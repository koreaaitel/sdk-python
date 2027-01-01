import datetime as dt
from typing import Any, Optional, cast as _typing_cast, Generator, List, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.sentinel import SENTINEL
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types.utils.base_model import build_request_model
from ..types import (
    CreateMessagesRequest,
    CreateMessagesRequestAlimtalk,
    CreateMessagesRequestFallback,
    CreateMessagesRequestText,
    CreateMessagesRequestType,
    ErrorV3,
    MessageDirectionFilter,
    MessageListV3,
    MessageStatusFilter,
    MessageTextFormatFilter,
    MessageTypeFilter,
    MessageV3,
)
from ..net.transport.serializer import Serializer
from ..net.transport.pagination import SyncPager
from ..net.transport.http_response import HttpResponse
from ..net.sdk_config import should_validate_response
from ..net.sdk_config import SdkConfig
from ..net.environment.environment import KoreaaitelApiEnvironment
from ..core.request_options import RequestOptions
from ..services.async_.utils.to_async import to_async
from typing import Awaitable
from ..net.transport.pagination import AsyncPager
import asyncio


class MessagesClient(BaseService):
    """
    Fern-style resource client for MessagesClient.
    Exposes this resource's endpoints and, when the resource has sub-resources, lazy
    accessors to its child clients (`client.<parent>.<child>.method(...)`).
    Inherits authentication, base-url and request handling from BaseService.
    """

    def __init__(self, *args, **kwargs):
        """Initialize the resource client, its child clients and method-level configs."""
        super().__init__(*args, **kwargs)
        self._raw_client = self.with_raw_response
        self._list_config: SdkConfig = {}
        self._create_config: SdkConfig = {}
        self._get_config: SdkConfig = {}

    def set_list_config(self, config: SdkConfig):
        """
        Sets method-level configuration for list.

        :param SdkConfig config: Configuration dictionary to override service-level defaults.
        :return: The service instance for method chaining.
        """
        self._list_config = config
        return self

    def set_create_config(self, config: SdkConfig):
        """
        Sets method-level configuration for create.

        :param SdkConfig config: Configuration dictionary to override service-level defaults.
        :return: The service instance for method chaining.
        """
        self._create_config = config
        return self

    def set_get_config(self, config: SdkConfig):
        """
        Sets method-level configuration for get.

        :param SdkConfig config: Configuration dictionary to override service-level defaults.
        :return: The service instance for method chaining.
        """
        self._get_config = config
        return self

    @property
    def with_raw_response(self) -> "RawMessagesClient":
        """
        Returns a raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers) instead of
        the bare deserialized body.
        """
        return RawMessagesClient(self)

    @cast_models
    def list(
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[MessageStatusFilter]] = SENTINEL,
        type: Optional[List[MessageTypeFilter]] = SENTINEL,
        text_format: Optional[List[MessageTextFormatFilter]] = SENTINEL,
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[dt.datetime] = SENTINEL,
        created_before: Optional[dt.datetime] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> SyncPager[MessageV3]:
        """
        보내고 받은 메시지 목록을 최신순으로 조회합니다. 문자, 알림톡, 브랜드 메시지가 모두 나옵니다.

        메시지 기록은 12개월 동안 보관합니다. 통화 번호를 지정한 API 키로 요청하면 `403 insufficient_scope`를 받습니다.

        **필터**
        - 여러 필터를 함께 쓰면 모두 만족하는 메시지만 조회합니다. 예: `status=failed&direction=outbound`
        - 같은 필터에 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=text&type=alimtalk`

        **다음 페이지**
        - 응답의 `nextCursor` 값을 `cursor`에 넣어 다시 요청하세요. 필터는 그대로 두어야 합니다.
        - `nextCursor`가 `null`이면 마지막 페이지입니다.

        **주기적으로 받아 갈 때**
        - 지난번 조회한 시각보다 30분 앞선 시각을 `createdAfter`에 넣으세요. 받은 문자가 늦게 들어올 수 있습니다.
        - `messageId`를 기준으로 저장하면 중복되지 않습니다.
        - `queued`였던 메시지는 `messageId`로 다시 조회하세요.

        Parameters
        ----------
        from_ : typing.Optional[typing.Sequence[str]]
            발신번호입니다. 최대 20개입니다.

            - `01012345678`, `010-1234-5678`, `+821012345678` 형식을 모두 받습니다. 번호로 읽을 수 없는 값이면 맞는 메시지가 없어 빈 목록을 받습니다.
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요. 예: `from=%2B821012345678`
            - 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `from=07012340001&from=07012340002`

        to : typing.Optional[typing.Sequence[str]]
            수신번호입니다. 최대 20개입니다. 번호 형식은 `from`과 같습니다.

            값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `to=01012345678&to=01087654321`

        number : typing.Optional[typing.Sequence[str]]
            이 번호가 발신번호(`from`)나 수신번호(`to`)인 메시지를 조회합니다. 최대 20개입니다.

            - 보낸 메시지와 받은 메시지를 한 번에 찾을 때 쓰세요.
            - `from`이나 `to`와 함께 쓰면 `400`을 받습니다.
            - 번호 형식은 `from`과 같습니다.
            - 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `number=07012340001&number=07012340002`

        status : typing.Optional[typing.Sequence[MessageStatusFilter]]
            메시지 상태입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `status=queued&status=failed`

            - `queued`: 보내는 중이거나 결과를 기다리는 중
            - `sent`: 보냄
            - `failed`: 보내지 못함
            - `received`: 받은 메시지

        type : typing.Optional[typing.Sequence[MessageTypeFilter]]
            메시지 종류입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=text&type=alimtalk`

            - `text`: 문자
            - `alimtalk`: 카카오 알림톡
            - `brand_message`: 카카오 브랜드 메시지

        text_format : typing.Optional[typing.Sequence[MessageTextFormatFilter]]
            문자의 형식입니다. 넣으면 문자만 조회합니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `textFormat=sms&textFormat=lms`

            - `sms`: 짧은 문자
            - `lms`: 긴 문자
            - `mms`: 이미지를 넣을 수 있는 문자

        direction : typing.Optional[MessageDirectionFilter]
            메시지 방향입니다.

            - `inbound`: 받은 메시지
            - `outbound`: 보낸 메시지

        created_after : typing.Optional[str]
            이 시각부터 보내거나 받은 메시지만 조회합니다. 정확히 이 시각의 메시지도 포함합니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-28T00:00:00Z`(UTC), `2026-12-28T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        created_before : typing.Optional[str]
            이 시각 전에 보내거나 받은 메시지만 조회합니다. 정확히 이 시각의 메시지는 뺍니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-29T00:00:00Z`(UTC), `2026-12-29T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        limit : typing.Optional[int]
            한 번에 받을 메시지 수입니다. 1부터 200까지이고, 기본값은 20입니다.

        cursor : typing.Optional[str]
            다음 페이지를 조회할 때 넣는 값입니다. 이전 응답의 `nextCursor`를 그대로 넣으세요.

            - 필터는 이전 요청과 같아야 합니다. 바꾸면 `400 invalid_cursor`를 받습니다.
            - `limit`은 바꿔도 됩니다.
            - 받은 뒤 최소 24시간 동안 쓸 수 있습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        SyncPager[MessageV3]
            메시지 목록입니다. 조건에 맞는 메시지가 없으면 `data`가 빈 배열입니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi
        from koreaaitel.types import MessageDirectionFilter

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        response = client.messages.list(
            from_=[
                "+827000000000"
            ],
            to=[
                "+821000000000"
            ],
            number=[
                "+827000000000"
            ],
            status=[
                "failed"
            ],
            type=[
                "text"
            ],
            text_format=[
                "lms"
            ],
            direction="inbound",
            created_after="2026-12-28T00:00:00Z",
            created_before="2026-12-29T00:00:00Z",
            limit=50,
            cursor="WyIyMDI2.c2ln",
        )
        for item in response:
            print(item)
        # alternatively, you can paginate page-by-page
        for page in response.iter_pages():
            print(page)
        """

        Validator(str).is_array().is_optional().is_nullable().validate(from_, "from_")
        Validator(str).is_array().is_optional().is_nullable().validate(to, "to")
        Validator(str).is_array().is_optional().is_nullable().validate(number, "number")
        Validator(MessageStatusFilter).is_array().is_optional().is_nullable().validate(
            status, "status"
        )
        Validator(MessageTypeFilter).is_array().is_optional().is_nullable().validate(
            type, "type"
        )
        Validator(
            MessageTextFormatFilter
        ).is_array().is_optional().is_nullable().validate(text_format, "text_format")
        Validator(MessageDirectionFilter).is_optional().is_nullable().validate(
            direction, "direction"
        )
        Validator(dt.datetime).is_optional().is_nullable().validate(
            created_after, "created_after"
        )
        Validator(dt.datetime).is_optional().is_nullable().validate(
            created_before, "created_before"
        )
        Validator(int).is_optional().is_nullable().validate(limit, "limit")
        Validator(str).is_optional().is_nullable().validate(cursor, "cursor")

        resolved_config = self._get_resolved_config(self._list_config, request_options)

        def _paginate() -> Generator[List[MessageV3], None, None]:
            nonlocal cursor
            while True:
                serialized_request = (
                    Serializer(
                        f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/messages",
                        [self.get_access_token(resolved_config)],
                        resolved_config,
                    )
                    .add_query("from", from_)
                    .add_query("to", to)
                    .add_query("number", number)
                    .add_query("status", status)
                    .add_query("type", type)
                    .add_query("textFormat", text_format)
                    .add_query("direction", direction)
                    .add_query("createdAfter", created_after)
                    .add_query("createdBefore", created_before)
                    .add_query("limit", limit)
                    .add_query("cursor", cursor)
                    .add_error(400, ErrorV3)
                    .add_error(401, ErrorV3)
                    .add_error(403, ErrorV3)
                    .add_error(429, ErrorV3)
                    .add_error(500, ErrorV3)
                    .add_error(503, ErrorV3)
                    .serialize()
                    .set_method("GET")
                )
                response, _response_status, _ = self.send_request(serialized_request)
                parsed_response = self._parse_response(
                    serialized_request,
                    response,
                    lambda response: (
                        MessageListV3.model_validate(response)
                        if should_validate_response(resolved_config)
                        else construct_lenient(MessageListV3, response)
                    ),
                )
                current_page = parsed_response.data

                if not current_page:
                    break

                yield current_page

                next_cursor = parsed_response.next_cursor
                if not next_cursor:
                    break

                cursor = next_cursor

        return SyncPager(_paginate(), lambda: self._last_response)

    @cast_models
    def create(
        self,
        *,
        from_: str,
        to: str,
        type: CreateMessagesRequestType,
        text: Optional[CreateMessagesRequestText] = SENTINEL,
        alimtalk: Optional[CreateMessagesRequestAlimtalk] = SENTINEL,
        fallback: Optional[CreateMessagesRequestFallback] = SENTINEL,
        managed_number: Optional[str] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> MessageV3:
        """
        문자나 카카오 알림톡을 한 사람에게 보냅니다.

        `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요.
        - `text`: 문자
        - `alimtalk`: 카카오 알림톡

        `201`은 보내기로 기록했다는 뜻입니다. 상대가 받았는지는 `GET /v3/messages/{messageId}`로 확인하세요.

        **두 번 보내지 않으려면**
        - 메시지마다 새 `Idempotency-Key`를 넣으세요. 응답이 없거나 `5xx`면 같은 키로 다시 보내세요.
        - 키는 24시간 동안 유지됩니다. 그 뒤에 같은 키로 보내면 새 메시지로 보냅니다.
        - 키 없이 보냈다면 1분쯤 기다린 뒤 메시지 목록에서 보냈는지 확인하세요.

        Parameters
        ----------
        from_ : str
            발신번호입니다. 콘솔에서 승인된 문자 발신번호여야 합니다. 알림톡을 보낼 때도 필요합니다.

            앱에서 문자 보내기를 켠 본인 휴대전화 번호는 승인 없이 쓸 수 있습니다. 이 번호로는 문자만 보낼 수 있고 알림톡은 보낼 수 없습니다.

            `+827012345678`, `07012345678`, `070-1234-5678` 형식을 모두 받습니다.

        to : str
            수신번호입니다. 국내 번호만 보낼 수 있습니다. 형식은 `from`과 같습니다.

        type : CreateMessagesRequestType
            보낼 메시지의 종류입니다. 같은 이름의 필드에 내용을 넣으세요.

            - `text`: 문자
            - `alimtalk`: 카카오 알림톡

        text : typing.Optional[CreateMessagesRequestText]
            문자의 내용입니다. `type`이 `text`일 때 꼭 넣으세요.

        alimtalk : typing.Optional[CreateMessagesRequestAlimtalk]
            알림톡의 내용입니다. `type`이 `alimtalk`일 때 꼭 넣으세요. 본문은 템플릿이 정합니다.

        fallback : typing.Optional[CreateMessagesRequestFallback]
            알림톡이 실패하면 대신 보낼 메시지입니다. 넣지 않으면 대신 보내지 않습니다.

            - `type`이 `alimtalk`일 때만 넣을 수 있습니다.
            - 대신 보낸 문자는 문자 요금이 나옵니다.
            - 카카오가 실패라고 알려 준 때만 보냅니다. 결과를 알 수 없으면 두 번 갈 수 있어 보내지 않습니다.
            - 요청한 뒤에 한도가 차거나 수신거부가 되면 보내지 않습니다.

            대신 보냈는지는 알림톡의 `fallbackMessageId`로 확인하세요.

        managed_number : typing.Optional[str]
            어느 관리번호의 발송인지 나타내는 번호입니다. `from`과 명의가 다르면 보내지 않습니다.

        idempotency_key : typing.Optional[str]
            같은 요청이 두 번 처리되지 않게 하는 고유한 값입니다. 요청마다 새 UUID를 만들어 넣으세요.

            응답을 받지 못했거나 `5xx`를 받아 다시 보낼 때는 같은 키를 쓰세요. 키는 24시간 동안 유지됩니다.

            `2xx`를 받은 뒤 실패한 일을 처음부터 다시 할 때는 새 키를 쓰세요. 같은 키로는 처음 응답만 다시 받습니다.

            **같은 키로 다시 보내면**
            - 본문이 같으면 처음 응답을 그대로 줍니다. 처음 요청이 중간에 끊겼으면 지금 상태를 줄 수도 있습니다.
            - 처음 요청을 아직 처리하고 있으면 `409 idempotency_in_progress`입니다.
            - 본문이 다르면 `422 idempotency_key_reused`입니다.
            - 처음 요청이 `4xx`나 `5xx`로 끝났으면 새 요청으로 처리합니다.

            **형식**
            - 공백과 큰따옴표가 없는 영문, 숫자, 기호 1~255자입니다.
            - 값 전체를 큰따옴표로 감싸도 됩니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        MessageV3
            메시지를 보내기로 기록했습니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.messages.create(
            idempotency_key="\\"00000000-0000-4000-8000-000000000001\\"",
            from_="+827000000000",
            to="+821000000000",
            type="text",
            text={
                "body": "예약이 확정되었습니다."
            },
        )
        """

        Validator(str).is_optional().is_nullable().validate(
            idempotency_key, "idempotency_key"
        )

        resolved_config = self._get_resolved_config(
            self._create_config, request_options
        )

        request_body = build_request_model(
            CreateMessagesRequest,
            from_=from_,
            to=to,
            type=type,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "text": text,
                        "alimtalk": alimtalk,
                        "fallback": fallback,
                        "managed_number": managed_number,
                    }.items()
                    if v is not SENTINEL
                }
            ),
        )
        Validator(CreateMessagesRequest).validate(request_body, "request_body")
        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/messages",
                [self.get_access_token(resolved_config)],
                resolved_config,
            )
            .add_header("Idempotency-Key", idempotency_key)
            .add_error(400, ErrorV3)
            .add_error(401, ErrorV3)
            .add_error(402, ErrorV3)
            .add_error(403, ErrorV3)
            .add_error(404, ErrorV3)
            .add_error(409, ErrorV3)
            .add_error(422, ErrorV3)
            .add_error(429, ErrorV3)
            .add_error(500, ErrorV3)
            .add_error(503, ErrorV3)
            .serialize()
            .set_method("POST")
            .set_idempotency_key_headers(["Idempotency-Key"])
            .set_body(request_body)
        )

        response, status, _ = self.send_request(serialized_request)
        return _typing_cast(
            MessageV3,
            self._parse_response(
                serialized_request,
                response,
                lambda response: (
                    MessageV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(MessageV3, response)
                ),
            ),
        )

    @cast_models
    def get(
        self, message_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> MessageV3:
        """
        메시지 하나를 조회합니다. 응답은 목록의 메시지와 같은 모양입니다. 통화 번호를 지정한 API 키로 요청하면 `403 insufficient_scope`를 받습니다.

        Parameters
        ----------
        message_id : str
            조회할 메시지의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        MessageV3
            메시지 정보입니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.messages.get(
            message_id="MG0123456789abcdef0123456789abcdef",
        )
        """

        Validator(str).validate(message_id, "message_id")

        resolved_config = self._get_resolved_config(self._get_config, request_options)

        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/messages/{{messageId}}",
                [self.get_access_token(resolved_config)],
                resolved_config,
            )
            .add_path("messageId", message_id)
            .add_error(400, ErrorV3)
            .add_error(401, ErrorV3)
            .add_error(403, ErrorV3)
            .add_error(404, ErrorV3)
            .add_error(429, ErrorV3)
            .add_error(500, ErrorV3)
            .add_error(503, ErrorV3)
            .serialize()
            .set_method("GET")
        )

        response, status, _ = self.send_request(serialized_request)
        return _typing_cast(
            MessageV3,
            self._parse_response(
                serialized_request,
                response,
                lambda response: (
                    MessageV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(MessageV3, response)
                ),
            ),
        )


class RawMessagesClient:
    """
    Raw-response client for MessagesClient.

    Each method delegates to the matching :class:`MessagesClient` method and wraps the result in
    an ``HttpResponse[T]`` so callers can read ``.data`` alongside ``.status_code`` and
    ``.headers``.
    """

    def __init__(self, client: MessagesClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    def list(
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[MessageStatusFilter]] = SENTINEL,
        type: Optional[List[MessageTypeFilter]] = SENTINEL,
        text_format: Optional[List[MessageTextFormatFilter]] = SENTINEL,
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[dt.datetime] = SENTINEL,
        created_before: Optional[dt.datetime] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[SyncPager[MessageV3]]:
        data = MessagesClient.list(
            self._client,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "to": to,
                        "number": number,
                        "status": status,
                        "type": type,
                        "text_format": text_format,
                        "direction": direction,
                        "created_after": created_after,
                        "created_before": created_before,
                        "limit": limit,
                        "cursor": cursor,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response_source=lambda: data.last_response)

    def create(
        self,
        *,
        from_: str,
        to: str,
        type: CreateMessagesRequestType,
        text: Optional[CreateMessagesRequestText] = SENTINEL,
        alimtalk: Optional[CreateMessagesRequestAlimtalk] = SENTINEL,
        fallback: Optional[CreateMessagesRequestFallback] = SENTINEL,
        managed_number: Optional[str] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[MessageV3]:
        data = MessagesClient.create(
            self._client,
            from_=from_,
            to=to,
            type=type,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "text": text,
                        "alimtalk": alimtalk,
                        "fallback": fallback,
                        "managed_number": managed_number,
                        "idempotency_key": idempotency_key,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response=self._client._last_response)

    def get(
        self, message_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[MessageV3]:
        data = MessagesClient.get(
            self._client, message_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)


class AsyncMessagesClient(MessagesClient):
    """
    Async wrapper for MessagesClient. Mirrors the sync client's endpoints (awaitable) and, for a
    resource with sub-resources, its lazy child accessors (returning the async child clients).
    """

    @property
    def with_raw_response(self) -> "AsyncRawMessagesClient":  # type: ignore[override]
        """
        Returns an async raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers).
        """
        return AsyncRawMessagesClient(self)

    def list(  # type: ignore[override]
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[MessageStatusFilter]] = SENTINEL,
        type: Optional[List[MessageTypeFilter]] = SENTINEL,
        text_format: Optional[List[MessageTextFormatFilter]] = SENTINEL,
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[dt.datetime] = SENTINEL,
        created_before: Optional[dt.datetime] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPager[MessageV3]:
        """
        보내고 받은 메시지 목록을 최신순으로 조회합니다. 문자, 알림톡, 브랜드 메시지가 모두 나옵니다.

        메시지 기록은 12개월 동안 보관합니다. 통화 번호를 지정한 API 키로 요청하면 `403 insufficient_scope`를 받습니다.

        **필터**
        - 여러 필터를 함께 쓰면 모두 만족하는 메시지만 조회합니다. 예: `status=failed&direction=outbound`
        - 같은 필터에 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=text&type=alimtalk`

        **다음 페이지**
        - 응답의 `nextCursor` 값을 `cursor`에 넣어 다시 요청하세요. 필터는 그대로 두어야 합니다.
        - `nextCursor`가 `null`이면 마지막 페이지입니다.

        **주기적으로 받아 갈 때**
        - 지난번 조회한 시각보다 30분 앞선 시각을 `createdAfter`에 넣으세요. 받은 문자가 늦게 들어올 수 있습니다.
        - `messageId`를 기준으로 저장하면 중복되지 않습니다.
        - `queued`였던 메시지는 `messageId`로 다시 조회하세요.

        Parameters
        ----------
        from_ : typing.Optional[typing.Sequence[str]]
            발신번호입니다. 최대 20개입니다.

            - `01012345678`, `010-1234-5678`, `+821012345678` 형식을 모두 받습니다. 번호로 읽을 수 없는 값이면 맞는 메시지가 없어 빈 목록을 받습니다.
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요. 예: `from=%2B821012345678`
            - 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `from=07012340001&from=07012340002`

        to : typing.Optional[typing.Sequence[str]]
            수신번호입니다. 최대 20개입니다. 번호 형식은 `from`과 같습니다.

            값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `to=01012345678&to=01087654321`

        number : typing.Optional[typing.Sequence[str]]
            이 번호가 발신번호(`from`)나 수신번호(`to`)인 메시지를 조회합니다. 최대 20개입니다.

            - 보낸 메시지와 받은 메시지를 한 번에 찾을 때 쓰세요.
            - `from`이나 `to`와 함께 쓰면 `400`을 받습니다.
            - 번호 형식은 `from`과 같습니다.
            - 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `number=07012340001&number=07012340002`

        status : typing.Optional[typing.Sequence[MessageStatusFilter]]
            메시지 상태입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `status=queued&status=failed`

            - `queued`: 보내는 중이거나 결과를 기다리는 중
            - `sent`: 보냄
            - `failed`: 보내지 못함
            - `received`: 받은 메시지

        type : typing.Optional[typing.Sequence[MessageTypeFilter]]
            메시지 종류입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=text&type=alimtalk`

            - `text`: 문자
            - `alimtalk`: 카카오 알림톡
            - `brand_message`: 카카오 브랜드 메시지

        text_format : typing.Optional[typing.Sequence[MessageTextFormatFilter]]
            문자의 형식입니다. 넣으면 문자만 조회합니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `textFormat=sms&textFormat=lms`

            - `sms`: 짧은 문자
            - `lms`: 긴 문자
            - `mms`: 이미지를 넣을 수 있는 문자

        direction : typing.Optional[MessageDirectionFilter]
            메시지 방향입니다.

            - `inbound`: 받은 메시지
            - `outbound`: 보낸 메시지

        created_after : typing.Optional[str]
            이 시각부터 보내거나 받은 메시지만 조회합니다. 정확히 이 시각의 메시지도 포함합니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-28T00:00:00Z`(UTC), `2026-12-28T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        created_before : typing.Optional[str]
            이 시각 전에 보내거나 받은 메시지만 조회합니다. 정확히 이 시각의 메시지는 뺍니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-29T00:00:00Z`(UTC), `2026-12-29T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        limit : typing.Optional[int]
            한 번에 받을 메시지 수입니다. 1부터 200까지이고, 기본값은 20입니다.

        cursor : typing.Optional[str]
            다음 페이지를 조회할 때 넣는 값입니다. 이전 응답의 `nextCursor`를 그대로 넣으세요.

            - 필터는 이전 요청과 같아야 합니다. 바꾸면 `400 invalid_cursor`를 받습니다.
            - `limit`은 바꿔도 됩니다.
            - 받은 뒤 최소 24시간 동안 쓸 수 있습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        AsyncPager[MessageV3]
            메시지 목록입니다. 조건에 맞는 메시지가 없으면 `data`가 빈 배열입니다.
        """
        sync_pager = super().list(
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "to": to,
                        "number": number,
                        "status": status,
                        "type": type,
                        "text_format": text_format,
                        "direction": direction,
                        "created_after": created_after,
                        "created_before": created_before,
                        "limit": limit,
                        "cursor": cursor,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )

        async def _paginate():
            for page in sync_pager.iter_pages():
                yield page

        return AsyncPager(_paginate(), lambda: sync_pager.last_response)

    def create(  # type: ignore[override]
        self,
        *,
        from_: str,
        to: str,
        type: CreateMessagesRequestType,
        text: Optional[CreateMessagesRequestText] = SENTINEL,
        alimtalk: Optional[CreateMessagesRequestAlimtalk] = SENTINEL,
        fallback: Optional[CreateMessagesRequestFallback] = SENTINEL,
        managed_number: Optional[str] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> Awaitable[MessageV3]:
        """
        문자나 카카오 알림톡을 한 사람에게 보냅니다.

        `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요.
        - `text`: 문자
        - `alimtalk`: 카카오 알림톡

        `201`은 보내기로 기록했다는 뜻입니다. 상대가 받았는지는 `GET /v3/messages/{messageId}`로 확인하세요.

        **두 번 보내지 않으려면**
        - 메시지마다 새 `Idempotency-Key`를 넣으세요. 응답이 없거나 `5xx`면 같은 키로 다시 보내세요.
        - 키는 24시간 동안 유지됩니다. 그 뒤에 같은 키로 보내면 새 메시지로 보냅니다.
        - 키 없이 보냈다면 1분쯤 기다린 뒤 메시지 목록에서 보냈는지 확인하세요.

        Parameters
        ----------
        from_ : str
            발신번호입니다. 콘솔에서 승인된 문자 발신번호여야 합니다. 알림톡을 보낼 때도 필요합니다.

            앱에서 문자 보내기를 켠 본인 휴대전화 번호는 승인 없이 쓸 수 있습니다. 이 번호로는 문자만 보낼 수 있고 알림톡은 보낼 수 없습니다.

            `+827012345678`, `07012345678`, `070-1234-5678` 형식을 모두 받습니다.

        to : str
            수신번호입니다. 국내 번호만 보낼 수 있습니다. 형식은 `from`과 같습니다.

        type : CreateMessagesRequestType
            보낼 메시지의 종류입니다. 같은 이름의 필드에 내용을 넣으세요.

            - `text`: 문자
            - `alimtalk`: 카카오 알림톡

        text : typing.Optional[CreateMessagesRequestText]
            문자의 내용입니다. `type`이 `text`일 때 꼭 넣으세요.

        alimtalk : typing.Optional[CreateMessagesRequestAlimtalk]
            알림톡의 내용입니다. `type`이 `alimtalk`일 때 꼭 넣으세요. 본문은 템플릿이 정합니다.

        fallback : typing.Optional[CreateMessagesRequestFallback]
            알림톡이 실패하면 대신 보낼 메시지입니다. 넣지 않으면 대신 보내지 않습니다.

            - `type`이 `alimtalk`일 때만 넣을 수 있습니다.
            - 대신 보낸 문자는 문자 요금이 나옵니다.
            - 카카오가 실패라고 알려 준 때만 보냅니다. 결과를 알 수 없으면 두 번 갈 수 있어 보내지 않습니다.
            - 요청한 뒤에 한도가 차거나 수신거부가 되면 보내지 않습니다.

            대신 보냈는지는 알림톡의 `fallbackMessageId`로 확인하세요.

        managed_number : typing.Optional[str]
            어느 관리번호의 발송인지 나타내는 번호입니다. `from`과 명의가 다르면 보내지 않습니다.

        idempotency_key : typing.Optional[str]
            같은 요청이 두 번 처리되지 않게 하는 고유한 값입니다. 요청마다 새 UUID를 만들어 넣으세요.

            응답을 받지 못했거나 `5xx`를 받아 다시 보낼 때는 같은 키를 쓰세요. 키는 24시간 동안 유지됩니다.

            `2xx`를 받은 뒤 실패한 일을 처음부터 다시 할 때는 새 키를 쓰세요. 같은 키로는 처음 응답만 다시 받습니다.

            **같은 키로 다시 보내면**
            - 본문이 같으면 처음 응답을 그대로 줍니다. 처음 요청이 중간에 끊겼으면 지금 상태를 줄 수도 있습니다.
            - 처음 요청을 아직 처리하고 있으면 `409 idempotency_in_progress`입니다.
            - 본문이 다르면 `422 idempotency_key_reused`입니다.
            - 처음 요청이 `4xx`나 `5xx`로 끝났으면 새 요청으로 처리합니다.

            **형식**
            - 공백과 큰따옴표가 없는 영문, 숫자, 기호 1~255자입니다.
            - 값 전체를 큰따옴표로 감싸도 됩니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        MessageV3
            메시지를 보내기로 기록했습니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.messages.create(
                idempotency_key="\\"00000000-0000-4000-8000-000000000001\\"",
                from_="+827000000000",
                to="+821000000000",
                type="text",
                text={
                    "body": "예약이 확정되었습니다."
                },
            )


        asyncio.run(main())
        """
        return to_async(super().create)(
            from_=from_,
            to=to,
            type=type,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "text": text,
                        "alimtalk": alimtalk,
                        "fallback": fallback,
                        "managed_number": managed_number,
                        "idempotency_key": idempotency_key,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )

    def get(  # type: ignore[override]
        self, message_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> Awaitable[MessageV3]:
        """
        메시지 하나를 조회합니다. 응답은 목록의 메시지와 같은 모양입니다. 통화 번호를 지정한 API 키로 요청하면 `403 insufficient_scope`를 받습니다.

        Parameters
        ----------
        message_id : str
            조회할 메시지의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        MessageV3
            메시지 정보입니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.messages.get(
                message_id="MG0123456789abcdef0123456789abcdef",
            )


        asyncio.run(main())
        """
        return to_async(super().get)(message_id, request_options=request_options)


class AsyncRawMessagesClient:
    """
    Async raw-response client for AsyncMessagesClient.
    """

    def __init__(self, client: AsyncMessagesClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    def list(
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[MessageStatusFilter]] = SENTINEL,
        type: Optional[List[MessageTypeFilter]] = SENTINEL,
        text_format: Optional[List[MessageTextFormatFilter]] = SENTINEL,
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[dt.datetime] = SENTINEL,
        created_before: Optional[dt.datetime] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[AsyncPager[MessageV3]]:
        data = AsyncMessagesClient.list(
            self._client,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "to": to,
                        "number": number,
                        "status": status,
                        "type": type,
                        "text_format": text_format,
                        "direction": direction,
                        "created_after": created_after,
                        "created_before": created_before,
                        "limit": limit,
                        "cursor": cursor,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response_source=lambda: data.last_response)

    async def create(
        self,
        *,
        from_: str,
        to: str,
        type: CreateMessagesRequestType,
        text: Optional[CreateMessagesRequestText] = SENTINEL,
        alimtalk: Optional[CreateMessagesRequestAlimtalk] = SENTINEL,
        fallback: Optional[CreateMessagesRequestFallback] = SENTINEL,
        managed_number: Optional[str] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[MessageV3]:
        data = await AsyncMessagesClient.create(
            self._client,
            from_=from_,
            to=to,
            type=type,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "text": text,
                        "alimtalk": alimtalk,
                        "fallback": fallback,
                        "managed_number": managed_number,
                        "idempotency_key": idempotency_key,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response=self._client._last_response)

    async def get(
        self, message_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[MessageV3]:
        data = await AsyncMessagesClient.get(
            self._client, message_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)
