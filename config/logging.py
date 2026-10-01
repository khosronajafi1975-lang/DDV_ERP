# D:\DDV_ERP\config\logging.py

import os
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class LoggingConfig(BaseSettings):
    """Logging configuration loaded from environment or defaults."""
    
    model_config = SettingsConfigDict(
        env_prefix="DDV_LOG_",
        env_file=".env",
        extra="ignore"
    )
    
    level: str = Field(default="INFO")
    format_str: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    logs_dir: str = Field(default="logs")

    def __init__(self, **values):
        super().__init__(**values)
        os.makedirs(self.logs_dir, exist_ok=True)


logging_config = LoggingConfig()
