import re
from datetime import date
from typing import Annotated

from pydantic import BeforeValidator


def require_full_date(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value
    ):
        raise ValueError("Use a calendar date in YYYY-MM-DD format.")
    return value


FullDate = Annotated[date, BeforeValidator(require_full_date)]
