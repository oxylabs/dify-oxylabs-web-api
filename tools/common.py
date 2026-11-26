"""Parameter checks shared by the Oxylabs tools."""

from __future__ import annotations

import re
from typing import Any

_COUNTRY_CODE = re.compile(r"^[A-Za-z]{2}$")


def country_code(value: Any) -> str | None:
    """An optional ISO 3166-1 alpha-2 code, upper-cased; `ValueError` for anything else."""
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    if not isinstance(value, str) or not _COUNTRY_CODE.match(value.strip()):
        raise ValueError(f"location must be a two-letter country code such as US, not {value!r}.")
    return value.strip().upper()


def bounded_int(value: Any, name: str, default: int, low: int, high: int) -> int:
    """An optional whole number clamped to ``[low, high]``."""
    if value is None or value == "":
        return default
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        raise ValueError(f"{name} must be a number, not {value!r}.") from None
    return max(low, min(high, number))
