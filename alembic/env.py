import sys
from logging.config import fileConfig
from pathlib import Path

from sqlalchemy import engine_from_config, pool

from alembic import context

# 1. افزودن مسیر ریشه پروژه به PYTHONPATH
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# 2. ایمپورت تنظیمات مرکزی پایگاه داده برای حل تعارض DSN
try:
    from config.database import db_config  # noqa: E402
except ImportError:
    from DDV_ERP.config.database import db_config

# 3. ایمپورت Base و رجیستری مدل‌ها
from src.infrastructure.database.base import Base  # noqa: E402
from src.infrastructure.database.registry import register_models  # noqa: E402

# 4. رجیستر کردن تمام مدل‌های متادیتا
#    بررسی پوشش مهاجرت‌ها در حین تولید revision جدید ممکن نیست (revision
#    در حال تولید هنوز روی دیسک نوشته نشده است)؛ بنابراین این بررسی در
#    مسیرهای دیگر (register_models) انجام می‌شود.
register_models(verify_migrations=False)

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# تزریق پویای آدرس دیتابیس از کانفیگ مرکزی (جلوگیری از خواندن مقدار پیش‌فرض dd_vala)
config.set_main_option("sqlalchemy.url", db_config.sync_url)

# 5. اتصال به متادیتای یکپارچه
target_metadata = Base.metadata


def include_object(object, name, type_, reflected, compare_to):  # noqa: A002, ARG001
    return not (type_ == "table" and name == "alembic_version")


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "pyformat"},
        include_schemas=True,
        include_object=include_object,
        version_table_schema="public",
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            include_schemas=True,
            include_object=include_object,
            version_table_schema="public",
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
