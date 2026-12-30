from __future__ import annotations
import typing
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Dict
from .utils.base_model import BaseModel

CreateMessagesRequestType = typing.Union[typing.Literal["text", "alimtalk"], typing.Any]

CreateMessagesRequestTextFormat = typing.Union[
    typing.Literal["sms", "lms", "mms"], typing.Any
]


class CreateMessagesRequestText(BaseModel):
    """문자의 내용입니다. `type`이 `text`일 때 꼭 넣으세요.

    :param body: 본문입니다. 최대 2,000자입니다.
    :type body: str
    :param subject: 제목입니다. 최대 40자입니다. 넣으면 `lms`나 `mms`로 보냅니다., defaults to None
    :type subject: str, optional
    :param media_urls: 첨부할 이미지의 주소입니다. 넣으면 `mms`로 보냅니다. 3개까지입니다. - JPG나 PNG 파일이고 하나에 300KB까지입니다. PNG는 JPG로 바꿔 보내며, 바꾼 뒤에도 300KB를 넘지 않아야 합니다. - 로그인 없이 받을 수 있는 `https` 주소여야 합니다., defaults to None
    :type media_urls: List[str], optional
    :param format: 문자의 형식입니다. 생략하면 내용에 맞춰 정합니다. 직접 정할 때만 넣으세요. - `sms`: 짧은 문자. 본문은 90바이트까지이고 제목과 이미지를 넣을 수 없습니다. - `lms`: 긴 문자. 이미지를 넣을 수 없습니다. - `mms`: 이미지를 넣은 문자. `mediaUrls`가 필요합니다. **생략하면** 위에서부터 맞는 형식으로 보냅니다. - 이미지가 있으면 `mms` - 제목이 있거나 본문이 90바이트를 넘으면 `lms` - 그 밖에는 `sms` 90바이트는 한글로 45자입니다. 한글은 2바이트, 영문과 숫자는 1바이트로 셉니다., defaults to None
    :type format: CreateMessagesRequestTextFormat, optional
    """

    body: str = Field(description="본문입니다. 최대 2,000자입니다.")
    subject: Optional[str] = Field(
        default=None,
        description="제목입니다. 최대 40자입니다. 넣으면 `lms`나 `mms`로 보냅니다.",
    )
    media_urls: Optional[List[str]] = Field(
        validation_alias="mediaUrls",
        serialization_alias="mediaUrls",
        default=None,
        description="첨부할 이미지의 주소입니다. 넣으면 `mms`로 보냅니다. 3개까지입니다. - JPG나 PNG 파일이고 하나에 300KB까지입니다. PNG는 JPG로 바꿔 보내며, 바꾼 뒤에도 300KB를 넘지 않아야 합니다. - 로그인 없이 받을 수 있는 `https` 주소여야 합니다.",
    )
    format: Optional[CreateMessagesRequestTextFormat] = Field(
        default=None,
        description="문자의 형식입니다. 생략하면 내용에 맞춰 정합니다. 직접 정할 때만 넣으세요. - `sms`: 짧은 문자. 본문은 90바이트까지이고 제목과 이미지를 넣을 수 없습니다. - `lms`: 긴 문자. 이미지를 넣을 수 없습니다. - `mms`: 이미지를 넣은 문자. `mediaUrls`가 필요합니다. **생략하면** 위에서부터 맞는 형식으로 보냅니다. - 이미지가 있으면 `mms` - 제목이 있거나 본문이 90바이트를 넘으면 `lms` - 그 밖에는 `sms` 90바이트는 한글로 45자입니다. 한글은 2바이트, 영문과 숫자는 1바이트로 셉니다.",
    )


class CreateMessagesRequestAlimtalk(BaseModel):
    """알림톡의 내용입니다. `type`이 `alimtalk`일 때 꼭 넣으세요. 본문은 템플릿이 정합니다.

    :param channel_id: 알림톡을 보낼 카카오톡 채널의 ID입니다.
    :type channel_id: str
    :param template_id: 승인된 알림톡 템플릿의 ID입니다.
    :type template_id: str
    :param variables: 템플릿 변수에 채울 값입니다. 이름은 `#{고객명}`이 아니라 `고객명`으로 쓰세요. 템플릿에 있는 변수를 모두 넣고, 없는 변수는 넣지 마세요., defaults to None
    :type variables: Dict[str, str], optional
    """

    channel_id: str = Field(
        validation_alias="channelId",
        serialization_alias="channelId",
        description="알림톡을 보낼 카카오톡 채널의 ID입니다.",
    )
    template_id: str = Field(
        validation_alias="templateId",
        serialization_alias="templateId",
        description="승인된 알림톡 템플릿의 ID입니다.",
    )
    variables: Optional[Dict[str, str]] = Field(
        default=None,
        description="템플릿 변수에 채울 값입니다. 이름은 `#{고객명}`이 아니라 `고객명`으로 쓰세요. 템플릿에 있는 변수를 모두 넣고, 없는 변수는 넣지 마세요.",
    )


CreateMessagesRequestFallbackType = typing.Union[typing.Literal["text"], typing.Any]


class CreateMessagesRequestFallbackText(BaseModel):
    """대신 보낼 문자의 내용입니다. 생략하면 변수를 채운 알림톡 본문을 보냅니다.

    :param body: 대신 보낼 본문입니다. 생략하면 변수를 채운 알림톡 본문을 보냅니다., defaults to None
    :type body: str, optional
    :param subject: 대신 보낼 문자의 제목입니다. 최대 40자입니다. 넣으면 긴 문자로 보냅니다., defaults to None
    :type subject: str, optional
    """

    body: Optional[str] = Field(
        default=None,
        description="대신 보낼 본문입니다. 생략하면 변수를 채운 알림톡 본문을 보냅니다.",
    )
    subject: Optional[str] = Field(
        default=None,
        description="대신 보낼 문자의 제목입니다. 최대 40자입니다. 넣으면 긴 문자로 보냅니다.",
    )


class CreateMessagesRequestFallback(BaseModel):
    """알림톡이 실패하면 대신 보낼 메시지입니다. 넣지 않으면 대신 보내지 않습니다. - `type`이 `alimtalk`일 때만 넣을 수 있습니다. - 대신 보낸 문자는 문자 요금이 나옵니다. - 카카오가 실패라고 알려 준 때만 보냅니다. 결과를 알 수 없으면 두 번 갈 수 있어 보내지 않습니다. - 요청한 뒤에 한도가 차거나 수신거부가 되면 보내지 않습니다. 대신 보냈는지는 알림톡의 `fallbackMessageId`로 확인하세요.

    :param type: 대신 보낼 메시지의 종류입니다. - `text`: 문자
    :type type: CreateMessagesRequestFallbackType
    :param text: 대신 보낼 문자의 내용입니다. 생략하면 변수를 채운 알림톡 본문을 보냅니다., defaults to None
    :type text: CreateMessagesRequestFallbackText, optional
    """

    type: CreateMessagesRequestFallbackType = Field(
        default="text", description="대신 보낼 메시지의 종류입니다. - `text`: 문자"
    )
    text: Optional[CreateMessagesRequestFallbackText] = Field(
        default=None,
        description="대신 보낼 문자의 내용입니다. 생략하면 변수를 채운 알림톡 본문을 보냅니다.",
    )


class CreateMessagesRequest(BaseModel):
    """CreateMessagesRequest

    :param from_: 발신번호입니다. 콘솔에서 승인된 문자 발신번호여야 합니다. 알림톡을 보낼 때도 필요합니다. 앱에서 문자 보내기를 켠 본인 휴대전화 번호는 승인 없이 쓸 수 있습니다. 이 번호로는 문자만 보낼 수 있고 알림톡은 보낼 수 없습니다. `+827012345678`, `07012345678`, `070-1234-5678` 형식을 모두 받습니다.
    :type from_: str
    :param to: 수신번호입니다. 국내 번호만 보낼 수 있습니다. 형식은 `from`과 같습니다.
    :type to: str
    :param type: 보낼 메시지의 종류입니다. 같은 이름의 필드에 내용을 넣으세요. - `text`: 문자 - `alimtalk`: 카카오 알림톡
    :type type: CreateMessagesRequestType
    :param text: 문자의 내용입니다. `type`이 `text`일 때 꼭 넣으세요., defaults to None
    :type text: CreateMessagesRequestText, optional
    :param alimtalk: 알림톡의 내용입니다. `type`이 `alimtalk`일 때 꼭 넣으세요. 본문은 템플릿이 정합니다., defaults to None
    :type alimtalk: CreateMessagesRequestAlimtalk, optional
    :param fallback: 알림톡이 실패하면 대신 보낼 메시지입니다. 넣지 않으면 대신 보내지 않습니다. - `type`이 `alimtalk`일 때만 넣을 수 있습니다. - 대신 보낸 문자는 문자 요금이 나옵니다. - 카카오가 실패라고 알려 준 때만 보냅니다. 결과를 알 수 없으면 두 번 갈 수 있어 보내지 않습니다. - 요청한 뒤에 한도가 차거나 수신거부가 되면 보내지 않습니다. 대신 보냈는지는 알림톡의 `fallbackMessageId`로 확인하세요., defaults to None
    :type fallback: CreateMessagesRequestFallback, optional
    :param managed_number: 어느 관리번호의 발송인지 나타내는 번호입니다. `from`과 명의가 다르면 보내지 않습니다., defaults to None
    :type managed_number: str, optional
    """

    from_: str = Field(
        validation_alias="from",
        serialization_alias="from",
        description="발신번호입니다. 콘솔에서 승인된 문자 발신번호여야 합니다. 알림톡을 보낼 때도 필요합니다. 앱에서 문자 보내기를 켠 본인 휴대전화 번호는 승인 없이 쓸 수 있습니다. 이 번호로는 문자만 보낼 수 있고 알림톡은 보낼 수 없습니다. `+827012345678`, `07012345678`, `070-1234-5678` 형식을 모두 받습니다.",
    )
    to: str = Field(
        description="수신번호입니다. 국내 번호만 보낼 수 있습니다. 형식은 `from`과 같습니다."
    )
    type: CreateMessagesRequestType = Field(
        description="보낼 메시지의 종류입니다. 같은 이름의 필드에 내용을 넣으세요. - `text`: 문자 - `alimtalk`: 카카오 알림톡"
    )
    text: Optional[CreateMessagesRequestText] = Field(
        default=None, description="문자의 내용입니다. `type`이 `text`일 때 꼭 넣으세요."
    )
    alimtalk: Optional[CreateMessagesRequestAlimtalk] = Field(
        default=None,
        description="알림톡의 내용입니다. `type`이 `alimtalk`일 때 꼭 넣으세요. 본문은 템플릿이 정합니다.",
    )
    fallback: Optional[CreateMessagesRequestFallback] = Field(
        default=None,
        description="알림톡이 실패하면 대신 보낼 메시지입니다. 넣지 않으면 대신 보내지 않습니다. - `type`이 `alimtalk`일 때만 넣을 수 있습니다. - 대신 보낸 문자는 문자 요금이 나옵니다. - 카카오가 실패라고 알려 준 때만 보냅니다. 결과를 알 수 없으면 두 번 갈 수 있어 보내지 않습니다. - 요청한 뒤에 한도가 차거나 수신거부가 되면 보내지 않습니다. 대신 보냈는지는 알림톡의 `fallbackMessageId`로 확인하세요.",
    )
    managed_number: Optional[str] = Field(
        validation_alias="managedNumber",
        serialization_alias="managedNumber",
        default=None,
        description="어느 관리번호의 발송인지 나타내는 번호입니다. `from`과 명의가 다르면 보내지 않습니다.",
    )
