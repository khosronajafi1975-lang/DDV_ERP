# -*- coding: utf-8 -*-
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

from src.modules.ai_service import (
    AiConnectionError,
    AiInferenceConfig,
    AiInferenceService,
    AiResponseJsonError,
    AiResponseValidationError,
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
    """تابع نرمال‌سازی باید اعداد لاتین و فارسی را یکسان کند."""
    assert normalize_digits("۱۲۳۴۵") == "12345"
    assert normalize_digits("12,345") == "12345"
    assert normalize_digits("12345") == "12345"


def test_invalid_payload_is_rejected() -> None:
    """پیامد ناقص باید رد شود (نه اینکه بی‌صدا پذیرفته شود)."""
    with pytest.raises(Exception):
        CustomsDeclarationAnalysis.model_validate(
            {
                "declaration_number": "1029384756",
                "incoterm": "FOB",
                "hs_code": "84713020",
                "risk_level": "RED",
                "required_permits": [],
                "customs_value_irr": 100,
            }
        )


# ---------------------------------------------------------------------------
# استخراج و اعتبارسنجی JSON (بدون شبکه)
# ---------------------------------------------------------------------------
def test_extract_json_from_markdown_fence() -> None:
    """پاسخ fenced Markdown باید به JSON تبدیل شود."""
    service = AiInferenceService(AiInferenceConfig())
    payload = service._extract_first_json_payload(
        '```json\n{"declaration_number": "1"}\n```'
    )
    assert "declaration_number" in payload


def test_strict_json_rejects_nan_and_duplicate_keys() -> None:
    """JSON سخت‌گیرانه باید NaN و کلید تکراری را رد کند."""
    service = AiInferenceService(AiInferenceConfig())
    with pytest.raises(AiResponseJsonError):
        service._strict_json_loads('{"a": NaN}')
    with pytest.raises(AiResponseJsonError):
        service._strict_json_loads('{"a": 1, "a": 2}')


# ---------------------------------------------------------------------------
# یکپارچگی با daemon محلی Ollama (در صورت در دسترس بودن)
# ---------------------------------------------------------------------------
@pytest.mark.integration
def test_live_inference_roundtrip() -> None:
    """رفت round-trip روی daemon محلی، در صورت وجود مدل."""
    service = AiInferenceService(AiInferenceConfig(timeout_seconds=60.0))
    try:
        models = service.get_available_models()
    except AiConnectionError:
        pytest.skip("daemon محلی Ollama در دسترس نیست.")

    target_model = "qwen2.5:7b"
    if not any(target_model in name for name in models):
        pytest.skip(f"مدل {target_model} روی daemon نصب نیست.")

    result = service.generate_json_response(
        prompt=(
            "اظهارنامه شماره ۱۰۴۵۸۹۲ برای واردات لپ‌تاپ با کد تعرفه ۸۴۷۱.۳۰.۲۰ "
            "تحت شرایط تحویل فوب به ارزش تخمینی ۶۵۰,۰۰۰,۰۰۰ ریال ثبت شده است."
        ),
        response_model=CustomsDeclarationAnalysis,
        system_instruction="You are DDV_ERP Customs Engine. Output strictly the requested JSON structure.",
        model_name=target_model,
    )

    assert result.hs_code == "84713020"
    assert result.incoterm == "FOB"
    assert result.risk_level is CustomsRiskLevel.RED
