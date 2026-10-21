"""پیکربندی بومی‌سازی و قالب‌های نمایشی سامانه.

این ماژول پیش از این تعریف شده بود ولی هیچ مصرفی نداشت؛ اکنون در
``config/__init__.py`` منتشر شده و پایهٔ لایهٔ ترجمه است.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict

class LocalizationConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DDV_LOC_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    default_language: str = "fa"
    supported_languages: list[str] = ["fa", "en"]
    default_calendar: str = "jalali"
    number_formatting_locale: str = "fa_IR"

localization_config = LocalizationConfig()
