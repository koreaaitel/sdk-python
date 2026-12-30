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

    :param data: 통화 목록입니다. 최근에 시작한 통화가 먼저 나옵니다.
    :type data: List[CallV3]
    :param next_cursor: 다음 페이지를 조회할 때 `cursor`에 넣는 값입니다. 마지막 페이지면 `null`입니다.
    :type next_cursor: str
    """

    data: List[CallV3] = Field(
        description="통화 목록입니다. 최근에 시작한 통화가 먼저 나옵니다."
    )
    next_cursor: Optional[str] = Field(
        validation_alias="nextCursor",
        serialization_alias="nextCursor",
        description="다음 페이지를 조회할 때 `cursor`에 넣는 값입니다. 마지막 페이지면 `null`입니다.",
    )
