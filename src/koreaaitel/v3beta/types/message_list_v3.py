from __future__ import annotations
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
from .utils.base_model import BaseModel
from .message_v3 import MessageV3


class MessageListV3(BaseModel):
    """MessageListV3

    :param data: 메시지 목록입니다. 최근 메시지가 먼저 나옵니다.
    :type data: List[MessageV3]
    :param next_cursor: 다음 페이지를 조회할 때 `cursor`에 넣는 값입니다. 마지막 페이지면 `null`입니다.
    :type next_cursor: str
    """

    data: List[MessageV3] = Field(
        description="메시지 목록입니다. 최근 메시지가 먼저 나옵니다."
    )
    next_cursor: Optional[str] = Field(
        validation_alias="nextCursor",
        serialization_alias="nextCursor",
        description="다음 페이지를 조회할 때 `cursor`에 넣는 값입니다. 마지막 페이지면 `null`입니다.",
    )
