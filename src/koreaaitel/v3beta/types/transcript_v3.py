from __future__ import annotations
import typing
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
import datetime as dt
from .utils.base_model import BaseModel

TranscriptV3Status = typing.Union[
    typing.Literal["pending", "completed", "failed"], typing.Any
]


class TranscriptV3(BaseModel):
    """통화 전사의 상태입니다. 통화 내용은 들어 있지 않습니다.

    :param call_id: 전사한 통화의 ID입니다. 전사는 통화마다 하나입니다.
    :type call_id: str
    :param status: 전사 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 순서를 기다리거나 처리하는 중 - `completed`: 끝남 - `failed`: 여러 번 시도했지만 전사하지 못함
    :type status: TranscriptV3Status
    :param failure_code: 전사하지 못한 이유입니다. `status`가 `failed`가 아니면 `null`입니다. 새 값이 추가될 수 있습니다. - `transcription_failed`: 처리하다 실패했습니다. 다시 요청해 보고, `409 retry_limit_exceeded`를 받으면 지원팀에 문의하세요. - `no_audio`: 녹음 파일에 소리가 없습니다. 다시 요청해도 결과가 같습니다. - `no_recording`: 녹음이 없습니다. 다시 요청해도 결과가 같습니다. - `trial_ai_limit_reached`: 무료 AI 제공량을 모두 썼습니다. 유료 플랜으로 바꾼 뒤 다시 요청하세요.
    :type failure_code: str
    :param completed_at: 전사가 끝난 시각입니다. `status`가 `completed`가 아니면 `null`입니다.
    :type completed_at: dt.datetime
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="전사한 통화의 ID입니다. 전사는 통화마다 하나입니다.",
    )
    status: TranscriptV3Status = Field(
        description="전사 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 순서를 기다리거나 처리하는 중 - `completed`: 끝남 - `failed`: 여러 번 시도했지만 전사하지 못함"
    )
    failure_code: Optional[str] = Field(
        validation_alias="failureCode",
        serialization_alias="failureCode",
        description="전사하지 못한 이유입니다. `status`가 `failed`가 아니면 `null`입니다. 새 값이 추가될 수 있습니다. - `transcription_failed`: 처리하다 실패했습니다. 다시 요청해 보고, `409 retry_limit_exceeded`를 받으면 지원팀에 문의하세요. - `no_audio`: 녹음 파일에 소리가 없습니다. 다시 요청해도 결과가 같습니다. - `no_recording`: 녹음이 없습니다. 다시 요청해도 결과가 같습니다. - `trial_ai_limit_reached`: 무료 AI 제공량을 모두 썼습니다. 유료 플랜으로 바꾼 뒤 다시 요청하세요.",
    )
    completed_at: Optional[dt.datetime] = Field(
        validation_alias="completedAt",
        serialization_alias="completedAt",
        description="전사가 끝난 시각입니다. `status`가 `completed`가 아니면 `null`입니다.",
    )
