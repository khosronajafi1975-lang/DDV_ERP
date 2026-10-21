"""پرچم‌های قابلیت (Feature Flags) سامانه.

هر قابلیتی که در حال توسعه است باید پرچم داشته باشد تا امکان خاموش/روشن کردن
کنترل‌شده وجود داشته باشد.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict

class FeatureFlags(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DDV_FEATURE_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    enable_multi_currency: bool = True
    enable_customs_auto_declaration: bool = False
    enable_fleet_live_tracking: bool = False
    enable_audit_logging: bool = True
    enable_realtime_notifications: bool = False

feature_flags = FeatureFlags()
