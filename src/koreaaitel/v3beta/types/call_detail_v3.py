from __future__ import annotations
import typing
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
from typing import Dict
import datetime as dt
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

CallDetailV3RecordingStatus = typing.Union[
    typing.Literal["pending", "completed"], typing.Any
]


class CallDetailV3Recording(BaseModel):
    """녹음 정보입니다. 파일은 `GET /v3/recordings/{callId}/content`로 받습니다.

    :param enabled: 녹음하도록 설정한 통화인지입니다. 설정 기록이 없는 옛 통화와 아직 시작하지 않은 통화는 `null`입니다. `true`여도 받지 않은 통화처럼 녹음이 없을 수 있습니다. 받을 수 있는지는 `status`로 확인하세요.
    :type enabled: bool
    :param status: 녹음 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 통화 중이거나 파일을 저장하는 중 - `completed`: 받을 수 있음 - `null`: 녹음이 없음. 보관 기간이 지나 지워진 녹음도 포함합니다. 통화 목록의 값은 어림값입니다. 정확한 상태는 녹음 조회로 확인하세요. - 끝난 지 15분이 안 된 통화는 녹음이 없어도 `pending`일 수 있습니다. - 드물게 녹음하고 있는 통화가 `null`일 수 있습니다. 파일을 저장하면 `completed`가 됩니다.
    :type status: CallDetailV3RecordingStatus
    """

    enabled: Optional[bool] = Field(
        description="녹음하도록 설정한 통화인지입니다. 설정 기록이 없는 옛 통화와 아직 시작하지 않은 통화는 `null`입니다. `true`여도 받지 않은 통화처럼 녹음이 없을 수 있습니다. 받을 수 있는지는 `status`로 확인하세요."
    )
    status: Optional[CallDetailV3RecordingStatus] = Field(
        description="녹음 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 통화 중이거나 파일을 저장하는 중 - `completed`: 받을 수 있음 - `null`: 녹음이 없음. 보관 기간이 지나 지워진 녹음도 포함합니다. 통화 목록의 값은 어림값입니다. 정확한 상태는 녹음 조회로 확인하세요. - 끝난 지 15분이 안 된 통화는 녹음이 없어도 `pending`일 수 있습니다. - 드물게 녹음하고 있는 통화가 `null`일 수 있습니다. 파일을 저장하면 `completed`가 됩니다."
    )


CallDetailV3HangupSource = typing.Union[
    typing.Literal["carrier", "callee", "caller", "app", "system"], typing.Any
]


class CallDetailV3Hangup(BaseModel):
    """통화가 어떻게 끝났는지입니다. 진행 중이거나 기록이 없으면 `null`입니다.

    :param cause: 통화가 끝난 이유입니다. 기록이 없으면 `null`입니다. 새 값이 추가될 수 있습니다. 값마다의 뜻은 [통화 실패 사유](https://koreaaitel.com/docs/call-failure-causes)에 있습니다.
    :type cause: str
    :param source: 통화를 끝낸 쪽입니다. 새 값이 추가될 수 있습니다. - `caller`: 건 쪽 - `callee`: 받는 쪽 - `carrier`: 통신망 - `app`: 통화를 처리하다 난 오류. 고객 웹훅의 오류도 포함합니다. - `system`: 비정상으로 남은 통화를 시스템이 정리함 - `null`: 알 수 없음
    :type source: CallDetailV3HangupSource
    :param q850code: 통신망이 알려 준 통화 종료 코드(Q.850)입니다. 기록이 없으면 `null`입니다.
    :type q850code: int
    :param sip_code: 통신망이 알려 준 SIP 응답 코드입니다. 기록이 없으면 `null`입니다.
    :type sip_code: int
    """

    cause: Optional[str] = Field(
        description="통화가 끝난 이유입니다. 기록이 없으면 `null`입니다. 새 값이 추가될 수 있습니다. 값마다의 뜻은 [통화 실패 사유](https://koreaaitel.com/docs/call-failure-causes)에 있습니다."
    )
    source: Optional[CallDetailV3HangupSource] = Field(
        description="통화를 끝낸 쪽입니다. 새 값이 추가될 수 있습니다. - `caller`: 건 쪽 - `callee`: 받는 쪽 - `carrier`: 통신망 - `app`: 통화를 처리하다 난 오류. 고객 웹훅의 오류도 포함합니다. - `system`: 비정상으로 남은 통화를 시스템이 정리함 - `null`: 알 수 없음"
    )
    q850code: Optional[int] = Field(
        validation_alias="q850Code",
        serialization_alias="q850Code",
        description="통신망이 알려 준 통화 종료 코드(Q.850)입니다. 기록이 없으면 `null`입니다.",
    )
    sip_code: Optional[int] = Field(
        validation_alias="sipCode",
        serialization_alias="sipCode",
        description="통신망이 알려 준 SIP 응답 코드입니다. 기록이 없으면 `null`입니다.",
    )


CallDetailV3TransferStatus = typing.Union[
    typing.Literal["completed", "failed", "no_answer", "busy", "canceled"], typing.Any
]


class CallDetailV3Transfer(BaseModel):
    """통화를 다른 곳으로 전환한 결과입니다. 전환하지 않았거나 전환이 아직 끝나지 않았으면 `null`입니다. 여러 번 전환했으면 성공한 전환을 주고, 모두 실패했으면 마지막 전환을 줍니다. 전체 기록은 통화 조회의 `transfers`에 있습니다.

    :param to: 전환한 상대입니다. 전화번호(E.164 형식)나 SIP 주소입니다. 기록이 없으면 `null`입니다.
    :type to: str
    :param status: 전환 결과입니다. 새 값이 추가될 수 있습니다. - `completed`: 연결됨 - `failed`: 연결하지 못함 - `no_answer`: 받지 않음 - `busy`: 상대가 통화 중 - `canceled`: 연결되기 전에 취소됨
    :type status: CallDetailV3TransferStatus
    :param duration_seconds: 상대가 받은 뒤 전환이 끝날 때까지의 시간(초)입니다. 연결되지 않았으면 `null`입니다. 요금을 계산하는 시간과 다를 수 있습니다.
    :type duration_seconds: int
    :param q850code: 통신망이 알려 준 통화 종료 코드(Q.850)입니다. 기록이 없으면 `null`입니다.
    :type q850code: int
    :param sip_code: SIP 응답 코드입니다. 기록이 없으면 `null`입니다.
    :type sip_code: int
    :param reason_text: 통신망이 보낸 설명 원문입니다. 형식이 정해져 있지 않으니 코드에서 비교하지 마세요. 없으면 `null`입니다.
    :type reason_text: str
    """

    to: Optional[str] = Field(
        description="전환한 상대입니다. 전화번호(E.164 형식)나 SIP 주소입니다. 기록이 없으면 `null`입니다."
    )
    status: CallDetailV3TransferStatus = Field(
        description="전환 결과입니다. 새 값이 추가될 수 있습니다. - `completed`: 연결됨 - `failed`: 연결하지 못함 - `no_answer`: 받지 않음 - `busy`: 상대가 통화 중 - `canceled`: 연결되기 전에 취소됨"
    )
    duration_seconds: Optional[int] = Field(
        validation_alias="durationSeconds",
        serialization_alias="durationSeconds",
        description="상대가 받은 뒤 전환이 끝날 때까지의 시간(초)입니다. 연결되지 않았으면 `null`입니다. 요금을 계산하는 시간과 다를 수 있습니다.",
    )
    q850code: Optional[int] = Field(
        validation_alias="q850Code",
        serialization_alias="q850Code",
        description="통신망이 알려 준 통화 종료 코드(Q.850)입니다. 기록이 없으면 `null`입니다.",
    )
    sip_code: Optional[int] = Field(
        validation_alias="sipCode",
        serialization_alias="sipCode",
        description="SIP 응답 코드입니다. 기록이 없으면 `null`입니다.",
    )
    reason_text: Optional[str] = Field(
        validation_alias="reasonText",
        serialization_alias="reasonText",
        description="통신망이 보낸 설명 원문입니다. 형식이 정해져 있지 않으니 코드에서 비교하지 마세요. 없으면 `null`입니다.",
    )


class CallDetailV3CallerAccess(BaseModel):
    """발신자가 먼저 걸어야 하는 통화의 접속 정보입니다. `status`가 `awaiting_caller`일 때만 값이 있고, 아니면 `null`입니다. `from` 번호의 휴대전화로 접속번호에 전화하면 `to`로 연결합니다.

    :param phone_number: 발신자가 걸어야 하는 접속번호입니다. E.164 형식입니다.
    :type phone_number: str
    :param dial_uri: 누르면 접속번호로 바로 전화하는 링크입니다. 예: `tel:+827012340001`
    :type dial_uri: str
    :param expires_at: 이 시각까지 걸어야 합니다. 지나면 `status`가 `expired`로 바뀝니다.
    :type expires_at: dt.datetime
    """

    phone_number: str = Field(
        validation_alias="phoneNumber",
        serialization_alias="phoneNumber",
        description="발신자가 걸어야 하는 접속번호입니다. E.164 형식입니다.",
    )
    dial_uri: str = Field(
        validation_alias="dialUri",
        serialization_alias="dialUri",
        description="누르면 접속번호로 바로 전화하는 링크입니다. 예: `tel:+827012340001`",
    )
    expires_at: dt.datetime = Field(
        validation_alias="expiresAt",
        serialization_alias="expiresAt",
        description="이 시각까지 걸어야 합니다. 지나면 `status`가 `expired`로 바뀝니다.",
    )


class CallDetailV3TransfersItem(BaseModel):
    """CallDetailV3TransfersItem

    :param sequence: 몇 번째 전환인지입니다. 1부터 셉니다.
    :type sequence: int
    :param to: 전환한 상대입니다. 전화번호(E.164 형식)나 SIP 주소입니다. 기록이 없으면 `null`입니다.
    :type to: str
    :param mode: 전환 방식입니다. 기록이 없으면 `null`입니다. 새 값이 추가될 수 있습니다. - `blind`: 바로 연결 - `warm`: 상대에게 먼저 안내한 뒤 연결 - `refer`: SIP REFER로 바로 넘김 - `refer_attended`: SIP REFER로, 상대와 먼저 통화한 뒤 넘김
    :type mode: str
    :param destination_type: 전환한 상대의 종류입니다. 2026-07-10 이전 전환은 `null`입니다. 새 값이 추가될 수 있습니다. - `pstn`: 전화번호 - `sip`: SIP 주소
    :type destination_type: str
    :param status: 전환 상태입니다. 기록이 없으면 `null`입니다. 새 값이 추가될 수 있습니다. **진행 중** - `initiated`: 전환을 시작함 - `ringing`: 연결하는 중 - `connected`: 상대와 통화 중 **끝남** - `completed`: 연결된 뒤 끝남 - `failed`: 연결하지 못함. 상대가 거절한 경우도 포함합니다. - `no_answer`: 받지 않음 - `busy`: 상대가 통화 중 - `canceled`: 연결되기 전에 취소됨 - `interrupted`: 통화가 끝나 시스템이 전환을 정리함
    :type status: str
    :param started_at: 전환을 시작한 시각입니다. 기록이 없으면 `null`입니다.
    :type started_at: dt.datetime
    :param answered_at: 상대가 전화를 받은 시각입니다. 받지 않았으면 `null`입니다. 2026-10-13 이전 전환은 받았어도 `null`입니다.
    :type answered_at: dt.datetime
    :param connected_at: 상대와 연결된 시각입니다. 연결되지 않았으면 `null`입니다. - 상대에게 먼저 안내하는 전환은 안내가 끝난 뒤라 `answeredAt`보다 늦습니다. - 2026-07-10 이전 전환은 연결됐어도 `null`입니다.
    :type connected_at: dt.datetime
    :param ended_at: 전환이 끝난 시각입니다. 진행 중이면 `null`입니다.
    :type ended_at: dt.datetime
    :param duration_seconds: 상대가 받은 뒤 전환이 끝날 때까지의 시간(초)입니다. 연결되지 않았으면 `null`입니다. 요금은 `billableDurationSeconds`로 계산합니다.
    :type duration_seconds: int
    :param timeout_seconds: 상대가 받기를 기다리는 최대 시간(초)입니다. 2026-10-13 이전 전환은 `null`입니다.
    :type timeout_seconds: int
    :param billable: 요금이 나오는 전환인지입니다. 여러 번 전환해도 통화마다 하나만 `true`입니다.
    :type billable: bool
    :param billable_duration_seconds: 요금을 계산하는 시간(초)입니다. 요금이 나오지 않는 전환은 `null`입니다.
    :type billable_duration_seconds: int
    :param q850code: 통신망이 알려 준 통화 종료 코드(Q.850)입니다. 기록이 없으면 `null`입니다.
    :type q850code: int
    :param sip_code: SIP 응답 코드입니다. 기록이 없으면 `null`입니다.
    :type sip_code: int
    :param reason_text: 통신망이 보낸 설명 원문입니다. 형식이 정해져 있지 않으니 코드에서 비교하지 마세요. 없으면 `null`입니다.
    :type reason_text: str
    """

    sequence: int = Field(description="몇 번째 전환인지입니다. 1부터 셉니다.")
    to: Optional[str] = Field(
        description="전환한 상대입니다. 전화번호(E.164 형식)나 SIP 주소입니다. 기록이 없으면 `null`입니다."
    )
    mode: Optional[str] = Field(
        description="전환 방식입니다. 기록이 없으면 `null`입니다. 새 값이 추가될 수 있습니다. - `blind`: 바로 연결 - `warm`: 상대에게 먼저 안내한 뒤 연결 - `refer`: SIP REFER로 바로 넘김 - `refer_attended`: SIP REFER로, 상대와 먼저 통화한 뒤 넘김"
    )
    destination_type: Optional[str] = Field(
        validation_alias="destinationType",
        serialization_alias="destinationType",
        description="전환한 상대의 종류입니다. 2026-07-10 이전 전환은 `null`입니다. 새 값이 추가될 수 있습니다. - `pstn`: 전화번호 - `sip`: SIP 주소",
    )
    status: Optional[str] = Field(
        description="전환 상태입니다. 기록이 없으면 `null`입니다. 새 값이 추가될 수 있습니다. **진행 중** - `initiated`: 전환을 시작함 - `ringing`: 연결하는 중 - `connected`: 상대와 통화 중 **끝남** - `completed`: 연결된 뒤 끝남 - `failed`: 연결하지 못함. 상대가 거절한 경우도 포함합니다. - `no_answer`: 받지 않음 - `busy`: 상대가 통화 중 - `canceled`: 연결되기 전에 취소됨 - `interrupted`: 통화가 끝나 시스템이 전환을 정리함"
    )
    started_at: Optional[dt.datetime] = Field(
        validation_alias="startedAt",
        serialization_alias="startedAt",
        description="전환을 시작한 시각입니다. 기록이 없으면 `null`입니다.",
    )
    answered_at: Optional[dt.datetime] = Field(
        validation_alias="answeredAt",
        serialization_alias="answeredAt",
        description="상대가 전화를 받은 시각입니다. 받지 않았으면 `null`입니다. 2026-10-13 이전 전환은 받았어도 `null`입니다.",
    )
    connected_at: Optional[dt.datetime] = Field(
        validation_alias="connectedAt",
        serialization_alias="connectedAt",
        description="상대와 연결된 시각입니다. 연결되지 않았으면 `null`입니다. - 상대에게 먼저 안내하는 전환은 안내가 끝난 뒤라 `answeredAt`보다 늦습니다. - 2026-07-10 이전 전환은 연결됐어도 `null`입니다.",
    )
    ended_at: Optional[dt.datetime] = Field(
        validation_alias="endedAt",
        serialization_alias="endedAt",
        description="전환이 끝난 시각입니다. 진행 중이면 `null`입니다.",
    )
    duration_seconds: Optional[int] = Field(
        validation_alias="durationSeconds",
        serialization_alias="durationSeconds",
        description="상대가 받은 뒤 전환이 끝날 때까지의 시간(초)입니다. 연결되지 않았으면 `null`입니다. 요금은 `billableDurationSeconds`로 계산합니다.",
    )
    timeout_seconds: Optional[int] = Field(
        validation_alias="timeoutSeconds",
        serialization_alias="timeoutSeconds",
        description="상대가 받기를 기다리는 최대 시간(초)입니다. 2026-10-13 이전 전환은 `null`입니다.",
    )
    billable: bool = Field(
        description="요금이 나오는 전환인지입니다. 여러 번 전환해도 통화마다 하나만 `true`입니다."
    )
    billable_duration_seconds: Optional[int] = Field(
        validation_alias="billableDurationSeconds",
        serialization_alias="billableDurationSeconds",
        description="요금을 계산하는 시간(초)입니다. 요금이 나오지 않는 전환은 `null`입니다.",
    )
    q850code: Optional[int] = Field(
        validation_alias="q850Code",
        serialization_alias="q850Code",
        description="통신망이 알려 준 통화 종료 코드(Q.850)입니다. 기록이 없으면 `null`입니다.",
    )
    sip_code: Optional[int] = Field(
        validation_alias="sipCode",
        serialization_alias="sipCode",
        description="SIP 응답 코드입니다. 기록이 없으면 `null`입니다.",
    )
    reason_text: Optional[str] = Field(
        validation_alias="reasonText",
        serialization_alias="reasonText",
        description="통신망이 보낸 설명 원문입니다. 형식이 정해져 있지 않으니 코드에서 비교하지 마세요. 없으면 `null`입니다.",
    )


class CallDetailV3(BaseModel):
    """CallDetailV3

    :param call_id: 통화 ID입니다.
    :type call_id: str
    :param status: 통화 상태입니다. 끝난 이유는 `hangup.cause`에 더 자세히 있습니다. 새 값이 추가될 수 있습니다. 한번 끝난 상태는 바뀌지 않습니다. **진행 중** - `queued`: 발신을 기다리는 중 - `ringing`: 연결하는 중. 상대 전화가 실제로 울렸다는 뜻은 아닙니다. - `in_progress`: 통화 중 **끝남** - `completed`: 통화한 뒤 끝남. 통화 중에 웹훅 오류로 끊긴 통화도 포함합니다. - `no_answer`: 받지 않음 - `busy`: 상대가 통화 중. 받은 통화에서는 동시통화 한도를 넘은 경우도 포함합니다. - `rejected`: 거절함 - `canceled`: 받기 전에 건 쪽이 끊음 - `failed`: 연결하지 못함 **발신자가 먼저 걸어야 하는 통화** 아래 상태는 통화 하나를 조회할 때만 나옵니다. 시작하지 못해 `failed`가 된 통화도 같습니다. 발신자가 걸어 와 통화를 시작하면 같은 `callId`로 목록에도 나옵니다. - `awaiting_caller`: 발신자가 접속번호로 걸어 오기를 기다리는 중 - `expired`: 정해진 시각까지 걸어 오지 않아 끝남
    :type status: CallDetailV3Status
    :param direction: 통화 방향입니다. - `inbound`: 받은 통화 - `outbound`: 건 통화
    :type direction: CallDetailV3Direction
    :param from_: 발신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다. SIP 주소(`sip:user@example.com`), 번호를 숨긴 통화(`anonymous`), 짧은 번호(`119`) 등입니다.
    :type from_: str
    :param to: 수신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다. SIP 주소(`sip:user@example.com`), 번호를 숨긴 통화(`anonymous`), 짧은 번호(`119`) 등입니다.
    :type to: str
    :param presented_from: 공용 010 번호로 건 통화에서 상대에게 표시된 번호입니다. 번호 형식은 `from`과 같습니다. 다른 통화는 `null`입니다.
    :type presented_from: str
    :param forwarded_from: 발신자가 처음 건 번호입니다. 번호 형식은 `from`과 같습니다. 착신전환이나 대표번호를 거쳐 들어와 `to`와 다를 때만 값이 있습니다. 아니면 `null`입니다.
    :type forwarded_from: str
    :param caller_id_restricted: 발신자가 번호를 숨기고 걸었는지입니다. `true`면 숨긴 통화입니다. 건 통화와 2026-09-29 이전에 받은 통화는 `null`입니다.
    :type caller_id_restricted: bool
    :param started_at: 통화 기록이 만들어진 시각입니다. 벨이 울린 시각과 다를 수 있습니다.
    :type started_at: dt.datetime
    :param answered_at: 전화를 받은 시각입니다. 받지 않았으면 `null`입니다. 받았어도 기록이 없어 `null`인 통화가 있습니다. 이 값이 있거나 `status`가 `completed`면 받은 통화입니다.
    :type answered_at: dt.datetime
    :param ended_at: 통화가 끝난 시각입니다. 진행 중이면 `null`입니다. 발신자가 먼저 걸어야 하는 통화는 시작하지 못하고 끝나도 `null`입니다. 끝났는지는 `status`로 판단하세요.
    :type ended_at: dt.datetime
    :param duration_seconds: 통화 시간(초)입니다. 진행 중이면 `null`이고, 받지 않은 통화도 `null`일 수 있습니다. 받은 통화인지는 이 값이 아니라 `status`와 `answeredAt`으로 판단하세요.
    :type duration_seconds: int
    :param answered_by: 사람이 받았는지 자동응답기가 받았는지입니다. 새 값이 추가될 수 있습니다. - `human`: 사람 - `machine`: 자동응답기나 음성사서함 - `unknown`: 판단하지 못함 - `null`: 자동응답 감지를 켜지 않았거나 감지 결과가 없는 통화
    :type answered_by: CallDetailV3AnsweredBy
    :param parent_call_id: 이 통화가 다른 통화에서 이어졌으면 원래 통화의 ID입니다. 아니면 `null`입니다. 통화를 다른 번호로 연결하거나, 같은 계정의 번호로 걸면 이어진 통화가 따로 생깁니다.
    :type parent_call_id: str
    :param batch_id: 통화 배치로 건 통화면 배치의 ID입니다. 아니면 `null`입니다.
    :type batch_id: str
    :param recording: 녹음 정보입니다. 파일은 `GET /v3/recordings/{callId}/content`로 받습니다.
    :type recording: CallDetailV3Recording
    :param hangup: 통화가 어떻게 끝났는지입니다. 진행 중이거나 기록이 없으면 `null`입니다.
    :type hangup: CallDetailV3Hangup
    :param transfer: 통화를 다른 곳으로 전환한 결과입니다. 전환하지 않았거나 전환이 아직 끝나지 않았으면 `null`입니다. 여러 번 전환했으면 성공한 전환을 주고, 모두 실패했으면 마지막 전환을 줍니다. 전체 기록은 통화 조회의 `transfers`에 있습니다.
    :type transfer: CallDetailV3Transfer
    :param caller_access: 발신자가 먼저 걸어야 하는 통화의 접속 정보입니다. `status`가 `awaiting_caller`일 때만 값이 있고, 아니면 `null`입니다. `from` 번호의 휴대전화로 접속번호에 전화하면 `to`로 연결합니다.
    :type caller_access: CallDetailV3CallerAccess
    :param failure_code: 통화를 만들었지만 걸지 못한 이유입니다. 새 값이 추가될 수 있습니다. 이미 걸었거나, 걸렸는지 확인할 수 없으면 `null`입니다. 이때 바로 다시 걸면 두 번 걸릴 수 있습니다. 이 값이 있으면 `hangup.cause` 대신 이 값을 보세요. 통화를 만들기 전에 같은 이유를 알면 `201` 대신 오류로 답합니다. - `no_active_subscription`: 구독이 없음 - `outbound_not_in_plan`: 발신을 지원하지 않는 플랜 - `quota_exceeded`: 이번 달 발신 시간을 다 씀 - `account_restricted`: 발신이 제한된 계정 - `concurrency_limit_exceeded`: 동시통화 한도를 넘음. 진행 중인 통화가 끝난 뒤 다시 거세요. - `sender_busy`: 휴대전화·SIM 회선이 통화 중. 끝난 뒤 다시 거세요. - `sender_balance_empty`: 관리번호의 잔액이 없음 - `sender_unavailable`: 휴대전화·SIM 회선에 연결할 수 없음 - `sender_not_supported`: 전화를 걸 수 없는 발신번호 - `recipient_not_supported`: 걸 수 없는 수신번호 - `recipient_blocked`: 수신거부 목록에 있는 번호 - `machine_detection_not_enabled`: 자동응답 감지 부가서비스가 꺼져 있음 - `daily_limit_exceeded`: 해외 번호의 하루 한도를 넘음. 한국 시각으로 자정이 지나면 다시 걸 수 있습니다. - `call_token_invalid`: 발신자가 걸어 온 통화를 확인하지 못함 - `original_call_ended`: 발신자가 걸어 온 통화가 먼저 끊김 - `temporarily_unavailable`: 지금은 걸 수 없음. 잠시 뒤 다시 거세요. - `originate_failed`: 우리 쪽 오류로 걸지 못함. 잠시 뒤 다시 거세요.
    :type failure_code: str
    :param metadata: 통화를 걸 때 붙인 값입니다. 붙이지 않은 통화와 걸려 온 통화는 `null`입니다. 통화 목록에는 없습니다.
    :type metadata: Dict[str, str]
    :param transfers: 전환을 시도한 기록입니다. 시도한 순서대로 나옵니다. 전환하지 않았으면 빈 배열입니다.
    :type transfers: List[CallDetailV3TransfersItem]
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="통화 ID입니다.",
    )
    status: CallDetailV3Status = Field(
        description="통화 상태입니다. 끝난 이유는 `hangup.cause`에 더 자세히 있습니다. 새 값이 추가될 수 있습니다. 한번 끝난 상태는 바뀌지 않습니다. **진행 중** - `queued`: 발신을 기다리는 중 - `ringing`: 연결하는 중. 상대 전화가 실제로 울렸다는 뜻은 아닙니다. - `in_progress`: 통화 중 **끝남** - `completed`: 통화한 뒤 끝남. 통화 중에 웹훅 오류로 끊긴 통화도 포함합니다. - `no_answer`: 받지 않음 - `busy`: 상대가 통화 중. 받은 통화에서는 동시통화 한도를 넘은 경우도 포함합니다. - `rejected`: 거절함 - `canceled`: 받기 전에 건 쪽이 끊음 - `failed`: 연결하지 못함 **발신자가 먼저 걸어야 하는 통화** 아래 상태는 통화 하나를 조회할 때만 나옵니다. 시작하지 못해 `failed`가 된 통화도 같습니다. 발신자가 걸어 와 통화를 시작하면 같은 `callId`로 목록에도 나옵니다. - `awaiting_caller`: 발신자가 접속번호로 걸어 오기를 기다리는 중 - `expired`: 정해진 시각까지 걸어 오지 않아 끝남"
    )
    direction: CallDetailV3Direction = Field(
        description="통화 방향입니다. - `inbound`: 받은 통화 - `outbound`: 건 통화"
    )
    from_: str = Field(
        validation_alias="from",
        serialization_alias="from",
        description="발신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다. SIP 주소(`sip:user@example.com`), 번호를 숨긴 통화(`anonymous`), 짧은 번호(`119`) 등입니다.",
    )
    to: str = Field(
        description="수신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다. SIP 주소(`sip:user@example.com`), 번호를 숨긴 통화(`anonymous`), 짧은 번호(`119`) 등입니다."
    )
    presented_from: Optional[str] = Field(
        validation_alias="presentedFrom",
        serialization_alias="presentedFrom",
        description="공용 010 번호로 건 통화에서 상대에게 표시된 번호입니다. 번호 형식은 `from`과 같습니다. 다른 통화는 `null`입니다.",
    )
    forwarded_from: Optional[str] = Field(
        validation_alias="forwardedFrom",
        serialization_alias="forwardedFrom",
        description="발신자가 처음 건 번호입니다. 번호 형식은 `from`과 같습니다. 착신전환이나 대표번호를 거쳐 들어와 `to`와 다를 때만 값이 있습니다. 아니면 `null`입니다.",
    )
    caller_id_restricted: Optional[bool] = Field(
        validation_alias="callerIdRestricted",
        serialization_alias="callerIdRestricted",
        description="발신자가 번호를 숨기고 걸었는지입니다. `true`면 숨긴 통화입니다. 건 통화와 2026-09-29 이전에 받은 통화는 `null`입니다.",
    )
    started_at: dt.datetime = Field(
        validation_alias="startedAt",
        serialization_alias="startedAt",
        description="통화 기록이 만들어진 시각입니다. 벨이 울린 시각과 다를 수 있습니다.",
    )
    answered_at: Optional[dt.datetime] = Field(
        validation_alias="answeredAt",
        serialization_alias="answeredAt",
        description="전화를 받은 시각입니다. 받지 않았으면 `null`입니다. 받았어도 기록이 없어 `null`인 통화가 있습니다. 이 값이 있거나 `status`가 `completed`면 받은 통화입니다.",
    )
    ended_at: Optional[dt.datetime] = Field(
        validation_alias="endedAt",
        serialization_alias="endedAt",
        description="통화가 끝난 시각입니다. 진행 중이면 `null`입니다. 발신자가 먼저 걸어야 하는 통화는 시작하지 못하고 끝나도 `null`입니다. 끝났는지는 `status`로 판단하세요.",
    )
    duration_seconds: Optional[int] = Field(
        validation_alias="durationSeconds",
        serialization_alias="durationSeconds",
        description="통화 시간(초)입니다. 진행 중이면 `null`이고, 받지 않은 통화도 `null`일 수 있습니다. 받은 통화인지는 이 값이 아니라 `status`와 `answeredAt`으로 판단하세요.",
    )
    answered_by: Optional[CallDetailV3AnsweredBy] = Field(
        validation_alias="answeredBy",
        serialization_alias="answeredBy",
        description="사람이 받았는지 자동응답기가 받았는지입니다. 새 값이 추가될 수 있습니다. - `human`: 사람 - `machine`: 자동응답기나 음성사서함 - `unknown`: 판단하지 못함 - `null`: 자동응답 감지를 켜지 않았거나 감지 결과가 없는 통화",
    )
    parent_call_id: Optional[str] = Field(
        validation_alias="parentCallId",
        serialization_alias="parentCallId",
        description="이 통화가 다른 통화에서 이어졌으면 원래 통화의 ID입니다. 아니면 `null`입니다. 통화를 다른 번호로 연결하거나, 같은 계정의 번호로 걸면 이어진 통화가 따로 생깁니다.",
    )
    batch_id: Optional[str] = Field(
        validation_alias="batchId",
        serialization_alias="batchId",
        description="통화 배치로 건 통화면 배치의 ID입니다. 아니면 `null`입니다.",
    )
    recording: CallDetailV3Recording = Field(
        description="녹음 정보입니다. 파일은 `GET /v3/recordings/{callId}/content`로 받습니다."
    )
    hangup: Optional[CallDetailV3Hangup] = Field(
        description="통화가 어떻게 끝났는지입니다. 진행 중이거나 기록이 없으면 `null`입니다."
    )
    transfer: Optional[CallDetailV3Transfer] = Field(
        description="통화를 다른 곳으로 전환한 결과입니다. 전환하지 않았거나 전환이 아직 끝나지 않았으면 `null`입니다. 여러 번 전환했으면 성공한 전환을 주고, 모두 실패했으면 마지막 전환을 줍니다. 전체 기록은 통화 조회의 `transfers`에 있습니다."
    )
    caller_access: Optional[CallDetailV3CallerAccess] = Field(
        validation_alias="callerAccess",
        serialization_alias="callerAccess",
        description="발신자가 먼저 걸어야 하는 통화의 접속 정보입니다. `status`가 `awaiting_caller`일 때만 값이 있고, 아니면 `null`입니다. `from` 번호의 휴대전화로 접속번호에 전화하면 `to`로 연결합니다.",
    )
    failure_code: Optional[str] = Field(
        validation_alias="failureCode",
        serialization_alias="failureCode",
        description="통화를 만들었지만 걸지 못한 이유입니다. 새 값이 추가될 수 있습니다. 이미 걸었거나, 걸렸는지 확인할 수 없으면 `null`입니다. 이때 바로 다시 걸면 두 번 걸릴 수 있습니다. 이 값이 있으면 `hangup.cause` 대신 이 값을 보세요. 통화를 만들기 전에 같은 이유를 알면 `201` 대신 오류로 답합니다. - `no_active_subscription`: 구독이 없음 - `outbound_not_in_plan`: 발신을 지원하지 않는 플랜 - `quota_exceeded`: 이번 달 발신 시간을 다 씀 - `account_restricted`: 발신이 제한된 계정 - `concurrency_limit_exceeded`: 동시통화 한도를 넘음. 진행 중인 통화가 끝난 뒤 다시 거세요. - `sender_busy`: 휴대전화·SIM 회선이 통화 중. 끝난 뒤 다시 거세요. - `sender_balance_empty`: 관리번호의 잔액이 없음 - `sender_unavailable`: 휴대전화·SIM 회선에 연결할 수 없음 - `sender_not_supported`: 전화를 걸 수 없는 발신번호 - `recipient_not_supported`: 걸 수 없는 수신번호 - `recipient_blocked`: 수신거부 목록에 있는 번호 - `machine_detection_not_enabled`: 자동응답 감지 부가서비스가 꺼져 있음 - `daily_limit_exceeded`: 해외 번호의 하루 한도를 넘음. 한국 시각으로 자정이 지나면 다시 걸 수 있습니다. - `call_token_invalid`: 발신자가 걸어 온 통화를 확인하지 못함 - `original_call_ended`: 발신자가 걸어 온 통화가 먼저 끊김 - `temporarily_unavailable`: 지금은 걸 수 없음. 잠시 뒤 다시 거세요. - `originate_failed`: 우리 쪽 오류로 걸지 못함. 잠시 뒤 다시 거세요.",
    )
    metadata: Optional[Dict[str, str]] = Field(
        description="통화를 걸 때 붙인 값입니다. 붙이지 않은 통화와 걸려 온 통화는 `null`입니다. 통화 목록에는 없습니다."
    )
    transfers: List[CallDetailV3TransfersItem] = Field(
        description="전환을 시도한 기록입니다. 시도한 순서대로 나옵니다. 전환하지 않았으면 빈 배열입니다."
    )
