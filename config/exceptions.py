# D:\DDV_ERP\config\exceptions.py

class ConfigurationError(Exception):
    """Base exception for configuration-related issues."""
    pass

class MissingConfigurationError(ConfigurationError):
    """Raised when a required configuration value is missing."""
    pass

class InvalidConfigurationValueError(ConfigurationError):
    """Raised when a configuration value is invalid or malformed."""
    pass
