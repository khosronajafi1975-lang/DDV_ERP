"""تست‌های لایهٔ Presentation و رجیستری ماژول‌های DG.

این تست‌ها «گارد» اصلاحات فاز ۱ دستورالعمل DIR-2026-10-21 هستند و تضمین
می‌کنند که:

* رجیستری canonical تنها منبع حقیقت نگاشت ماژول‌ها باقی بماند،
* هر ۲۱ ماژول DG بدون خطا بارگذاری شوند (پیش از این ۰ از ۲۱ کار می‌کرد)،
* هیچ ویوی DG از ``QMainWindow`` مشتق نشده باشد (در ``QStackedWidget``
  جاسازی نمی‌شود)،
* خطای بارگذاری ماژول هرگز به‌صورت خاموش بلعیده نشود.
"""

from __future__ import annotations

import os

import pytest

# باید پیش از ساخت QApplication تنظیم شود (اجرای بدون نمایشگر در CI).
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMainWindow, QWidget  # noqa: E402

from src.presentation.main_window import MainWindow  # noqa: E402
from src.presentation.module_registry import (  # noqa: E402
    MAIN_MODULE,
    MODULE_BY_CODE,
    MODULES,
    load_view_class,
    validate_registry,
)
from src.presentation.widgets import ModuleLoadErrorView  # noqa: E402


@pytest.fixture(scope="module")
def qapp() -> QApplication:
    """نمونهٔ سراسری ``QApplication`` برای کل ماژول تست."""
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture(scope="module")
def main_window(qapp: QApplication) -> MainWindow:
    """پنجرهٔ اصلی برای تست ناوبری."""
    window = MainWindow()
    yield window
    window.close()
    window.deleteLater()


def test_registry_is_valid() -> None:
    """رجیستری canonical نباید هیچ خطایی داشته باشد."""
    errors = validate_registry()
    assert errors == [], "خطاهای رجیستری:\n" + "\n".join(errors)


def test_registry_contains_all_dg_modules() -> None:
    """باید دقیقاً ۲۱ ماژول DG به‌علاوهٔ داشبورد اصلی ثبت شده باشد."""
    assert len(MODULES) == 21
    assert MAIN_MODULE.code == "DG-MAIN"
    assert set(MODULE_BY_CODE) == {f"DG{index:02d}" for index in range(1, 22)}


def test_registry_is_the_single_source_of_truth() -> None:
    """هیچ فهرست دومی از ماژول‌ها نباید در Presentation وجود داشته باشد."""
    from src.presentation import main_window

    assert not hasattr(main_window, "OFFICIAL_MODULES"), (
        "رجیستری دوم در main_window بازگردانده شده است؛ منبع حقیقت فقط src.presentation.module_registry است."
    )
    assert main_window.MODULE_BY_CODE is MODULE_BY_CODE


@pytest.mark.parametrize("entry", MODULES, ids=lambda e: e.code)
def test_module_view_is_importable_and_is_a_widget(entry) -> None:
    """هر ماژول باید قابل import باشد و ویوی آن ``QWidget`` باشد."""
    view_class = load_view_class(entry)
    assert issubclass(view_class, QWidget)
    assert not issubclass(view_class, QMainWindow), f"{entry.code}: ویوی DG نباید QMainWindow باشد."


def test_every_module_navigates_without_error(main_window: MainWindow) -> None:
    """کلیک روی هر ۲۱ آیتم سایدبار باید به یک ویوی واقعی منتهی شود."""
    for code in MODULE_BY_CODE:
        main_window.navigate_to_module(code)
        view = main_window.loaded_views.get(code)
        assert view is not None, f"{code}: ویو بارگذاری نشد."
        assert not isinstance(view, ModuleLoadErrorView), f"{code}: بارگذاری ماژول با خطا مواجه شد: {view.text()[:200]}"


def test_navigation_is_idempotent(main_window: MainWindow) -> None:
    """ناوبری مجدد نباید ویو را دوباره بسازد یا خطا بدهد."""
    main_window.navigate_to_module("DG01")
    first = main_window.loaded_views["DG01"]
    main_window.navigate_to_module("DG01")
    assert main_window.loaded_views["DG01"] is first


def test_unknown_module_code_is_ignored(main_window: MainWindow) -> None:
    """کد ناشناخته نباید باعث crash شود."""
    before = main_window.stacked_widget.count()
    main_window.navigate_to_module("DG99")
    assert main_window.stacked_widget.count() == before
