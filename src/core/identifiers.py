"""
Core Identifier Module - RFC 9562 Compliant UUIDv7 Implementation
Ensures strictly monotonic, time-ordered primary keys.
"""

import os
import time
import uuid
from typing import Any
from sqlalchemy.types import TypeDecorator, CHAR
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

class UUIDv7:
    _last_timestamp: int = -1
    _sequence: int = 0

    @classmethod
    def generate(cls) -> uuid.UUID:
        nanos = time.time_ns()
        timestamp_ms = nanos // 1_000_000

        if timestamp_ms <= cls._last_timestamp:
            timestamp_ms = cls._last_timestamp
            cls._sequence = (cls._sequence + 1) & 0x0FFF
            if cls._sequence == 0:
                timestamp_ms += 1
                cls._last_timestamp = timestamp_ms
        else:
            cls._last_timestamp = timestamp_ms
            cls._sequence = int.from_bytes(os.urandom(2), byteorder='big') & 0x0FFF

        time_high = (timestamp_ms >> 16) & 0xFFFFFFFF
        time_mid = timestamp_ms & 0xFFFF
        time_hi_and_version = 0x7000 | cls._sequence

        rand_bytes = bytearray(os.urandom(8))
        rand_bytes[0] = (rand_bytes[0] & 0x3F) | 0x80

        raw_bytes = bytearray(16)
        raw_bytes[0:4] = time_high.to_bytes(4, byteorder='big')
        raw_bytes[4:6] = time_mid.to_bytes(2, byteorder='big')
        raw_bytes[6:8] = time_hi_and_version.to_bytes(2, byteorder='big')
        raw_bytes[8:16] = rand_bytes

        return uuid.UUID(bytes=bytes(raw_bytes))


class GUID(TypeDecorator):
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect: Any) -> Any:
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PG_UUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return str(value) if isinstance(value, uuid.UUID) else value
        else:
            if isinstance(value, uuid.UUID):
                return str(value)
            return str(uuid.UUID(value))

    def process_result_value(self, value: Any, dialect: Any) -> Any:
        if value is None:
            return value
        if isinstance(value, uuid.UUID):
            return value
        return uuid.UUID(value)
