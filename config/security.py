from pydantic_settings import BaseSettings, SettingsConfigDict

class SecurityConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DDV_SEC_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    password_hash_algorithm: str = "bcrypt"
    jwt_algorithm: str = "HS256"
    jwt_expiration_minutes: int = 480
    refresh_token_expiration_days: int = 7
    allowed_hosts: list[str] = ["*"]
    ssl_required: bool = False

security_config = SecurityConfig()
