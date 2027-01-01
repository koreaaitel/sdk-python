from __future__ import annotations
import typing
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
import datetime as dt
from .utils.base_model import BaseModel

TranscriptDetailV3Status = typing.Union[
    typing.Literal["pending", "completed", "failed"], typing.Any
]


class TranscriptDetailV3SegmentsItem(BaseModel):
    """TranscriptDetailV3SegmentsItem

    :param speaker: 말한 사람을 구분하는 값입니다. `speaker_0`, `speaker_1`처럼 번호가 붙습니다. 어느 쪽이 고객인지는 알 수 없습니다. 2026년 8월 이전 전사는 `agent`와 `customer`입니다. 이 값도 실제와 다를 수 있습니다.
    :type speaker: str
    :param start_seconds: 말을 시작한 시점입니다. 녹음이 시작된 뒤 몇 초인지입니다.
    :type start_seconds: float
    :param end_seconds: 말을 끝낸 시점입니다. 녹음이 시작된 뒤 몇 초인지입니다.
    :type end_seconds: float
    :param text: 말한 내용입니다.
    :type text: str
    """

    speaker: str = Field(
        description="말한 사람을 구분하는 값입니다. `speaker_0`, `speaker_1`처럼 번호가 붙습니다. 어느 쪽이 고객인지는 알 수 없습니다. 2026년 8월 이전 전사는 `agent`와 `customer`입니다. 이 값도 실제와 다를 수 있습니다."
    )
    start_seconds: float = Field(
        validation_alias="startSeconds",
        serialization_alias="startSeconds",
        description="말을 시작한 시점입니다. 녹음이 시작된 뒤 몇 초인지입니다.",
    )
    end_seconds: float = Field(
        validation_alias="endSeconds",
        serialization_alias="endSeconds",
        description="말을 끝낸 시점입니다. 녹음이 시작된 뒤 몇 초인지입니다.",
    )
    text: str = Field(description="말한 내용입니다.")


class TranscriptDetailV3(BaseModel):
    """TranscriptDetailV3

    :param call_id: 전사한 통화의 ID입니다. 전사는 통화마다 하나입니다.
    :type call_id: str
    :param status: 전사 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 순서를 기다리거나 처리하는 중 - `completed`: 끝남 - `failed`: 여러 번 시도했지만 전사하지 못함
    :type status: TranscriptDetailV3Status
    :param failure_code: 전사하지 못한 이유입니다. `status`가 `failed`가 아니면 `null`입니다. 새 값이 추가될 수 있습니다. - `transcription_failed`: 처리하다 실패했습니다. 다시 요청해 보고, `409 retry_limit_exceeded`를 받으면 지원팀에 문의하세요. - `no_audio`: 녹음 파일에 소리가 없습니다. 다시 요청해도 결과가 같습니다. - `no_recording`: 녹음이 없습니다. 다시 요청해도 결과가 같습니다. - `trial_ai_limit_reached`: 무료 AI 제공량을 모두 썼습니다. 유료 플랜으로 바꾼 뒤 다시 요청하세요.
    :type failure_code: str
    :param completed_at: 전사가 끝난 시각입니다. `status`가 `completed`가 아니면 `null`입니다.
    :type completed_at: dt.datetime
    :param segments: 말한 순서대로 나눈 통화 내용입니다. - `status`가 `completed`가 아니면 `null`입니다. - 말소리가 없는 통화는 빈 배열입니다.
    :type segments: List[TranscriptDetailV3SegmentsItem]
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="전사한 통화의 ID입니다. 전사는 통화마다 하나입니다.",
    )
    status: TranscriptDetailV3Status = Field(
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
    segments: Optional[List[TranscriptDetailV3SegmentsItem]] = Field(
        description="말한 순서대로 나눈 통화 내용입니다. - `status`가 `completed`가 아니면 `null`입니다. - 말소리가 없는 통화는 빈 배열입니다."
    )
