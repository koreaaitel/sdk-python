from __future__ import annotations
from pydantic import Field
from typing import Optional
from typing import Any
from .utils.base_model import BaseModel


class CreateTranscriptsRequest(BaseModel):
    """CreateTranscriptsRequest

    :param call_id: 전사할 통화의 ID입니다. 끝난 통화만 전사할 수 있습니다.
    :type call_id: str
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="전사할 통화의 ID입니다. 끝난 통화만 전사할 수 있습니다.",
    )
