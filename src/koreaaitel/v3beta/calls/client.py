from typing import Any, Optional, cast as _typing_cast, Generator, List, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.sentinel import SENTINEL
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types import CallDetailV3, CallListV3, CallV3, Direction, ErrorV3, Status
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


class CallsClient(BaseService):
    """
    Fern-style resource client for CallsClient.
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
    def with_raw_response(self) -> "RawCallsClient":
        """
        Returns a raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers) instead of
        the bare deserialized body.
        """
        return RawCallsClient(self)

    @cast_models
    def list(
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[Status]] = SENTINEL,
        direction: Optional[Direction] = SENTINEL,
        started_after: Optional[str] = SENTINEL,
        started_before: Optional[str] = SENTINEL,
        root_only: Optional[bool] = SENTINEL,
        batch_id: Optional[str] = SENTINEL,
        hangup_cause: Optional[List[str]] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> SyncPager[CallV3]:
        """
        통화를 최근 시작한 순서로 조회합니다. 서로 다른 조건은 모두 만족해야 하고, 같은 이름을 반복한 값은 하나만 맞으면 됩니다.
        `nextCursor` 가 `null` 이 아니면 같은 조건에 `cursor` 로 넣어 다음 페이지를 조회합니다.

        Parameters
        ----------
        from_ : typing.Optional[typing.Sequence[str]]
            발신번호입니다. 여러 번 쓸 수 있습니다. E.164(`+821012345678`), 국내 표기(`01012345678`), 하이픈이 있는 번호를 모두 받습니다. `+` 는 `%2B` 로 보내세요.

        to : typing.Optional[typing.Sequence[str]]
            수신번호입니다. 여러 번 쓸 수 있습니다.

        number : typing.Optional[typing.Sequence[str]]
            발신번호, 수신번호, 발신자가 원래 건 번호 중 하나라도 같은 통화입니다. `from`·`to` 와 함께 쓰면 `400` 입니다.

        status : typing.Optional[typing.Sequence[Status]]
            통화 상태입니다. 여러 번 쓸 수 있습니다.

        direction : typing.Optional[Direction]
            통화 방향입니다.

        started_after : typing.Optional[str]
            이 시각부터 시작된 통화입니다(포함). 시간대가 있는 RFC 3339 형식입니다.

        started_before : typing.Optional[str]
            이 시각 전에 시작된 통화입니다(포함하지 않음). 시간대가 있는 RFC 3339 형식입니다.

        root_only : typing.Optional[bool]
            `true` 면 다른 통화에서 이어진 통화(`parentCallId` 가 있는 통화)를 뺍니다.

        batch_id : typing.Optional[str]
            이 통화 배치에서 나간 통화만 조회합니다.

        hangup_cause : typing.Optional[typing.Sequence[str]]
            통화 종료 사유입니다. 여러 번 쓸 수 있습니다.

        limit : typing.Optional[int]
            한 번에 받을 통화 수입니다.

        cursor : typing.Optional[str]
            이전 응답의 `nextCursor` 입니다. 조건을 바꾸면 쓸 수 없고, `limit` 은 바꿔도 됩니다. 발급 뒤 최소 24시간 쓸 수 있습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        SyncPager[CallV3]
            통화 목록

        Examples
        --------
        from koreaaitel import KoreaaitelApi
        from koreaaitel.types import Direction

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        response = client.calls.list(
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
                "completed"
            ],
            direction="inbound",
            started_after="2026-12-28T00:00:00Z",
            started_before="2026-12-29T00:00:00Z",
            root_only=True,
            batch_id="clx1a2b3c4d5e",
            hangup_cause=[
                "invalid_number"
            ],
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
        Validator(Status).is_array().is_optional().is_nullable().validate(
            status, "status"
        )
        Validator(Direction).is_optional().is_nullable().validate(
            direction, "direction"
        )
        Validator(str).is_optional().is_nullable().validate(
            started_after, "started_after"
        )
        Validator(str).is_optional().is_nullable().validate(
            started_before, "started_before"
        )
        Validator(bool).is_optional().is_nullable().validate(root_only, "root_only")
        Validator(str).is_optional().is_nullable().validate(batch_id, "batch_id")
        Validator(str).is_array().is_optional().is_nullable().validate(
            hangup_cause, "hangup_cause"
        )
        Validator(int).is_optional().is_nullable().validate(limit, "limit")
        Validator(str).is_optional().is_nullable().validate(cursor, "cursor")

        resolved_config = self._get_resolved_config(self._list_config, request_options)

        def _paginate() -> Generator[List[CallV3], None, None]:
            nonlocal cursor
            while True:
                serialized_request = (
                    Serializer(
                        f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/calls",
                        [self.get_access_token(resolved_config)],
                        resolved_config,
                    )
                    .add_query("from", from_)
                    .add_query("to", to)
                    .add_query("number", number)
                    .add_query("status", status)
                    .add_query("direction", direction)
                    .add_query("startedAfter", started_after)
                    .add_query("startedBefore", started_before)
                    .add_query("rootOnly", root_only)
                    .add_query("batchId", batch_id)
                    .add_query("hangupCause", hangup_cause)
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
                    CallListV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(CallListV3, response)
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
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> CallDetailV3:
        """
        통화 하나와 전환 이력 전체를 조회합니다.

        Parameters
        ----------
        call_id : str
            통화 ID

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        CallDetailV3
            통화

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.calls.get(
            call_id="CA0123456789abcdef",
        )
        """

        Validator(str).validate(call_id, "call_id")

        resolved_config = self._get_resolved_config(self._get_config, request_options)

        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/calls/{{callId}}",
                [self.get_access_token(resolved_config)],
                resolved_config,
            )
            .add_path("callId", call_id)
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
            CallDetailV3,
            (
                None
                if response in (b"", "")
                else (
                    CallDetailV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(CallDetailV3, response)
                )
            ),
        )


class RawCallsClient:
    """
    Raw-response client for CallsClient.

    Each method delegates to the matching :class:`CallsClient` method and wraps the result in
    an ``HttpResponse[T]`` so callers can read ``.data`` alongside ``.status_code`` and
    ``.headers``.
    """

    def __init__(self, client: CallsClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    def list(
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[Status]] = SENTINEL,
        direction: Optional[Direction] = SENTINEL,
        started_after: Optional[str] = SENTINEL,
        started_before: Optional[str] = SENTINEL,
        root_only: Optional[bool] = SENTINEL,
        batch_id: Optional[str] = SENTINEL,
        hangup_cause: Optional[List[str]] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[SyncPager[CallV3]]:
        data = CallsClient.list(
            self._client,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "to": to,
                        "number": number,
                        "status": status,
                        "direction": direction,
                        "started_after": started_after,
                        "started_before": started_before,
                        "root_only": root_only,
                        "batch_id": batch_id,
                        "hangup_cause": hangup_cause,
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
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[CallDetailV3]:
        data = CallsClient.get(self._client, call_id, request_options=request_options)
        return HttpResponse(data=data, response=self._client._last_response)


class AsyncCallsClient(CallsClient):
    """
    Async wrapper for CallsClient. Mirrors the sync client's endpoints (awaitable) and, for a
    resource with sub-resources, its lazy child accessors (returning the async child clients).
    """

    @property
    def with_raw_response(self) -> "AsyncRawCallsClient":  # type: ignore[override]
        """
        Returns an async raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers).
        """
        return AsyncRawCallsClient(self)

    def list(  # type: ignore[override]
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[Status]] = SENTINEL,
        direction: Optional[Direction] = SENTINEL,
        started_after: Optional[str] = SENTINEL,
        started_before: Optional[str] = SENTINEL,
        root_only: Optional[bool] = SENTINEL,
        batch_id: Optional[str] = SENTINEL,
        hangup_cause: Optional[List[str]] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> AsyncPager[CallV3]:
        """
        통화를 최근 시작한 순서로 조회합니다. 서로 다른 조건은 모두 만족해야 하고, 같은 이름을 반복한 값은 하나만 맞으면 됩니다.
        `nextCursor` 가 `null` 이 아니면 같은 조건에 `cursor` 로 넣어 다음 페이지를 조회합니다.

        Parameters
        ----------
        from_ : typing.Optional[typing.Sequence[str]]
            발신번호입니다. 여러 번 쓸 수 있습니다. E.164(`+821012345678`), 국내 표기(`01012345678`), 하이픈이 있는 번호를 모두 받습니다. `+` 는 `%2B` 로 보내세요.

        to : typing.Optional[typing.Sequence[str]]
            수신번호입니다. 여러 번 쓸 수 있습니다.

        number : typing.Optional[typing.Sequence[str]]
            발신번호, 수신번호, 발신자가 원래 건 번호 중 하나라도 같은 통화입니다. `from`·`to` 와 함께 쓰면 `400` 입니다.

        status : typing.Optional[typing.Sequence[Status]]
            통화 상태입니다. 여러 번 쓸 수 있습니다.

        direction : typing.Optional[Direction]
            통화 방향입니다.

        started_after : typing.Optional[str]
            이 시각부터 시작된 통화입니다(포함). 시간대가 있는 RFC 3339 형식입니다.

        started_before : typing.Optional[str]
            이 시각 전에 시작된 통화입니다(포함하지 않음). 시간대가 있는 RFC 3339 형식입니다.

        root_only : typing.Optional[bool]
            `true` 면 다른 통화에서 이어진 통화(`parentCallId` 가 있는 통화)를 뺍니다.

        batch_id : typing.Optional[str]
            이 통화 배치에서 나간 통화만 조회합니다.

        hangup_cause : typing.Optional[typing.Sequence[str]]
            통화 종료 사유입니다. 여러 번 쓸 수 있습니다.

        limit : typing.Optional[int]
            한 번에 받을 통화 수입니다.

        cursor : typing.Optional[str]
            이전 응답의 `nextCursor` 입니다. 조건을 바꾸면 쓸 수 없고, `limit` 은 바꿔도 됩니다. 발급 뒤 최소 24시간 쓸 수 있습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        AsyncPager[CallV3]
            통화 목록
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
                        "direction": direction,
                        "started_after": started_after,
                        "started_before": started_before,
                        "root_only": root_only,
                        "batch_id": batch_id,
                        "hangup_cause": hangup_cause,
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
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> Awaitable[CallDetailV3]:
        """
        통화 하나와 전환 이력 전체를 조회합니다.

        Parameters
        ----------
        call_id : str
            통화 ID

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        CallDetailV3
            통화

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.calls.get(
                call_id="CA0123456789abcdef",
            )


        asyncio.run(main())
        """
        return to_async(super().get)(call_id, request_options=request_options)


class AsyncRawCallsClient:
    """
    Async raw-response client for AsyncCallsClient.
    """

    def __init__(self, client: AsyncCallsClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    def list(
        self,
        *,
        from_: Optional[List[str]] = SENTINEL,
        to: Optional[List[str]] = SENTINEL,
        number: Optional[List[str]] = SENTINEL,
        status: Optional[List[Status]] = SENTINEL,
        direction: Optional[Direction] = SENTINEL,
        started_after: Optional[str] = SENTINEL,
        started_before: Optional[str] = SENTINEL,
        root_only: Optional[bool] = SENTINEL,
        batch_id: Optional[str] = SENTINEL,
        hangup_cause: Optional[List[str]] = SENTINEL,
        limit: Optional[int] = SENTINEL,
        cursor: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[AsyncPager[CallV3]]:
        data = AsyncCallsClient.list(
            self._client,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "to": to,
                        "number": number,
                        "status": status,
                        "direction": direction,
                        "started_after": started_after,
                        "started_before": started_before,
                        "root_only": root_only,
                        "batch_id": batch_id,
                        "hangup_cause": hangup_cause,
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
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[CallDetailV3]:
        data = await AsyncCallsClient.get(
            self._client, call_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)
