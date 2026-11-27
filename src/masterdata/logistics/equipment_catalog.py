"""بذر نوع تجهیزات. منبع دائمی جدول مستردیتا است، نه خود این دیکشنری."""
from __future__ import annotations

EQUIPMENT_TYPES: dict[str, dict] = {
    "van": {
        "name": "Van / Dry Van",
        "fa": "ون و اتاقدار",
        "items": [
            {"code": "V", "label": "Dry Van", "fa": "اتاقدار خشک", "type": "base"},
            {"code": "VA", "label": "Van Air Ride", "fa": "ون تعلیق بادی", "type": "sub"},
            {"code": "VS", "label": "Van Conestoga", "fa": "ون چادر کشویی", "type": "sub"},
            {"code": "V2", "label": "Van Double", "fa": "ون دو محموله", "type": "sub"},
            {"code": "VZ", "label": "Van Hazmat", "fa": "ون مواد خطرناک", "type": "sub"},
            {"code": "VH", "label": "Van Hotshot", "fa": "ون بار فوری", "type": "sub"},
            {"code": "VI", "label": "Van Insulated", "fa": "ون عایق", "type": "sub"},
            {"code": "VN", "label": "Van Intermodal", "fa": "ون چندوجهی", "type": "sub"},
            {"code": "VG", "label": "Van Lift Gate", "fa": "ون بالابر عقب", "type": "sub"},
            {"code": "OT", "label": "Van Open Top", "fa": "ون بدون سقف", "type": "sub"},
            {"code": "VV", "label": "Van Vented", "fa": "ون تهویهدار", "type": "sub"},
            {"code": "VC", "label": "Van w/ Curtains", "fa": "ون چادری", "type": "sub"},
        ],
    },
    "reefer": {
        "name": "Reefer",
        "fa": "یخچالی",
        "items": [
            {"code": "R", "label": "Reefer", "fa": "یخچالی", "type": "base"},
            {"code": "RA", "label": "Reefer Air-Ride", "fa": "یخچالی تعلیق بادی", "type": "sub"},
            {"code": "R2", "label": "Reefer Double", "fa": "یخچالی دو محموله", "type": "sub"},
            {"code": "RZ", "label": "Reefer Hazmat", "fa": "یخچالی مواد خطرناک", "type": "sub"},
            {"code": "RN", "label": "Reefer Intermodal", "fa": "یخچالی چندوجهی", "type": "sub"},
        ],
    },
    "flatbed": {
        "name": "Flatbed / Open Deck",
        "fa": "کفی و کمرشکن",
        "items": [
            {"code": "F", "label": "Flatbed", "fa": "کفی", "type": "base"},
            {"code": "FA", "label": "Flatbed Air-Ride", "fa": "کفی تعلیق بادی", "type": "sub"},
            {"code": "FN", "label": "Flatbed Conestoga", "fa": "کفی چادر کشویی", "type": "sub"},
            {"code": "F2", "label": "Flatbed Double", "fa": "کفی دو محموله", "type": "sub"},
            {"code": "FZ", "label": "Flatbed Hazmat", "fa": "کفی مواد خطرناک", "type": "sub"},
            {"code": "FH", "label": "Flatbed Hotshot", "fa": "کفی بار فوری", "type": "sub"},
            {"code": "MX", "label": "Flatbed Maxi", "fa": "کفی حجیم", "type": "sub"},
            {"code": "FD", "label": "Flatbed or Step Deck", "fa": "کفی/پلهای", "type": "sub"},
            {"code": "FO", "label": "Flatbed Over Dimension", "fa": "کفی فوقحجیم", "type": "sub"},
            {"code": "FS", "label": "Flatbed w/ Sides", "fa": "کفی با دیواره", "type": "sub"},
            {"code": "FT", "label": "Flatbed w/ Tarps", "fa": "کفی برزنت‌دار", "type": "sub"},
            {"code": "SD", "label": "Step Deck", "fa": "کفی پلهای", "type": "base"},
            {"code": "SN", "label": "Stepdeck Conestoga", "fa": "پلهای چادر کشویی", "type": "sub"},
            {"code": "DD", "label": "Double Drop", "fa": "تریلر دوطبقه پایین", "type": "base"},
            {"code": "LB", "label": "Lowboy", "fa": "کمرشکن", "type": "base"},
            {"code": "RG", "label": "Removable Gooseneck", "fa": "کمرشکن گردن جداشدنی", "type": "sub"},
        ],
    },
    "tanker": {
        "name": "Tanker / Bulk",
        "fa": "تانکر و فله",
        "items": [
            {"code": "T", "label": "Tanker", "fa": "تانکر", "type": "base"},
            {"code": "TA", "label": "Tanker Aluminum", "fa": "تانکر آلومینیومی", "type": "sub"},
            {"code": "TS", "label": "Tanker Steel", "fa": "تانکر فولادی", "type": "sub"},
            {"code": "TN", "label": "Tanker Intermodal", "fa": "تانکر چندوجهی", "type": "sub"},
            {"code": "B", "label": "Dry Bulk", "fa": "فلهبر خشک", "type": "base"},
            {"code": "HB", "label": "Hopper Bottom", "fa": "فلهبر تخلیه از پایین", "type": "sub"},
            {"code": "NU", "label": "Pneumatic", "fa": "تانکر بادی فله خشک", "type": "sub"},
        ],
    },
    "container": {
        "name": "Container / Auto",
        "fa": "کانتینر و خودروبر",
        "items": [
            {"code": "C", "label": "Container", "fa": "کانتینر", "type": "base"},
            {"code": "CI", "label": "Container Insulated", "fa": "کانتینر عایق", "type": "sub"},
            {"code": "CR", "label": "Container Refrigerated", "fa": "کانتینر یخچالی", "type": "sub"},
            {"code": "AC", "label": "Auto Carrier", "fa": "خودروبر", "type": "base"},
            {"code": "CN", "label": "Conestoga", "fa": "چادر کشویی", "type": "base"},
        ],
    },
    "specialized": {
        "name": "Specialized / Heavy Haul",
        "fa": "تخصصی و سنگین",
        "items": [
            {"code": "DT", "label": "Dump Trailer", "fa": "کمپرسی", "type": "base"},
            {"code": "CV", "label": "Conveyor", "fa": "تریلر نوار نقاله", "type": "sub"},
            {"code": "LA", "label": "Drop Deck Landoll", "fa": "تریلر هیدرولیک", "type": "sub"},
            {"code": "BT", "label": "B-Train", "fa": "دو تریلی متصل", "type": "sub"},
            {"code": "PO", "label": "Power Only", "fa": "فقط کشنده", "type": "base"},
            {"code": "ST", "label": "Stretch Trailer", "fa": "تریلر قابل گسترش", "type": "sub"},
            {"code": "TT", "label": "Truck and Trailer", "fa": "کامیون + تریلی", "type": "base"},
        ],
    },
}

EQUIPMENT_EDI_CODES: dict[str, str] = {
    "TF": "Dry Freight Trailer",
    "TE": "Trailer",
    "FT": "Flatbed Trailer",
    "RC": "Refrigerated Car",
    "TA": "Heated / Insulated / Ventilated",
    "DD": "Double-Drop Trailer",
    "FH": "Flatbed with Headboards",
    "OT": "Open-top / Flatbed",
}
