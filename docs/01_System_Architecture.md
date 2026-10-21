# 01 — System Architecture (DDV ERP)

> این سند معماری کلان لایه‌ای DDV ERP، نام canonical لایه‌ها، مسئولیت هر لایه و مرزهای معماری میان آن‌ها را تعریف می‌کند.

---

## Purpose

تثبیت ساختار لایه‌ای پروژه به‌عنوان یک معماری Enterprise با مرزهای مستقل، مسئولیت‌های تفکیک‌شده و ترتیب اجرای کنترل‌شده.

این سند مرجع معماری برای تعیین محل صحیح قابلیت‌ها، جلوگیری از نشت مسئولیت، حفظ استقلال دامنه و تعیین مرزهای کلان وابستگی است.

نام لایه‌ها و ترتیب canonical تعریف‌شده در این سند باید در تمام اسناد، ساختار پوشه‌ها و گزارش‌های اجرایی پروژه به‌صورت یکسان استفاده شود.

---

## Responsibility

- تعریف نام رسمی و ترتیب canonical لایه‌های پروژه.
- تعریف مسئولیت هر لایه در سطح معماری.
- تعیین مرزهای مستقل میان Configuration، Documentation، Master Data، Business Domains، Database، App، Presentation، DG Modules، Infrastructure، API، Testing و Deployment.
- تعیین جایگاه App به‌عنوان لایهٔ orchestration و هماهنگ‌کنندهٔ جریان‌های سطح برنامه.
- حفظ استقلال Business Domains از Database، Presentation، Infrastructure و API.
- تعیین نقش Configuration به‌عنوان لایهٔ پایه و Single Source of Truth پیکربندی.
- تعیین قواعد کلی فعال‌سازی، بازبینی و Freeze لایه‌ها.
- فراهم‌کردن مبنای مشترک برای Dependency Rules، Folder Structure و Guidelineهای لایه‌ای.

---

## Allowed Scope

### Canonical Layer Names

لایه‌های رسمی پروژه، با همین نام و ترتیب، عبارت‌اند از:

1. **Configuration**
2. **Documentation**
3. **Master Data Foundation**
4. **Business Domains**
5. **Database Foundation**
6. **App**
7. **Presentation**
8. **DG Modules**
9. **Infrastructure**
10. **API**
11. **Testing**
12. **Deployment**

### High-Level Layer Responsibilities

- **Configuration:** نگهداری ساختار و منابع متمرکز پیکربندی، بدون منطق بیزینسی و بدون side effect اجرایی.
- **Documentation:** نگهداری اسناد معماری، استانداردها، راهنماها و تصمیم‌های مستند پروژه.
- **Master Data Foundation:** تعریف ساختار داده‌های مرجع و پایه، بدون اجرای منطق بیزینسی.
- **Business Domains:** تعریف مرزها، مفاهیم و قواعد سطح دامنه، مستقل از جزئیات زیرساختی.
- **Database Foundation:** تعریف مرز پایگاه داده، persistence و حاکمیت تغییرات ذخیره‌سازی.
- **App:** هماهنگ‌سازی جریان‌های سطح برنامه و اتصال کنترل‌شدهٔ قابلیت‌ها، بدون مالکیت منطق دامنه.
- **Presentation:** ارائهٔ اطلاعات و دریافت تعامل کاربر، بدون مالکیت منطق بیزینسی.
- **DG Modules:** سازمان‌دهی قابلیت‌های گروه‌های دامنه در مرزهای مصوب.
- **Infrastructure:** فراهم‌کردن خدمات فنی و زیرساختی در مرزهای تعریف‌شده.
- **API:** ارائهٔ مرز ارتباطی خارجی سیستم، بدون انتقال مالکیت منطق دامنه به API.
- **Testing:** تعریف و اجرای اعتبارسنجی کیفیت در سطوح مورد تأیید پروژه.
- **Deployment:** تعریف و اجرای انتقال کنترل‌شدهٔ محصول بین محیط‌های عملیاتی.

### Architectural Rules

- هر قابلیت باید در لایهٔ مالک مسئولیت خود قرار گیرد.
- لایه‌های بیرونی نباید منطق داخلی لایه‌های مستقل را مالک شوند.
- Business Domains نباید به جزئیات Database، Infrastructure، Presentation یا API وابسته شود.
- Presentation و API مصرف‌کنندهٔ قابلیت‌های مجاز هستند و مالک منطق دامنه نیستند.
- App مسئول orchestration است و نباید به محل تجمیع منطق بیزینسی تبدیل شود.
- Testing و Deployment لایه‌های عملیاتی پیرامونی هستند و مالک منطق دامنه یا دادهٔ مرجع نیستند.
- ترتیب اجرای لایه‌ها باید مطابق `10_Project_Roadmap.md` باشد.
- چرخهٔ وضعیت هر لایه باید دقیقاً `LOCKED → ACTIVE → UNDER REVIEW → FROZEN` باشد.
- هیچ لایه‌ای بدون عبور از وضعیت `UNDER REVIEW` مجاز به ورود به وضعیت `FROZEN` نیست.

### Layer-to-Directory Mapping (نگاشت لایه به مسیر فیزیکی)

این نگاشت، «ساختار فیزیکی» را به لایه‌های canonical وصل می‌کند. رعایت آن اجباری
است؛ پیش از این، نبودِ همین نگاشت باعث شده بود جای‌گذاری فایل‌ها قابل‌اعمال
نباشد.

| لایه | مسیر فیزیکی | وضعیت |
|---|---|---|
| Configuration | `config/` | فعال |
| Documentation | `docs/` | فعال |
| Master Data Foundation | `src/masterdata/`، `src/core/enums/` | فعال |
| Business Domains | `src/domains/`، `src/core/contracts/` | فعال |
| Database Foundation | `src/infrastructure/database/`، `alembic/` | فعال |
| App | `src/main.py`، `src/__main__.py`، `src/module_runner.py` | فعال |
| Presentation | `src/presentation/`، `src/modules/dg*/presentation/` | فعال |
| DG Modules | `src/modules/dg01_shipment` … `src/modules/dg21_management_dashboard` | فعال |
| Infrastructure | `src/infrastructure/` (database, analytics, repositories) | فعال |
| API | — | `LOCKED` (هنوز ساخته نشده) |
| Testing | `tests/`، `scripts/audit_codebase_contradictions.py` | فعال |
| Deployment | `docs/12_Operations_Runbook.md`، `.github/workflows/ci.yml` | فعال (دسکتاپ) |

### Layer Invariants (قواعد تغییرناپذیر لایه‌ها)

این قواعد پس از برنامهٔ اصلاحی `DIR-2026-10-21` اضافه شده‌اند و توسط
`scripts/audit_codebase_contradictions.py` و تست‌های `tests/` به‌صورت خودکار
پایش می‌شوند:

| # | قاعده | ابزار پایش |
|---|---|---|
| R1 | Alembic تنها مرجع اسکیما؛ هیچ فرایندی به‌صورت خودسرانه جدول نمی‌سازد | `audit` (D4) |
| R2 | برای هر مفهوم دامنه دقیقاً یک تعریف ORM | `audit` (D1, D2) |
| R3 | برای هر مقدار دامنه دقیقاً یک فضای مقدار | `audit` (D2, D5) |
| R4 | Presentation به DB/ORM وابسته نیست | `tests/test_presentation_quality.py` |
| R5 | هیچ داشبوردی دادهٔ ساختگی نمایش نمی‌دهد | `tests/test_presentation_quality.py` |
| R6 | هیچ فایل `.py` صفر بایتی | `audit` (D6) |
| R7 | هیچ رنگ/فونت هاردکد در Presentation | `tests/test_presentation_quality.py` |
| R9 | هیچ ویجت تکراری در ماژول‌ها | `tests/test_presentation_quality.py` |
| R12 | هر تغییر commit می‌شود؛ working tree تمیز | CI |

---

## Forbidden Scope

- طراحی implementation یا ساختار کلاس و تابع.
- کدنویسی، شبه‌کد یا مثال فریم‌ورکی.
- تعریف SQL یا جزئیات schema در سطح اجرا.
- تعریف منطق بیزینسی یا قوانین اجرایی دامنه.
- تعریف مسیرهای API یا جزئیات endpoint.
- تعریف ساختار UI، View یا Widget.
- تعریف Seed Data یا Registry.
- انتقال منطق دامنه به App، Presentation، API، Database یا Infrastructure.
- استفاده از نام‌های جایگزین و مبهم برای لایه‌های canonical.
- تغییر ترتیب لایه‌ها بدون Architecture Review و تأیید Project Director.

---

## Dependencies

- وابسته به: `00_Project_Charter.md`
- مرجع برای: `03_Naming_Convention.md`
- مرجع برای: `04_Folder_Structure.md`
- مرجع برای: `05_Dependency_Rules.md`
- مرجع برای: `06_MasterData_Guideline.md`
- مرجع برای: `07_Database_Guideline.md`
- مرجع برای: `08_Domain_Guideline.md`
- مرجع برای: `09_Presentation_Guideline.md`
- مرجع برای: `10_Project_Roadmap.md`

---

## Future Expansion Rules

1. هر لایهٔ جدید باید پیش از فعال‌سازی با این سند، Folder Structure و Dependency Rules تطبیق داده شود.
2. افزودن لایهٔ جدید فقط با تأیید Project Director مجاز است.
3. جهت وابستگی و مرز مسئولیت لایه‌های موجود نباید بدون Review معماری تغییر کند.
4. هر تغییر در مرز یک لایه باید با بازنگری هم‌زمان اسناد وابسته همراه باشد.
5. نام‌های canonical لایه‌ها نباید با نام‌های مترادف یا کوتاه‌شده جایگزین شوند.
6. لایه‌های FROZEN تا زمان بازنگری رسمی و تأیید Release جدید تغییرپذیر نیستند.
7. هر تغییر معماری باید اثر خود را بر Execution Order و Dependency Rules مشخص کند.
