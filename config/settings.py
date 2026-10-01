# config/settings.py

from pydantic import BaseModel, ConfigDict
from config.database import database_config, DatabaseConfig
from config.logging import logging_config, LoggingConfig
from config.security import security_config, SecurityConfig
from config.paths import paths, Paths
from config.constants import constants, Constants


class Settings(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    db: DatabaseConfig = database_config
    logging: LoggingConfig = logging_config
    security: SecurityConfig = security_config
    paths: Paths = paths
    constants: Constants = constants


settings = Settings()
