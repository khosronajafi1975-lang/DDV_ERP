from enum import Enum

class CustomerType(str, Enum):
    COMPANY = "COMPANY"
    INDIVIDUAL = "INDIVIDUAL"
    GOVERNMENT = "GOVERNMENT"

class LocationType(str, Enum):
    CITY = "CITY"
    PORT = "PORT"
    AIRPORT = "AIRPORT"
    BORDER = "BORDER"
    CUSTOMS = "CUSTOMS"
    WAREHOUSE = "WAREHOUSE"
    TERMINAL = "TERMINAL"

class ContactType(str, Enum):
    PHONE = "PHONE"
    MOBILE = "MOBILE"
    EMAIL = "EMAIL"
    WHATSAPP = "WHATSAPP"
    TELEGRAM = "TELEGRAM"

class UnitType(str, Enum):
    WEIGHT = "WEIGHT"
    VOLUME = "VOLUME"
    QUANTITY = "QUANTITY"
    DIMENSION = "DIMENSION"

class TransactionStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"
    COMPLETED = "COMPLETED"
