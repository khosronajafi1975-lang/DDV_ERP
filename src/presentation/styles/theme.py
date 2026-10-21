"""توکن‌های طراحی (Design Tokens) لایهٔ Presentation.

قانون R7 دستورالعمل DIR-2026-10-21 می‌گوید هیچ رنگ، فونت، شعاع یا فاصلهٔ
هاردکدی در Presentation مجاز نیست. همهٔ ویوها باید مقادیر را از این ماژول
بگیرند تا یک زبان بصری واحد در کل سامانه حاکم باشد.

پیش از این، ده‌ها کد رنگ hex در ۲۱ فایل داشبورد پخش شده بود و پالت‌ها ناسازگار
بودند (مثلاً «سومین آبی» در dg03–dg06، «آبی نفتی» در dg07 و «آبی روشن» در
dg02/dg08/dg09/dg10 برای یک کارت یکسان).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from PySide6.QtGui import QFont, QFontDatabase

__all__ = [
    "Palette",
    "Spacing",
    "Radius",
    "Typography",
    "Theme",
    "theme",
    "resolve_ui_font",
]


@dataclass(frozen=True)
class Palette:
    """پالت رنگی سامانه (مقیاس Tailwind)."""

    # خنثی‌ها
    slate_50: Final[str] = "#F8FAFC"
    slate_100: Final[str] = "#F1F5F9"
    slate_200: Final[str] = "#E2E8F0"
    slate_300: Final[str] = "#CBD5E1"
    slate_400: Final[str] = "#94A3B8"
    slate_500: Final[str] = "#64748B"
    slate_600: Final[str] = "#475569"
    slate_700: Final[str] = "#334155"
    slate_800: Final[str] = "#1E293B"
    slate_900: Final[str] = "#0F172A"
    navy_900: Final[str] = "#0B1A30"

    # رنگ اصلی (Primary)
    sky_50: Final[str] = "#F0F9FF"
    sky_100: Final[str] = "#E0F2FE"
    sky_400: Final[str] = "#38BDF8"
    sky_500: Final[str] = "#0EA5E9"
    sky_600: Final[str] = "#0284C7"
    sky_700: Final[str] = "#0369A1"

    # رنگ‌های معنایی
    blue_600: Final[str] = "#2563EB"
    blue_700: Final[str] = "#1D4ED8"
    green_600: Final[str] = "#16A34A"
    green_50: Final[str] = "#F0FDF4"
    red_50: Final[str] = "#FEF2F2"
    red_200: Final[str] = "#FECACA"
    red_700: Final[str] = "#991B1B"
    red_800: Final[str] = "#7F1D1D"
    red_600: Final[str] = "#DC2626"
    amber_500: Final[str] = "#F59E0B"
    amber_50: Final[str] = "#FFFBEB"

    # سطوح
    surface: Final[str] = "#FFFFFF"
    app_background: Final[str] = "#F0F4F9"
    border: Final[str] = "#E2E8F0"
    text_primary: Final[str] = "#0F172A"
    text_secondary: Final[str] = "#64748B"
    text_inverse: Final[str] = "#FFFFFF"


@dataclass(frozen=True)
class Spacing:
    """فاصله‌های استاندارد (پیکسل)."""

    xxs: Final[int] = 2
    xs: Final[int] = 4
    sm: Final[int] = 8
    md: Final[int] = 12
    lg: Final[int] = 16
    xl: Final[int] = 24
    xxl: Final[int] = 32
    xxxl: Final[int] = 48


@dataclass(frozen=True)
class Radius:
    """شعاع گردی گوشه‌ها (پیکسل)."""

    sm: Final[int] = 6
    md: Final[int] = 8
    lg: Final[int] = 10
    xl: Final[int] = 12
    pill: Final[int] = 999


@dataclass(frozen=True)
class Typography:
    """اندازه‌های تایپوگرافی (پیکسل)."""

    caption: Final[int] = 10
    small: Final[int] = 11
    body: Final[int] = 12
    body_large: Final[int] = 13
    subtitle: Final[int] = 14
    title: Final[int] = 16
    headline: Final[int] = 20
    display: Final[int] = 28


@dataclass(frozen=True)
class Theme:
    """مجموعهٔ توکن‌های فعال."""

    palette: Palette = Palette()
    spacing: Spacing = Spacing()
    radius: Radius = Radius()
    typography: Typography = Typography()


theme = Theme()


#: فونت‌های ترجیحی به ترتیب اولویت. اولین فونت نصب‌شده انتخاب می‌شود.
#: Shabnam در این فهرست نیست چون روی اکثر ویندوزها نصب نیست و بی‌صدا
#: به فونت لاتین fallback می‌کرد (قلم فارسی درست نمایش داده نمی‌شد).
PREFERRED_FONT_FAMILIES: Final[tuple[str, ...]] = (
    "Vazirmatn",
    "Segoe UI",
    "Tahoma",
    "Arial",
)

#: فونتی که در محیط‌های بدون نمایشگر (که پایگاه فونت Qt خالی است) به‌عنوان
#: نام فونت اعلام می‌شود تا سیستم‌عامل آن را هنگام رندر واقعی resolve کند.
HEADLESS_FALLBACK_FAMILY: Final[str] = "Tahoma"


def resolve_ui_font(point_size: int = 10) -> QFont:
    """بهترین فونت موجودِ پشتیبان فارسی را برمی‌گرداند.

    اگر هیچ‌کدام از فونت‌های ترجیحی نصب نباشد، به فونت پیش‌فرض Qt
    برمی‌گردد — اما هرگز نام فونتِ ناموجود را برنمی‌گرداند.

    در محیط‌های بدون نمایشگر (offscreen/CI) پایگاه فونت Qt **خالی** است؛ در
    آن حالت نام فونت خالی برنمی‌گردانیم، بلکه یک فونت استانداردِ
    پشتیبانِ فارسی انتخاب می‌شود تا هنگام رندر واقعی، سیستم‌عامل آن را
    resolve کند.
    """
    available = set(QFontDatabase.families())

    if not available:
        # محیط headless: پایگاه فونت در دسترس نیست.
        return QFont(HEADLESS_FALLBACK_FAMILY, point_size)

    for family in PREFERRED_FONT_FAMILIES:
        if family in available:
            return QFont(family, point_size)
    return QFont("", point_size)
