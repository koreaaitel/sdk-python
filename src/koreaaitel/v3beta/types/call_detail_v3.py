from __future__ import annotations
import typing
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
from .utils.base_model import BaseModel

CallDetailV3Status = typing.Union[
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
        "awaiting_caller",
        "expired",
    ],
    typing.Any,
]

CallDetailV3Direction = typing.Union[typing.Literal["inbound", "outbound"], typing.Any]

CallDetailV3AnsweredBy = typing.Union[
    typing.Literal["human", "machine", "unknown"], typing.Any
]


class CallDetailV3Recording(BaseModel):
    """CallDetailV3Recording

    :param enabled: 녹음하도록 설정된 통화였는지입니다. 기록이 없으면 null 입니다.
    :type enabled: bool
    :param path: 녹음 파일 경로입니다. 전체 주소가 아니므로 API 주소 뒤에 붙이고, 같은 인증 정보로 받으세요. 받은 값을 그대로 쓰세요. 파일이 없으면 null 입니다.
    :type path: str
    """

    enabled: Optional[bool] = Field(
        description="녹음하도록 설정된 통화였는지입니다. 기록이 없으면 null 입니다."
    )
    path: Optional[str] = Field(
        description="녹음 파일 경로입니다. 전체 주소가 아니므로 API 주소 뒤에 붙이고, 같은 인증 정보로 받으세요. 받은 값을 그대로 쓰세요. 파일이 없으면 null 입니다."
    )


CallDetailV3HangupSource = typing.Union[
    typing.Literal["carrier", "callee", "caller", "app", "system"], typing.Any
]


class CallDetailV3Hangup(BaseModel):
    """종료 정보입니다. 진행 중이거나 기록이 없으면 null 입니다.

    :param cause: 종료 사유입니다. 새 값이 추가될 수 있습니다. 값마다의 뜻은 통화 실패 사유 문서(https://koreaaitel.com/docs/call-failure-causes)를 보세요.
    :type cause: str
    :param source: 통화를 끝낸 쪽입니다. `carrier`(통신망), `callee`(받는 쪽), `caller`(거는 쪽), `app`(통화 처리 오류, 고객 웹훅 오류 포함), `system`(시스템이 정리함). 알 수 없으면 null 입니다.
    :type source: CallDetailV3HangupSource
    :param q850code: 통신망이 준 Q.850 종료 코드입니다.
    :type q850code: int
    :param sip_code: 통신망이 준 SIP 응답 코드입니다.
    :type sip_code: int
    """

    cause: Optional[str] = Field(
        description="종료 사유입니다. 새 값이 추가될 수 있습니다. 값마다의 뜻은 통화 실패 사유 문서(https://koreaaitel.com/docs/call-failure-causes)를 보세요."
    )
    source: Optional[CallDetailV3HangupSource] = Field(
        description="통화를 끝낸 쪽입니다. `carrier`(통신망), `callee`(받는 쪽), `caller`(거는 쪽), `app`(통화 처리 오류, 고객 웹훅 오류 포함), `system`(시스템이 정리함). 알 수 없으면 null 입니다."
    )
    q850code: Optional[int] = Field(
        validation_alias="q850Code",
        serialization_alias="q850Code",
        description="통신망이 준 Q.850 종료 코드입니다.",
    )
    sip_code: Optional[int] = Field(
        validation_alias="sipCode",
        serialization_alias="sipCode",
        description="통신망이 준 SIP 응답 코드입니다.",
    )


CallDetailV3TransferStatus = typing.Union[
    typing.Literal["completed", "failed", "no_answer", "busy", "canceled"], typing.Any
]


class CallDetailV3Transfer(BaseModel):
    """대표 전환 결과입니다. 전환이 없었거나 끝나지 않았으면 null 입니다.

    :param to: 전환 대상입니다. 전화번호면 E.164 형식이고 `sip:` 주소일 수 있습니다.
    :type to: str
    :param status: 전환 결과입니다. `completed`(연결됨), `failed`(연결하지 못함), `no_answer`(받지 않음), `busy`(통화 중), `canceled`(연결 전에 취소). 새 값이 추가될 수 있습니다.
    :type status: CallDetailV3TransferStatus
    :param duration_seconds: 대상이 받은 뒤의 시간(초)입니다. 과금 시간이 아닙니다.
    :type duration_seconds: int
    :param q850code: 전환한 통화의 Q.850 종료 코드입니다.
    :type q850code: int
    :param sip_code: 전환한 통화의 SIP 응답 코드입니다.
    :type sip_code: int
    :param reason_text: 통신망 원본 설명입니다. 분기 조건으로 쓰지 마세요.
    :type reason_text: str
    """

    to: Optional[str] = Field(
        description="전환 대상입니다. 전화번호면 E.164 형식이고 `sip:` 주소일 수 있습니다."
    )
    status: CallDetailV3TransferStatus = Field(
        description="전환 결과입니다. `completed`(연결됨), `failed`(연결하지 못함), `no_answer`(받지 않음), `busy`(통화 중), `canceled`(연결 전에 취소). 새 값이 추가될 수 있습니다."
    )
    duration_seconds: Optional[int] = Field(
        validation_alias="durationSeconds",
        serialization_alias="durationSeconds",
        description="대상이 받은 뒤의 시간(초)입니다. 과금 시간이 아닙니다.",
    )
    q850code: Optional[int] = Field(
        validation_alias="q850Code",
        serialization_alias="q850Code",
        description="전환한 통화의 Q.850 종료 코드입니다.",
    )
    sip_code: Optional[int] = Field(
        validation_alias="sipCode",
        serialization_alias="sipCode",
        description="전환한 통화의 SIP 응답 코드입니다.",
    )
    reason_text: Optional[str] = Field(
        validation_alias="reasonText",
        serialization_alias="reasonText",
        description="통신망 원본 설명입니다. 분기 조건으로 쓰지 마세요.",
    )


class CallDetailV3CallerAccess(BaseModel):
    """`status` 가 `awaiting_caller` 일 때만 값이 있습니다.

    :param phone_number: 걸어 올 접속번호입니다. E.164 형식입니다.
    :type phone_number: str
    :param dial_uri: 바로 걸기 링크(`tel:`)입니다.
    :type dial_uri: str
    :param expires_at: 이 시각까지 걸어 와야 합니다.
    :type expires_at: str
    """

    phone_number: str = Field(
        validation_alias="phoneNumber",
        serialization_alias="phoneNumber",
        description="걸어 올 접속번호입니다. E.164 형식입니다.",
    )
    dial_uri: str = Field(
        validation_alias="dialUri",
        serialization_alias="dialUri",
        description="바로 걸기 링크(`tel:`)입니다.",
    )
    expires_at: str = Field(
        validation_alias="expiresAt",
        serialization_alias="expiresAt",
        description="이 시각까지 걸어 와야 합니다.",
    )


class CallDetailV3TransfersItem(BaseModel):
    """CallDetailV3TransfersItem

    :param sequence: 몇 번째 전환인지입니다. 1부터 셉니다.
    :type sequence: int
    :param to: 전환 대상입니다. 전화번호면 E.164 형식이고 `sip:` 주소일 수 있습니다.
    :type to: str
    :param mode: 전환 방식입니다. `blind`(바로 넘김), `warm`(먼저 안내하고 연결), `refer`·`refer_attended`(SIP REFER). 새 값이 추가될 수 있습니다.
    :type mode: str
    :param destination_type: 전환 대상의 종류입니다. `pstn`(전화번호) 또는 `sip`(SIP 주소)입니다. 2026-07-10 이전 전환은 null 입니다. 새 값이 추가될 수 있습니다.
    :type destination_type: str
    :param status: 전환 상태입니다. `interrupted` 는 통화가 끝나 시스템이 전환을 정리한 것입니다. 대상이 거절하면 `failed` 입니다. 새 값이 추가될 수 있습니다.
    :type status: str
    :param started_at: 전환을 시작한 시각입니다.
    :type started_at: str
    :param answered_at: 전환 대상이 전화를 받은 시각입니다.
    :type answered_at: str
    :param connected_at: 전환 대상과 상대가 연결된 시각입니다.
    :type connected_at: str
    :param ended_at: 전환한 통화가 끝난 시각입니다.
    :type ended_at: str
    :param duration_seconds: 대상이 받은 뒤의 시간(초)입니다. 과금 시간이 아닙니다.
    :type duration_seconds: int
    :param timeout_seconds: 대상이 받기를 기다린 최대 시간(초)입니다.
    :type timeout_seconds: int
    :param billable: 과금하는 전환인지입니다.
    :type billable: bool
    :param billable_duration_seconds: 과금하는 시간(초)입니다.
    :type billable_duration_seconds: int
    :param q850code: 전환한 통화의 Q.850 종료 코드입니다.
    :type q850code: int
    :param sip_code: 전환한 통화의 SIP 응답 코드입니다.
    :type sip_code: int
    :param reason_text: 통신망 원본 설명입니다. 분기 조건으로 쓰지 마세요.
    :type reason_text: str
    """

    sequence: int = Field(description="몇 번째 전환인지입니다. 1부터 셉니다.")
    to: Optional[str] = Field(
        description="전환 대상입니다. 전화번호면 E.164 형식이고 `sip:` 주소일 수 있습니다."
    )
    mode: Optional[str] = Field(
        description="전환 방식입니다. `blind`(바로 넘김), `warm`(먼저 안내하고 연결), `refer`·`refer_attended`(SIP REFER). 새 값이 추가될 수 있습니다."
    )
    destination_type: Optional[str] = Field(
        validation_alias="destinationType",
        serialization_alias="destinationType",
        description="전환 대상의 종류입니다. `pstn`(전화번호) 또는 `sip`(SIP 주소)입니다. 2026-07-10 이전 전환은 null 입니다. 새 값이 추가될 수 있습니다.",
    )
    status: Optional[str] = Field(
        description="전환 상태입니다. `interrupted` 는 통화가 끝나 시스템이 전환을 정리한 것입니다. 대상이 거절하면 `failed` 입니다. 새 값이 추가될 수 있습니다."
    )
    started_at: Optional[str] = Field(
        validation_alias="startedAt",
        serialization_alias="startedAt",
        description="전환을 시작한 시각입니다.",
    )
    answered_at: Optional[str] = Field(
        validation_alias="answeredAt",
        serialization_alias="answeredAt",
        description="전환 대상이 전화를 받은 시각입니다.",
    )
    connected_at: Optional[str] = Field(
        validation_alias="connectedAt",
        serialization_alias="connectedAt",
        description="전환 대상과 상대가 연결된 시각입니다.",
    )
    ended_at: Optional[str] = Field(
        validation_alias="endedAt",
        serialization_alias="endedAt",
        description="전환한 통화가 끝난 시각입니다.",
    )
    duration_seconds: Optional[int] = Field(
        validation_alias="durationSeconds",
        serialization_alias="durationSeconds",
        description="대상이 받은 뒤의 시간(초)입니다. 과금 시간이 아닙니다.",
    )
    timeout_seconds: Optional[int] = Field(
        validation_alias="timeoutSeconds",
        serialization_alias="timeoutSeconds",
        description="대상이 받기를 기다린 최대 시간(초)입니다.",
    )
    billable: bool = Field(description="과금하는 전환인지입니다.")
    billable_duration_seconds: Optional[int] = Field(
        validation_alias="billableDurationSeconds",
        serialization_alias="billableDurationSeconds",
        description="과금하는 시간(초)입니다.",
    )
    q850code: Optional[int] = Field(
        validation_alias="q850Code",
        serialization_alias="q850Code",
        description="전환한 통화의 Q.850 종료 코드입니다.",
    )
    sip_code: Optional[int] = Field(
        validation_alias="sipCode",
        serialization_alias="sipCode",
        description="전환한 통화의 SIP 응답 코드입니다.",
    )
    reason_text: Optional[str] = Field(
        validation_alias="reasonText",
        serialization_alias="reasonText",
        description="통신망 원본 설명입니다. 분기 조건으로 쓰지 마세요.",
    )


class CallDetailV3(BaseModel):
    """CallDetailV3

    :param call_id: 통화 ID입니다.
    :type call_id: str
    :param status: 통화가 어떻게 끝났는지를 크게 나눈 값입니다. 왜 끝났는지는 `hangup.cause` 로 보세요. 새 값이 추가될 수 있습니다. 진행 중: `queued`(발신 대기), `ringing`(연결 전 진행), `in_progress`(통화 중). 종료: `completed`(받은 통화가 끝남. 받은 뒤 웹훅 오류 등으로 끝난 통화 포함), `no_answer`(받지 않음), `busy`(통화 중이거나 동시통화 한도 초과), `rejected`(거절), `canceled`(받기 전에 건 쪽이 끊음), `failed`(연결하지 못함). `awaiting_caller`(고객이 걸어 오기를 기다림)와 `expired`(기한까지 걸어 오지 않음)는 통화 하나를 조회할 때만 나옵니다.
    :type status: CallDetailV3Status
    :param direction: 통화 방향입니다. `inbound`(받은 통화), `outbound`(건 통화).
    :type direction: CallDetailV3Direction
    :param from_: 발신번호입니다. E.164 형식입니다. 바꿀 수 없는 값은 받은 그대로 줍니다(`sip:` 주소, 번호를 숨긴 `anonymous`, 짧은 번호 등).
    :type from_: str
    :param to: 수신번호입니다. E.164 형식입니다. 바꿀 수 없는 값은 받은 그대로 줍니다(`sip:` 주소, 번호를 숨긴 `anonymous`, 짧은 번호 등).
    :type to: str
    :param presented_from: 공용 010으로 건 발신에서 실제로 표시된 번호입니다. E.164 형식입니다.
    :type presented_from: str
    :param forwarded_from: 착신전환이나 대표번호로 들어온 통화에서 발신자가 원래 건 번호입니다. E.164 형식입니다.
    :type forwarded_from: str
    :param caller_id_restricted: 발신번호 표시제한 여부입니다. 발신 통화와 2026-09-29 이전 수신 통화는 null 입니다.
    :type caller_id_restricted: bool
    :param started_at: 통화 기록이 만들어진 시각입니다. 벨이 울린 시각이 아닙니다.
    :type started_at: str
    :param answered_at: 전화를 받은 시각입니다. `status` 가 `completed` 면 이 값이 null 이어도 받은 통화입니다.
    :type answered_at: str
    :param ended_at: 통화가 끝난 시각입니다.
    :type ended_at: str
    :param duration_seconds: 통화 시간(초)입니다.
    :type duration_seconds: int
    :param answered_by: 자동응답 감지 결과입니다. 새 값이 추가될 수 있습니다.
    :type answered_by: CallDetailV3AnsweredBy
    :param parent_call_id: 다른 통화에서 이어진 통화면 원 통화의 ID입니다.
    :type parent_call_id: str
    :param batch_id: 통화 배치로 건 통화면 배치 ID입니다.
    :type batch_id: str
    :param recording: recording
    :type recording: CallDetailV3Recording
    :param hangup: 종료 정보입니다. 진행 중이거나 기록이 없으면 null 입니다.
    :type hangup: CallDetailV3Hangup
    :param transfer: 대표 전환 결과입니다. 전환이 없었거나 끝나지 않았으면 null 입니다.
    :type transfer: CallDetailV3Transfer
    :param caller_access: `status` 가 `awaiting_caller` 일 때만 값이 있습니다.
    :type caller_access: CallDetailV3CallerAccess
    :param failure_code: 「내 번호」 발신이 시작되지 못하고 `failed` 로 끝난 이유입니다. 통화 걸기 API의 오류 `code` 를 소문자로 바꾼 값입니다. 발신이 시작된 통화는 null 입니다.
    :type failure_code: str
    :param transfers: 전환 시도 전체입니다. 순서대로이며 전환이 없었으면 빈 배열입니다.
    :type transfers: List[CallDetailV3TransfersItem]
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="통화 ID입니다.",
    )
    status: CallDetailV3Status = Field(
        description="통화가 어떻게 끝났는지를 크게 나눈 값입니다. 왜 끝났는지는 `hangup.cause` 로 보세요. 새 값이 추가될 수 있습니다. 진행 중: `queued`(발신 대기), `ringing`(연결 전 진행), `in_progress`(통화 중). 종료: `completed`(받은 통화가 끝남. 받은 뒤 웹훅 오류 등으로 끝난 통화 포함), `no_answer`(받지 않음), `busy`(통화 중이거나 동시통화 한도 초과), `rejected`(거절), `canceled`(받기 전에 건 쪽이 끊음), `failed`(연결하지 못함). `awaiting_caller`(고객이 걸어 오기를 기다림)와 `expired`(기한까지 걸어 오지 않음)는 통화 하나를 조회할 때만 나옵니다."
    )
    direction: CallDetailV3Direction = Field(
        description="통화 방향입니다. `inbound`(받은 통화), `outbound`(건 통화)."
    )
    from_: str = Field(
        validation_alias="from",
        serialization_alias="from",
        description="발신번호입니다. E.164 형식입니다. 바꿀 수 없는 값은 받은 그대로 줍니다(`sip:` 주소, 번호를 숨긴 `anonymous`, 짧은 번호 등).",
    )
    to: str = Field(
        description="수신번호입니다. E.164 형식입니다. 바꿀 수 없는 값은 받은 그대로 줍니다(`sip:` 주소, 번호를 숨긴 `anonymous`, 짧은 번호 등)."
    )
    presented_from: Optional[str] = Field(
        validation_alias="presentedFrom",
        serialization_alias="presentedFrom",
        description="공용 010으로 건 발신에서 실제로 표시된 번호입니다. E.164 형식입니다.",
    )
    forwarded_from: Optional[str] = Field(
        validation_alias="forwardedFrom",
        serialization_alias="forwardedFrom",
        description="착신전환이나 대표번호로 들어온 통화에서 발신자가 원래 건 번호입니다. E.164 형식입니다.",
    )
    caller_id_restricted: Optional[bool] = Field(
        validation_alias="callerIdRestricted",
        serialization_alias="callerIdRestricted",
        description="발신번호 표시제한 여부입니다. 발신 통화와 2026-09-29 이전 수신 통화는 null 입니다.",
    )
    started_at: str = Field(
        validation_alias="startedAt",
        serialization_alias="startedAt",
        description="통화 기록이 만들어진 시각입니다. 벨이 울린 시각이 아닙니다.",
    )
    answered_at: Optional[str] = Field(
        validation_alias="answeredAt",
        serialization_alias="answeredAt",
        description="전화를 받은 시각입니다. `status` 가 `completed` 면 이 값이 null 이어도 받은 통화입니다.",
    )
    ended_at: Optional[str] = Field(
        validation_alias="endedAt",
        serialization_alias="endedAt",
        description="통화가 끝난 시각입니다.",
    )
    duration_seconds: Optional[int] = Field(
        validation_alias="durationSeconds",
        serialization_alias="durationSeconds",
        description="통화 시간(초)입니다.",
    )
    answered_by: Optional[CallDetailV3AnsweredBy] = Field(
        validation_alias="answeredBy",
        serialization_alias="answeredBy",
        description="자동응답 감지 결과입니다. 새 값이 추가될 수 있습니다.",
    )
    parent_call_id: Optional[str] = Field(
        validation_alias="parentCallId",
        serialization_alias="parentCallId",
        description="다른 통화에서 이어진 통화면 원 통화의 ID입니다.",
    )
    batch_id: Optional[str] = Field(
        validation_alias="batchId",
        serialization_alias="batchId",
        description="통화 배치로 건 통화면 배치 ID입니다.",
    )
    recording: CallDetailV3Recording
    hangup: Optional[CallDetailV3Hangup] = Field(
        description="종료 정보입니다. 진행 중이거나 기록이 없으면 null 입니다."
    )
    transfer: Optional[CallDetailV3Transfer] = Field(
        description="대표 전환 결과입니다. 전환이 없었거나 끝나지 않았으면 null 입니다."
    )
    caller_access: Optional[CallDetailV3CallerAccess] = Field(
        validation_alias="callerAccess",
        serialization_alias="callerAccess",
        description="`status` 가 `awaiting_caller` 일 때만 값이 있습니다.",
    )
    failure_code: Optional[str] = Field(
        validation_alias="failureCode",
        serialization_alias="failureCode",
        description="「내 번호」 발신이 시작되지 못하고 `failed` 로 끝난 이유입니다. 통화 걸기 API의 오류 `code` 를 소문자로 바꾼 값입니다. 발신이 시작된 통화는 null 입니다.",
    )
    transfers: List[CallDetailV3TransfersItem] = Field(
        description="전환 시도 전체입니다. 순서대로이며 전환이 없었으면 빈 배열입니다."
    )
