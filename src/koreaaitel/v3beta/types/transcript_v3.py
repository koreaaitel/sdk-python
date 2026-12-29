from __future__ import annotations
import typing
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
from .utils.base_model import BaseModel

TranscriptV3Status = typing.Union[
    typing.Literal["pending", "completed", "failed"], typing.Any
]


class TranscriptV3(BaseModel):
    """통화 전사의 상태입니다. 전사 내용은 들어 있지 않습니다.

    :param call_id: 통화 ID입니다. 전사는 통화마다 하나이고 이 값으로 구분합니다.
    :type call_id: str
    :param status: `pending`(순서를 기다리거나 처리 중), `completed`(끝남), `failed`(시스템이 여러 번 다시 시도한 뒤에 포기함). 새 값이 추가될 수 있습니다.
    :type status: TranscriptV3Status
    :param failure_code: `failed` 일 때 실패한 이유입니다. 새 값이 추가될 수 있습니다. `transcription_failed`(전사하지 못함)는 지원팀에 문의하세요. `no_audio`(소리 데이터가 비어 있음)와 `no_recording`(녹음이 없음)은 다시 요청해도 결과가 같습니다.
    :type failure_code: str
    :param completed_at: 전사가 끝난 시각입니다. `completed` 일 때만 값이 있습니다.
    :type completed_at: str
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="통화 ID입니다. 전사는 통화마다 하나이고 이 값으로 구분합니다.",
    )
    status: TranscriptV3Status = Field(
        description="`pending`(순서를 기다리거나 처리 중), `completed`(끝남), `failed`(시스템이 여러 번 다시 시도한 뒤에 포기함). 새 값이 추가될 수 있습니다."
    )
    failure_code: Optional[str] = Field(
        validation_alias="failureCode",
        serialization_alias="failureCode",
        description="`failed` 일 때 실패한 이유입니다. 새 값이 추가될 수 있습니다. `transcription_failed`(전사하지 못함)는 지원팀에 문의하세요. `no_audio`(소리 데이터가 비어 있음)와 `no_recording`(녹음이 없음)은 다시 요청해도 결과가 같습니다.",
    )
    completed_at: Optional[str] = Field(
        validation_alias="completedAt",
        serialization_alias="completedAt",
        description="전사가 끝난 시각입니다. `completed` 일 때만 값이 있습니다.",
    )
