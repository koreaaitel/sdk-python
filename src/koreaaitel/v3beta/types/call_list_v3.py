from __future__ import annotations
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
from .utils.base_model import BaseModel
from .call_v3 import CallV3


class CallListV3(BaseModel):
    """CallListV3

    :param data: data
    :type data: List[CallV3]
    :param next_cursor: 다음 페이지 커서입니다. `null` 이면 마지막 페이지입니다.
    :type next_cursor: str
    """

    data: List[CallV3]
    next_cursor: Optional[str] = Field(
        validation_alias="nextCursor",
        serialization_alias="nextCursor",
        description="다음 페이지 커서입니다. `null` 이면 마지막 페이지입니다.",
    )
