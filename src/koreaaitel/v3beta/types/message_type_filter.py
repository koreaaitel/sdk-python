from __future__ import annotations
import typing
from typing import Any

MessageTypeFilter = typing.Union[
    typing.Literal["sms", "lms", "mms", "alimtalk", "brand_message"], typing.Any
]
