# 04 — Folder Structure (DDV ERP)

> این سند ساختار پوشه‌ای پروژه و مسئولیت هر بخش را در سطح معماری تعریف می‌کند.
> درخت زیر **عیناً از روی فایل‌سیستم زندهٔ مخزن** تولید شده است (snapshot: 2026-10-21).

---

## Purpose

تعیین محل صحیح هر لایه و جلوگیری از اختلاط مسئولیت‌ها از طریق ساختار فزیکی پروژه. این سند مرجع دائمی برای تعیین محل جایگذاری هر عنصر جدید است.

---

## Responsibility

- تعریف ساختار درختی لایه‌ها در سطح کلان.
- تعریف مسئولیت هر پوشهٔ اصلی.
- تعریف مرز فیزیکی بین لایه‌ها.
- الزام وجود `__init__.py` در هر پوشهٔ پکیج‌دار.
- ممنوعیت فایل‌های `.py` صفر بایتی.
- الزام وجود README داخلی در پوشه‌های اصلی (فقط مستندات معماری، بدون کد).
- حفظ تفکیک `config/` به‌عنوان لایهٔ پیکربندی متمرکز.

---

## Real Tree (وضعیت فعلی مخزن)

```
DDV_ERP/
├── .github/
│   └── workflows/               # CI: ruff → mypy → pytest
├── alembic/                     # مرجع یگانهٔ اسکیما (Alembic)
│   ├── versions/                # اسکریپت‌های revision
│   ├── env.py                   # تزریق DSN از config.database
│   └── script.py.mako
├── config/                      # لایهٔ پیکربندی متمرکز (برگ)
│   ├── application.py           # DDV_APP_*
│   ├── database.py              # DDV_DB_*
│   ├── environment.py           # DDV_ENV
│   ├── features.py              # DDV_FEATURE_*
│   ├── localization.py          # DDV_LOC_*
│   ├── logging.py               # DDV_LOG_*
│   ├── paths.py                 # DDV_PATH_*
│   ├── security.py              # DDV_SEC_*
│   ├── settings.py              # تجمیع‌کنندهٔ تنظیمات
│   ├── constants.py
│   ├── exceptions.py
│   ├── version.py
│   └── README.md
├── docs/                        # اسناد معماری و راهنماها (00 .. 12)
│   ├── adr/  api/  architecture/  database/
│   ├── master_data/  modules/  ui/  workflows/
│   └── 00_Project_Charter.md ... 12_Operations_Runbook.md
├── scripts/                     # اسکریپت‌های نگهداری (seed، audit، inspect)
│   ├── audit_codebase_contradictions.py
│   ├── db_audit.py
│   ├── inspect_enums.py
│   ├── inspect_inquiry.py
│   ├── inspect_tables.py
│   ├── seed_masterdata.py
│   └── seed_operational_masterdata.py
├── src/
│   ├── core/                    # قراردادها و primitiveهای مشترک
│   │   ├── contracts/
│   │   ├── enums/
│   │   └── identifiers.py
│   ├── domains/                 # منطق دامنهٔ خالص (بدون ORM، بدون Qt)
│   │   ├── crm/
│   │   └── shipment/
│   ├── infrastructure/          # persistence، repository، analytics
│   │   ├── analytics/
│   │   ├── database/
│   │   └── repositories/
│   ├── masterdata/              # دامنهٔ master data
│   │   ├── base/  finance/  geography/  logistics/
│   │   ├── numbering/  organization/  templates/  validators/
│   ├── modules/                 # ماژول‌های کسب‌وکار DG01 .. DG21
│   │   ├── dg01_shipment/ ... dg21_management_dashboard/
│   │   └── ai_service.py
│   ├── presentation/            # ویوها، تم، ویجت‌ها، ابزارهای RTL
│   │   ├── fonts/  icons/  layouts/  navigation/  resources/
│   │   ├── rtl/  shared/  styles/  translations/  widgets/
│   │   ├── dashboard_base.py
│   │   ├── main_window.py
│   │   └── module_registry.py
│   ├── __main__.py              # نقطهٔ ورود `python -m src`
│   ├── main.py                  # چرخهٔ عمر برنامه
│   └── module_runner.py         # اجرای تک‌ماژولی
├── tests/                       # مجموعهٔ تست pytest
│   ├── unit/
│   ├── conftest.py
│   └── test_*.py
├── tools/                       # ابزار توسعه (پکیج نیست؛ __init__.py ندارد)
│   └── project_exporter.py
├── .env                         # git-ignored — هرگز commit نشود
├── .env.example                 # الگوی همهٔ متغیرهای محیطی
├── alembic.ini                  # بدون هیچ credential
├── pyproject.toml               # build، وابستگی، lint، type، test
├── requirements.txt             # وابستگی‌های runtime پین‌شده
└── run_dg.py                    # راه‌انداز تک‌ماژولی
```

> پوشه‌های `venv/`، `.venv/`، `__pycache__/`، `.pytest_cache/`، `.mypy_cache/`،
> `.ruff_cache/`، `build/`، `dist/`، `logs/`، `storage/` و `_ai_export/` در درخت
> بالا **عمداً حذف شده‌اند**؛ این‌ها artifact هستند و در `.gitignore` نیز هستند.

---

## Layer Placement Rules

| مسیر | لایه | مسئولیت | وابستگی مجاز |
|---|---|---|---|
| `src/presentation/` | Presentation | ویو، تم، ویجت، RTL، ترجمه | `src.modules`، `src.core`، `config` |
| `src/modules/` | DG Modules | هماهنگ‌کنندهٔ ماژول‌های کسب‌وکار DG01..DG21 | `src.domains`، `src.core`، `src.infrastructure` (از راه پورت) |
| `src/domains/` | Business Domains | منطق دامنهٔ خالص، بدون ORM و بدون Qt | `src.core`، `config` |
| `src/masterdata/` | Master Data | موجودیت‌ها و قواعد master data | `src.core`، `config` |
| `src/core/` | Core | قرارداد، enum، شناسه (UUIDv7)، ابزار مشترک | `config` |
| `src/infrastructure/` | Infrastructure | persistence، repository، اتصال به سرویس بیرونی | `src.core`، `src.domains` (قرارداد) |
| `config/` | Configuration | تنظیمات، مسیرها، نسخه — **بدون منطق کسب‌وکار** | هیچ لایهٔ بالاتری |
| `alembic/` | Migration | اسکیما؛ تنها مرجع ساخت جدول | `src.infrastructure.database`، `config` |
| `tests/` | Testing | اعتبارسنجی رفتار لایه‌ها | همهٔ لایه‌ها (فقط در تست) |
| `scripts/` | Maintenance | seed، audit، بازرسی | `src.*`، `config` |
| `tools/` | Dev Tooling | ابزارهای توسعه (exporter و ...) | `src.*` (اختیاری) |

### قاعدهٔ جهت وابستگی

```
presentation  ->  modules  ->  domains  ->  core
                                ^
                                |
                        infrastructure  (پیاده‌سازی پورت‌های دامنه)

config  =  لایهٔ برگ  (هیچ‌جا به آن وابسته نیست؛ همه به آن وابسته‌اند)
```

- `presentation` **هرگز** مستقیم به DB/ORM وابسته نمی‌شود (قانون R4).
- `domains` **هرگز** به `infrastructure`، `presentation` یا ORM وابسته نمی‌شود.
- `infrastructure` **هرگز** به `presentation` وابسته نمی‌شود.
- `config` **هرگز** به هیچ لایهٔ بالاتری وابسته نمی‌شود.
- هیچ مسیر مطلق، رمز یا endpoint ثابتی در کد مجاز نیست (قانون R10) — همه از `config/`.

---

## `__init__.py` Rule

1. **هر پوشه‌ای که ماژول Python دارد، یک پکیج است و باید `__init__.py` داشته باشد.**
   بدون `__init__.py`، پوشه یک *implicit namespace package* است و:
   - در بسته‌بندی (`pip install -e .` / wheel) به‌درستی کشف نمی‌شود؛
   - ابزارهای static analysis و IDE آن را ناقص می‌بینند؛
   - مرز مالکیت کد مبهم می‌شود.
2. `__init__.py` باید **حداقل یک docstring** داشته باشد که نقش پکیج را در یک جمله
   توضیح دهد. `__init__.py` خالیِ مطلق مجاز نیست.
3. `__init__.py` نباید منطق اجرایی، import سنگین (مانند ایجاد `QApplication` یا اتصال
   به DB) یا side-effect داشته باشد. فقط `import` و `__all__` مجاز است.
4. استثنا: پوشه‌های ابزار (`tools/`, `scripts/`) **پکیج نیستند** و نباید
   `__init__.py` داشته باشند؛ اسکریپت‌ها مستقیم اجرا می‌شوند.
5. پوشه‌های داده (`docs/`, `alembic/versions/`, `storage/`) پکیج نیستند و
   `__init__.py` در آن‌ها معنا ندارد.

---

## Zero-Byte Module Rule

1. **هیچ فایل `.py` صفر بایتی در مخزن باقی نمی‌ماند** (قانون R6).
2. فایل `__init__.py` خالی نیز مجاز **نیست** — باید docstring داشته باشد.
3. اگر یک ماژول هنوز هیچ کاری انجام نمی‌دهد، یکی از این دو تصمیم الزامی است:
   - **حذف کامل** فایل و پوشهٔ آن (پوشهٔ استخوانی، «ساختار بدون محتوا»)، یا
   - **پیاده‌سازی واقعی** با یک قرارداد مشخص (مدل، سرویس، ویو، تابع).
4. ساخت پوشهٔ خالی صرفاً برای «ساختار بدون محتوا» ممنوع است؛ پوشه باید محتوای
   اجرایی داشته باشد.
5. اسکن این قاعده به‌صورت دوره‌ای:

   ```powershell
   Get-ChildItem -Recurse -File -Filter *.py |
       Where-Object { $_.Length -eq 0 -and $_.FullName -notmatch '\\(\.venv|venv)\\' }
   ```

   خروجی این دستور باید **خالی** باشد.

---

## Allowed Scope

- تعریف tree structure و مسئولیت پوشه‌ها.
- تعریف مرز فیزیکی و boundary definition.
- تعریف قواعد جایگذاری عناصر جدید.
- تعریف قواعد `__init__.py` و ممنوعیت فایل صفر بایتی.
- تعریف قواعد README داخلی پوشه‌ها.

---

## Forbidden Scope

- source code یا implementation detail.
- runtime behavior.
- منطق بیزینسی یا دامنه.
- تنظیمات اجرایی فریم‌ورک.

---

## Dependencies

- وابسته به: `00_Project_Charter.md`، `01_System_Architecture.md`
- مرجع برای: `05_Dependency_Rules.md` و تمام Guidelineهای لایه‌ای.

---

## Future Expansion Rules

1. هر پوشهٔ جدید باید پیش از ایجاد از نظر معماری و وابستگی‌ها تأیید شود.
2. ساختار پوشه‌ای باید انعکاس مستقیم مرزهای لایه‌ای باشد.
3. هیچ عنصر اجرایی نباید خارج از پوشهٔ لایهٔ مسئول خود قرار گیرد.
4. هر پوشهٔ اصلی باید دارای README داخلی معماری باشد.
5. هر پوشهٔ کدی جدید باید `__init__.py` دارای docstring داشته باشد.
6. هیچ فایل `.py` صفر بایتی مجاز نیست؛ فایل بی‌محتوا حذف می‌شود.
7. تغییر در ساختار پوشه‌ایِ لایهٔ FROZEN تا بازنگری Release مجاز نیست.
8. با تغییر ساختار، درخت این سند باید هم‌زمان به‌روزرسانی شود.
