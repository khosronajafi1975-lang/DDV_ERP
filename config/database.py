import os
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class DatabaseConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="DDV_DB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    host: str = Field(default="localhost")
    port: int = Field(default=5432)
    user: str = Field(default="postgres")
    password: str = Field(default="postgres")
    name: str = Field(default="dd_vala")
    pool_size: int = Field(default=20)
    max_overflow: int = Field(default=10)
    echo: bool = Field(default=False)
    echo_queries: bool = Field(default=False)
    pool_timeout: int = Field(default=30)
    pool_recycle: int = Field(default=1800)

    def model_post_init(self, __context):
        # Fallback to DB_* environment variables if DDV_DB_* are not set
        if self.host == "localhost" and os.getenv("DB_HOST"):
            self.host = os.getenv("DB_HOST")
        if self.port == 5432 and os.getenv("DB_PORT"):
            try:
                self.port = int(os.getenv("DB_PORT"))
            except ValueError:
                pass
        if self.user == "postgres" and os.getenv("DB_USER"):
            self.user = os.getenv("DB_USER")
        if self.password == "postgres" and os.getenv("DB_PASSWORD"):
            self.password = os.getenv("DB_PASSWORD")
        if self.name == "dd_vala" and os.getenv("DB_NAME"):
            self.name = os.getenv("DB_NAME")
        
        # Sync echo and echo_queries
        if self.echo:
            self.echo_queries = True
        elif self.echo_queries:
            self.echo = True

    @property
    def url(self) -> str:
        return f"postgresql+psycopg2://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

    @property
    def sync_url(self) -> str:
        return self.url

    @property
    def async_url(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.name}"

database_config = DatabaseConfig()
