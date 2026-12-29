from __future__ import annotations
import typing
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
from .utils.base_model import BaseModel

TranscriptDetailV3Status = typing.Union[
    typing.Literal["pending", "completed", "failed"], typing.Any
]


class TranscriptDetailV3SegmentsItem(BaseModel):
    """TranscriptDetailV3SegmentsItem

    :param speaker: 말한 사람을 구분하는 값입니다. `speaker_0`, `speaker_1` 처럼 늘어납니다. 2026년 8월 이전 전사는 `agent`, `customer` 입니다. 고객과 상담원 중 누구인지는 보장하지 않습니다.
    :type speaker: str
    :param start_seconds: 녹음이 시작된 뒤 말을 시작한 시점(초)입니다.
    :type start_seconds: float
    :param end_seconds: 녹음이 시작된 뒤 말을 끝낸 시점(초)입니다.
    :type end_seconds: float
    :param text: 말한 내용입니다.
    :type text: str
    """

    speaker: str = Field(
        description="말한 사람을 구분하는 값입니다. `speaker_0`, `speaker_1` 처럼 늘어납니다. 2026년 8월 이전 전사는 `agent`, `customer` 입니다. 고객과 상담원 중 누구인지는 보장하지 않습니다."
    )
    start_seconds: float = Field(
        validation_alias="startSeconds",
        serialization_alias="startSeconds",
        description="녹음이 시작된 뒤 말을 시작한 시점(초)입니다.",
    )
    end_seconds: float = Field(
        validation_alias="endSeconds",
        serialization_alias="endSeconds",
        description="녹음이 시작된 뒤 말을 끝낸 시점(초)입니다.",
    )
    text: str = Field(description="말한 내용입니다.")


class TranscriptDetailV3(BaseModel):
    """TranscriptDetailV3

    :param call_id: 통화 ID입니다. 전사는 통화마다 하나이고 이 값으로 구분합니다.
    :type call_id: str
    :param status: `pending`(순서를 기다리거나 처리 중), `completed`(끝남), `failed`(시스템이 여러 번 다시 시도한 뒤에 포기함). 새 값이 추가될 수 있습니다.
    :type status: TranscriptDetailV3Status
    :param failure_code: `failed` 일 때 실패한 이유입니다. 새 값이 추가될 수 있습니다. `transcription_failed`(전사하지 못함)는 지원팀에 문의하세요. `no_audio`(소리 데이터가 비어 있음)와 `no_recording`(녹음이 없음)은 다시 요청해도 결과가 같습니다.
    :type failure_code: str
    :param completed_at: 전사가 끝난 시각입니다. `completed` 일 때만 값이 있습니다.
    :type completed_at: str
    :param segments: 전사 내용입니다. 말한 순서대로입니다. `completed` 가 아니면 `null` 이고, 말소리가 없는 통화는 빈 배열입니다.
    :type segments: List[TranscriptDetailV3SegmentsItem]
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="통화 ID입니다. 전사는 통화마다 하나이고 이 값으로 구분합니다.",
    )
    status: TranscriptDetailV3Status = Field(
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
    segments: Optional[List[TranscriptDetailV3SegmentsItem]] = Field(
        description="전사 내용입니다. 말한 순서대로입니다. `completed` 가 아니면 `null` 이고, 말소리가 없는 통화는 빈 배열입니다."
    )
