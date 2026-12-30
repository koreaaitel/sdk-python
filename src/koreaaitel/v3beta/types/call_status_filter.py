from __future__ import annotations
import typing
from typing import Any

CallStatusFilter = typing.Union[
    typing.Literal[
        "queued",
        "ringing",
        "in_progress",
        "completed",
        "no_answer",
        "busy",
        "rejected",
        "canceled",
        "failed",
    ],
    typing.Any,
]
