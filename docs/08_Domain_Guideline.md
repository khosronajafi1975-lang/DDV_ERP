# 08 — Domain Guideline (DDV ERP)

> این سند قواعد معماری لایهٔ Domain و استقلال آن را تعریف می‌کند.

---

## Purpose

حفظ Purity دامنه و جلوگیری از ورود وابستگی‌های نامعتبر (زیرساخت، پایگاه داده، Presentation) به لایهٔ دامنه.

---

## Responsibility

- تعریف مرز دامنه و مسئولیت آن.
- تعریف Invariantها در سطح معماری (نه اجرا).
- حفظ استقلال دامنه از زیرساخت و Presentation.
- تعریف قواعد Entity، Value Object و Aggregate در سطح مرز.
- تعریف قواعد تست‌پذیری دامنه بدون وابستگی به زیرساخت.

---

## Allowed Scope

- تعریف مرز دامنه و مسئولیت.
- تعریف Invariant در سطح معماری.
- تعریف قواعد isolation و purity.
- تعریف قواعد تعامل دامنه با لایه‌های مجاور (فقط از طریق مرز تعریف‌شده).

---

## Forbidden Scope

- جزئیات persistence.
- جزئیات UI.
- جزئیات infrastructure.
- کد implementation.
- منطق اجرایی یا query.

---

## Dependencies

- وابسته به: `01_System_Architecture.md`، `05_Dependency_Rules.md`، `02_Coding_Standards.md`

---

## Future Expansion Rules

1. هر دامنهٔ جدید باید مستقل، قابل تست و هم‌راستا با قراردادهای معماری باشد.
2. دامنه نباید به ORM، پایگاه داده یا Presentation وابسته شود.
3. افزودن Aggregate یا Entity جدید نیازمند تأیید معماری است.
4. هر Invariant باید قابل اعتبارسنجی در زمان Review باشد.
5. دامنه نباید حاوی Registry یا Seed Data باشد.
