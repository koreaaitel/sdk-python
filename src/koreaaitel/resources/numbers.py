from __future__ import annotations

from typing import Literal

from typing_extensions import Required, TypedDict

from .._resource import AsyncAPIResource, SyncAPIResource
from .._utils import strip_not_given
from ..types.number import NumberListItem, NumberUpdateResponse, ProvisionedPhoneNumber, RoutingType


def _create_body(
    webhook_url: str | None,
    webhook_method: Literal["POST", "GET"] | None,
    webhook_headers: dict[str, str] | None,
    status_callback: str | None,
    status_callback_events: str | None,
    sip: SipTarget | None = None,
    number: str | None = None,
    stream_url: str | None = None,
    stream_auth_token: str | None = None,
) -> dict[str, object]:
    return strip_not_given({
        "webhookUrl": webhook_url,
        "webhookMethod": webhook_method,
        "webhookHeaders": webhook_headers,
        "statusCallback": status_callback,
        "statusCallbackEvents": status_callback_events,
        "sip": _sip_body(sip) if sip is not None else None,
        "number": number,
        "streamUrl": stream_url,
        "streamAuthToken": stream_auth_token,
    })


class SipTarget(TypedDict, total=False):
    """발급과 함께 SIP 로 연결할 착신 주소. ``uri`` 만 필수입니다."""

    uri: Required[str]
    """착신을 보낼 SIP 주소. 예: ``sip:proj_abc@sip.api.openai.com;transport=tls``"""
    transport: Literal["udp", "tls"]
    """시그널링 전송 방식. 기본 ``udp``."""
    media_crypto: Literal["rtp", "sdes"]
    """음성 암호화. ``sdes`` 는 ``transport='tls'`` 일 때만. 기본 ``rtp``."""
    endpoint_name: str
    """새로 만들 엔드포인트 이름. 없으면 「070 <번호>」."""


def _sip_body(sip: SipTarget) -> dict[str, object]:
    return strip_not_given({
        "uri": sip.get("uri"),
        "transport": sip.get("transport"),
        "mediaCrypto": sip.get("media_crypto"),
        "endpointName": sip.get("endpoint_name"),
    })


def _update_body(
    webhook_url: str | None,
    webhook_method: Literal["POST", "GET"] | None,
    webhook_headers: dict[str, str] | None,
    call_context_url: str | None,
    routing_type: RoutingType | None,
    agent_id: str | None,
    call_flow_id: str | None,
    forward_to: str | None,
    sip_endpoint_id: str | None,
    sip_credential_id: str | None,
    status_callback: str | None,
    status_callback_events: str | None,
    dictionary_id: str | None,
    stream_url: str | None = None,
    stream_auth_token: str | None = None,
    fax_enabled: bool | None = None,
) -> dict[str, object]:
    return strip_not_given({
        "routingType": routing_type,
        "agentId": agent_id,
        "callFlowId": call_flow_id,
        "forwardTo": forward_to,
        "sipEndpointId": sip_endpoint_id,
        "sipCredentialId": sip_credential_id,
        "streamUrl": stream_url,
        "streamAuthToken": stream_auth_token,
        "webhookUrl": webhook_url,
        "webhookMethod": webhook_method,
        "webhookHeaders": webhook_headers,
        "callContextUrl": call_context_url,
        "statusCallback": status_callback,
        "statusCallbackEvents": status_callback_events,
        "dictionaryId": dictionary_id,
        "faxEnabled": fax_enabled,
    })


class Numbers(SyncAPIResource):
    """전화번호(Numbers) 리소스."""

    def create(self, *, webhook_url: str | None = None,
               webhook_method: Literal["POST", "GET"] | None = None,
               webhook_headers: dict[str, str] | None = None,
               status_callback: str | None = None,
               status_callback_events: str | None = None,
               sip: SipTarget | None = None,
               number: str | None = None,
               stream_url: str | None = None,
               stream_auth_token: str | None = None,
               extra_headers: dict[str, str] | None = None,
               extra_query: dict[str, object] | None = None, timeout: float | None = None) -> ProvisionedPhoneNumber:
        """PSTN 번호를 발급합니다.

        번호 풀에서 자동으로 번호를 발급합니다. 원하는 번호가 있으면 :meth:`available` 로 후보를 보고
        ``number`` 로 지정합니다. 그사이 다른 계정이 가져가면 ConflictError(``NUMBER_UNAVAILABLE``)입니다.

        웹훅으로 받으려면 ``webhook_url`` 을, SIP 로 받으려면 ``sip`` 을 줍니다. ``sip`` 을 주면 요청 한 번으로
        SIP 엔드포인트·라우트를 만들고(같은 주소의 엔드포인트가 있으면 재사용) 번호를 연결합니다.
        웹훅 서버 없이 WebSocket 으로 바로 받으려면 ``stream_url``(``wss://``)을 줍니다(routing_type='stream').
        셋 다 주지 않으면 routing_type='webhook' 이고 webhook_url 이 비어 있어, 이어서 update() 로 착신 라우팅을 지정하세요.

        회선 수 한도 안이면 문자 발신번호로도 자동 등록되며, 결과는 ``sms_sender`` 에 실립니다.
        ``sms_sender.registered`` 가 False 여도 발급은 성공입니다 — 그 번호로 문자를 보내려면
        ``reason`` 을 해결한 뒤 ``sender_numbers.create()`` 로 등록하세요.

        Args:
            webhook_url: 수신 전화 처리용 Webhook URL.
            webhook_method: 'POST' 또는 'GET'.
            webhook_headers: Webhook 호출 시 덧붙일 헤더. 키는 'X-' 로 시작해야 합니다.
            status_callback: 수신 통화 상태 통지 URL.
            status_callback_events: 구독할 상태 이벤트(공백 구분).
            sip: 발급과 함께 SIP 로 연결할 착신 주소 ``{"uri", "transport", "media_crypto", "endpoint_name"}``.
                webhook_url·webhook_headers 와 함께 줄 수 없습니다.
            number: 직접 고른 070 번호(:meth:`available` 결과). 없으면 자동 배정.
            stream_url: 발급과 함께 routing_type 을 'stream' 으로 둘 WebSocket 주소(``wss://`` 만).
                걸려 온 전화가 웹훅·VoiceML 없이 그 WebSocket 에 Stream 프로토콜로 연결됩니다.
                webhook_url·webhook_headers·sip 와 함께 줄 수 없습니다.
            stream_auth_token: stream 연결 업그레이드 요청에 ``Authorization: Bearer <토큰>`` 으로 실을 토큰.
                stream_url 과 함께만 줄 수 있고, 응답에는 끝 4자리(``stream_auth_token_hint``)만 돌아옵니다.
            extra_headers: 추가 HTTP 헤더.
            extra_query: 추가 쿼리 파라미터.
            timeout: 이 요청의 타임아웃 (초).

        Returns:
            등록된 PhoneNumber 객체.

        Raises:
            ConflictError: 법인 인증 미완료, 또는 지정한 number 를 지금 발급할 수 없음.
            UnprocessableEntityError: 번호 할당량 초과.
            ServiceUnavailableError: 발급 가능한 번호 없음.
        """
        body = _create_body(webhook_url, webhook_method, webhook_headers,
                            status_callback, status_callback_events, sip, number,
                            stream_url, stream_auth_token)
        return self._client._post(
            f"{self._base_path}/numbers", body=body if body else None, cast_to=ProvisionedPhoneNumber,
            extra_headers=extra_headers, extra_query=extra_query, timeout=timeout,
        )

    def available(self, *, contains: str | None = None, limit: int | None = None,
                  extra_headers: dict[str, str] | None = None, extra_query: dict[str, object] | None = None,
                  timeout: float | None = None) -> list[str]:
        """지금 골라서 발급할 수 있는 070 번호 후보를 조회합니다(최대 20개, 가장 오래 쉰 번호부터).

        고른 번호는 ``create(number=...)`` 로 발급합니다. 후보를 잡아 두지 않으므로 그사이 다른 계정이
        가져갈 수 있습니다. 최근 30일 안에 다른 계정이 반납한 번호는 나오지 않습니다.

        Args:
            contains: 번호에 포함될 숫자 2~8자리 (예: ``"1234"``).
            limit: 돌려줄 최대 개수 (1~20).
            extra_headers: 추가 HTTP 헤더.
            extra_query: 추가 쿼리 파라미터.
            timeout: 이 요청의 타임아웃 (초).

        Returns:
            070 번호 문자열 리스트.
        """
        from .._models import BaseModel

        class _Item(BaseModel):
            number: str

        class _AvailableResponse(BaseModel):
            data: list[_Item]

        query = {**strip_not_given({"contains": contains, "limit": limit}), **(extra_query or {})}
        result = self._client._get(
            f"{self._base_path}/numbers/available", cast_to=_AvailableResponse,
            extra_headers=extra_headers, extra_query=query or None, timeout=timeout,
        )
        return [item.number for item in result.data]

    def list(self, *, extra_headers: dict[str, str] | None = None, extra_query: dict[str, object] | None = None,
             timeout: float | None = None) -> list[NumberListItem]:
        """등록된 번호 목록을 조회합니다.

        페이지네이션과 필터가 없으며 계정이 보유한 번호가 한 번에 전부 반환됩니다.

        Args:
            extra_headers: 추가 HTTP 헤더.
            extra_query: 추가 쿼리 파라미터.
            timeout: 이 요청의 타임아웃 (초).

        Returns:
            NumberListItem 리스트.
        """
        from .._models import BaseModel

        class _NumbersResponse(BaseModel):
            data: list[NumberListItem]

        result = self._client._get(
            f"{self._base_path}/numbers", cast_to=_NumbersResponse,
            extra_headers=extra_headers, extra_query=extra_query, timeout=timeout,
        )
        return result.data

    def update(self, number: str, *, routing_type: RoutingType | None = None,
               agent_id: str | None = None,
               call_flow_id: str | None = None,
               forward_to: str | None = None,
               sip_endpoint_id: str | None = None,
               sip_credential_id: str | None = None,
               webhook_url: str | None = None,
               webhook_method: Literal["POST", "GET"] | None = None,
               webhook_headers: dict[str, str] | None = None,
               call_context_url: str | None = None,
               status_callback: str | None = None,
               status_callback_events: str | None = None,
               dictionary_id: str | None = None,
               stream_url: str | None = None,
               stream_auth_token: str | None = None,
               fax_enabled: bool | None = None,
               extra_headers: dict[str, str] | None = None, extra_query: dict[str, object] | None = None,
               timeout: float | None = None) -> NumberUpdateResponse:
        """등록된 번호의 설정을 수정합니다.

        착신 라우팅(webhook/agent/callflow/forward/sip/softphone/stream)과 webhook, 상태 통지,
        받아쓰기 사전을 변경할 수 있습니다. 보낸 필드만 반영되고 생략한 필드는 유지됩니다.

        라우팅을 바꾸면 다른 라우팅 필드는 서버에서 자동으로 비워집니다. 예를 들어
        'agent' 에서 'webhook' 으로 되돌리면 agent_id 가 null 이 되므로, 다시 'agent' 로
        돌아갈 때 agent_id 를 새로 지정해야 합니다.

        Args:
            number: 수정할 전화번호.
            routing_type: 착신 라우팅 모드.
            agent_id: routing_type='agent' 일 때 필수. 같은 계정의 에이전트 id.
            call_flow_id: routing_type='callflow' 일 때 필수. 같은 계정의 콜 플로우 id.
            forward_to: routing_type='forward' 일 때 필수. 같은 계정이 보유한 번호.
            sip_endpoint_id: routing_type='sip' 일 때 필수. SipEndpoint id.
            sip_credential_id: routing_type='softphone' 일 때 필수. 등록 단말의 credential id.
            stream_url: routing_type='stream' 일 때 연결할 WebSocket 주소(``wss://`` 만). 이미 저장돼 있으면 생략 가능.
            stream_auth_token: stream 연결 요청에 ``Authorization: Bearer`` 로 실을 토큰. 빈 문자열 = 지움.
            webhook_url: Webhook URL.
            webhook_method: 'POST' 또는 'GET'.
            webhook_headers: Webhook 호출 시 덧붙일 헤더.
            call_context_url: routing_type='agent' 에서 통화별 컨텍스트를 조회할 endpoint.
            status_callback: 수신 통화 상태 통지 URL.
            status_callback_events: 구독할 상태 이벤트(공백 구분).
            dictionary_id: 이 번호의 통화 전사에 적용할 받아쓰기 사전 id.
            fax_enabled: 이 번호로 팩스도 받을지.
            extra_headers: 추가 HTTP 헤더.
            extra_query: 추가 쿼리 파라미터.
            timeout: 이 요청의 타임아웃 (초).

        Returns:
            수정된 NumberUpdateResponse 객체.

        Raises:
            BadRequestError: 수정할 필드 없음 / 라우팅에 필요한 id 누락 / 대상 소유권 없음.
            NotFoundError: 번호를 찾을 수 없음.
            PermissionDeniedError: 번호 소유권 없음 또는 sip_trunk 부가서비스 비활성.
            ConflictError: 엔드포인트·단말 비활성 또는 활성 라우트 없음.
        """
        body = _update_body(webhook_url, webhook_method, webhook_headers, call_context_url,
                            routing_type, agent_id, call_flow_id, forward_to,
                            sip_endpoint_id, sip_credential_id,
                            status_callback, status_callback_events, dictionary_id,
                            stream_url, stream_auth_token, fax_enabled)
        return self._client._put(
            f"{self._base_path}/numbers/{number}", body=body, cast_to=NumberUpdateResponse,
            extra_headers=extra_headers, extra_query=extra_query, timeout=timeout,
        )

    def delete(self, number: str, *, extra_headers: dict[str, str] | None = None,
               timeout: float | None = None) -> None:
        """등록된 번호를 삭제합니다. 번호는 풀로 복귀됩니다.

        되돌릴 수 없으며 같은 번호를 다시 발급받는다는 보장이 없습니다.

        Args:
            number: 삭제할 전화번호.
            extra_headers: 추가 HTTP 헤더.
            timeout: 이 요청의 타임아웃 (초).

        Raises:
            NotFoundError: 번호를 찾을 수 없음.
            PermissionDeniedError: 번호 소유권 없음.
            ServiceUnavailableError: 번호 반납 기능 사용 불가.
        """
        self._client._delete(f"{self._base_path}/numbers/{number}", extra_headers=extra_headers, timeout=timeout)


class AsyncNumbers(AsyncAPIResource):
    """전화번호(Numbers) 비동기 리소스."""

    async def create(self, *, webhook_url: str | None = None,
                     webhook_method: Literal["POST", "GET"] | None = None,
                     webhook_headers: dict[str, str] | None = None,
                     status_callback: str | None = None,
                     status_callback_events: str | None = None,
                     sip: SipTarget | None = None,
                     number: str | None = None,
                     stream_url: str | None = None,
                     stream_auth_token: str | None = None,
                     extra_headers: dict[str, str] | None = None,
                     extra_query: dict[str, object] | None = None, timeout: float | None = None) -> ProvisionedPhoneNumber:
        """번호를 비동기로 발급합니다."""
        body = _create_body(webhook_url, webhook_method, webhook_headers,
                            status_callback, status_callback_events, sip, number,
                            stream_url, stream_auth_token)
        return await self._client._post(
            f"{self._base_path}/numbers", body=body if body else None, cast_to=ProvisionedPhoneNumber,
            extra_headers=extra_headers, extra_query=extra_query, timeout=timeout,
        )

    async def available(self, *, contains: str | None = None, limit: int | None = None,
                        extra_headers: dict[str, str] | None = None, extra_query: dict[str, object] | None = None,
                        timeout: float | None = None) -> list[str]:
        """070 번호 후보를 비동기로 조회합니다. 인자는 :meth:`Numbers.available` 과 같습니다."""
        from .._models import BaseModel

        class _Item(BaseModel):
            number: str

        class _AvailableResponse(BaseModel):
            data: list[_Item]

        query = {**strip_not_given({"contains": contains, "limit": limit}), **(extra_query or {})}
        result = await self._client._get(
            f"{self._base_path}/numbers/available", cast_to=_AvailableResponse,
            extra_headers=extra_headers, extra_query=query or None, timeout=timeout,
        )
        return [item.number for item in result.data]

    async def list(self, *, extra_headers: dict[str, str] | None = None, extra_query: dict[str, object] | None = None,
                   timeout: float | None = None) -> list[NumberListItem]:
        """번호 목록을 비동기로 조회합니다."""
        from .._models import BaseModel

        class _NumbersResponse(BaseModel):
            data: list[NumberListItem]

        result = await self._client._get(
            f"{self._base_path}/numbers", cast_to=_NumbersResponse,
            extra_headers=extra_headers, extra_query=extra_query, timeout=timeout,
        )
        return result.data

    async def update(self, number: str, *, routing_type: RoutingType | None = None,
                     agent_id: str | None = None,
                     call_flow_id: str | None = None,
                     forward_to: str | None = None,
                     sip_endpoint_id: str | None = None,
                     sip_credential_id: str | None = None,
                     webhook_url: str | None = None,
                     webhook_method: Literal["POST", "GET"] | None = None,
                     webhook_headers: dict[str, str] | None = None,
                     call_context_url: str | None = None,
                     status_callback: str | None = None,
                     status_callback_events: str | None = None,
                     dictionary_id: str | None = None,
                     stream_url: str | None = None,
                     stream_auth_token: str | None = None,
                     fax_enabled: bool | None = None,
                     extra_headers: dict[str, str] | None = None, extra_query: dict[str, object] | None = None,
                     timeout: float | None = None) -> NumberUpdateResponse:
        """번호 설정(착신 라우팅 + webhook + 상태 통지)을 비동기로 수정합니다."""
        body = _update_body(webhook_url, webhook_method, webhook_headers, call_context_url,
                            routing_type, agent_id, call_flow_id, forward_to,
                            sip_endpoint_id, sip_credential_id,
                            status_callback, status_callback_events, dictionary_id,
                            stream_url, stream_auth_token, fax_enabled)
        return await self._client._put(
            f"{self._base_path}/numbers/{number}", body=body, cast_to=NumberUpdateResponse,
            extra_headers=extra_headers, extra_query=extra_query, timeout=timeout,
        )

    async def delete(self, number: str, *, extra_headers: dict[str, str] | None = None,
                     timeout: float | None = None) -> None:
        """번호를 비동기로 삭제합니다."""
        await self._client._delete(f"{self._base_path}/numbers/{number}", extra_headers=extra_headers, timeout=timeout)
