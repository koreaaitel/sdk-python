from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal, Optional, Union

from .._models import BaseModel

FaxDirection = Literal["inbound", "outbound"]
FaxStatus = Union[Literal["receiving", "received", "queued", "sending", "sent", "failed"], str]
"""받은 팩스는 receiving·received·failed, 보낸 팩스는 queued·sending·sent·failed. 서버가 값을 늘릴 수 있어 열려 있다."""


class FaxDocument(BaseModel):
    """팩스로 보내려고 올린 문서. 90일 동안 여러 곳에 보낼 수 있습니다."""

    document_id: str
    file_name: str
    pages: int
    created_at: datetime


class Fax(BaseModel):
    """주고받은 팩스 하나.

    Attributes:
        pages: 실제로 주고받은 장수. 보낸 팩스는 이 장수만큼 요금이 붙습니다.
        partial: 도중에 끊겨 앞의 ``pages`` 장만 전달됐으면 True.
        failure_reason: 실패한 이유. 성공했으면 None.
    """

    fax_id: str
    call_id: str
    direction: Union[FaxDirection, str]
    document_id: Optional[str] = None
    from_: Optional[str] = None
    to: str
    status: FaxStatus
    pages: int
    partial: bool
    remote_station_id: Optional[str] = None
    failure_reason: Optional[str] = None
    started_at: datetime
    completed_at: Optional[datetime] = None


class FaxPage(BaseModel):
    """팩스 목록 한 페이지. 더 있으면 ``next_cursor`` 를 다음 ``list(cursor=...)`` 에 넘깁니다."""

    data: list[Fax]
    next_cursor: Optional[str] = None


@dataclass
class FaxContent:
    """팩스 문서(PDF)."""

    data: bytes
    content_type: str
