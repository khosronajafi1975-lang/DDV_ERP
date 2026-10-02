# 09 — Presentation Guideline (DDV ERP)

> این سند مرزهای لایهٔ Presentation و مسئولیت آن را تعریف می‌کند.

---

## Purpose

تعیین نحوهٔ ارائهٔ اطلاعات به کاربر بدون ورود به منطق بیزینسی، و حفظ Presentation به‌عنوان لایه‌ای صرفاً مصرف‌کننده.

---

## Responsibility

- تعریف مرز UI و مسئولیت Presentation.
- تعریف اصول interaction در سطح معماری.
- جلوگیری از نشت منطق بیزینسی به لایهٔ Presentation.
- تعریف قواعد جداسازی State و View در سطح مرز.
- تعریف قواعد دسترسی Presentation به لایه‌های مجاز.

---

## Allowed Scope

- تعریف مرز UI و presentation responsibility.
- تعریف interaction principles.
- تعریف قواعد جداسازی نمایش از منطق.
- تعریف قواعد وابستگی مجاز Presentation به لایه‌های بالاتر.

---

## Forbidden Scope

- منطق بیزینسی.
- منطق پایگاه داده.
- منطق دامنه.
- کد implementation یا widget detail.

---

## Dependencies

- وابسته به: `01_System_Architecture.md`، `05_Dependency_Rules.md`، `02_Coding_Standards.md`

---

## Future Expansion Rules

1. هر قابلیت presentation باید مصرف‌کنندهٔ لایه‌های بالاتر باشد، نه تولیدکنندهٔ منطق دامنه.
2. Presentation نباید مستقیماً به پایگاه داده یا زیرساخت وابسته شود.
3. افزودن View یا Screen جدید نیازمند تطبیق با این سند است.
4. هرگز منطق بیزینسی نباید در لایهٔ Presentation تعبیه شود.
5. تغییر در معماری Presentation نیازمند بازنگری هم‌زمان Dependency Rules است.
