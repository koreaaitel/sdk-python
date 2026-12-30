from typing import Any, Optional, cast as _typing_cast, Generator, List, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.sentinel import SENTINEL
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types import (
    ErrorV3,
    MessageDirectionFilter,
    MessageListV3,
    MessageStatusFilter,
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
        self._get_config: SdkConfig = {}

    def set_list_config(self, config: SdkConfig):
        """
        Sets method-level configuration for list.

        :param SdkConfig config: Configuration dictionary to override service-level defaults.
        :return: The service instance for method chaining.
        """
        self._list_config = config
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
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[str] = SENTINEL,
        created_before: Optional[str] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> SyncPager[MessageV3]:
        """
        보내고 받은 메시지 목록을 최신순으로 조회합니다. 문자, 알림톡, 브랜드 메시지가 모두 나옵니다.

        메시지 기록은 12개월 동안 보관합니다. 통화 번호를 지정한 API 키로 요청하면 `403 insufficient_scope`를 받습니다.

        **필터**
        - 여러 필터를 함께 쓰면 모두 만족하는 메시지만 조회합니다. 예: `status=failed&direction=outbound`
        - 같은 필터에 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=sms&type=lms`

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
            메시지 종류입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=sms&type=lms`

            - `sms`: 짧은 문자
            - `lms`: 긴 문자
            - `mms`: 이미지를 넣을 수 있는 문자
            - `alimtalk`: 카카오 알림톡
            - `brand_message`: 카카오 브랜드 메시지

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
                "sms"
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
        Validator(MessageDirectionFilter).is_optional().is_nullable().validate(
            direction, "direction"
        )
        Validator(str).is_optional().is_nullable().validate(
            created_after, "created_after"
        )
        Validator(str).is_optional().is_nullable().validate(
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
                parsed_response = (
                    MessageListV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(MessageListV3, response)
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
            (
                None
                if response in (b"", "")
                else (
                    MessageV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(MessageV3, response)
                )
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
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[str] = SENTINEL,
        created_before: Optional[str] = SENTINEL,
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
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[str] = SENTINEL,
        created_before: Optional[str] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPager[MessageV3]:
        """
        보내고 받은 메시지 목록을 최신순으로 조회합니다. 문자, 알림톡, 브랜드 메시지가 모두 나옵니다.

        메시지 기록은 12개월 동안 보관합니다. 통화 번호를 지정한 API 키로 요청하면 `403 insufficient_scope`를 받습니다.

        **필터**
        - 여러 필터를 함께 쓰면 모두 만족하는 메시지만 조회합니다. 예: `status=failed&direction=outbound`
        - 같은 필터에 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=sms&type=lms`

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
            메시지 종류입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 메시지를 조회합니다. 예: `type=sms&type=lms`

            - `sms`: 짧은 문자
            - `lms`: 긴 문자
            - `mms`: 이미지를 넣을 수 있는 문자
            - `alimtalk`: 카카오 알림톡
            - `brand_message`: 카카오 브랜드 메시지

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
        direction: Optional[MessageDirectionFilter] = SENTINEL,
        created_after: Optional[str] = SENTINEL,
        created_before: Optional[str] = SENTINEL,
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

    async def get(
        self, message_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[MessageV3]:
        data = await AsyncMessagesClient.get(
            self._client, message_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)
