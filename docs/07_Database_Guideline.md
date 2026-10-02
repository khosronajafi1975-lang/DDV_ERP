# 07 — Database Guideline (DDV ERP)

> این سند مرزهای معماری پایگاه داده و قواعد تعامل لایه‌ها با آن را تعریف می‌کند.

---

## Purpose

تعیین نقش پایگاه داده در معماری به‌عنوان لایهٔ پایدارِ persistence، و حفظ جداسازی آن از دامنه و قواعد بیزینسی.

---

## Responsibility

- تعریف مرز پایگاه داده به‌عنوان لایهٔ زیرساختی پایدار.
- تعریف قواعد persistence در سطح معماری.
- تعیین ممنوعیت قرارگیری منطق بیزینسی یا Registry درون Entityها.
- تعیین ممنوعیت Dataclass برای Entity و الزام مدل‌سازی صریح.
- تعریف قواعد Migration و Schema Governance در سطح مرز.

---

## Allowed Scope

- تعریف مرز پایگاه داده و persistence principles.
- تعریف schema governance در سطح معماری.
- تعریف قواعد ایزولاسیون ORM از دامنه.
- تعریف قواعد Migration و نسخه‌گذاری schema.

---

## Forbidden Scope

- مثال SQL.
- جزئیات migration در سطح اجرا.
- پیاده‌سازی ORM یا تعریف مدل.
- query logic یا business rule در لایهٔ دیتابیس.

---

## Dependencies

- وابسته به: `01_System_Architecture.md`، `05_Dependency_Rules.md`، `02_Coding_Standards.md`

---

## Future Expansion Rules

1. هر تغییر دیتابیس باید با معماری کل سیستم و لایه‌های مصرف‌کننده تطبیق داشته باشد.
2. منطق بیزینسی هرگز نباید به لایهٔ دیتابیس نشت کند.
3. Entity نباید حاوی Registry یا منطق بیزینسی باشد.
4. هر schema جدید باید پیش از پیاده‌سازی از نظر معماری تأیید شود.
5. Migrationها باید قابل بازگشت (reversible) و قابل اعتبارسنجی باشند.


