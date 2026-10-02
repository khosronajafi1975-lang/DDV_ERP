# 05 — Dependency Rules (DDV ERP)

> این سند قوانین دائمی وابستگی بین لایه‌ها و ماژول‌های DDV ERP را تعریف می‌کند.

---

## Purpose

جلوگیری از Circular Dependency، Coupling غیرمجاز، نشت مسئولیت و نقض ایزولاسیون لایه‌ها از طریق تعریف دقیق جهت وابستگی و مرزهای مجاز.

---

## Responsibility

- تعریف جهت مجاز وابستگی بین لایه‌های canonical.
- تعریف ممنوعیت وابستگی معکوس و Circular Dependency.
- تعیین جایگاه Configuration به‌عنوان لایهٔ پایه.
- حفظ استقلال Business Domains از جزئیات فنی.
- تعیین مرز وابستگی Master Data و Database.
- تعیین جایگاه App به‌عنوان orchestration layer.
- تعیین وابستگی مجاز Presentation و API به قابلیت‌های بالاتر.
- تعیین نقش Infrastructure به‌عنوان ارائه‌دهندهٔ خدمات فنی، بدون مالکیت منطق دامنه.
- تعیین نقش Testing و Deployment به‌عنوان لایه‌های اعتبارسنجی و انتقال عملیاتی.

---

## Allowed Scope

### General Direction

- وابستگی باید از لایهٔ مصرف‌کننده به قرارداد یا قابلیت لایهٔ مالک انجام شود.
- وابستگی از لایهٔ پایین‌تر به لایهٔ بالاتر مجاز نیست.
- وابستگی مستقیم میان لایه‌هایی که مرز آن‌ها در Architecture یا Guideline مشخص نشده است مجاز نیست.
- Circular Dependency در هر سطحی ممنوع است.
- هیچ لایه‌ای نباید برای دسترسی به قابلیت لایهٔ دیگر، مرز معماری آن را دور بزند.

### Layer Dependency Boundaries

- **Configuration:** لایهٔ پایه است و به هیچ لایهٔ بالاتر وابسته نیست.
- **Documentation:** مرجع توصیفی پروژه است و مالک وابستگی اجرایی runtime نیست.
- **Master Data Foundation:** فقط به Configuration و قراردادهای مستندات پایه وابسته است؛ منطق بیزینسی، UI و persistence را مالک نمی‌شود.
- **Business Domains:** می‌تواند از قراردادهای پایه و ساختارهای مرجع مصوب استفاده کند، اما به Database، Infrastructure، Presentation و API وابسته نمی‌شود.
- **Database Foundation:** مسئول persistence است و نباید مالک منطق بیزینسی یا قوانین دامنه باشد.
- **App:** برای orchestration به قراردادها و قابلیت‌های لایه‌های مجاز بالادست خود متکی است و نباید منطق دامنه را در خود جای دهد.
- **Presentation:** فقط مصرف‌کنندهٔ App و قراردادهای ارائهٔ مصوب است و به Database یا Infrastructure به‌صورت مستقیم وابسته نمی‌شود.
- **DG Modules:** در مرز Business Domains سازمان‌دهی می‌شوند و فقط به قراردادهای دامنه و لایه‌های مجاز پایین‌دستی وابسته می‌مانند.
- **Infrastructure:** خدمات فنی را از طریق مرزهای تعریف‌شده ارائه می‌کند و نباید به Presentation یا API وابسته شود.
- **API:** مرز ارتباطی خارجی است و فقط از قراردادها و قابلیت‌های مجاز App و Domain استفاده می‌کند؛ مالک منطق دامنه نیست.
- **Testing:** می‌تواند لایه‌ها و قراردادهای مورد آزمون را مصرف کند، اما نباید به‌عنوان وابستگی اجرایی آن‌ها عمل کند.
- **Deployment:** به خروجی‌ها و قراردادهای عملیاتی تأییدشده وابسته است و نباید منطق لایه‌های برنامه را مالک شود.

### Isolation Rules

- Business Domains نباید به ORM، Database، UI، API implementation یا Infrastructure implementation وابسته شود.
- Master Data نباید شامل Registry، Seed Data، Trigger، Index، Constraint یا منطق بیزینسی باشد، مگر در Task صریح و مستقل.
- Presentation نباید منطق بیزینسی یا persistence را اجرا کند.
- API نباید منطق بیزینسی را از Domain به خود منتقل کند.
- Database نباید محل اجرای قواعد دامنه یا بیزینس باشد.
- Infrastructure نباید مرزهای Domain یا Presentation را نقض کند.
- Testing نباید برای عبور از مرزهای معماری، وابستگی پنهان ایجاد کند.
- Deployment نباید فایل‌های لایه‌های Freeze‌شده را بدون Release و تأیید رسمی تغییر دهد.

---

## Forbidden Scope

- کد یا import example.
- تعریف implementation tactic.
- تعریف DI یا Container در سطح اجرا.
- انتقال منطق بیزینسی بین لایه‌ها.
- وابستگی معکوس یا Circular Dependency.
- دسترسی مستقیم Presentation یا API به Database.
- وابستگی مستقیم Business Domains به Infrastructure، Database، Presentation یا API.
- قرار دادن Registry، Seed یا منطق بیزینسی در Master Data یا Entity.
- استفاده از Testing یا Deployment برای دورزدن قواعد وابستگی.
- تغییر ماتریس وابستگی بدون بازنگری هم‌زمان Architecture و Guidelineهای مرتبط.

---

## Dependencies

- وابسته به: `01_System_Architecture.md`
- وابسته به: `04_Folder_Structure.md`
- مرجع برای: `06_MasterData_Guideline.md`
- مرجع برای: `07_Database_Guideline.md`
- مرجع برای: `08_Domain_Guideline.md`
- مرجع برای: `09_Presentation_Guideline.md`
- مرجع برای: App، DG Modules، Infrastructure، API، Testing و Deployment

---

## Future Expansion Rules

1. هر وابستگی جدید باید پیش از فعال‌سازی از نظر جهت، مالکیت و ایزولاسیون اعتبارسنجی شود.
2. ایجاد وابستگی معکوس یا Circular Dependency به‌صورت دائم ممنوع است.
3. هر ماژول جدید باید پیش از فعال‌سازی با Architecture و Folder Structure تطبیق داده شود.
4. Configuration همواره لایهٔ پایه باقی می‌ماند و به لایه‌های بالاتر وابسته نمی‌شود.
5. هر تغییر در این سند نیازمند بازنگری هم‌زمان Architecture و تمام Guidelineهای لایه‌ای مرتبط است.
6. لایه‌های FROZEN فقط از طریق بازنگری رسمی و Release تأییدشده قابل تغییر هستند.
7. هر Dependency جدید باید مالک، مصرف‌کننده، جهت وابستگی و اثر آن بر استقلال لایه‌ها را مشخص کند.
