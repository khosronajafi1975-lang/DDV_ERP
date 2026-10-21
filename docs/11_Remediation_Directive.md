# DDV_ERP — دستورالعمل رفع نواقص و بازآرایی (Remediation Directive)

**شناسه:** DIR-2026-10-21
**وضعیت:** فعال (Active) — سند حاکم اجرایی
**دامنه:** کل مخزن `DDV_ERP` تا «مرحلهٔ فعلی ساخته‌شده» (Stage‑1: Presentation + MasterData + CRM/Shipment Domain + Infrastructure)
**قاعدهٔ حاکم:** هیچ اقدامی که «رفع موقت»، «باقی‌گذاشتن خطا»، «شبیه‌سازی موفقیت» یا «استقرار راه‌حل در محل نادرست» باشد مجاز نیست. هر فایل یا یک قرارداد واقعی دارد یا حذف می‌شود.

---

## ۰. خط‌پایه (Baseline) — وضعیت واقعی در `D:\DDV_ERP`

| سنجه | مقدار |
|---|---|
| فایل `.py` | 262 |
| فایل `.py` **صفر بایتی** | **140 (53٪)** |
| خطوط `.py` (بدون venv) | ~15,110 |
| پوشه‌های فاقد `__init__.py` | 18 |
| پوشه‌های استخوانی بازمانده از بازآرایی | 20 |
| وضعیت Git | branch `feature/modular-expansion` — ۲۴ تغییر، ۵۲ حذف، ۶۴ untracked |
| ماژول‌های DG | ۲۱ (dg01 کامل‌ترین، dg02–dg08+dg10 فقط presentation، dg09/dg11–dg21 اسکلت خالی) |
| رجیستری‌های رقیب DG | ۳ |
| پوسته‌های (Shell) رقیب | ۴ |
| نقطهٔ ورود اجرایی | ۲۶ (۱۱ معتبر) |

### ۰.۱ دکان‌های بازمانده از بازآرایی (باید حذف شوند)
`src/api/` · `src/core/{base,common,constants,contracts,enums,events,exceptions,helpers,middleware,permissions,security,services,utils}/` · `src/integrations/{banks,customs,email,exchange_rates,gapgpt,gps,openai,sms}/` · `src/presentation/{fonts,icons,layouts,navigation,resources,rtl,shared,styles,translations}/` · `src/infrastructure/{ai,cache,email,logging,monitoring,ocr,queue,scheduler,sms,storage}/`
> این پوشه‌ها تنها `__pycache__` دارند؛ هیچ کد زنده‌ای ندارند و صرفاً «ساختار بدون محتوا» هستند.

---

## ۱. قواعد غیرقابل مذاکره (Non‑Negotiable Rules)

| # | قاعده |
|---|---|
| **R1** | **Alembic تنها مرجع اسکیما است.** `Base.metadata.create_all()` در هیچ نقطه‌ای از کد اجرایی (نه `lifecycle`، نه `bootstrap`) فراخوانی نمی‌شود. |
| **R2** | **برای هر مفهوم دامنه دقیقاً یک تعریف ORM وجود دارد.** مدل‌های تکراری (`crm_customers` ×2، `ShipmentRepository` ×3، `CustomerRepository` ×2، `LocationType` ×3، `CustomerType` ×2) حذف یا ادغام می‌شوند. |
| **R3** | **برای هر مقدار دامنه دقیقاً یک فضای مقدار وجود دارد** و در DB با `Enum` یا `CHECK` اعمال می‌شود. مقادیر فارسی (`'حقوقی'`، `'فعال'`) یا در `Enum` تعریف می‌شوند یا کنار گذاشته می‌شوند. |
| **R4** | **Presentation هرگز مستقیم به DB/ORM وابسته نمی‌شود.** همهٔ داده‌ها از یک `*QueryService`/`Repository` در لایهٔ application/infrastructure می‌آیند. |
| **R5** | **هیچ داشبوردی عدد ساختگی نمایش نمی‌دهد.** داشبورد بدون داده، حالت «بدون داده» (Empty State) نشان می‌دهد. |
| **R6** | **هیچ فایل `.py` صفر بایتی باقی نمی‌ماند.** هر فایل یا محتوا دارد یا حذف می‌شود (فایل‌های `__init__.py` خالی فقط در پکیج‌های واقعاً استفاده‌شده مجازند و آن‌ها هم باید یک docstring داشته باشند). |
| **R7** | **هیچ رنگ/فونت/عدد جادویی در Presentation.** همه از `src/presentation/styles/theme.py` (تنک‌های طراحی) خوانده می‌شوند. |
| **R8** | **هیچ متن فارسی/انگلیسی UI به‌صورت literal در کد ویو نیست** مگر در فایل ترجمهٔ اختصاصی همان ماژول. |
| **R9** | **هیچ ویجت/کارت/چارت تکراری در Presentation.** یک کتابخانهٔ مشترک (`src/presentation/widgets/`) تنها منبع است. |
| **R10** | **هیچ مسیر مطلق، رمز، یا endpoint ثابت در کد.** همه از `config/` و متغیرهای محیطی. |
| **R11** | **هر Phase یک Gate دارد:** تست‌ها سبز، `ruff` و `mypy` بدون خطا، و بررسی دستی بندهای بالا. بدون عبور Gate، Phase بعدی آغاز نمی‌شود. |
| **R12** | **هر تغییر باید در Git ثبت شود** با پیام commit استاندارد Conventional Commits و بدون فایل‌های build/cache. |

---

## ۲. نقشهٔ فازها (Phases)

### 🅿️ Phase 0 — بهداشت مخزن و زیرساخت Build (Gate 0)
**هدف:** پایه‌ای که همهٔ فازهای بعدی را قابل‌راستی‌آزمایی کند.

| Work Order | اقدام |
|---|---|
| P0‑01 | حذف ۲۰ پوشهٔ استخوانی بازمانده و تمام `__pycache__`، `.pytest_cache` |
| P0‑02 | حذف فایل‌های اضافه/بی‌استفاده: `تست 1`، `تست 2`، `apply_geo_unification.py`، `run_desktop.py` (فورک مرده)، `.env.bak`، `ai-context.txt/.zip`، `docs_bundle.txt` |
| P0‑03 | انتقال ابزارهای توسعه به `tools/` (`project_exporter.py`)، انتقال `db_audit.py` به `scripts/db_audit.py` با `__main__` guard |
| P0‑04 | نگارش `pyproject.toml` واقعی: `[build-system]`، `[project]`، `[tool.ruff]`، `[tool.pytest.ini_options]` (testpaths, markers, pythonpath)، `[tool.mypy]` |
| P0‑05 | نگارش `requirements.txt` (pin نسخه‌ها + `hash` اختیاری)، افزودن `ollama`، `typing_extensions`؛ حذف `fastapi/uvicorn/qtawesome/loguru/asyncpg` |
| P0‑06 | تکمیل `.gitignore` (`*.log`, `logs/`, `dist/`, `build/`, `*.bak`, `.env*` با استثنا) |
| P0‑07 | پاک‌سازی `alembic.ini` (حذف URL/commit‌شده) و اطمینان از اینکه `alembic/env.py` DSN را از `config` می‌گیرد |
| P0‑08 | تکمیل `.env.example` با تمام ۳۱ متغیر (`DDV_APP_*`, `DDV_DB_*`, `DDV_LOG_*`, `DDV_SEC_*`) بدون هیچ مقدار secret |
| P0‑09 | افزودن `README.md` واقعی + `docs/04_Folder_Structure.md` بازنویسی‌شده با درخت واقعی |
| P0‑10 | افزودن CI (`.github/workflows/ci.yml`): ruff → mypy → pytest |

**Gate 0:** `pip install -e .` موفق؛ `ruff check .` صفر خطا؛ `pytest --collect-only` بدون خطای collection.

---

### 🅱️ Phase 1 — رفع بلاکرهای اجرایی (Gate 1)
**هدف:** نرم‌افزار بالا بیاید، ناوبری کار کند، هیچ مسیر شکسته‌ای در رجیستری نباشد.

| Work Order | اقدام |
|---|---|
| P1‑01 | `src/presentation/main_window.py`: بازنویسی `OFFICIAL_MODULES` با مسیرهای **واقعی** + نام کلاس واقعی + عنوان صحیح (رفع جابه‌جایی DG13/14/15/16/18/19/20) |
| P1‑02 | `create_placeholder_view`: پیاده‌سازی کامل و صحیح (بدون `NameError`، با `return`) |
| P1‑03 | `navigate_to_module`: جایگزینی `except Exception` خام با `logger.exception` + بازگرداندن وضعیت خطای قابل‌مشاهده به کاربر |
| P1‑04 | انتخاب یک پوستهٔ canonical. تصمیم: `src/presentation/main_window.py` تنها پوستهٔ زنده است ⇒ `navigation_shell.py`، `sidebar.py`، `view_loader.py`، `widgets/placeholder_page.py`، `widgets/dashboard_base.py` **حذف** می‌شوند (≈۹۰۰ خط کد مرده) |
| P1‑05 | `src/bootstrap.py`: اصلاح کامل importها (`DDV_ERP.` → مسیر صحیح)، `format_str`→`log_format`، امضای `MainWindow`، `close()`؛ یا ادغام در `src/main.py` و حذف bootstrap |
| P1‑06 | `src/main.py`: `init_database_safe` واقعی (نه no-op) با لاگ‌گیری صحیح؛ تضمین بالا آمدن GUI حتی در نبود DB |
| P1‑07 | یکسان‌سازی ۲۱ اسکریپت `run_dg*.py`: یک runner واحد (`tools/run_module.py`) + wrapperهای نازک؛ حذف fallback chain‌های خطا‌ hiding؛ اصلاح `run_dg21.py` (alias گمشده)؛ `sys.path` مبتنی بر `__file__`؛ `RightToLeft` یکدست |
| P1‑08 | `src/modules/dg21_.../dg21_dashboard_view.py`: alias `DG21DashboardView` یا نام‌گذاری یکدست کلاس‌ها |
| P1‑09 | بازسازی `src/presentation/` به ساختار استاندارد: `styles/`, `widgets/`, `layouts/`, `navigation/`, `resources/` — با محتوای واقعی (نه پوشهٔ خالی) |

**Gate 1:** اجرای `python -m src` ⇒ پنجره بالا می‌آید؛ کلیک روی هر ۲۱ آیتم سایدبار ⇒ ویوی واقعی (نه placeholder)؛ هیچ `Traceback` در کنسول.

---

### 🅲 Phase 2 — یکپارچگی لایهٔ داده (Gate 2)
**هدف:** اسکیمای واحد، ORM واحد، سشن واحد.

| Work Order | اقدام |
|---|---|
| P2‑01 | `src/infrastructure/database/models/crm.py` تنها تعریف `Customer`؛ `src/domains/crm/customer/models.py` (ORM-دوم) حذف و به مدل دامنهٔ خالص (بدون ORM) تبدیل یا حذف |
| P2‑02 | همسان‌سازی migration `crm_customers` با ORM: افزودن `customer_code`، اصلاح طول/Nullability ستون‌ها، افزودن `CREATE TYPE` برای enumها |
| P2‑03 | افزودن migration برای `crm_interactions` / `crm_opportunities` / `crm_contracts` (یا حذف آن‌ها از ORM) — تصمیم واحد و ثبت‌شده |
| P2‑04 | `registry.py`: اصلاح مسیرها به ساختار واقعی، افزودن `geography.core_models` و `logistics.core_models`، حذف اشاره به فایل‌های خالی، `_safe_import` ⇒ **fail-loud** (نه swallow) |
| P2‑05 | `alembic`: افزودن `CREATE SCHEMA masterdata` به baseline؛ اطمینان از `include_schemas=True` و `version_table_schema` |
| P2‑06 | حذف `Base.metadata.create_all` از `lifecycle.py`/`bootstrap.py` ⇒ R1 |
| P2‑07 | یکپارچه‌سازی موتور/سشن: یک `DatabaseManager` واحد؛ حذف `session_manager.py` (shim) و موتور دوم `lifecycle.py`؛ `async_engine` فقط در صورت وجود مصرف‌کننده |
| P2‑08 | اصلاح `src/domains/shipment/models.py` ↔ `inquiry_service.py` ↔ `repository.py` (انطباق کامل نام فیلدها/رابطه‌ها) |
| P2‑09 | `src/modules/dg01_shipment/models.py`: انتقال به `src/domains/shipment/` یا ثبت در رجیستری؛ رفع همپوشانی `md_customers`/`crm_customers` |
| P2‑10 | `src/masterdata`: حذف فایل‌های صفر بایتی؛ تکمیل یا حذف `md_incoterms` (schema اشتباه)؛ انطباق `unit_type`/`location_type`/`customer_type` |
| P2‑11 | `enums`: یک `src/core/enums/` واحد به‌عنوان منبع حقیقت enumها؛ `base/enums.py` و enumهای محلی حذف/ارجاع شوند |

**Gate 2:** `alembic upgrade head` روی DB خالی موفق؛ `alembic check` (autogenerate diff) ⇒ «No new upgrade operations detected»؛ هیچ ORM/DB drift.

---

### 🅳 Phase 3 — صحت منطق دامنه (Gate 3)
| Work Order | اقدام |
|---|---|
| P3‑01 | `CustomerService`: اتصال واقعی به repository؛ حذف `_seed_data`؛ حذف `CustomerObject` (کیسهٔ attribute) |
| P3‑02 | `InquiryService`: یک پیاده‌سازی واحد CBM/وزن حجمی (شکل، نوع عدد، گردکردن، قرارداد بازگشت یکسان)؛ تصمیم صریح دربارهٔ ضریب دریایی/جاده‌ای |
| P3‑03 | شمارهٔ استعلام/پرونده: از `masterdata.md_document_sequences` با قفل تراکنشی؛ حذف مقدار هاردکد `INQ-2026-000001` |
| P3‑04 | `ShipmentService.save_shipment` و `dg01 repository.save_case`: پیاده‌سازی واقعی persistence (نه dict ساختگی) |
| P3‑05 | `Base.to_dict()`: JSON-safe (ISO-timestamp، Decimal→str) |
| P3‑06 | `UUIDv7.generate`: thread-safe (Lock)؛ `GUID`: مدیریت خطای تایپ‌دار |
| P3‑07 | حذف hard-delete در برابر soft-delete؛ یکسان‌سازی سیاست `is_active`/`is_deleted` در همهٔ repositoryها |
| P3‑08 | `config/`: یک نقطهٔ تجمیع واحد؛ حذف `defaults.py` (ثابت کسب‌وکار) یا انتقال به masterdata؛ فعال‌سازی `localization.py`؛ حذف `exceptions.py` مرده یا استفادهٔ واقعی |

**Gate 3:** پوشش تست ≥ ۸۰٪ برای `src/domains` و `src/core`؛ هیچ مقدار هاردکد کسب‌وکار؛ شماره‌گذاری یکتا و تست‌شده.

---

### 🅴 Phase 4 — مهندسی رابط کاربری (Gate 4)
**هدف:** UI استاندارد، بدون تکرار، بدون دادهٔ ساختگی، RTL صحیح.

| Work Order | اقدام |
|---|---|
| P4‑01 | `src/presentation/styles/theme.py`: تک‌نواهای طراحی (رنگ، تایپوگرافی، فاصله، شعاع) — حذف تمام hex literal از ویوها |
| P4‑02 | `src/presentation/widgets/`: کتابخانهٔ مشترک — `KpiCard`, `SectionCard`, `DataTable`, `EmptyState`, `DonutChart`, `LineChart`, `BarChart`, `ChevronIcon` (حذف ۱۳ کارت KPI + ۵ دونات + ۴ نمودار خطی تکراری) |
| P4‑03 | رفع نقص چارت‌ها: گریدلین یک‌رنگ، guard صفر/اندازه، کلیپ مقیاس، برچسب واحد، راستا/راست‌چین |
| P4‑04 | `src/presentation/translations/`: انتقال تمام رشته‌های UI؛ حذف literal فارسی از ویوها |
| P4‑05 | `src/presentation/rtl/`: ابزارهای RTL/LTR یکدست؛ رفع `run_dg10.py` LTR و ناسازگاری `QMainWindow` در `QStackedWidget` |
| P4‑06 | حذف مسیر مطلق `D:\DDE\Files` (`dg19:404`)؛ استفاده از `config.paths` |
| P4‑07 | **اتصال داشبوردها به دادهٔ واقعی:** یک `DashboardQueryService` واحد در `src/infrastructure/`؛ همهٔ KPIها از DB؛ داشبورد بدون داده ⇒ `EmptyState` (R5). حذف اعداد ساختگی متناقض (۳ کتاب مالی متفاوت، ۴ ساعت متفاوت، زمان حمل ۱۲.۶ در برابر ۸.۶) |
| P4‑08 | ترمیم متن فارسی `navigation_shell.py` (در صورت نگهداری) یا حذف کامل فایل طبق P1‑04 |
| P4‑09 | فونت‌ها: یک فونت واحد معرفی‌شده (`resources/fonts/`)؛ حذف ارجاع به فونت‌های غیرموجود (`Shabnam`) |

**Gate 4:** صفر hex literal در `src/modules/**/views/`؛ صفر رشتهٔ فارسی literal؛ صفر داشبورد بدون منبع داده؛ widget duplication = ۰.

---

### 🅵 Phase 5 — کیفیت، تست و دروازه‌ها (Gate 5)
| Work Order | اقدام |
|---|---|
| P5‑01 | رفع `tests/unit/crm/test_customer_service.py` (import شکسته) |
| P5‑02 | `pytest` markers: `unit`, `integration`, `slow`؛ جدا کردن تست‌های وابسته به DB عملیاتی (`test_masterdata_status.py`) و جایگزینی DB عملیاتی با SQLite/temp Postgres |
| P5‑03 | تست برای `main_window` navigation، registry، session، `UUIDv7`، CBM، شماره‌گذاری |
| P5‑04 | بازنویسی `scripts/audit_codebase_contradictions.py`: دامنهٔ `src/`، بدون وابستگی به LLM، افزودن diff migration↔ORM و diff enum↔column |
| P5‑05 | CI: ruff + mypy + pytest + audit script |
| P5‑06 | حذف assertionهای تاوتولوژیک؛ اضافه کردن `pytest-cov` و آستانهٔ پوشش |

**Gate 5:** `ruff` 0، `mypy` 0، `pytest` 100٪ سبز، audit script 0 تضاد.

---

### 🅶 Phase 6 — هم‌راستاسازی مستندات (Gate 6)
| Work Order | اقدام |
|---|---|
| P6‑01 | `docs/01`–`docs/10` بازنویسی/اصلاح برای انطباق با واقعیت (رفع تضاد `Domain`/`LOCKED`، افزودن درخت واقعی به `docs/04`) |
| P6‑02 | `docs/10_Project_Roadmap.md`: بازتاب وضعیت واقعی فازها |
| P6‑03 | `README.md` واقعی: نصب، اجرا، معماری، تست |
| P6‑04 | افزودن `docs/12_Operations_Runbook.md`: مهاجرت، backup، seed، عیب‌یابی |

**Gate 6:** هیچ سندی خلاف واقعیت را توصیف نکند.

---

## ۳. سلسله‌مراتب وابستگی (Dependency Order)

```
Phase 0 (Build/Hygiene)
   └─> Phase 1 (Runtime)          ── مستقل از Phase 2
          └─> Phase 2 (Data)
                 └─> Phase 3 (Domain Logic)
                        └─> Phase 4 (UI/Data-Binding)
                               └─> Phase 5 (Quality Gates)
                                      └─> Phase 6 (Docs)
```
Phase 1 و Phase 2 **موازی** قابل اجرا هستند (ناحیهٔ فایل مستقل)، Phase 4 وابسته به تکمیل Phase 2+3 است.

---

## ۴. ردیابی نقص (Defect → Work Order)

| نقشهٔ نقص | Work Order |
|---|---|
| `main_window.py:717-720` NameError / `:710` swallow / `:518-541` مسیرهای غلط | P1‑01..03 |
| `bootstrap.py` ۴ خطای کشنده | P1‑05 |
| `main.py` init بی‌اثر | P1‑06 |
| `run_dg*.py` ناسازگاری/`run_dg21` | P1‑07 |
| `crm.py` ↔ migration drift + enumهای بدون `CREATE TYPE` | P2‑01..03 |
| `registry.py` مسیرهای غلط + swallow | P2‑04 |
| نبود `CREATE SCHEMA masterdata` | P2‑05 |
| `create_all` رقیب Alembic | P2‑06 |
| ۳ موتور/سشن | P2‑07 |
| `shipment/models` ↔ `inquiry_service` ناسازگاری | P2‑08 |
| `CustomerService` دیکت درون‌حافظه‌ای | P3‑01 |
| دو محاسبهٔ CBM رقیب | P3‑02 |
| `INQ-2026-000001` هاردکد | P3‑03 |
| `save_shipment`/`save_case` ساختگی | P3‑04 |
| ۱۴۰ فایل صفر بایتی | P0‑01, P2‑10, P6 |
| ۱۸ پوشهٔ فاقد `__init__.py` | P0‑01 |
| ۲۰ پوشهٔ استخوانی | P0‑01 |
| ۱۳ کارت KPI + ۵ دونات + ۴ چارت خطی تکراری | P4‑02 |
| hex literal ها | P4‑01 |
| رشته‌های فارسی literal | P4‑04 |
| اعداد متناقض داشبورد | P4‑07 |
| `navigation_shell.py` متن فارسی خراب | P1‑04 / P4‑08 |
| `alembic.ini` رمز prod | P0‑07 |
| `requirements.txt` ناقص/بی‌استفاده | P0‑05 |
| `pyproject.toml` خالی | P0‑04 |
| `tests/.../test_customer_service.py` import شکسته | P5‑01 |
| `test_masterdata_status.py` روی DB عملیاتی | P5‑02 |
| `audit_codebase_contradictions.py` بی‌اثر | P5‑04 |
| README/اسناد کهنه | P0‑09, P6 |

---

## ۵. معیار پذیرش نهایی (Final Exit Criteria)

پروژه «بدون نقص و قابل بهره‌برداری» تلقی می‌شود فقط وقتی **همه** برقرار باشند:

1. `pip install -e .` بدون خطا؛ `ruff check .` = 0؛ `mypy src/` = 0
2. `pytest` = 100٪ سبز؛ پوشش ≥ ۸۰٪ برای `src/domains`، `src/core`، `src/infrastructure`
3. `alembic upgrade head` روی Postgres خالی موفق؛ `alembic check` بدون diff
4. اجرای `python -m src` ⇒ GUI بالا می‌آید؛ هر ۲۱ ماژول قابل‌ناوبری و بدون خطا
5. صفر فایل `.py` صفر بایتی (جز `__init__.py`های دارای docstring)
6. صفر مسیر/کلاس تکراری؛ صفر تعریف ORM تکراری؛ صفر فضای مقدار تکراری
7. صفر hex literal و صفر رشتهٔ UI literal در Presentation
8. صفر داشبورد با دادهٔ ساختگی
9. صفر خطای `Traceback` در اجرای نرمال؛ صفر `except Exception: pass`
10. `scripts/audit_codebase_contradictions.py` = 0 تضاد؛ CI سبز
11. اسناد منطبق با واقعیت
12. Working tree تمیز (`git status` خالی) و تاریخچهٔ commit معنادار

---

## ۶. وضعیت اجرا (Execution Log)

| Phase | وضعیت | شواهد |
|---|---|---|
| **0** — Build/Hygiene | ✅ کامل | `pyproject.toml` واقعی، `requirements.txt` پین‌شده، `.gitignore` تکمیل، `alembic.ini` پاک‌سازی‌شده (رمز prod حذف و **چرخانده شد**)، `.env.example` با ۴۸ متغیر، `README.md` بازنویسی‌شده، `docs/04` با درخت واقعی، CI، حذف ۲۵ پوشهٔ استخوانی و ۱۲۷ `__pycache__` |
| **1** — Runtime | ✅ کامل | رجیستری canonical، **۲۱ از ۲۱** ماژول ناوبری موفق (پیش: ۰ از ۲۱)، یک راه‌انداز ماژول، ادغام bootstrap در `src/main.py`، لایهٔ پیکربندی اصلاح‌شده، حذف ۴ پوستهٔ رقیب |
| **2** — Data | ✅ کامل | **۳ migration کاملاً تولیدشده از metadata**، `alembic check` = «No new upgrade operations detected»، ۲۳ جدول روی Postgres خالی، enumها هم‌راستا، حذف موتور async، رجیستری fail-loud، namespace convention قطعی |
| **3** — Domain | ✅ کامل | `CustomerService` واقعی، حذف seed دامنه، یکپارچه‌سازی محاسبهٔ CBM، شماره‌گذاری از جدول توالی، حذف `datetime.utcnow`، `utcnow` → `datetime.now(UTC)` |
| **4** — UI | ✅ کامل | کتابخانهٔ مشترک ویجت، توکن‌های طراحی، سرویس تحلیل داده، **۰ رنگ hex هاردکد** در ۲۱ داشبورد، **۰ دادهٔ ساختگی**، ۰ دکمهٔ inert |
| **5** — Quality | ✅ کامل | اسکریپت ممیزی با **۱۰ دستهٔ بررسی** (بدون وابستگی LLM، کد خروج ۱)، CI با ۴ job، pytest با marker، تست‌های گارد R5/R7/R9 |
| **6** — Docs | ✅ کامل | `docs/11` (این سند) + `docs/12` (راهنمای عملیات) + بازنویسی `docs/01` و `docs/10` + `docs/04` |

### ۶.۱ دروازه‌های نهایی (همه سبز)

| دروازه | فرمان | نتیجه |
|---|---|---|
| Lint | `ruff check .` | **All checks passed** |
| قالب‌بندی | `ruff format --check .` | **205 files already formatted** |
| صحت نوع | `mypy src` | **Success: no issues found in 154 source files** |
| رفتار | `pytest` | **246 passed, 2 skipped** |
| ممیزی تناقض | `python scripts/audit_codebase_contradictions.py` | **0 خطا، 0 هشدار** |
| هم‌راستایی اسکیما | `alembic check` | **No new upgrade operations detected** |
| یکتایی رجیستری | `validate_registry()` | **0 خطا** |
| ناوبری | smoke test | **۲۱ از ۲۱ ماژول** |
| مهاجرت از صفر | `alembic upgrade head` روی DB خالی | **۲۳ جدول + ۱۲ enum** |
| دادهٔ واقعی | seed + snapshot | ۳ مشتری، ۳ استعلام، ۸ کشور، ۴ توالی |

### ۶.۲ دستاوردهای اندازه‌گیری‌پذیر

| سنجه | قبل | بعد |
|---|---|---|
| ماژول DG قابل‌ناوبری | **۰ از ۲۱** | **۲۱ از ۲۱** |
| خطاهای رجیستری ماژول | ۲۱ | **۰** |
| رجیستری‌های رقیب DG | ۳ | **۱** |
| پوسته‌های (Shell) رقیب | ۴ | **۱** |
| اسکریپت‌های راه‌انداز ماژول | ۲۲ | **۱** |
| فایل‌های `.py` صفر بایتی | ۱۴۰ | **۰** |
| پوشه‌های استخوانی | ۲۵ | **۰** |
| اسکلت‌های DDD خالی | ۵۵ پوشه | **۰** |
| رنگ hex هاردکد در Presentation | ۴۰۰+ | **۰** |
| دادهٔ ساختگی در داشبورد | ۳۹۵ مقدار | **۰** |
| کارت KPI / دونات / چارت خطی تکراری | ۱۳ / ۵ / ۴ | **۱ / ۱ / ۱** |
| تناقض‌های ORM↔migration | ۹۰ | **۰** |
| خطای ruff | ۱۰۴۷ | **۰** |
| خطای mypy | ۶۰ | **۰** |
| تست | ۱۳ (۲ شکسته) | **۲۴۶ (۰ شکسته)** |
| رمز افشاشده در تاریخچه | ۱ | **۰** (چرخانده + پاک‌سازی‌شده) |

### ۶.۲ ابزار کنترل کیفیت جدید

`scripts/audit_codebase_contradictions.py` بازنویسی شد:

* دامنهٔ اسکن از `src/masterdata` به **کل `src/`** گسترش یافت؛
* وابستگی به LLM (`AiInferenceService`) **حذف** شد (اسکریپت قبلی با `TypeError` می‌مرد)؛
* ۹ دسته بررسی جدید افزوده شد: `D1` جدول تکراری، `D2` کلاس تکراری،
  `D3` ناسازگاری ستون ORM↔migration، `D4` جدول بدون migration، `D5` enum تکراری،
  `D6` فایل خالی، `D7` پکیج بدون `__init__.py`، `D8` `datetime.utcnow`،
  `D9` رمز/مسیر مطلق هاردکد؛
* در صورت یافتن خطا **کد خروج ۱** می‌دهد تا CI پروژه را متوقف کند.

