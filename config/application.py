from pydantic_settings import BaseSettings, SettingsConfigDict
from DDV_ERP.config.environment import get_environment

class ApplicationConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DDV_APP_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    title: str = "D.D.Vala ERP"
    debug: bool = get_environment() != "prod"
    secret_key: str = "placeholder_development_secret_key_change_in_production"
    api_gateway_url: str = "http://localhost:8000"
    request_timeout_seconds: int = 30

application_config = ApplicationConfig()
