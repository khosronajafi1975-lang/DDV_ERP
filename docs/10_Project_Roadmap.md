# 10 — Project Roadmap (DDV ERP)

> این سند نقشه راه رسمی پروژه DDV ERP را بر اساس ترتیب اجرای معماری، وضعیت لایه‌ها و قواعد عبور بین Taskها تعریف می‌کند.

---

## Purpose

هدف این سند، تثبیت ترتیب رسمی اجرای پروژه و جلوگیری از شروع، توسعه یا بازبینی لایه‌ها خارج از زنجیره مصوب معماری است.

در پروژه DDV ERP، Roadmap به‌معنای زمان‌بندی تقویمی یا برنامه‌ریزی منابع نیست. این سند صرفاً مرجع معماری و اجرایی برای تعیین تقدم لایه‌ها، وضعیت هر لایه و شروط عبور از یک مرحله به مرحله بعد است.

این Roadmap تضمین می‌کند که توسعه پروژه از زیرساخت مفهومی و پیکربندی آغاز شود، سپس مستندسازی Freeze گردد، بعد لایه‌های داده‌ای و دامنه‌ای فعال شوند و در نهایت زیرساخت، API، Testing و Deployment وارد فاز اجرا شوند.

---

## Responsibility

این سند مسئول تعریف و تثبیت موارد زیر است:

- ترتیب رسمی اجرای لایه‌های پروژه.
- رابطه Taskها با لایه‌های معماری.
- وضعیت جاری هر Task یا لایه.
- چرخه مجاز تغییر وضعیت هر Task.
- شروط لازم برای عبور از یک لایه به لایه بعد.
- جلوگیری از شروع زودهنگام Taskهای وابسته.
- ثبت وضعیت `LOCKED`, `ACTIVE`, `UNDER REVIEW`, `FROZEN` برای هر لایه یا Task.
- هماهنگی وضعیت Roadmap با اسناد معماری و Dependency.
- محافظت از زنجیره اجرای پروژه در برابر پرش، دورزدن یا شروع غیرمجاز.

---

## Allowed Scope

موارد زیر در این سند مجاز و الزامی هستند:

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

---

### 2. Task-Level Execution Mapping

نگاشت فعلی Taskهای شناخته‌شده به Roadmap:

- **TASK-001 — Configuration Foundation**
- **TASK-002 — Documentation Foundation**
- **TASK-003 — Master Data Foundation**

Taskهای بعدی هنوز در سطح جزئیات شماره‌گذاری عملیاتی در این سند تعریف نشده‌اند، اما باید در همان ترتیب canonical معماری فعال شوند.

---

### 3. Current Official Status

در وضعیت فعلی پروژه، وضعیت رسمی لایه‌ها و Taskهای شناخته‌شده به شرح زیر است:

- **TASK-001 — Configuration Foundation:** `FROZEN`
- **TASK-002 — Documentation Foundation:** `UNDER REVIEW`
- **TASK-003 — Master Data Foundation:** `LOCKED`

وضعیت لایه‌های بعدی تا زمان فعال‌سازی رسمی:

- **Business Domains:** `LOCKED`
- **Database Foundation:** `LOCKED`
- **App:** `LOCKED`
- **Presentation:** `LOCKED`
- **DG Modules:** `LOCKED`
- **Infrastructure:** `LOCKED`
- **API:** `LOCKED`
- **Testing:** `LOCKED`
- **Deployment:** `LOCKED`

---

### 4. Lifecycle Rule

هر Task یا لایه باید فقط از چرخه رسمی زیر عبور کند:

`ACTIVE → UNDER REVIEW → FROZEN`

معنای وضعیت‌ها:

- **LOCKED**: هنوز مجاز به شروع نیست.
- **ACTIVE**: Task به‌صورت رسمی برای اجرا باز شده است.
- **UNDER REVIEW**: خروجی Task تحویل شده و در حال بررسی قراردادی/معماری است.
- **FROZEN**: Task تأیید نهایی شده و خروجی آن تا بازبینی رسمی قفل است.

قواعد چرخه وضعیت:

- هیچ Taskی نباید مستقیماً از `LOCKED` به `UNDER REVIEW` منتقل شود.
- هیچ Taskی نباید مستقیماً از `ACTIVE` به `FROZEN` منتقل شود.
- هیچ Taskی بدون تحویل کامل خروجی‌ها نباید وارد `UNDER REVIEW` شود.
- هیچ لایه‌ای بدون تأیید رسمی نباید از `UNDER REVIEW` به `FROZEN` منتقل شود.

---

### 5. Gate Rules for Advancement

شروع Task بعدی فقط زمانی مجاز است که تمام شروط زیر برقرار باشند:

1. Task جاری به‌طور کامل تحویل شده باشد.
2. همه فایل‌های مورد انتظار Task جاری موجود باشند.
3. خروجی‌ها با اسناد معماری و Dependency سازگار باشند.
4. Verification نهایی Task جاری نتیجه مثبت داشته باشد.
5. وضعیت Task جاری رسماً `FROZEN` شده باشد.
6. Task بعدی در Roadmap از حالت `LOCKED` خارج شده باشد.
7. Project Director اجازه عبور به مرحله بعد را صادر کرده باشد.

---

### 6. Review Integrity Rules

- Review هر Task باید در محدوده همان Task انجام شود.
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
- شروع `TASK-003` قبل از Freeze رسمی `TASK-002`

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

اگر Roadmap با Architecture یا Dependency Rules در تناقض قرار گیرد، آن تناقض باید قبل از هر Freeze برطرف شود.

---

## Future Expansion Rules

1. هر Task جدید باید پیش از ثبت، جایگاه دقیق خود را در Execution Order مشخص کند.
2. هر لایه جدید باید پیش از فعال‌سازی دارای وضعیت اولیه `LOCKED` باشد.
3. تغییر در ترتیب canonical فقط با Architecture Review و تأیید Project Director مجاز است.
4. هر تغییر وضعیت باید قابل ردیابی، مستند و مبتنی بر خروجی واقعی باشد.
5. هیچ Taskی نباید صرفاً بر اساس فرض یا پیش‌بینی به وضعیت بالاتر منتقل شود.
6. اگر یک Task وابسته هنوز Freeze نشده باشد، Task بعدی باید `LOCKED` باقی بماند.
7. هر توسعه جدید باید از تقدم Configuration و Documentation بر سایر لایه‌ها تبعیت کند.
8. اگر در آینده Taskهای جزئی‌تر برای Domain، Database، App، Infrastructure یا API تعریف شوند، همه آن‌ها باید همچنان از همین زنجیره اصلی تبعیت کنند.
9. Roadmap نباید به سندی برای مدیریت محصول یا زمان‌بندی اجرایی تبدیل شود؛ کارکرد آن صرفاً معماری و کنترلی است.
10. اگر هر تغییری باعث ابهام در مرز لایه‌ها یا تقدم اجرای آن‌ها شود، وضعیت باید `ARCHITECT REVIEW REQUIRED` اعلام گردد.
