# DDV_ERP — راهنمای عملیات (Operations Runbook)

**سند مرجع:** DIR-2026-10-21 / فاز ۶
**مخاطب:** اپراتور سامانه، مدیر پایگاه داده، توسعه‌دهندهٔ on-call

---

## ۱. پیش‌نیازها

| مؤلفه | نسخه | توضیح |
|---|---|---|
| Python | 3.12+ | نسخهٔ مرجع پروژه |
| PostgreSQL | 16 | پایگاه داده اصلی |
| سیستم‌عامل | Windows / Linux | رابط کاربری دسکتاپ با PySide6 |

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux
pip install -r requirements.txt
pip install -e ".[dev]"
```

---

## ۲. پیکربندی

```bash
copy .env.example .env          # Windows
cp .env.example .env            # Linux/macOS
```

متغیرهای کلیدی:

| متغیر | پیش‌فرض | توضیح |
|---|---|---|
| `DDV_ENV` | `dev` | محیط اجرایی: `dev` / `test` / `stage` / `prod` |
| `DDV_DB_HOST` / `DDV_DB_PORT` | `localhost` / `5432` | میزبان پایگاه داده |
| `DDV_DB_USER` / `DDV_DB_PASSWORD` | `postgres` | اطلاعات اتصال |
| `DDV_DB_NAME` | خالک | در صورت خالی بودن، بر اساس `DDV_ENV` تعیین می‌شود |
| `DDV_APP_SECRET_KEY` | خالک | **در محیط `prod` الزامی است**؛ سامانه بدون آن اجرا نمی‌شود |
| `DDV_LOG_LEVEL` | `INFO` | سطح لاگ |
| `DDV_LOG_DIR` | `logs/` | مسیر فایل لاگ |

> **نگهبان ایمنی:** اگر `DDV_ENV` محیط عملیاتی نباشد ولی نام پایگاه داده شامل
> `prod` باشد، سامانه با خطای صریح `InvalidConfigurationValueError` متوقف می‌شود.

---

## ۳. مهاجرت پایگاه داده

> **قانون R1:** Alembic تنها مرجع اسکیما است. سامانه هرگز به‌صورت خودسرانه
> جدول نمی‌سازد.

```bash
# ۱) ایجاد پایگاه داده (یک‌بار)
createdb ddvala_erp_dev

# ۲) اعمال مهاجرت‌ها
alembic upgrade head

# ۳) بررسی نبود اختلاف بین ORM و migration
alembic check

# ۴) وضعیت نسخه‌ها
alembic current
alembic history --verbose
```

اگر `alembic check` اختلاف گزارش کرد، یعنی مدل‌های ORM با migrationها هم‌راستا
نیستند. اسکریپت `scripts/audit_codebase_contradictions.py` همین ناسازگاری را
به‌صورت خودکار تشخیص می‌دهد.

---

## ۴. داده‌های اولیه (Seed)

```bash
python -m scripts.seed_masterdata
python -m scripts.seed_operational_masterdata
```

> اسکریپت‌های seed **idempotent** هستند و باید روی پایگاه دادهٔ عملیاتی
> اجرا نشوند.

---

## ۵. اجرا

```bash
# ۵-۱) اجرای کامل سامانه
python -m src

# ۵-۲) اجرای مستقل یک ماژول
python run_dg.py --list
python run_dg.py DG16
```

اگر پایگاه داده در دسترس نباشد، GUI **همچنان بالا می‌آید** و داشبوردها حالت
«داده‌ای برای نمایش وجود ندارد» را نشان می‌دهند؛ خطا در لاگ ثبت می‌شود.

---

## ۶. تست و کیفیت

```bash
pytest                                  # کل تست‌ها
pytest -m "not integration"             # فقط تست‌های واحد
ruff check .                            # lint
ruff format --check .                   # قالب‌بندی
mypy src/core src/presentation          # type check
python scripts/audit_codebase_contradictions.py
```

اسکریپت ممیزی در صورت یافتن تناقض **کد خروج ۱** می‌دهد.

---

## ۷. لاگ

* محل: `logs/ddv_erp.log` (چرخشی، ۱۰ مگابایت × ۵ نسخه)
* فرمت: `%(asctime)s [%(levelname)s] %(name)s (%(filename)s:%(lineno)d): %(message)s`
* سطح: با `DDV_LOG_LEVEL` کنترل می‌شود.

---

## ۸. عیب‌یابی

| نشانه | علت محتمل | راه‌حل |
|---|---|---|
| `ConfigurationError: DDV_APP_SECRET_KEY ...` | محیط `prod` بدون کلید | کلید را در `.env` تنظیم کنید |
| `[CRITICAL SAFETY GUARD]` | نام DB شامل `prod` در محیط غیرعملیاتی | `DDV_DB_NAME` یا `DDV_ENV` را اصلاح کنید |
| `ModuleNotFoundError: No module named 'greenlet'` | وابستگی ناقص | `pip install -r requirements.txt` |
| داشبوردها خالی‌اند | پایگاه داده در دسترس نیست یا جدول‌ها مهاجرت نشده‌اند | `alembic upgrade head` و بررسی لاگ |
| «داده‌ای برای نمایش وجود ندارد» | رکوردی ثبت نشده است | طبیعی است؛ سامانه داده ساختگی نشان نمی‌دهد |
| خطای import در `alembic` | مسیر پروژه | از ریشهٔ مخزن اجرا کنید |

---

## ۹. پشتیبان‌گیری

```bash
pg_dump -Fc -d ddvala_erp_dev -f backup/ddv_erp_$(date +%F).dump
pg_restore -d ddvala_erp_dev_restore --clean backup/ddv_erp_YYYY-MM-DD.dump
```

پشتیبان‌گیری از فایل‌های لاگ و پوشهٔ `storage/` نیز لازم است.

---

## ۱۰. استقرار (Deployment)

این نسخه یک برنامهٔ دسکتاپ است. استقرار روی سرور صرفاً به‌صورت **ایستا**
(تعبیره و اجرای محلی) پشتیبانی می‌شود؛ لایهٔ API در نقشهٔ راه فاز بعدی است.

مراحل استقرار:

1. `pip install -e ".[dev]"`
2. `.env` را با تنظیمات محیط هدف پر کنید (`DDV_ENV=stage` یا `prod`)
3. `alembic upgrade head`
4. اجرای seedهای لازم
5. `python -m src`
