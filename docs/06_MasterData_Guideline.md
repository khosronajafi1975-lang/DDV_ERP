# 06 — MasterData Guideline (DDV ERP)

> این سند مرز معماری لایه Master Data Foundation را به‌عنوان ساختار داده‌های مرجع و پایه در پروژه DDV ERP تعریف می‌کند.

---

## Purpose

هدف این سند، تعریف دقیق جایگاه Master Data Foundation در معماری پروژه و جلوگیری از ورود مسئولیت‌های غیرمجاز به این لایه است.

در پروژه DDV ERP، Master Data Foundation فقط مسئول تعریف ساختار داده‌های مرجع، پایه و مشترک سیستم است. این لایه محل نگهداری اطلاعات بنیادی‌ای است که توسط لایه‌های مجاز دیگر مصرف می‌شوند، اما خود این لایه مالک منطق بیزینسی، رفتار دامنه، orchestration، persistence logic، UI behavior یا API contract نیست.

این سند به‌صورت مستقیم از نشت منطق بیزینسی به Entityهای پایه، آلودگی مدل‌های مرجع به داده‌های Seed، وابستگی نامعتبر به لایه‌های پایین‌دستی یا بالادستی، و نقض اصل تفکیک مسئولیت جلوگیری می‌کند.

---

## Responsibility

لایه Master Data Foundation فقط مسئول موارد زیر است:

- تعریف ساختار داده‌های مرجع و پایه سیستم.
- تعریف Entityهای پایه صرفاً در حد ساختار داده‌ای.
- تعریف فیلدها، نوع داده‌ها و معنای هر فیلد در سطح معماری.
- تعریف قراردادهای ساختاری برای داده‌های مرجع قابل مصرف در لایه‌های مجاز.
- تثبیت مرز بین داده مرجع و منطق بیزینسی.
- پشتیبانی از توسعه تدریجی و کنترل‌شده داده‌های پایه بدون شکستن معماری.
- جداسازی کامل Validation از Entityها و قرار دادن آن در مرزهای مجاز مستقل.
- جلوگیری از ورود Registry، Seed Data، رفتار اجرایی و تصمیم‌گیری بیزینسی به لایه Master Data.
- فراهم‌کردن مبنای استاندارد برای توسعه آتی لایه‌های Domain، Database و App که به داده مرجع نیاز دارند.

---

## Allowed Scope

موارد زیر در Master Data Foundation مجاز هستند:

### 1. Structural Entity Definition
- تعریف Entityها فقط به‌عنوان ساختار داده‌ای.
- تعریف فیلدها و نوع داده‌های مربوط به داده‌های مرجع.
- تعریف نام مفهومی و معنای فیلدها در سطح مدل.
- تعریف ساختارهای پایه‌ای که برای فهم داده مرجع لازم هستند.

### 2. Reference Data Modeling
- تعریف مدل‌های مرجع پایدار و عمومی سیستم.
- تعریف ساختار داده‌هایی که چند بخش پروژه ممکن است به آن‌ها وابسته باشند.
- تعریف موجودیت‌هایی که نقش مرجع اطلاعاتی دارند، نه رفتار بیزینسی.

### 3. Documentation-Level Constraints
- مستندسازی هدف هر Entity و مرز استفاده از آن.
- تعریف محدودیت‌های معماری مرتبط با لایه Master Data.
- تعریف اینکه هر ساختار صرفاً برای نگهداری داده مرجع استفاده می‌شود.

### 4. External Validation Boundary
- استفاده از مرز مستقل برای Validation.
- قرار دادن Validationها در پوشه یا ماژول مجاز مستقل مانند `validators/`.
- تعریف Validationهای پایه‌ای در لایه مناسب، بدون انتقال آن‌ها به داخل Entity.

### 5. Controlled Structural Evolution
- افزودن فیلدهای جدید با حفظ سازگاری معماری.
- توسعه ساختار مدل‌ها در صورتی که مرز Reference Data حفظ شود.
- آماده‌سازی ساختار برای مصرف توسط لایه‌های مجاز آینده، بدون ورود به جزئیات اجرایی.

---

## Forbidden Scope

موارد زیر در Master Data Foundation صراحتاً ممنوع هستند:

### 1. Business Logic
- هرگونه منطق بیزینسی.
- هرگونه تصمیم‌گیری دامنه‌ای.
- هرگونه محاسبه وابسته به سناریوهای واقعی کسب‌وکار.
- هرگونه شرط‌گذاری رفتاری که ماهیت دامنه‌ای داشته باشد.

### 2. Domain Behavior
- تعریف متدهای رفتاری در Entityهای Master Data.
- تعریف invariant اجرایی دامنه.
- تعریف Rule Engine یا Policy Behavior.
- قرار دادن رفتار در مدل‌های مرجع.

### 3. Persistence Logic
- Query Logic
- Repository Logic
- Session Logic
- ORM Behavior Configuration در سطح اجرایی
- هرگونه تعامل مستقیم با Database Layer
- تعریف migration
- تعریف mapping اجرایی وابسته به persistence

### 4. Database Structure Ownership
- تعریف Tableهای اجرایی
- تعریف Index
- تعریف Constraint
- تعریف Trigger
- تعریف Stored Procedure
- تعریف Sequence
- تعریف Partition Strategy

### 5. Seed / Registry / Static Runtime Ownership
- Seed Data
- Hardcoded Seed
- Registry
- Runtime Lookup Population
- Initialization Behavior
- Bootstrapping Logic

### 6. Presentation / API Scope
- تعریف UI Label
- تعریف Screen Behavior
- تعریف Form Logic
- تعریف Widget Binding
- تعریف API Schema اجرایی
- تعریف Request/Response behavior
- Serialization strategy اجرایی

### 7. App / Orchestration Scope
- Workflow
- Use Case Flow
- Service Coordination
- Transaction Boundary
- Application-level orchestration

### 8. Validation Inside Entity
- قراردادن Validation در داخل Entity
- قراردادن شرط‌های کنترلی در setterها
- قراردادن sanitization رفتاری در مدل
- قراردادن guard logic در ساختار Master Data

### 9. Disallowed Implementation Style
- استفاده از `dataclass`
- استفاده از ساختاری که Entity را از حالت معماری استاندارد پروژه خارج کند
- طراحی مدل به شکلی که منطق دامنه یا persistence را به داخل آن نشت دهد

---

## Dependencies

این سند از اسناد زیر تبعیت می‌کند و باید با آن‌ها هم‌راستا باقی بماند:

- `00_Project_Charter.md`
- `01_System_Architecture.md`
- `02_Coding_Standards.md`
- `05_Dependency_Rules.md`

این سند بر توسعه و تفسیر معماری اسناد و لایه‌های زیر اثر مستقیم دارد:

- `07_Database_Guideline.md`
- `08_Domain_Guideline.md`
- `10_Project_Roadmap.md`

Master Data Foundation فقط در مرزهای مجاز می‌تواند توسط لایه‌های بالاتر و وابسته مصرف شود و حق نقض Dependency Rules را ندارد.

---

## Future Expansion Rules

هر توسعه آتی در Master Data Foundation باید از قواعد زیر پیروی کند:

1. هر Entity جدید فقط باید ساختار داده‌ای داشته باشد و فاقد رفتار بیزینسی باشد.
2. هر فیلد جدید باید از نظر اثر بر مصرف‌کنندگان فعلی و سازگاری کلی معماری بررسی شود.
3. هیچ توسعه‌ای نباید این لایه را به محل Registry، Seed یا Business Logic تبدیل کند.
4. Validationها باید خارج از Entity و در مرز مستقل باقی بمانند.
5. هر توسعه جدید باید با `01_System_Architecture.md` و `05_Dependency_Rules.md` سازگار باشد.
6. افزودن اجزایی که به Database، API، Presentation یا App تعلق دارند در این لایه ممنوع است.
7. اگر توسعه پیشنهادی مرز بین Reference Data و Domain Behavior را مبهم کند، وضعیت باید `ARCHITECT REVIEW REQUIRED` اعلام شود.
8. هر تغییر ساختاری باید قابلیت نگهداری بلندمدت، خوانایی و انطباق با اصل Zero Simplification Policy را حفظ کند.
9. Entityهای Master Data نباید به محل تجمیع قراردادهای بین‌لایه‌ای نامرتبط تبدیل شوند.
10. تا پیش از Freeze رسمی این لایه در Roadmap، هر توسعه باید فقط در محدوده Task فعال و تأییدشده انجام شود.
