import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class DatabaseConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    host: str = os.getenv("DDV_DB_HOST", os.getenv("DB_HOST", "localhost"))
    port: int = int(os.getenv("DDV_DB_PORT", os.getenv("DB_PORT", 5432)))
    user: str = os.getenv("DDV_DB_USER", os.getenv("DB_USER", "postgres"))
    password: str = os.getenv("DDV_DB_PASSWORD", os.getenv("DB_PASSWORD", "postgres"))
    name: str = os.getenv("DDV_DB_NAME", os.getenv("DB_NAME", "dd_vala"))
    pool_size: int = int(os.getenv("DDV_DB_POOL_SIZE", 20))
    max_overflow: int = int(os.getenv("DDV_DB_MAX_OVERFLOW", 10))
    echo: bool = os.getenv("DDV_DB_ECHO", "false").lower() in ("true", "1", "yes")

    @property
    def url(self) -> str:
        return f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

database_config = DatabaseConfig()
