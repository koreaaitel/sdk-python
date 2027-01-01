from __future__ import annotations
import typing
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Union
import datetime as dt
from .utils.base_model import BaseModel

MessageV3Status = typing.Union[
    typing.Literal["queued", "sent", "failed", "received"], typing.Any
]

MessageV3Type = typing.Union[
    typing.Literal["text", "alimtalk", "brand_message"], typing.Any
]

MessageV3Direction = typing.Union[typing.Literal["inbound", "outbound"], typing.Any]

MessageV3TextFormat = typing.Union[typing.Literal["sms", "lms", "mms"], typing.Any]


class MessageV3TextMediaItem(BaseModel):
    """MessageV3TextMediaItem

    :param path: 첨부 파일을 받을 수 있는 경로입니다. API 주소(`https://api.koreaaitel.com`) 뒤에 붙이고, 같은 인증 정보로 요청하세요. - 같은 파일은 한 시간에 10번까지 받을 수 있습니다. 받은 파일은 저장해 두고 쓰세요. - 보관 기간이 지난 파일은 받을 수 없습니다. 보낸 파일은 90일, 받은 파일은 365일 보관합니다.
    :type path: str
    """

    path: str = Field(
        description="첨부 파일을 받을 수 있는 경로입니다. API 주소(`https://api.koreaaitel.com`) 뒤에 붙이고, 같은 인증 정보로 요청하세요. - 같은 파일은 한 시간에 10번까지 받을 수 있습니다. 받은 파일은 저장해 두고 쓰세요. - 보관 기간이 지난 파일은 받을 수 없습니다. 보낸 파일은 90일, 받은 파일은 365일 보관합니다."
    )


class MessageV3Text(BaseModel):
    """문자의 내용입니다. 다른 종류의 메시지면 `null`입니다.

    :param format: 문자의 형식입니다. 형식마다 요금이 다릅니다. - `sms`: 짧은 문자 - `lms`: 긴 문자 - `mms`: 이미지를 넣을 수 있는 문자
    :type format: MessageV3TextFormat
    :param subject: 제목입니다. 제목이 없으면 `null`입니다.
    :type subject: str
    :param body: 본문입니다. 사진만 있는 문자처럼 본문이 없으면 `null`입니다.
    :type body: str
    :param media: 첨부 파일입니다. 첨부가 없으면 빈 배열입니다.
    :type media: List[MessageV3TextMediaItem]
    """

    format: MessageV3TextFormat = Field(
        description="문자의 형식입니다. 형식마다 요금이 다릅니다. - `sms`: 짧은 문자 - `lms`: 긴 문자 - `mms`: 이미지를 넣을 수 있는 문자"
    )
    subject: Optional[str] = Field(
        description="제목입니다. 제목이 없으면 `null`입니다."
    )
    body: Optional[str] = Field(
        description="본문입니다. 사진만 있는 문자처럼 본문이 없으면 `null`입니다."
    )
    media: List[MessageV3TextMediaItem] = Field(
        description="첨부 파일입니다. 첨부가 없으면 빈 배열입니다."
    )


class MessageV3Alimtalk(BaseModel):
    """알림톡의 내용입니다. 다른 종류의 메시지면 `null`입니다.

    :param channel_id: 보낸 카카오톡 채널의 ID입니다. 지금은 지운 채널의 ID일 수도 있습니다. 찾을 수 없으면 `null`입니다.
    :type channel_id: str
    :param template_id: 보낸 알림톡 템플릿의 ID입니다. 지금은 지운 템플릿의 ID일 수도 있습니다. 찾을 수 없으면 `null`입니다.
    :type template_id: str
    :param body: 변수를 채운 본문입니다. 본문이 없으면 `null`입니다. 버튼과 강조 문구는 들어 있지 않습니다.
    :type body: str
    """

    channel_id: Optional[str] = Field(
        validation_alias="channelId",
        serialization_alias="channelId",
        description="보낸 카카오톡 채널의 ID입니다. 지금은 지운 채널의 ID일 수도 있습니다. 찾을 수 없으면 `null`입니다.",
    )
    template_id: Optional[str] = Field(
        validation_alias="templateId",
        serialization_alias="templateId",
        description="보낸 알림톡 템플릿의 ID입니다. 지금은 지운 템플릿의 ID일 수도 있습니다. 찾을 수 없으면 `null`입니다.",
    )
    body: Optional[str] = Field(
        description="변수를 채운 본문입니다. 본문이 없으면 `null`입니다. 버튼과 강조 문구는 들어 있지 않습니다."
    )


class MessageV3BrandMessage(BaseModel):
    """브랜드 메시지의 내용입니다. 다른 종류의 메시지면 `null`입니다.

    :param channel_id: 보낸 카카오톡 채널의 ID입니다. 지금은 지운 채널의 ID일 수도 있습니다. 찾을 수 없으면 `null`입니다.
    :type channel_id: str
    :param template_id: 보낸 브랜드 메시지 템플릿의 ID입니다. 템플릿 없이 보냈거나 찾을 수 없으면 `null`입니다.
    :type template_id: str
    :param body: 변수를 채운 본문입니다. 본문이 없으면 `null`입니다. 버튼과 이미지는 들어 있지 않습니다. 카드가 여러 장이면 첫 장의 글만 있습니다.
    :type body: str
    """

    channel_id: Optional[str] = Field(
        validation_alias="channelId",
        serialization_alias="channelId",
        description="보낸 카카오톡 채널의 ID입니다. 지금은 지운 채널의 ID일 수도 있습니다. 찾을 수 없으면 `null`입니다.",
    )
    template_id: Optional[str] = Field(
        validation_alias="templateId",
        serialization_alias="templateId",
        description="보낸 브랜드 메시지 템플릿의 ID입니다. 템플릿 없이 보냈거나 찾을 수 없으면 `null`입니다.",
    )
    body: Optional[str] = Field(
        description="변수를 채운 본문입니다. 본문이 없으면 `null`입니다. 버튼과 이미지는 들어 있지 않습니다. 카드가 여러 장이면 첫 장의 글만 있습니다."
    )


class MessageV3(BaseModel):
    """MessageV3

    :param message_id: 메시지 ID입니다.
    :type message_id: str
    :param status: 메시지 상태입니다. 새 값이 추가될 수 있습니다. - `queued`: 보내는 중이거나 결과를 기다리는 중. 72시간이 지나도 이 상태면 결과를 받지 못한 것입니다. - `sent`: 보냄 - `failed`: 보내지 못함. 이유는 `failureCode`에 있습니다. - `received`: 받은 메시지 **다시 보내도 되는지** - `queued`와 `failureCode`가 `timeout`인 `failed`는 실제로 보냈을 수 있습니다. 나중에 `sent`로 바뀌기도 합니다. - 실패한 알림톡은 문자로 대신 보냈을 수 있습니다. `fallbackMessageId`를 먼저 확인하세요.
    :type status: MessageV3Status
    :param failure_code: 보내지 못한 이유입니다. `status`가 `failed`가 아니면 `null`입니다. 2026-11-04 이전에 실패한 문자도 `null`일 수 있습니다. 새 값이 추가될 수 있습니다. **받는 쪽** - `invalid_number`: 없거나 쓸 수 없는 번호. 가입하지 않았거나 정지된 번호도 포함합니다. - `number_ported`: 다른 통신사로 옮긴 번호라 전달하지 못함 - `handset_off`: 전화기가 꺼져 있음 - `out_of_coverage`: 서비스 지역 밖 - `handset_storage_full`: 전화기에 저장 공간이 없음 - `recipient_opted_out`: 수신을 거부한 번호 - `spam_blocked`: 통신사가 스팸으로 막음 **카카오톡** - `kakao_not_user`: 카카오톡을 쓰지 않는 번호 - `kakao_unreachable`: 최근 72시간 동안 카카오톡을 쓰지 않았거나 알림톡을 차단함 - `kakao_not_friend`: 채널을 추가하지 않은 사용자 - `kakao_template_mismatch`: 등록하지 않은 템플릿이거나, 내용이 템플릿과 다름 - `outside_sending_hours`: 보낼 수 있는 시간이 아님 **보내는 쪽** - `invalid_sender`: 발신번호 형식이 틀림 - `sender_not_registered`: 통신사에 등록하지 않은 발신번호 - `sender_blocked`: 통신사가 막은 발신번호 - `service_not_permitted`: 이 번호로 보내거나 받을 권한이 없음 - `invalid_data`: 발송 데이터 오류 - `invalid_message`: 메시지 형식 오류 - `message_too_large`: 본문이나 첨부가 너무 큼 - `rate_limited`: 통신사의 전송 한도를 넘음 **직접 연결한 휴대전화나 SIM 장비로 보낸 문자** - `device_rejected`: 장비가 보내지 못했다고 알림 - `device_unreachable`: 장비에 연결하지 못해 보내지 않음 - `submit_deadline_passed`: 30분 안에 장비로 넘기지 못해 보내지 않음 - `route_changed`: 번호에 연결된 장비가 바뀌어 보내지 않음 - `sender_unavailable`: 장비의 문자 발송이 꺼져 있어 보내지 않음 **그 밖** - `timeout`: 결과를 제때 받지 못함. 실제로는 보냈을 수 있으니 바로 다시 보내지 마세요. - `carrier_error`: 통신사 오류 - `unknown`: 이유를 알 수 없음
    :type failure_code: str
    :param delivery_confirmed: 상대에게 전달된 것을 확인했는지입니다. `status`가 `sent`가 아니면 `null`입니다. `false`면 보낸 것까지만 확인했습니다. 상대가 받았는지는 알 수 없습니다.
    :type delivery_confirmed: bool
    :param type: 메시지 종류입니다. 내용은 종류와 같은 이름의 필드에 있습니다. 새 값이 추가될 수 있습니다. - `text`: 문자. 내용은 `text`에 있습니다. - `alimtalk`: 카카오 알림톡. 내용은 `alimtalk`에 있습니다. - `brand_message`: 카카오 브랜드 메시지. 내용은 `brandMessage`에 있습니다.
    :type type: MessageV3Type
    :param direction: 메시지 방향입니다. - `inbound`: 받은 메시지 - `outbound`: 보낸 메시지
    :type direction: MessageV3Direction
    :param from_: 발신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다. 짧은 번호나 통신사가 보낸 특수한 번호 등입니다. 카카오 메시지는 상대에게 번호가 아니라 채널이 보입니다. 알림톡의 이 값은 대신 문자를 보낼 때 쓰는 번호입니다.
    :type from_: str
    :param to: 수신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다.
    :type to: str
    :param text: 문자의 내용입니다. 다른 종류의 메시지면 `null`입니다.
    :type text: MessageV3Text
    :param alimtalk: 알림톡의 내용입니다. 다른 종류의 메시지면 `null`입니다.
    :type alimtalk: MessageV3Alimtalk
    :param brand_message: 브랜드 메시지의 내용입니다. 다른 종류의 메시지면 `null`입니다.
    :type brand_message: MessageV3BrandMessage
    :param fallback_message_id: 이 알림톡을 보내지 못해 대신 보낸 문자의 ID입니다. 대신 보낸 문자가 없으면 `null`입니다. 값이 있으면 받는 사람에게 문자가 갔을 수 있습니다. 다시 보내기 전에 그 문자의 상태를 확인하세요.
    :type fallback_message_id: str
    :param fallback_of_message_id: 알림톡을 보내지 못해 대신 보낸 문자면 원래 알림톡의 ID입니다. 아니면 `null`입니다.
    :type fallback_of_message_id: str
    :param created_at: 보내기를 요청했거나 메시지를 받은 시각입니다.
    :type created_at: dt.datetime
    :param updated_at: 메시지 기록이 마지막으로 바뀐 시각입니다. 응답의 다른 값이 그대로여도 바뀔 수 있습니다.
    :type updated_at: dt.datetime
    """

    message_id: str = Field(
        validation_alias="messageId",
        serialization_alias="messageId",
        description="메시지 ID입니다.",
    )
    status: MessageV3Status = Field(
        description="메시지 상태입니다. 새 값이 추가될 수 있습니다. - `queued`: 보내는 중이거나 결과를 기다리는 중. 72시간이 지나도 이 상태면 결과를 받지 못한 것입니다. - `sent`: 보냄 - `failed`: 보내지 못함. 이유는 `failureCode`에 있습니다. - `received`: 받은 메시지 **다시 보내도 되는지** - `queued`와 `failureCode`가 `timeout`인 `failed`는 실제로 보냈을 수 있습니다. 나중에 `sent`로 바뀌기도 합니다. - 실패한 알림톡은 문자로 대신 보냈을 수 있습니다. `fallbackMessageId`를 먼저 확인하세요."
    )
    failure_code: Optional[str] = Field(
        validation_alias="failureCode",
        serialization_alias="failureCode",
        description="보내지 못한 이유입니다. `status`가 `failed`가 아니면 `null`입니다. 2026-11-04 이전에 실패한 문자도 `null`일 수 있습니다. 새 값이 추가될 수 있습니다. **받는 쪽** - `invalid_number`: 없거나 쓸 수 없는 번호. 가입하지 않았거나 정지된 번호도 포함합니다. - `number_ported`: 다른 통신사로 옮긴 번호라 전달하지 못함 - `handset_off`: 전화기가 꺼져 있음 - `out_of_coverage`: 서비스 지역 밖 - `handset_storage_full`: 전화기에 저장 공간이 없음 - `recipient_opted_out`: 수신을 거부한 번호 - `spam_blocked`: 통신사가 스팸으로 막음 **카카오톡** - `kakao_not_user`: 카카오톡을 쓰지 않는 번호 - `kakao_unreachable`: 최근 72시간 동안 카카오톡을 쓰지 않았거나 알림톡을 차단함 - `kakao_not_friend`: 채널을 추가하지 않은 사용자 - `kakao_template_mismatch`: 등록하지 않은 템플릿이거나, 내용이 템플릿과 다름 - `outside_sending_hours`: 보낼 수 있는 시간이 아님 **보내는 쪽** - `invalid_sender`: 발신번호 형식이 틀림 - `sender_not_registered`: 통신사에 등록하지 않은 발신번호 - `sender_blocked`: 통신사가 막은 발신번호 - `service_not_permitted`: 이 번호로 보내거나 받을 권한이 없음 - `invalid_data`: 발송 데이터 오류 - `invalid_message`: 메시지 형식 오류 - `message_too_large`: 본문이나 첨부가 너무 큼 - `rate_limited`: 통신사의 전송 한도를 넘음 **직접 연결한 휴대전화나 SIM 장비로 보낸 문자** - `device_rejected`: 장비가 보내지 못했다고 알림 - `device_unreachable`: 장비에 연결하지 못해 보내지 않음 - `submit_deadline_passed`: 30분 안에 장비로 넘기지 못해 보내지 않음 - `route_changed`: 번호에 연결된 장비가 바뀌어 보내지 않음 - `sender_unavailable`: 장비의 문자 발송이 꺼져 있어 보내지 않음 **그 밖** - `timeout`: 결과를 제때 받지 못함. 실제로는 보냈을 수 있으니 바로 다시 보내지 마세요. - `carrier_error`: 통신사 오류 - `unknown`: 이유를 알 수 없음",
    )
    delivery_confirmed: Optional[bool] = Field(
        validation_alias="deliveryConfirmed",
        serialization_alias="deliveryConfirmed",
        description="상대에게 전달된 것을 확인했는지입니다. `status`가 `sent`가 아니면 `null`입니다. `false`면 보낸 것까지만 확인했습니다. 상대가 받았는지는 알 수 없습니다.",
    )
    type: MessageV3Type = Field(
        description="메시지 종류입니다. 내용은 종류와 같은 이름의 필드에 있습니다. 새 값이 추가될 수 있습니다. - `text`: 문자. 내용은 `text`에 있습니다. - `alimtalk`: 카카오 알림톡. 내용은 `alimtalk`에 있습니다. - `brand_message`: 카카오 브랜드 메시지. 내용은 `brandMessage`에 있습니다."
    )
    direction: MessageV3Direction = Field(
        description="메시지 방향입니다. - `inbound`: 받은 메시지 - `outbound`: 보낸 메시지"
    )
    from_: str = Field(
        validation_alias="from",
        serialization_alias="from",
        description="발신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다. 짧은 번호나 통신사가 보낸 특수한 번호 등입니다. 카카오 메시지는 상대에게 번호가 아니라 채널이 보입니다. 알림톡의 이 값은 대신 문자를 보낼 때 쓰는 번호입니다.",
    )
    to: str = Field(
        description="수신번호입니다. E.164 형식입니다. 예: `+821012345678` 바꿀 수 없는 값은 그대로 줍니다."
    )
    text: Optional[MessageV3Text] = Field(
        description="문자의 내용입니다. 다른 종류의 메시지면 `null`입니다."
    )
    alimtalk: Optional[MessageV3Alimtalk] = Field(
        description="알림톡의 내용입니다. 다른 종류의 메시지면 `null`입니다."
    )
    brand_message: Optional[MessageV3BrandMessage] = Field(
        validation_alias="brandMessage",
        serialization_alias="brandMessage",
        description="브랜드 메시지의 내용입니다. 다른 종류의 메시지면 `null`입니다.",
    )
    fallback_message_id: Optional[str] = Field(
        validation_alias="fallbackMessageId",
        serialization_alias="fallbackMessageId",
        description="이 알림톡을 보내지 못해 대신 보낸 문자의 ID입니다. 대신 보낸 문자가 없으면 `null`입니다. 값이 있으면 받는 사람에게 문자가 갔을 수 있습니다. 다시 보내기 전에 그 문자의 상태를 확인하세요.",
    )
    fallback_of_message_id: Optional[str] = Field(
        validation_alias="fallbackOfMessageId",
        serialization_alias="fallbackOfMessageId",
        description="알림톡을 보내지 못해 대신 보낸 문자면 원래 알림톡의 ID입니다. 아니면 `null`입니다.",
    )
    created_at: dt.datetime = Field(
        validation_alias="createdAt",
        serialization_alias="createdAt",
        description="보내기를 요청했거나 메시지를 받은 시각입니다.",
    )
    updated_at: dt.datetime = Field(
        validation_alias="updatedAt",
        serialization_alias="updatedAt",
        description="메시지 기록이 마지막으로 바뀐 시각입니다. 응답의 다른 값이 그대로여도 바뀔 수 있습니다.",
    )
