from __future__ import annotations
import typing
from typing import Any

MessageStatusFilter = typing.Union[
    typing.Literal["queued", "sent", "failed", "received"], typing.Any
]
