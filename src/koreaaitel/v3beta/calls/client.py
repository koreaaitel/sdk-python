from typing import Any, Optional, cast as _typing_cast, Generator, List, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.sentinel import SENTINEL
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types import (
    CallDetailV3,
    CallDirectionFilter,
    CallListV3,
    CallStatusFilter,
    CallV3,
    ErrorV3,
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
        status: Optional[List[CallStatusFilter]] = SENTINEL,
        direction: Optional[CallDirectionFilter] = SENTINEL,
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
        통화 목록을 최신순으로 조회합니다. 통화 기록은 12개월 동안 보관합니다.

        **필터**
        - 여러 필터를 함께 쓰면 모두 만족하는 통화만 조회합니다. 예: `status=completed&direction=outbound`
        - 같은 필터에 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `status=busy&status=no_answer`

        **다음 페이지**
        - 응답의 `nextCursor` 값을 `cursor`에 넣어 다시 요청하세요. 필터는 그대로 두어야 합니다.
        - `nextCursor`가 `null`이면 마지막 페이지입니다.

        **주기적으로 받아 갈 때**
        - 지난번 조회한 시각보다 4시간 앞선 시각을 `startedAfter`에 넣으세요. 끝난 뒤에야 목록에 나오는 통화가 있습니다.
        - `callId`를 기준으로 저장하면 중복되지 않습니다.
        - 진행 중이던 통화는 `callId`로 다시 조회하세요.

        통화 번호를 지정한 API 키는 그 번호의 통화만 받습니다. 모든 통화가 필요하면 번호를 지정하지 않은 키를 쓰세요.

        Parameters
        ----------
        from_ : typing.Optional[typing.Sequence[str]]
            발신번호입니다. 최대 20개입니다.

            - `01012345678`, `010-1234-5678`, `+821012345678` 형식을 모두 받습니다. 번호로 읽을 수 없는 값이면 맞는 통화가 없어 빈 목록을 받습니다.
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요. 예: `from=%2B821012345678`
            - 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `from=07012340001&from=07012340002`

        to : typing.Optional[typing.Sequence[str]]
            수신번호입니다. 최대 20개입니다. 번호 형식은 `from`과 같습니다.

            값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `to=01012345678&to=0212345678`

        number : typing.Optional[typing.Sequence[str]]
            이 번호가 발신번호(`from`), 수신번호(`to`), 처음 건 번호(`forwardedFrom`) 중 하나인 통화를 조회합니다. 최대 20개입니다.

            - 건 통화와 받은 통화를 한 번에 찾을 때 쓰세요.
            - `from`이나 `to`와 함께 쓰면 `400`을 받습니다.
            - 번호 형식은 `from`과 같습니다.
            - 통화 중에 전환한 상대(`transfer.to`)는 찾지 않습니다.
            - 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `number=07012340001&number=07012340002`

        status : typing.Optional[typing.Sequence[CallStatusFilter]]
            통화 상태입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `status=busy&status=no_answer`

            - `queued`: 발신을 기다리는 중
            - `ringing`: 연결하는 중
            - `in_progress`: 통화 중
            - `completed`: 통화한 뒤 끝남
            - `no_answer`: 받지 않음
            - `busy`: 상대가 통화 중
            - `rejected`: 거절함
            - `canceled`: 받기 전에 건 쪽이 끊음
            - `failed`: 연결하지 못함

        direction : typing.Optional[CallDirectionFilter]
            통화 방향입니다.

            - `inbound`: 받은 통화
            - `outbound`: 건 통화

        started_after : typing.Optional[str]
            이 시각부터 시작된 통화만 조회합니다. 정확히 이 시각에 시작된 통화도 포함합니다.

            시작한 시각만 봅니다. 그 뒤에 상태가 바뀐 통화를 찾아 주지는 않습니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-28T00:00:00Z`(UTC), `2026-12-28T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        started_before : typing.Optional[str]
            이 시각 전에 시작된 통화만 조회합니다. 정확히 이 시각에 시작된 통화는 뺍니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-29T00:00:00Z`(UTC), `2026-12-29T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        root_only : typing.Optional[bool]
            `true`면 다른 통화에서 이어진 통화를 뺍니다. 기본값은 `false`입니다.

            이어진 통화는 `parentCallId`가 있는 통화입니다. 통화를 다른 번호로 연결하거나, 같은 계정의 번호로 걸 때 생깁니다.

        batch_id : typing.Optional[str]
            이 통화 배치로 건 통화만 조회합니다.

        hangup_cause : typing.Optional[typing.Sequence[str]]
            통화가 끝난 이유입니다. 응답의 `hangup.cause` 값을 넣으세요. 최대 20개입니다.

            값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `hangupCause=user_busy&hangupCause=no_answer`

        limit : typing.Optional[int]
            한 번에 받을 통화 수입니다. 1부터 200까지이고, 기본값은 20입니다.

        cursor : typing.Optional[str]
            다음 페이지를 조회할 때 넣는 값입니다. 이전 응답의 `nextCursor`를 그대로 넣으세요.

            - 필터는 이전 요청과 같아야 합니다. 바꾸면 `400 invalid_cursor`를 받습니다.
            - `limit`은 바꿔도 됩니다.
            - 받은 뒤 최소 24시간 동안 쓸 수 있습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        SyncPager[CallV3]
            통화 목록입니다. 조건에 맞는 통화가 없으면 `data`가 빈 배열입니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi
        from koreaaitel.types import CallDirectionFilter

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
        Validator(CallStatusFilter).is_array().is_optional().is_nullable().validate(
            status, "status"
        )
        Validator(CallDirectionFilter).is_optional().is_nullable().validate(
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
        통화 하나를 조회합니다.

        목록에 없는 세 가지를 더 줍니다.
        - `transfers`: 전환을 시도한 기록 전체
        - `callerAccess`: 발신자가 먼저 걸어야 하는 통화의 접속번호
        - `failureCode`: 발신자가 먼저 걸어야 하는 통화를 시작하지 못한 이유

        Parameters
        ----------
        call_id : str
            조회할 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        CallDetailV3
            통화 정보입니다.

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
        status: Optional[List[CallStatusFilter]] = SENTINEL,
        direction: Optional[CallDirectionFilter] = SENTINEL,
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
        status: Optional[List[CallStatusFilter]] = SENTINEL,
        direction: Optional[CallDirectionFilter] = SENTINEL,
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
        통화 목록을 최신순으로 조회합니다. 통화 기록은 12개월 동안 보관합니다.

        **필터**
        - 여러 필터를 함께 쓰면 모두 만족하는 통화만 조회합니다. 예: `status=completed&direction=outbound`
        - 같은 필터에 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `status=busy&status=no_answer`

        **다음 페이지**
        - 응답의 `nextCursor` 값을 `cursor`에 넣어 다시 요청하세요. 필터는 그대로 두어야 합니다.
        - `nextCursor`가 `null`이면 마지막 페이지입니다.

        **주기적으로 받아 갈 때**
        - 지난번 조회한 시각보다 4시간 앞선 시각을 `startedAfter`에 넣으세요. 끝난 뒤에야 목록에 나오는 통화가 있습니다.
        - `callId`를 기준으로 저장하면 중복되지 않습니다.
        - 진행 중이던 통화는 `callId`로 다시 조회하세요.

        통화 번호를 지정한 API 키는 그 번호의 통화만 받습니다. 모든 통화가 필요하면 번호를 지정하지 않은 키를 쓰세요.

        Parameters
        ----------
        from_ : typing.Optional[typing.Sequence[str]]
            발신번호입니다. 최대 20개입니다.

            - `01012345678`, `010-1234-5678`, `+821012345678` 형식을 모두 받습니다. 번호로 읽을 수 없는 값이면 맞는 통화가 없어 빈 목록을 받습니다.
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요. 예: `from=%2B821012345678`
            - 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `from=07012340001&from=07012340002`

        to : typing.Optional[typing.Sequence[str]]
            수신번호입니다. 최대 20개입니다. 번호 형식은 `from`과 같습니다.

            값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `to=01012345678&to=0212345678`

        number : typing.Optional[typing.Sequence[str]]
            이 번호가 발신번호(`from`), 수신번호(`to`), 처음 건 번호(`forwardedFrom`) 중 하나인 통화를 조회합니다. 최대 20개입니다.

            - 건 통화와 받은 통화를 한 번에 찾을 때 쓰세요.
            - `from`이나 `to`와 함께 쓰면 `400`을 받습니다.
            - 번호 형식은 `from`과 같습니다.
            - 통화 중에 전환한 상대(`transfer.to`)는 찾지 않습니다.
            - 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `number=07012340001&number=07012340002`

        status : typing.Optional[typing.Sequence[CallStatusFilter]]
            통화 상태입니다. 값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `status=busy&status=no_answer`

            - `queued`: 발신을 기다리는 중
            - `ringing`: 연결하는 중
            - `in_progress`: 통화 중
            - `completed`: 통화한 뒤 끝남
            - `no_answer`: 받지 않음
            - `busy`: 상대가 통화 중
            - `rejected`: 거절함
            - `canceled`: 받기 전에 건 쪽이 끊음
            - `failed`: 연결하지 못함

        direction : typing.Optional[CallDirectionFilter]
            통화 방향입니다.

            - `inbound`: 받은 통화
            - `outbound`: 건 통화

        started_after : typing.Optional[str]
            이 시각부터 시작된 통화만 조회합니다. 정확히 이 시각에 시작된 통화도 포함합니다.

            시작한 시각만 봅니다. 그 뒤에 상태가 바뀐 통화를 찾아 주지는 않습니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-28T00:00:00Z`(UTC), `2026-12-28T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        started_before : typing.Optional[str]
            이 시각 전에 시작된 통화만 조회합니다. 정확히 이 시각에 시작된 통화는 뺍니다.

            - 시간대를 꼭 넣으세요. 예: `2026-12-29T00:00:00Z`(UTC), `2026-12-29T09:00:00+09:00`(한국 시간)
            - 요청 주소에 직접 쓸 때는 `+`를 `%2B`로 바꾸세요.

        root_only : typing.Optional[bool]
            `true`면 다른 통화에서 이어진 통화를 뺍니다. 기본값은 `false`입니다.

            이어진 통화는 `parentCallId`가 있는 통화입니다. 통화를 다른 번호로 연결하거나, 같은 계정의 번호로 걸 때 생깁니다.

        batch_id : typing.Optional[str]
            이 통화 배치로 건 통화만 조회합니다.

        hangup_cause : typing.Optional[typing.Sequence[str]]
            통화가 끝난 이유입니다. 응답의 `hangup.cause` 값을 넣으세요. 최대 20개입니다.

            값을 여러 개 넣으면 그중 하나라도 맞는 통화를 조회합니다. 예: `hangupCause=user_busy&hangupCause=no_answer`

        limit : typing.Optional[int]
            한 번에 받을 통화 수입니다. 1부터 200까지이고, 기본값은 20입니다.

        cursor : typing.Optional[str]
            다음 페이지를 조회할 때 넣는 값입니다. 이전 응답의 `nextCursor`를 그대로 넣으세요.

            - 필터는 이전 요청과 같아야 합니다. 바꾸면 `400 invalid_cursor`를 받습니다.
            - `limit`은 바꿔도 됩니다.
            - 받은 뒤 최소 24시간 동안 쓸 수 있습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        AsyncPager[CallV3]
            통화 목록입니다. 조건에 맞는 통화가 없으면 `data`가 빈 배열입니다.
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
        통화 하나를 조회합니다.

        목록에 없는 세 가지를 더 줍니다.
        - `transfers`: 전환을 시도한 기록 전체
        - `callerAccess`: 발신자가 먼저 걸어야 하는 통화의 접속번호
        - `failureCode`: 발신자가 먼저 걸어야 하는 통화를 시작하지 못한 이유

        Parameters
        ----------
        call_id : str
            조회할 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        CallDetailV3
            통화 정보입니다.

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
        status: Optional[List[CallStatusFilter]] = SENTINEL,
        direction: Optional[CallDirectionFilter] = SENTINEL,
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
