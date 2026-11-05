# -*- coding: utf-8 -*-
"""ابعاد، فواصل و شعاع‌های گوشه استاندارد سیستم DDV_ERP."""

from __future__ import annotations


class Dimensions:
    # ابعاد پایه نوارها
    SIDEBAR_WIDTH: int = 240
    TOPBAR_HEIGHT: int = 60

    # فواصل استاندارد (Padding & Margin)
    PAD_XS: int = 4
    PAD_SM: int = 8
    PAD_MD: int = 16
    PAD_LG: int = 24
    PAD_XL: int = 32

    # شعاع گوشه‌ها (Border Radius)
    RADIUS_SM: int = 4
    RADIUS_MD: int = 8
    RADIUS_LG: int = 12
    BTN_RADIUS: int = 6

    # دکمه‌ها و المان‌های تعاملی
    BTN_HEIGHT_SM: int = 32
    BTN_HEIGHT_MD: int = 38
    BTN_HEIGHT_LG: int = 44
    BTN_HORIZONTAL_PADDING: int = 14
