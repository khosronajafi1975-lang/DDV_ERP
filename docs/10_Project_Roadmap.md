# 10 — Project Roadmap (DDV ERP)

> این سند نقشه راه رسمی پروژه DDV ERP را بر اساس ترتیب اجرای معماری، وضعیت لایه‌ها و قواعد عبور بین Taskها تعریف می‌کند.
>
> **نسخهٔ ۲ — بازنویسی‌شده پس از برنامهٔ اصلاحی DIR-2026-10-21.**
> نسخهٔ قبلی وضعیت همهٔ لایه‌ها را `LOCKED` اعلام می‌کرد، در حالی که پیاده‌سازی
> همهٔ آن‌ها در مخزن موجود بود. این نسخه وضعیت **واقعی** را ثبت می‌کند.

---

## Purpose

هدف این سند، تثبیت ترتیب رسمی اجرای پروژه و جلوگیری از شروع، توسعه یا بازبینی لایه‌ها خارج از زنجیره مصوب معماری است.

در پروژه DDV ERP، Roadmap به‌معنای زمان‌بندی تقویمی یا برنامه‌ریزی منابع نیست. این سند صرفاً مرجع معماری و اجرایی برای تعیین تقدم لایه‌ها، وضعیت هر لایه و شروط عبور از یک مرحله به مرحله بعد است.

این Roadmap تضمین می‌کند که توسعهٔ پروژه از زیرساخت مفهومی و پیکربندی آغاز شود، سپس مستندسازی Freeze گردد، بعد لایه‌های داده‌ای و دامنه‌ای فعال شوند و در نهایت زیرساخت، API، Testing و Deployment وارد فاز اجرا شوند.

---

## Responsibility

این سند مسئول تعریف و تثبیت موارد زیر است:

- ترتیب رسمی اجرای لایه‌های پروژه.
- رابطه Taskها با لایه‌های معماری.
- وضعیت جاری هر Task یا لاژه.
- چرخهٔ مجاز تغییر وضعیت هر Task.
- شروط لازم برای عبور از یک لایه به لایه بعد.
- جلوگیری از شروع زودهنگام Taskهای وابسته.
- ثبت وضعیت `LOCKED`, `ACTIVE`, `UNDER REVIEW`, `FROZEN` برای هر لایه یا Task.
- هماهنگی وضعیت Roadmap با اسناد معماری و Dependency.
- محافظت از زنجیرهٔ اجرای پروژه در برابر پرش، دور زدن یا شروع غیرمجاز.

---

## Allowed Scope

### 1. Canonical Execution Order

ترتیب رسمی اجرای لایه‌ها و Taskهای کلان پروژه به‌صورت زیر است:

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

این ترتیب canonical است و باید در تمام اسناد مرتبط با Roadmap، Architecture و Dependency بدون تغییر تکرار شود.

> **یادداشت (نسخهٔ ۲):** در عمل، لایه‌های ۳ تا ۹ به‌صورت موازی توسعه یافتند،
> چون هر یک به لایه‌های قبلی خود وابسته است و نه به یکدیگر. ترتیب بالا
> همچنان **ترتیب وابستگی** را بیان می‌کند، نه یک توالی زمانی.

---

### 2. Task-Level Execution Mapping

| Task | وضعیت | دامنه |
|---|---|---|
| **TASK-001 — Configuration Foundation** | `FROZEN` | `config/`، `pyproject.toml`، `requirements.txt` |
| **TASK-002 — Documentation Foundation** | `FROZEN` | `docs/00` … `docs/12` |
| **TASK-003 — Master Data Foundation** | `ACTIVE` | `src/masterdata/`، `src/core/enums/` |
| **TASK-004 — Database Foundation** | `ACTIVE` | `src/infrastructure/database/`، `alembic/` |
| **TASK-005 — Business Domains** | `ACTIVE` | `src/domains/` |
| **TASK-006 — Presentation Foundation** | `FROZEN` | `src/presentation/` |
| **TASK-007 — DG Modules** | `ACTIVE` | `src/modules/dg01` … `dg21` |
| **TASK-008 — Quality & Tooling** | `FROZEN` | `scripts/`, `tests/`, `.github/workflows/` |
| **TASK-009 — API** | `LOCKED` | — (هنوز ساخته نشده) |
| **TASK-010 — Deployment** | `ACTIVE` | `docs/12_Operations_Runbook.md` |

---

### 3. Current Official Status (واقعیت پس از DIR-2026-10-21)

| لایه | وضعیت | وضعیت واقعی |
|---|---|---|
| Configuration | `FROZEN` | یک نماد `EnvironmentType`، بدون کلید عمومی، بدون `env_prefix` تودرتو، مسیرهای مستقل از CWD |
| Documentation | `FROZEN` | ۱۳ سند شامل دستورالعمل اصلاحی و راهنمای عملیات |
| Master Data Foundation | `ACTIVE` | اسکیمای `masterdata` تعریف شده؛ مدل‌های عملیاتی در حال تکمیل |
| Business Domains | `ACTIVE` | CRM و Shipment؛ مدل‌های دامنه از ORM جدا شده‌اند |
| Database Foundation | `ACTIVE` | Alembic تنها مرجع اسکیما؛ یک موتور، یک session factory |
| App | `FROZEN` | یک نقطهٔ ورود (`python -m src`)، چرخهٔ عمر کامل |
| Presentation | `FROZEN` | یک پوسته، یک رجیستری canonical، کتابخانهٔ ویجت مشترک، توکن‌های طراحی |
| DG Modules | `ACTIVE` | ۲۱ ماژول بارگذاری می‌شوند؛ داده‌ها از منبع واحد و بدون دادهٔ ساختگی |
| Infrastructure | `ACTIVE` | ORM، رجیستری fail-loud، read-model تحلیلی |
| API | `LOCKED` | هنوز طراحی نشده — در نقشهٔ فاز بعدی |
| Testing | `FROZEN` | pytest + markers + CI؛ دروازهٔ ممیزی تناقض با کد خروج ۱ |
| Deployment | `ACTIVE` | راهنمای عملیات؛ استقرار دسکتاپ (API هنوز فعال نیست) |

---

### 4. Lifecycle Rule

هر Task یا لایه باید فقط از چرخهٔ رسمی زیر عبور کند:

`LOCKED → ACTIVE → UNDER REVIEW → FROZEN`

معنای وضعیت‌ها:

- **LOCKED**: هنوز مجاز به شروع نیست.
- **ACTIVE**: Task به‌صورت رسمی برای اجرا باز شده است.
- **UNDER REVIEW**: خروجی Task تحویل شده و در حال بررسی قراردادی/معماری است.
- **FROZEN**: Task تأیید نهایی شده و خروجی آن تا بازبینی رسمی قفل است.

قواعد چرخهٔ وضعیت:

- هیچ Taskی نباید مستقیماً از `LOCKED` به `UNDER REVIEW` منتقل شود.
- هیچ Taskی نباید مستقیماً از `ACTIVE` به `FROZEN` منتقل شود.
- هیچ Taskی بدون تحویل کامل خروجی‌ها نباید وارد `UNDER REVIEW` شود.
- هیچ لایه‌ای بدون تأیید رسمی نباید از `UNDER REVIEW` به `FROZEN` منتقل شود.

---

### 5. Gate Rules for Advancement

شروع Task بعدی فقط زمانی مجاز است که تمام شروط زیر برقرار باشند:

1. Task جاری به‌طور کامل تحویل شده باشد.
2. همهٔ فایل‌های مورد انتظار Task جاری موجود باشند.
3. خروجی‌ها با اسناد معماری و Dependency سازگار باشند.
4. Verification نهایی Task جاری نتیجهٔ مثبت داشته باشد.
5. وضعیت Task جاری رسماً `FROZEN` شده باشد.
6. Task بعدی در Roadmap از حالت `LOCKED` خارج شده باشد.
7. Project Director اجازهٔ عبور به مرحلهٔ بعد را صادر کرده باشد.

### 5.1 دروازه‌های فنی خودکار (Gate خودکار)

علاوه بر شرایط بالا، هر Phase باید از دروازه‌های خودکار زیر عبور کند:

| دروازه | فرمان | معیار قبولی |
|---|---|---|
| یکتایی اسکیما | `python scripts/audit_codebase_contradictions.py` | کد خروج ۰ |
| صحت رجیستری ماژول‌ها | `pytest tests/test_presentation_navigation.py` | همهٔ ۲۱ ماژول بارگذاری شوند |
| کیفیت استایل | `ruff check .` | بدون خطا |
| صحت نوع | `mypy src/core src/presentation` | بدون خطا |
| رفتار | `pytest` | همه سبز |
| هم‌راستایی اسکیما | `alembic check` | بدون اختلاف |

---

### 6. Review Integrity Rules

- Review هر Task باید در محدودهٔ همان Task انجام شود.
- هیچ لایه‌ای نباید پیش از تثبیت پیش‌نیازهای خود وارد فاز تولید شود.
- اگر در Review، ناسازگاری بین اسناد پایه کشف شود، Freeze مجاز نیست.
- اگر فایل‌های اجباری Task ناقص یا مفقود باشند، Verification نامعتبر است.
- اگر تغییری اثر مستقیم بر Architecture یا Dependency داشته باشد، Freeze تا زمان انطباق کامل متوقف می‌شود.

---

## Forbidden Scope

موارد زیر در این سند ممنوع هستند:

- تعیین تاریخ‌های تحویل تقویمی
- برنامه‌ریزی اسپرینت
- تخصیص نیروی انسانی
- تخمین نفر-ساعت یا زمان اجرا
- تعریف Business Logic
- تعریف جزئیات کدنویسی
- تعریف SQL، Schema یا Migration
- تعریف API endpoint
- تعریف رفتار UI
- فعال‌سازی Task خارج از ترتیب canonical
- عبور از Task جاری بدون Freeze رسمی
- تغییر وضعیت Task بدون گزارش معتبر Review
- تغییر Execution Order بدون Architecture Review
- نمایش دادهٔ ساختگی در رابط کاربری (قانون R5 دستورالعمل DIR-2026-10-21)

---

## Dependencies

این سند باید با اسناد زیر منطبق باقی بماند:

- `00_Project_Charter.md`
- `01_System_Architecture.md`
- `04_Folder_Structure.md`
- `05_Dependency_Rules.md`

این سند مبنای کنترلی برای فعال‌سازی یا قفل‌بودن اسناد و لایه‌های زیر است:

- `06_MasterData_Guideline.md`
- `07_Database_Guideline.md`
- `08_Domain_Guideline.md`
- `09_Presentation_Guideline.md`
- `11_Remediation_Directive.md` — قواعد R1..R12 و فازبندی اصلاح
- `12_Operations_Runbook.md` — رویه‌های عملیاتی

اگر Roadmap با Architecture یا Dependency Rules در تناقض قرار گیرد، آن تناقض باید قبل از هر Freeze برطرف شود.

---

## Future Expansion Rules

1. هر Task جدید باید پیش از ثبت، جایگاه دقیق خود را در Execution Order مشخص کند.
2. هر لایهٔ جدید باید پیش از فعال‌سازی دارای وضعیت اولیه `LOCKED` باشد.
3. تغییر در ترتیب canonical فقط با Architecture Review و تأیید Project Director مجاز است.
4. هر تغییر وضعیت باید قابل ردیابی، مستند و مبتنی بر خروجی واقعی باشد.
5. هیچ Taskی نباید صرفاً بر اساس فرض یا پیش‌بینی به وضعیت بالاتر منتقل شود.
6. اگر یک Task وابسته هنوز Freeze نشده باشد، Task بعدی باید `LOCKED` باقی بماند.
7. هر توسعهٔ جدید باید از تقدم Configuration و Documentation بر سایر لایه‌ها تبعیت کند.
8. اگر در آینده Taskهای جزئی‌تر برای Domain، Database، App، Infrastructure یا API تعریف شوند، همهٔ آن‌ها باید همچنان از همین زنجیرهٔ اصلی تبعیت کنند.
9. Roadmap نباید به سندی برای مدیریت محصول یا زمان‌بندی اجرایی تبدیل شود؛ کارکرد آن صرفاً معماری و کنترلی است.
10. اگر هر تغییری باعث ابهام در مرز لایه‌ها یا تقدم اجرای آن‌ها شود، وضعیت باید `ARCHITECT REVIEW REQUIRED` اعلام گردد.
11. **افزودن مدل دادهٔ جدید بدون migration متناظر ممنوع است** — اسکیما فقط از مسیر Alembic تغییر می‌کند (قانون R1).
12. **افزودن ویجت تکراری در ماژول‌ها ممنوع است** — همهٔ ویجت‌های مشترک در `src/presentation/widgets/` تعریف می‌شوند (قانون R9).
