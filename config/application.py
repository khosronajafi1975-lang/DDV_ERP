"""
Application Level Settings - DDV ERP
"""

from pydantic import Field
from pydantic_settings import BaseSettings

from config.environment import get_environment


class ApplicationConfig(BaseSettings):
    """Core application runtime configurations."""

    app_name: str = Field(default="DDV ERP Enterprise", description="Application Title")
    app_slug: str = Field(default="ddv-erp", description="Slug Identifier")
    debug: bool = Field(default_factory=lambda: get_environment() != "prod")
    secret_key: str = Field(default="ddv-erp-insecure-dev-secret-key-change-in-prod")
    api_base_url: str = Field(default="http://localhost:8000")
    request_timeout_seconds: int = Field(default=30)

    class Config:
        env_prefix = "DDV_APP_"
        case_sensitive = False
        extra = "ignore"


application_config = ApplicationConfig()
