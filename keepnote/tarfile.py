"""
    KeepNote
    Wrapper around Python 3's standard library tarfile module.
"""

import tarfile as _stdlib_tarfile
from tarfile import *  # noqa: F401, F403

__all__ = getattr(
    _stdlib_tarfile,
    "__all__",
    ["TarFile", "TarInfo", "is_tarfile", "TarError", "open"],
)
