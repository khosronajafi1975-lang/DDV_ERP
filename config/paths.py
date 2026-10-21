"""مسیرهای استاندارد سامانه.

مسیر ریشه به‌صورت پیش‌فرض از موقعیت این فایل استخراج می‌شود، ولی با
متغیر محیطی ``DDV_PATH_ROOT_DIR`` قابل بازنویسی است تا بستهٔ نصب‌شده (که در
``site-packages`` قرار می‌گیرد) مسیر درست را پیدا کند.

قاعدهٔ حل مسیر
--------------
* مقدار **خالی** ⇒ استفاده از مقدار پیش‌فرض.
* مقدار **نسبی** ⇒ حل نسبت به ``root_dir`` (نه نسبت به پوشهٔ جاری فرمان؛
  وگرنه رفتار برنامه به پوشهٔ اجرا وابسته می‌شد).
* مقدار **مطلق** ⇒ بدون تغییر.
"""

from __future__ import annotations

import os
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

__all__ = ["Paths", "paths"]


def _default_root() -> Path:
    """ریشهٔ پروژه؛ با ``DDV_PATH_ROOT_DIR`` قابل بازنویسی."""
    override = os.getenv("DDV_PATH_ROOT_DIR", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    return Path(__file__).resolve().parent.parent


class Paths(BaseSettings):
    """مدیریت مسیرهای استاندارد پروژه با پشتیبانی کامل از Pydantic V2."""

    model_config = SettingsConfigDict(
        env_prefix="DDV_PATH_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        arbitrary_types_allowed=True,
    )

    root_dir: Path = Field(default_factory=_default_root)
    src_dir: Path = Field(default_factory=lambda: _default_root() / "src")
    config_dir: Path = Field(default_factory=lambda: _default_root() / "config")
    storage_dir: Path = Field(default_factory=lambda: _default_root() / "storage")
    logs_dir: Path = Field(default_factory=lambda: _default_root() / "logs")
    temp_dir: Path = Field(default_factory=lambda: _default_root() / "temp")

    @field_validator("root_dir", mode="after")
    @classmethod
    def _resolve_root(cls, value: Path) -> Path:
        """مقدار خالی یا نسبی ریشه را به مسیر پیش‌فرض/مطلق تبدیل می‌کند."""
        text = str(value).strip()
        if not text or text == ".":
            return _default_root()
        return Path(text).expanduser().resolve()

    @field_validator("src_dir", "config_dir", "storage_dir", "logs_dir", "temp_dir", mode="after")
    @classmethod
    def _resolve_against_root(cls, value: Path, info) -> Path:
        """مسیرهای نسبی را نسبت به ``root_dir`` حل می‌کند."""
        text = str(value).strip()
        if not text or text == ".":
            root: Path | None = info.data.get("root_dir")
            base = root if isinstance(root, Path) else _default_root()
            return (
                base
                / {
                    "src_dir": "src",
                    "config_dir": "config",
                    "storage_dir": "storage",
                    "logs_dir": "logs",
                    "temp_dir": "temp",
                }[info.field_name]
            )
        candidate = Path(text).expanduser()
        if candidate.is_absolute():
            return candidate
        root = info.data.get("root_dir")
        base = root if isinstance(root, Path) else _default_root()
        return (base / candidate).resolve()


paths = Paths()
