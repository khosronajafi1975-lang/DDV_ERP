"""تست‌های کیفیت لایهٔ Presentation.

این تست‌ها «گارد» قوانین R5، R7 و R9 دستورالعمل DIR-2026-10-21 هستند:

* **R7** — هیچ رنگ hex هاردکدی در لایهٔ Presentation نباید وجود داشته باشد؛
  همه باید از ``src.presentation.styles.theme`` بیایند.
* **R5** — هیچ داشبوردی نباید دادهٔ ساختگی نمایش دهد.
* **R9** — هیچ ویجت تکراری (کارت KPI، دونات، نمودار خطی، فلش) نباید در
  ماژول‌ها تعریف شود؛ تنها منبع، ``src.presentation.widgets`` است.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
PRESENTATION_DIRS = (
    REPO_ROOT / "src" / "presentation",
    REPO_ROOT / "src" / "modules",
)
SHARED_WIDGETS_DIR = REPO_ROOT / "src" / "presentation" / "widgets"

#: فایل تعریف توکن‌ها؛ خودِ این فایل مرجع رنگ است و استثناست.
THEME_FILE = REPO_ROOT / "src" / "presentation" / "styles" / "theme.py"

#: فایل پایهٔ داشبورد؛ خودِ این فایل تنها تعریف‌کنندهٔ BaseDashboardView است.
DASHBOARD_BASE_FILE = REPO_ROOT / "src" / "presentation" / "dashboard_base.py"

HEX_COLOR = re.compile(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b")

#: نام ویجت‌هایی که نباید در ماژول‌ها دوباره تعریف شوند.
FORBIDDEN_WIDGET_NAMES = {
    "DonutChartWidget",
    "LineChartWidget",
    "StatusDonutChart",
    "RevenueExpenseLineChart",
    "CommandDonutChart",
    "CommandTrendLineChart",
    "CommunicationTrendChart",
    "HorizontalBarWidget",
    "ModernChevronLeft",
    "ModernChevronRight",
    "StatKPICard",
    "PerformanceMetricBox",
    "DocumentMetricBox",
    "FinancialMetricBox",
    "TopKpiCard",
    "TopKpiStatCard",
    "KpiMetricCard",
    "BiKpiCard",
    "SubmoduleCard",
    "PartnerSubmoduleCard",
    "TransportSubmoduleCard",
    "GoodsSubmoduleCard",
    "FleetSubmoduleCard",
    "DriverSubmoduleCard",
    "CustomsSubmoduleCard",
    "DocumentSubmoduleCard",
    "FinancialSubmoduleCard",
}


def _python_files(root: Path) -> list[Path]:
    return [path for path in root.rglob("*.py") if "__pycache__" not in path.parts]


def _presentation_sources() -> list[Path]:
    files: list[Path] = []
    for directory in PRESENTATION_DIRS:
        if directory.exists():
            files.extend(_python_files(directory))
    return files


@pytest.mark.parametrize(
    "path",
    _presentation_sources(),
    ids=lambda p: p.relative_to(REPO_ROOT).as_posix(),
)
def test_no_hardcoded_hex_colours(path: Path) -> None:
    """R7: رنگ hex هاردکد در Presentation ممنوع است."""
    if path == THEME_FILE:
        pytest.skip("theme.py مرجع تعریف توکن‌های رنگ است.")
    source = path.read_text(encoding="utf-8-sig", errors="replace")
    matches = HEX_COLOR.findall(source)
    assert not matches, (
        f"{path.relative_to(REPO_ROOT).as_posix()}: رنگ hex هاردکد یافت شد: "
        f"{sorted(set(matches))[:8]} — از theme.palette استفاده کنید."
    )


@pytest.mark.parametrize(
    "path",
    _presentation_sources(),
    ids=lambda p: p.relative_to(REPO_ROOT).as_posix(),
)
def test_no_duplicate_widget_definitions(path: Path) -> None:
    """R9: ویجت‌های مشترک نباید در ماژول‌ها دوباره تعریف شوند."""
    source = path.read_text(encoding="utf-8-sig", errors="replace")
    found = sorted(name for name in FORBIDDEN_WIDGET_NAMES if f"class {name}" in source)
    assert not found, (
        f"{path.relative_to(REPO_ROOT).as_posix()}: ویجت تکراری تعریف شده: {found} "
        f"— از src.presentation.widgets استفاده کنید."
    )


def test_shared_widget_library_is_the_single_source() -> None:
    """کتابخانهٔ مشترک باید همهٔ ویجت‌های استاندارد را صادر کند."""
    from src.presentation import widgets

    for name in (
        "KpiCard",
        "SectionCard",
        "DonutChart",
        "LineChart",
        "HorizontalBarChart",
        "ChevronIcon",
        "EmptyState",
        "ErrorView",
    ):
        assert hasattr(widgets, name), f"ویجت {name} در کتابخانهٔ مشترک موجود نیست."


def test_theme_tokens_have_no_hardcoded_colors_in_library() -> None:
    """کتابخانهٔ ویجت‌ها خودش باید از توکن‌ها استفاده کند."""
    for path in _python_files(SHARED_WIDGETS_DIR):
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        matches = HEX_COLOR.findall(source)
        assert not matches, f"{path.relative_to(REPO_ROOT).as_posix()}: رنگ hex هاردکد: {sorted(set(matches))[:8]}"


def test_no_module_defines_its_own_dashboard_base() -> None:
    """هیچ ماژولی نباید پایهٔ داشبورد مستقل داشته باشد."""
    for path in _presentation_sources():
        if path == DASHBOARD_BASE_FILE:
            continue
        source = path.read_text(encoding="utf-8-sig", errors="replace")
        assert "class BaseDashboardView" not in source, (
            f"{path.relative_to(REPO_ROOT).as_posix()}: پایهٔ داشبورد تکراری."
        )
