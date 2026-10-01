import os
from enum import Enum

class EnvironmentType(str, Enum):
    DEVELOPMENT = "dev"
    TESTING = "test"
    STAGING = "stage"
    PRODUCTION = "prod"

def get_environment() -> EnvironmentType:
    env_str = os.getenv("DDV_ENV", "dev").lower()
    try:
        return EnvironmentType(env_str)
    except ValueError:
        return EnvironmentType.DEVELOPMENT
