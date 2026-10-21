"""اطلاعات نسخهٔ سامانه."""
from typing import NamedTuple

class VersionInfo(NamedTuple):
    major: int
    minor: int
    patch: int
    release: str
    build: str

version_info = VersionInfo(
    major=1,
    minor=0,
    patch=0,
    release="alpha",
    build="20260728.01"
)

__version__ = f"{version_info.major}.{version_info.minor}.{version_info.patch}-{version_info.release}+{version_info.build}"
