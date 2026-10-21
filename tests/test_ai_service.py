"""تست‌های مرز AI (Inference Service).

پیش از این، «خودآزمون» به‌صورت یک تابع ``_run_self_test`` داخل خود ماژول
``src/modules/ai_service.py`` نوشته شده بود که:

* با ``print`` خروجی می‌داد و **توسط pytest جمع‌آوری نمی‌شد** (پوشش صفر)،
* در انتها ادعای «10/10 Production-Grade Verification Passed» می‌کرد در حالی
  که فقط ۵ assert اجرا می‌شد و بخش زندهٔ آن اغلب skip می‌شد،
* از ``assert`` خام استفاده می‌کرد که در اجرای ``python -O`` حذف می‌شود.

اکنون همان سناریو به‌صورت تست استاندارد pytest پیاده شده است: بخش واحد بدون
شبکه، و بخش یکپارچگی فقط در صورت در دسترس بودن daemon محلی Ollama اجرا می‌شود.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from src.modules.ai_service import (
    AiConnectionError,
    AiInferenceConfig,
    AiInferenceService,
    CustomsDeclarationAnalysis,
    CustomsRiskLevel,
    normalize_digits,
)

pytestmark = pytest.mark.unit


# ---------------------------------------------------------------------------
# اعتبارسنجی داده (بدون شبکه)
# ---------------------------------------------------------------------------
def test_customs_payload_normalization() -> None:
    """اعداد فارسی، جداکنندهٔ هزار و نقطهٔ HS-Code باید نرمال شوند."""
    payload = {
        "declaration_number": "۱۰۲۹۳۸۴۷۵۶",
        "incoterm": "fob",
        "hs_code": "۸۴۷۱.۳۰.۲۰",
        "risk_level": "RED",
        "required_permits": ["وزارت صمت", "مجوز استاندارد"],
        "customs_value_irr": "۴,۵۰۰,۰۰۰,۰۰۰",
    }
    obj = CustomsDeclarationAnalysis.model_validate(payload)

    assert obj.declaration_number == "1029384756"
    assert obj.incoterm == "FOB"
    assert obj.hs_code == "84713020"
    assert obj.customs_value_irr == 4_500_000_000
    assert obj.risk_level is CustomsRiskLevel.RED


def test_normalize_digits_handles_both_scripts() -> None:
    """تابع نرمال‌سازی باید اعداد فارسی و عربی را به لاتین تبدیل کند.

    این تابع فقط ارقام را تبدیل می‌کند؛ جداکنندهٔ هزار در validator
    ``_normalize_value_irr`` حذف می‌شود.
    """
    assert normalize_digits("۱۲۳۴۵") == "12345"
    assert normalize_digits("١٢٣٤٥") == "12345"
    assert normalize_digits("12345") == "12345"
    assert normalize_digits("12,345") == "12,345"


def test_invalid_payload_is_rejected() -> None:
    """پیامد ناقص یا نامعتبر باید رد شود (نه اینکه بی‌صدا پذیرفته شود)."""
    base = {
        "declaration_number": "1029384756",
        "incoterm": "FOB",
        "hs_code": "84713020",
        "risk_level": "RED",
        "required_permits": [],
        "customs_value_irr": 100,
    }

    # مقدار نامشخص (مقدار صفر ممنوع است)
    with pytest.raises(ValidationError):
        CustomsDeclarationAnalysis.model_validate({**base, "customs_value_irr": 0})

    # کد تعرفهٔ نامعتبر
    with pytest.raises(ValidationError):
        CustomsDeclarationAnalysis.model_validate({**base, "hs_code": "123"})

    # اینکوترم نامعتبر
    with pytest.raises(ValidationError):
        CustomsDeclarationAnalysis.model_validate({**base, "incoterm": "XXX"})

    # فیلد اضافه (مدل extra="forbid" دارد)
    with pytest.raises(ValidationError):
        CustomsDeclarationAnalysis.model_validate({**base, "unexpected": "value"})


# ---------------------------------------------------------------------------
# استخراج و اعتبارسنجی JSON (بدون شبکه)
# ---------------------------------------------------------------------------
def test_extract_json_from_markdown_fence() -> None:
    """پاسخ fenced Markdown باید به JSON تبدیل شود."""
    service = AiInferenceService(AiInferenceConfig())
    payload = service._extract_first_json_payload('```json\n{"declaration_number": "1"}\n```')
    assert "declaration_number" in payload


def test_strict_json_rejects_nan_and_duplicate_keys() -> None:
    """JSON سخت‌گیرانه باید NaN و کلید تکراری را رد کند.

    ``_strict_json_loads`` در سطح پایین ``ValueError`` پرتاب می‌کند؛
    ``generate_json_response`` این خطا را به ``AiResponseJsonError`` تبدیل
    می‌کند (ترجمهٔ خطا در مرز سرویس).
    """
    service = AiInferenceService(AiInferenceConfig())
    with pytest.raises(ValueError):
        service._strict_json_loads('{"a": NaN}')
    with pytest.raises(ValueError):
        service._strict_json_loads('{"a": 1, "a": 2}')
    with pytest.raises(ValueError):
        service._strict_json_loads('{"a": Infinity}')


# ---------------------------------------------------------------------------
# یکپارچگی با daemon محلی Ollama (در صورت در دسترس بودن)
# ---------------------------------------------------------------------------
@pytest.mark.integration
def test_live_inference_roundtrip() -> None:
    """رفت round-trip روی daemon محلی، در صورت وجود مدل.

    این تست به یک LLM واقعی نیاز دارد؛ اگر daemon در دسترس نباشد یا مدل
    روی سخت‌افزار این ماشین در بازهٔ زمانی پاسخ ندهد، **skip** می‌شود (نه
    fail). یک تست flaky که به سرعت سخت‌افزار وابسته باشد، خودش یک نقص است.
    """
    service = AiInferenceService(AiInferenceConfig(timeout_seconds=30.0))
    try:
        models = service.get_available_models()
    except AiConnectionError:
        pytest.skip("daemon محلی Ollama در دسترس نیست.")

    target_model = "qwen2.5:7b"
    if not any(target_model in name for name in models):
        pytest.skip(f"مدل {target_model} روی daemon نصب نیست.")

    try:
        result = service.generate_json_response(
            prompt=(
                "اظهارنامه شماره ۱۰۴۵۸۹۲ برای واردات لپ‌تاپ با کد تعرفه ۸۴۷۱.۳۰.۲۰ "
                "تحت شرایط تحویل فوب به ارزش تخمینی ۶۵۰,۰۰۰,۰۰۰ ریال ثبت شده است."
            ),
            response_model=CustomsDeclarationAnalysis,
            system_instruction=("You are DDV_ERP Customs Engine. Output strictly the requested JSON structure."),
            model_name=target_model,
        )
    except AiConnectionError as exc:
        pytest.skip(f"استنتاج LLM در بازهٔ زمانی پاسخ نداد: {exc}")

    assert result.hs_code == "84713020"
    assert result.incoterm == "FOB"
    assert result.risk_level is CustomsRiskLevel.RED
