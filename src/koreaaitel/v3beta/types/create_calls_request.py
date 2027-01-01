from __future__ import annotations
import typing
from typing import Union
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from typing import Annotated
from pydantic import TypeAdapter
from typing import Dict
from .utils.base_model import BaseModel

CreateCallsRequestCallerIdMode = typing.Union[
    typing.Literal[
        "account_number", "shared_010", "original_caller", "customer_mobile"
    ],
    typing.Any,
]

CreateCallsRequestHandlerType = typing.Union[
    typing.Literal["voiceml", "agent", "call_flow", "sdk_agent"], typing.Any
]

CreateCallsRequestHandlerVoicemlMethod = typing.Union[
    typing.Literal["POST", "GET"], typing.Any
]

CreateCallsRequestHandlerVoicemlFallbackMethod = typing.Union[
    typing.Literal["POST", "GET"], typing.Any
]


class CreateCallsRequestHandlerVoiceml(BaseModel):
    """VoiceML을 줄 서버입니다. `type`이 `voiceml`일 때 꼭 넣으세요.

    :param url: 상대가 받으면 요청할 주소입니다. 통화를 어떻게 진행할지 적은 VoiceML로 답해야 합니다. 한글과 공백은 인코딩하세요. 내부망 주소는 쓸 수 없습니다.
    :type url: str
    :param method: `url`에 요청할 방법입니다. 생략하면 `POST`입니다. - `POST`: 값을 본문에 넣어 보냅니다. - `GET`: 값을 쿼리에 넣어 보냅니다., defaults to None
    :type method: CreateCallsRequestHandlerVoicemlMethod, optional
    :param fallback_url: `url` 요청이 실패하거나 응답을 VoiceML로 읽을 수 없을 때 대신 요청할 주소입니다., defaults to None
    :type fallback_url: str, optional
    :param fallback_method: `fallbackUrl`에 요청할 방법입니다. 생략하면 `POST`입니다. `fallbackUrl` 없이 넣을 수 없습니다. - `POST`: 값을 본문에 넣어 보냅니다. - `GET`: 값을 쿼리에 넣어 보냅니다., defaults to None
    :type fallback_method: CreateCallsRequestHandlerVoicemlFallbackMethod, optional
    """

    url: str = Field(
        description="상대가 받으면 요청할 주소입니다. 통화를 어떻게 진행할지 적은 VoiceML로 답해야 합니다. 한글과 공백은 인코딩하세요. 내부망 주소는 쓸 수 없습니다."
    )
    method: Optional[CreateCallsRequestHandlerVoicemlMethod] = Field(
        default=None,
        description="`url`에 요청할 방법입니다. 생략하면 `POST`입니다. - `POST`: 값을 본문에 넣어 보냅니다. - `GET`: 값을 쿼리에 넣어 보냅니다.",
    )
    fallback_url: Optional[str] = Field(
        validation_alias="fallbackUrl",
        serialization_alias="fallbackUrl",
        default=None,
        description="`url` 요청이 실패하거나 응답을 VoiceML로 읽을 수 없을 때 대신 요청할 주소입니다.",
    )
    fallback_method: Optional[CreateCallsRequestHandlerVoicemlFallbackMethod] = Field(
        validation_alias="fallbackMethod",
        serialization_alias="fallbackMethod",
        default=None,
        description="`fallbackUrl`에 요청할 방법입니다. 생략하면 `POST`입니다. `fallbackUrl` 없이 넣을 수 없습니다. - `POST`: 값을 본문에 넣어 보냅니다. - `GET`: 값을 쿼리에 넣어 보냅니다.",
    )


# Union type for CreateCallsRequestHandlerAgentVariablesValue
# Pydantic will attempt to validate against each type in order
CreateCallsRequestHandlerAgentVariablesValue = Union[str, float, bool]
# TypeAdapter for runtime validation of CreateCallsRequestHandlerAgentVariablesValue
# This allows validation of Union types which are not directly instantiable
from pydantic import TypeAdapter

CreateCallsRequestHandlerAgentVariablesValue_adapter: TypeAdapter[Any] = TypeAdapter(
    CreateCallsRequestHandlerAgentVariablesValue
)


class CreateCallsRequestHandlerAgent(BaseModel):
    """AI 에이전트입니다. `type`이 `agent`일 때 꼭 넣으세요.

    :param agent_id: 콘솔에서 만든 에이전트의 ID입니다.
    :type agent_id: str
    :param instruction: 이번 통화에서만 따를 지시입니다. 최대 4,000자입니다. 저장된 에이전트 설정은 바뀌지 않습니다., defaults to None
    :type instruction: str, optional
    :param variables: 이번 통화에서 에이전트가 쓸 값입니다. 50개, 전체 8KB까지입니다. 에이전트 지시문의 `{{이름}}` 자리에 들어갑니다. 지시문에 자리가 없어도 에이전트는 이 값을 참고합니다. 이름은 영문, 숫자, `_`만 쓸 수 있고 숫자로 시작할 수 없습니다., defaults to None
    :type variables: Dict[str, CreateCallsRequestHandlerAgentVariablesValue], optional
    """

    agent_id: str = Field(
        validation_alias="agentId",
        serialization_alias="agentId",
        description="콘솔에서 만든 에이전트의 ID입니다.",
    )
    instruction: Optional[str] = Field(
        default=None,
        description="이번 통화에서만 따를 지시입니다. 최대 4,000자입니다. 저장된 에이전트 설정은 바뀌지 않습니다.",
    )
    variables: Optional[Dict[str, CreateCallsRequestHandlerAgentVariablesValue]] = (
        Field(
            default=None,
            description="이번 통화에서 에이전트가 쓸 값입니다. 50개, 전체 8KB까지입니다. 에이전트 지시문의 `{{이름}}` 자리에 들어갑니다. 지시문에 자리가 없어도 에이전트는 이 값을 참고합니다. 이름은 영문, 숫자, `_`만 쓸 수 있고 숫자로 시작할 수 없습니다.",
        )
    )


# Union type for CreateCallsRequestHandlerCallFlowVariablesValue
# Pydantic will attempt to validate against each type in order
CreateCallsRequestHandlerCallFlowVariablesValue = Union[str, float, bool]
# TypeAdapter for runtime validation of CreateCallsRequestHandlerCallFlowVariablesValue
# This allows validation of Union types which are not directly instantiable
from pydantic import TypeAdapter

CreateCallsRequestHandlerCallFlowVariablesValue_adapter: TypeAdapter[Any] = TypeAdapter(
    CreateCallsRequestHandlerCallFlowVariablesValue
)


class CreateCallsRequestHandlerCallFlow(BaseModel):
    """콜 플로우입니다. `type`이 `call_flow`일 때 꼭 넣으세요.

    :param call_flow_id: 콘솔에서 만든 콜 플로우의 ID입니다.
    :type call_flow_id: str
    :param variables: 콜 플로우의 `{{이름}}` 자리에 채울 값입니다. 50개, 전체 8KB까지입니다. 이름은 영문, 숫자, `_`만 쓸 수 있고 숫자로 시작할 수 없습니다. 넣지 않은 값은 빈칸이 됩니다. 통화 중에 저절로 채워지는 이름은 쓸 수 없습니다. - `caller`, `callee`, `http_status` - `recording_url`, `recording_duration`, `dial_status`, defaults to None
    :type variables: Dict[str, CreateCallsRequestHandlerCallFlowVariablesValue], optional
    """

    call_flow_id: str = Field(
        validation_alias="callFlowId",
        serialization_alias="callFlowId",
        description="콘솔에서 만든 콜 플로우의 ID입니다.",
    )
    variables: Optional[Dict[str, CreateCallsRequestHandlerCallFlowVariablesValue]] = (
        Field(
            default=None,
            description="콜 플로우의 `{{이름}}` 자리에 채울 값입니다. 50개, 전체 8KB까지입니다. 이름은 영문, 숫자, `_`만 쓸 수 있고 숫자로 시작할 수 없습니다. 넣지 않은 값은 빈칸이 됩니다. 통화 중에 저절로 채워지는 이름은 쓸 수 없습니다. - `caller`, `callee`, `http_status` - `recording_url`, `recording_duration`, `dial_status`",
        )
    )


class CreateCallsRequestHandlerSdkAgent(BaseModel):
    """번호 없이 연결한 SDK 에이전트입니다. - `from`을 넣었으면 넣지 마세요. 그 번호에 연결된 에이전트가 처리합니다. - `from` 없이 `shared_010`으로 걸 때는 꼭 넣으세요.

    :param sdk_agent_id: 번호 없이 연결한 에이전트의 ID입니다. Agent SDK로 연결할 때 내가 정한 값입니다.
    :type sdk_agent_id: str
    """

    sdk_agent_id: str = Field(
        validation_alias="sdkAgentId",
        serialization_alias="sdkAgentId",
        description="번호 없이 연결한 에이전트의 ID입니다. Agent SDK로 연결할 때 내가 정한 값입니다.",
    )


class CreateCallsRequestHandler(BaseModel):
    """상대가 받은 뒤 통화를 처리할 곳입니다. `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요. `sdk_agent`는 `from`이 있으면 `type`만 넣습니다.

    :param type: 통화를 처리할 곳의 종류입니다. - `voiceml`: 내 서버가 VoiceML로 처리합니다. - `agent`: 콘솔에서 만든 AI 에이전트가 처리합니다. - `call_flow`: 콘솔에서 만든 콜 플로우가 처리합니다. - `sdk_agent`: Agent SDK로 연결한 내 에이전트가 처리합니다. `callerIdMode`가 `original_caller`나 `customer_mobile`이면 지금은 `voiceml`만 됩니다.
    :type type: CreateCallsRequestHandlerType
    :param voiceml: VoiceML을 줄 서버입니다. `type`이 `voiceml`일 때 꼭 넣으세요., defaults to None
    :type voiceml: CreateCallsRequestHandlerVoiceml, optional
    :param agent: AI 에이전트입니다. `type`이 `agent`일 때 꼭 넣으세요., defaults to None
    :type agent: CreateCallsRequestHandlerAgent, optional
    :param call_flow: 콜 플로우입니다. `type`이 `call_flow`일 때 꼭 넣으세요., defaults to None
    :type call_flow: CreateCallsRequestHandlerCallFlow, optional
    :param sdk_agent: 번호 없이 연결한 SDK 에이전트입니다. - `from`을 넣었으면 넣지 마세요. 그 번호에 연결된 에이전트가 처리합니다. - `from` 없이 `shared_010`으로 걸 때는 꼭 넣으세요., defaults to None
    :type sdk_agent: CreateCallsRequestHandlerSdkAgent, optional
    """

    type: CreateCallsRequestHandlerType = Field(
        description="통화를 처리할 곳의 종류입니다. - `voiceml`: 내 서버가 VoiceML로 처리합니다. - `agent`: 콘솔에서 만든 AI 에이전트가 처리합니다. - `call_flow`: 콘솔에서 만든 콜 플로우가 처리합니다. - `sdk_agent`: Agent SDK로 연결한 내 에이전트가 처리합니다. `callerIdMode`가 `original_caller`나 `customer_mobile`이면 지금은 `voiceml`만 됩니다."
    )
    voiceml: Optional[CreateCallsRequestHandlerVoiceml] = Field(
        default=None,
        description="VoiceML을 줄 서버입니다. `type`이 `voiceml`일 때 꼭 넣으세요.",
    )
    agent: Optional[CreateCallsRequestHandlerAgent] = Field(
        default=None,
        description="AI 에이전트입니다. `type`이 `agent`일 때 꼭 넣으세요.",
    )
    call_flow: Optional[CreateCallsRequestHandlerCallFlow] = Field(
        validation_alias="callFlow",
        serialization_alias="callFlow",
        default=None,
        description="콜 플로우입니다. `type`이 `call_flow`일 때 꼭 넣으세요.",
    )
    sdk_agent: Optional[CreateCallsRequestHandlerSdkAgent] = Field(
        validation_alias="sdkAgent",
        serialization_alias="sdkAgent",
        default=None,
        description="번호 없이 연결한 SDK 에이전트입니다. - `from`을 넣었으면 넣지 마세요. 그 번호에 연결된 에이전트가 처리합니다. - `from` 없이 `shared_010`으로 걸 때는 꼭 넣으세요.",
    )


CreateCallsRequestMachineDetection = typing.Union[
    typing.Literal["notify", "hang_up"], typing.Any
]

CreateCallsRequestStatusCallbackEventsItem = typing.Union[
    typing.Literal["initiated", "ringing", "answered", "completed", "transfer"],
    typing.Any,
]


class CreateCallsRequestStatusCallback(BaseModel):
    """통화 상태가 바뀔 때마다 알림을 받을 곳입니다. 알림의 내용과 확인 방법은 [통화 상태 웹훅](https://koreaaitel.com/docs/webhooks/status)에 있습니다. 알림이 오지 않을 수도 있는 통화는 통화 조회로 확인하세요. - 고객이 걸어 오지 않아 `expired`가 된 통화 - 고객이 걸어 왔지만 우리 쪽 오류로 이어 걸지 못한 통화 - 결과를 알 수 없어 나중에 정리된 통화. 걸고 40분이 지나도 알림이 없으면 조회하세요.

    :param url: 알림을 받을 주소입니다. 내부망 주소는 쓸 수 없습니다.
    :type url: str
    :param events: 받을 알림입니다. 생략하면 `transfer`를 뺀 네 가지를 모두 받습니다. - `initiated`: 걸기 시작함 - `ringing`: 연결하는 중 - `answered`: 상대가 받음 - `completed`: 통화가 끝남. 받지 않은 통화와 걸지 못한 통화도 포함합니다. - `transfer`: 통화를 다른 곳으로 전환함, defaults to None
    :type events: List[CreateCallsRequestStatusCallbackEventsItem], optional
    """

    url: str = Field(
        description="알림을 받을 주소입니다. 내부망 주소는 쓸 수 없습니다."
    )
    events: Optional[List[CreateCallsRequestStatusCallbackEventsItem]] = Field(
        default=None,
        description="받을 알림입니다. 생략하면 `transfer`를 뺀 네 가지를 모두 받습니다. - `initiated`: 걸기 시작함 - `ringing`: 연결하는 중 - `answered`: 상대가 받음 - `completed`: 통화가 끝남. 받지 않은 통화와 걸지 못한 통화도 포함합니다. - `transfer`: 통화를 다른 곳으로 전환함",
    )


class CreateCallsRequest(BaseModel):
    """CreateCallsRequest

    :param to: 전화를 받을 번호입니다. `+821012345678`, `01012345678`, `010-1234-5678`, `15880000` 형식을 모두 받습니다. 해외 번호는 `+`로 시작해야 합니다. - `from`이 국내 번호이면 해외로 걸 때 계정 승인이 필요합니다. - `from`이 `+1` 번호이면 미국과 캐나다로만 걸 수 있습니다.
    :type to: str
    :param from_: 발신번호입니다. 형식은 `to`와 같습니다. 응답의 `from`에도 이 번호가 나옵니다. 보통 이 계정의 번호를 넣습니다. 다른 번호로 걸려면 `callerIdMode`를 함께 넣으세요. [통화 발신번호 표기](https://koreaaitel.com/docs/presentation-numbers)를 연결한 번호이면 상대에게 그 표기 번호가 보입니다. 응답에는 나오지 않습니다., defaults to None
    :type from_: str, optional
    :param caller_id_mode: 상대에게 어떤 번호를 표시할지입니다. 생략하면 `account_number`입니다. - `account_number`: 이 계정의 번호. `from`을 꼭 넣으세요. - `shared_010`: 공용 010 번호 중 하나. 표시된 번호는 `presentedFrom`에 있습니다. 다른 방식은 `presentedFrom`이 `null`입니다. `from`은 생략할 수 있습니다. - `original_caller`: 걸려 온 통화의 발신자 번호. `from` 대신 `callToken`을 넣으세요. - `customer_mobile`: 내 서비스를 쓰는 고객의 휴대전화 번호. `from`에 그 010 번호를 넣으세요. `account_number`가 아닌 방식은 계정마다 먼저 열어야 하고, 국내 번호로만 걸 수 있습니다. **`original_caller`로 걸 때** - 걸려 온 통화와 따로 새 통화를 겁니다. 두 통화는 저절로 이어지지 않습니다. - 두 통화의 소리를 잇는 일은 내 서버에서 해야 합니다. [CallToken](https://koreaaitel.com/docs/call-token)을 참고하세요. **`customer_mobile`로 걸 때** 1. 응답의 `status`는 `awaiting_caller`이고 접속번호는 `callerAccess`에 있습니다. 2. 접속번호를 고객에게 보여 주세요. 고객은 `from` 휴대전화로 3분 안에 접속번호로 걸어야 합니다. 3. 고객이 걸면 확인한 뒤 같은 `callId`로 `to`에 겁니다. 걸지 않으면 `expired`로 끝납니다. `shared_010`에 이 계정의 번호를 `from`으로 넣으면 그 번호의 통화로 남습니다. 생략하면 응답의 `from`에도 공용 010 번호가 나옵니다., defaults to None
    :type caller_id_mode: CreateCallsRequestCallerIdMode, optional
    :param call_token: 걸려 온 통화의 웹훅에서 받은 `CallToken`입니다. `callerIdMode`가 `original_caller`일 때만 넣습니다. 그 통화가 이어지는 동안에만 쓸 수 있습니다. 표시할 번호는 이 값으로 정해집니다., defaults to None
    :type call_token: str, optional
    :param handler: 상대가 받은 뒤 통화를 처리할 곳입니다. `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요. `sdk_agent`는 `from`이 있으면 `type`만 넣습니다.
    :type handler: CreateCallsRequestHandler
    :param ring_timeout_seconds: 상대가 받기를 기다리는 시간(초)입니다. 1~600이고 생략하면 30입니다. 지나면 `no_answer`로 끝납니다., defaults to None
    :type ring_timeout_seconds: int, optional
    :param max_duration_seconds: 최대 통화 시간(초)입니다. 30~43200이고, 생략하면 제한하지 않습니다. 상대가 받은 때부터 셉니다. 대기와 전환 중에도 셉니다. 실제로는 몇 초 차이가 날 수 있습니다. 시간이 되면 안내 없이 끊고 `hangup.cause`는 `max_duration_reached`입니다., defaults to None
    :type max_duration_seconds: int, optional
    :param send_digits: 상대가 받으면 누를 번호입니다. 내선이나 ARS 메뉴로 연결할 때 씁니다. 최대 32자입니다. - `0`~`9`, `*`, `#`: 누를 번호. 하나는 꼭 있어야 합니다. `#`은 상대 ARS가 요구할 때만 넣으세요. - `w`: 0.5초 기다림. 첫 번호를 놓치지 않게 앞에 넣는 것이 좋습니다. 다 누른 뒤에 `handler`가 시작합니다. 누르지 못해도 통화는 이어집니다. `machineDetection`과 함께 쓸 수 없습니다. 누른 번호는 응답과 통화 기록에 남지 않습니다., defaults to None
    :type send_digits: str, optional
    :param record: 이 통화를 녹음할지입니다. 생략하면 다음 설정을 따릅니다. - `from`에 내 번호를 넣었으면 그 번호의 설정 - `original_caller`와 `customer_mobile`은 고객의 전화가 들어온 내 번호의 설정 - `from` 없는 `shared_010`은 계정의 설정 계정의 통화 녹음이 꺼져 있으면 `true`여도 녹음하지 않습니다. 실제로 녹음하는지는 응답의 `recording.enabled`에 있습니다., defaults to None
    :type record: bool, optional
    :param machine_detection: 자동응답기나 음성사서함이 받았는지 감지합니다. 생략하면 감지하지 않습니다. 부가서비스를 켜야 합니다. - `notify`: 결과만 알립니다. 통화는 계속됩니다. 결과는 `answeredBy`에 있습니다. - `hang_up`: 자동응답기나 음성사서함이면 끊습니다., defaults to None
    :type machine_detection: CreateCallsRequestMachineDetection, optional
    :param metadata: 통화에 붙여 둘 값입니다. 주문번호처럼 이 통화가 무엇인지 적어 둘 때 씁니다. 통화 하나를 조회할 때 그대로 돌려줍니다. 통화 목록에는 없고, 이 값으로 찾을 수 없습니다. - 50개, 전체 8KB까지입니다. - 이름은 1~40자, 값은 500자까지의 문자열입니다. - 만든 뒤에는 바꿀 수 없습니다. 통화 기록과 함께 12개월 뒤 지웁니다., defaults to None
    :type metadata: Dict[str, str], optional
    :param status_callback: 통화 상태가 바뀔 때마다 알림을 받을 곳입니다. 알림의 내용과 확인 방법은 [통화 상태 웹훅](https://koreaaitel.com/docs/webhooks/status)에 있습니다. 알림이 오지 않을 수도 있는 통화는 통화 조회로 확인하세요. - 고객이 걸어 오지 않아 `expired`가 된 통화 - 고객이 걸어 왔지만 우리 쪽 오류로 이어 걸지 못한 통화 - 결과를 알 수 없어 나중에 정리된 통화. 걸고 40분이 지나도 알림이 없으면 조회하세요., defaults to None
    :type status_callback: CreateCallsRequestStatusCallback, optional
    """

    to: str = Field(
        description="전화를 받을 번호입니다. `+821012345678`, `01012345678`, `010-1234-5678`, `15880000` 형식을 모두 받습니다. 해외 번호는 `+`로 시작해야 합니다. - `from`이 국내 번호이면 해외로 걸 때 계정 승인이 필요합니다. - `from`이 `+1` 번호이면 미국과 캐나다로만 걸 수 있습니다."
    )
    from_: Optional[str] = Field(
        validation_alias="from",
        serialization_alias="from",
        default=None,
        description="발신번호입니다. 형식은 `to`와 같습니다. 응답의 `from`에도 이 번호가 나옵니다. 보통 이 계정의 번호를 넣습니다. 다른 번호로 걸려면 `callerIdMode`를 함께 넣으세요. [통화 발신번호 표기](https://koreaaitel.com/docs/presentation-numbers)를 연결한 번호이면 상대에게 그 표기 번호가 보입니다. 응답에는 나오지 않습니다.",
    )
    caller_id_mode: Optional[CreateCallsRequestCallerIdMode] = Field(
        validation_alias="callerIdMode",
        serialization_alias="callerIdMode",
        default=None,
        description="상대에게 어떤 번호를 표시할지입니다. 생략하면 `account_number`입니다. - `account_number`: 이 계정의 번호. `from`을 꼭 넣으세요. - `shared_010`: 공용 010 번호 중 하나. 표시된 번호는 `presentedFrom`에 있습니다. 다른 방식은 `presentedFrom`이 `null`입니다. `from`은 생략할 수 있습니다. - `original_caller`: 걸려 온 통화의 발신자 번호. `from` 대신 `callToken`을 넣으세요. - `customer_mobile`: 내 서비스를 쓰는 고객의 휴대전화 번호. `from`에 그 010 번호를 넣으세요. `account_number`가 아닌 방식은 계정마다 먼저 열어야 하고, 국내 번호로만 걸 수 있습니다. **`original_caller`로 걸 때** - 걸려 온 통화와 따로 새 통화를 겁니다. 두 통화는 저절로 이어지지 않습니다. - 두 통화의 소리를 잇는 일은 내 서버에서 해야 합니다. [CallToken](https://koreaaitel.com/docs/call-token)을 참고하세요. **`customer_mobile`로 걸 때** 1. 응답의 `status`는 `awaiting_caller`이고 접속번호는 `callerAccess`에 있습니다. 2. 접속번호를 고객에게 보여 주세요. 고객은 `from` 휴대전화로 3분 안에 접속번호로 걸어야 합니다. 3. 고객이 걸면 확인한 뒤 같은 `callId`로 `to`에 겁니다. 걸지 않으면 `expired`로 끝납니다. `shared_010`에 이 계정의 번호를 `from`으로 넣으면 그 번호의 통화로 남습니다. 생략하면 응답의 `from`에도 공용 010 번호가 나옵니다.",
    )
    call_token: Optional[str] = Field(
        validation_alias="callToken",
        serialization_alias="callToken",
        default=None,
        description="걸려 온 통화의 웹훅에서 받은 `CallToken`입니다. `callerIdMode`가 `original_caller`일 때만 넣습니다. 그 통화가 이어지는 동안에만 쓸 수 있습니다. 표시할 번호는 이 값으로 정해집니다.",
    )
    handler: CreateCallsRequestHandler = Field(
        description="상대가 받은 뒤 통화를 처리할 곳입니다. `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요. `sdk_agent`는 `from`이 있으면 `type`만 넣습니다."
    )
    ring_timeout_seconds: Optional[int] = Field(
        validation_alias="ringTimeoutSeconds",
        serialization_alias="ringTimeoutSeconds",
        default=None,
        description="상대가 받기를 기다리는 시간(초)입니다. 1~600이고 생략하면 30입니다. 지나면 `no_answer`로 끝납니다.",
    )
    max_duration_seconds: Optional[int] = Field(
        validation_alias="maxDurationSeconds",
        serialization_alias="maxDurationSeconds",
        default=None,
        description="최대 통화 시간(초)입니다. 30~43200이고, 생략하면 제한하지 않습니다. 상대가 받은 때부터 셉니다. 대기와 전환 중에도 셉니다. 실제로는 몇 초 차이가 날 수 있습니다. 시간이 되면 안내 없이 끊고 `hangup.cause`는 `max_duration_reached`입니다.",
    )
    send_digits: Optional[str] = Field(
        validation_alias="sendDigits",
        serialization_alias="sendDigits",
        default=None,
        description="상대가 받으면 누를 번호입니다. 내선이나 ARS 메뉴로 연결할 때 씁니다. 최대 32자입니다. - `0`~`9`, `*`, `#`: 누를 번호. 하나는 꼭 있어야 합니다. `#`은 상대 ARS가 요구할 때만 넣으세요. - `w`: 0.5초 기다림. 첫 번호를 놓치지 않게 앞에 넣는 것이 좋습니다. 다 누른 뒤에 `handler`가 시작합니다. 누르지 못해도 통화는 이어집니다. `machineDetection`과 함께 쓸 수 없습니다. 누른 번호는 응답과 통화 기록에 남지 않습니다.",
    )
    record: Optional[bool] = Field(
        default=None,
        description="이 통화를 녹음할지입니다. 생략하면 다음 설정을 따릅니다. - `from`에 내 번호를 넣었으면 그 번호의 설정 - `original_caller`와 `customer_mobile`은 고객의 전화가 들어온 내 번호의 설정 - `from` 없는 `shared_010`은 계정의 설정 계정의 통화 녹음이 꺼져 있으면 `true`여도 녹음하지 않습니다. 실제로 녹음하는지는 응답의 `recording.enabled`에 있습니다.",
    )
    machine_detection: Optional[CreateCallsRequestMachineDetection] = Field(
        validation_alias="machineDetection",
        serialization_alias="machineDetection",
        default=None,
        description="자동응답기나 음성사서함이 받았는지 감지합니다. 생략하면 감지하지 않습니다. 부가서비스를 켜야 합니다. - `notify`: 결과만 알립니다. 통화는 계속됩니다. 결과는 `answeredBy`에 있습니다. - `hang_up`: 자동응답기나 음성사서함이면 끊습니다.",
    )
    metadata: Optional[Dict[str, str]] = Field(
        default=None,
        description="통화에 붙여 둘 값입니다. 주문번호처럼 이 통화가 무엇인지 적어 둘 때 씁니다. 통화 하나를 조회할 때 그대로 돌려줍니다. 통화 목록에는 없고, 이 값으로 찾을 수 없습니다. - 50개, 전체 8KB까지입니다. - 이름은 1~40자, 값은 500자까지의 문자열입니다. - 만든 뒤에는 바꿀 수 없습니다. 통화 기록과 함께 12개월 뒤 지웁니다.",
    )
    status_callback: Optional[CreateCallsRequestStatusCallback] = Field(
        validation_alias="statusCallback",
        serialization_alias="statusCallback",
        default=None,
        description="통화 상태가 바뀔 때마다 알림을 받을 곳입니다. 알림의 내용과 확인 방법은 [통화 상태 웹훅](https://koreaaitel.com/docs/webhooks/status)에 있습니다. 알림이 오지 않을 수도 있는 통화는 통화 조회로 확인하세요. - 고객이 걸어 오지 않아 `expired`가 된 통화 - 고객이 걸어 왔지만 우리 쪽 오류로 이어 걸지 못한 통화 - 결과를 알 수 없어 나중에 정리된 통화. 걸고 40분이 지나도 알림이 없으면 조회하세요.",
    )
