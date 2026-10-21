# -*- coding: utf-8 -*-
"""
DDV_ERP - Configuration Paths
File: config/paths.py
"""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Paths(BaseSettings):
    """مدیریت مسیرهای استاندارد پروژه با پشتیبانی کامل از Pydantic V2"""
    root_dir: Path = Path(__file__).resolve().parent.parent
    src_dir: Path = Path(__file__).resolve().parent.parent / "src"
    config_dir: Path = Path(__file__).resolve().parent.parent / "config"
    storage_dir: Path = Path(__file__).resolve().parent.parent / "storage"
    logs_dir: Path = Path(__file__).resolve().parent.parent / "logs"
    temp_dir: Path = Path(__file__).resolve().parent.parent / "temp"

    model_config = SettingsConfigDict(
        env_prefix="DDV_PATH_",
        extra="ignore",
        arbitrary_types_allowed=True
    )


paths = Paths()
