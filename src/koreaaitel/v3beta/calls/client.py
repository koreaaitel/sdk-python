import datetime as dt
from typing import Any, Optional, cast as _typing_cast, Dict, Generator, List, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.sentinel import SENTINEL
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types.utils.base_model import build_request_model
from ..types import (
    CallDetailV3,
    CallDirectionFilter,
    CallListV3,
    CallStatusFilter,
    CallV3,
    CreateCallsRequest,
    CreateCallsRequestCallerIdMode,
    CreateCallsRequestHandler,
    CreateCallsRequestMachineDetection,
    CreateCallsRequestStatusCallback,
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
        started_after: Optional[dt.datetime] = SENTINEL,
        started_before: Optional[dt.datetime] = SENTINEL,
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
        Validator(dt.datetime).is_optional().is_nullable().validate(
            started_after, "started_after"
        )
        Validator(dt.datetime).is_optional().is_nullable().validate(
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
                parsed_response = self._parse_response(
                    serialized_request,
                    response,
                    lambda response: (
                        CallListV3.model_validate(response)
                        if should_validate_response(resolved_config)
                        else construct_lenient(CallListV3, response)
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
        to: str,
        handler: CreateCallsRequestHandler,
        from_: Optional[str] = SENTINEL,
        caller_id_mode: Optional[CreateCallsRequestCallerIdMode] = SENTINEL,
        call_token: Optional[str] = SENTINEL,
        ring_timeout_seconds: Optional[int] = SENTINEL,
        max_duration_seconds: Optional[int] = SENTINEL,
        send_digits: Optional[str] = SENTINEL,
        record: Optional[bool] = SENTINEL,
        machine_detection: Optional[CreateCallsRequestMachineDetection] = SENTINEL,
        metadata: Optional[Dict[str, str]] = SENTINEL,
        status_callback: Optional[CreateCallsRequestStatusCallback] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> CallDetailV3:
        """
        전화를 한 통 겁니다.

        두 가지를 정하세요.
        - 어떤 번호로 걸지: `from`. 내 번호가 아니면 `callerIdMode`도 넣으세요.
        - 상대가 받으면 무엇이 통화를 처리할지: `handler`

        `201`은 통화를 만들었다는 뜻입니다. 상대가 받았는지는 `GET /v3/calls/{callId}`나 `statusCallback`으로 확인하세요.

        **두 번 걸지 않으려면**
        - 통화마다 새 `Idempotency-Key`를 넣으세요. 응답이 없거나 `5xx`면 같은 키로 다시 요청하세요.
        - 키는 24시간 동안 유지됩니다. 그 뒤에 같은 키로 요청하면 새로 겁니다.
        - 키 없이 요청했다면 1분쯤 기다린 뒤 통화 목록에서 확인하세요. 받는 번호와 시작 시각으로 찾습니다.
        - `customer_mobile`은 키를 꼭 넣으세요. 고객을 기다리는 통화는 목록에 나오지 않습니다.

        Parameters
        ----------
        to : str
            전화를 받을 번호입니다.

            `+821012345678`, `01012345678`, `010-1234-5678`, `15880000` 형식을 모두 받습니다. 해외 번호는 `+`로 시작해야 합니다.

            - `from`이 국내 번호이면 해외로 걸 때 계정 승인이 필요합니다.
            - `from`이 `+1` 번호이면 미국과 캐나다로만 걸 수 있습니다.

        handler : CreateCallsRequestHandler
            상대가 받은 뒤 통화를 처리할 곳입니다. `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요.

            `sdk_agent`는 `from`이 있으면 `type`만 넣습니다.

        from_ : typing.Optional[str]
            발신번호입니다. 형식은 `to`와 같습니다. 응답의 `from`에도 이 번호가 나옵니다.

            보통 이 계정의 번호를 넣습니다. 다른 번호로 걸려면 `callerIdMode`를 함께 넣으세요.

            [통화 발신번호 표기](https://koreaaitel.com/docs/presentation-numbers)를 연결한 번호이면 상대에게 그 표기 번호가 보입니다. 응답에는 나오지 않습니다.

        caller_id_mode : typing.Optional[CreateCallsRequestCallerIdMode]
            상대에게 어떤 번호를 표시할지입니다. 생략하면 `account_number`입니다.

            - `account_number`: 이 계정의 번호. `from`을 꼭 넣으세요.
            - `shared_010`: 공용 010 번호 중 하나. 표시된 번호는 `presentedFrom`에 있습니다. 다른 방식은 `presentedFrom`이 `null`입니다. `from`은 생략할 수 있습니다.
            - `original_caller`: 걸려 온 통화의 발신자 번호. `from` 대신 `callToken`을 넣으세요.
            - `customer_mobile`: 내 서비스를 쓰는 고객의 휴대전화 번호. `from`에 그 010 번호를 넣으세요.

            `account_number`가 아닌 방식은 계정마다 먼저 열어야 하고, 국내 번호로만 걸 수 있습니다.

            **`original_caller`로 걸 때**
            - 걸려 온 통화와 따로 새 통화를 겁니다. 두 통화는 저절로 이어지지 않습니다.
            - 두 통화의 소리를 잇는 일은 내 서버에서 해야 합니다. [CallToken](https://koreaaitel.com/docs/call-token)을 참고하세요.

            **`customer_mobile`로 걸 때**
            1. 응답의 `status`는 `awaiting_caller`이고 접속번호는 `callerAccess`에 있습니다.
            2. 접속번호를 고객에게 보여 주세요. 고객은 `from` 휴대전화로 3분 안에 접속번호로 걸어야 합니다.
            3. 고객이 걸면 확인한 뒤 같은 `callId`로 `to`에 겁니다. 걸지 않으면 `expired`로 끝납니다.

            `shared_010`에 이 계정의 번호를 `from`으로 넣으면 그 번호의 통화로 남습니다. 생략하면 응답의 `from`에도 공용 010 번호가 나옵니다.

        call_token : typing.Optional[str]
            걸려 온 통화의 웹훅에서 받은 `CallToken`입니다. `callerIdMode`가 `original_caller`일 때만 넣습니다.

            그 통화가 이어지는 동안에만 쓸 수 있습니다. 표시할 번호는 이 값으로 정해집니다.

        ring_timeout_seconds : typing.Optional[int]
            상대가 받기를 기다리는 시간(초)입니다. 1~600이고 생략하면 30입니다. 지나면 `no_answer`로 끝납니다.

        max_duration_seconds : typing.Optional[int]
            최대 통화 시간(초)입니다. 30~43200이고, 생략하면 제한하지 않습니다.

            상대가 받은 때부터 셉니다. 대기와 전환 중에도 셉니다. 실제로는 몇 초 차이가 날 수 있습니다. 시간이 되면 안내 없이 끊고 `hangup.cause`는 `max_duration_reached`입니다.

        send_digits : typing.Optional[str]
            상대가 받으면 누를 번호입니다. 내선이나 ARS 메뉴로 연결할 때 씁니다. 최대 32자입니다.

            - `0`~`9`, `*`, `#`: 누를 번호. 하나는 꼭 있어야 합니다. `#`은 상대 ARS가 요구할 때만 넣으세요.
            - `w`: 0.5초 기다림. 첫 번호를 놓치지 않게 앞에 넣는 것이 좋습니다.

            다 누른 뒤에 `handler`가 시작합니다. 누르지 못해도 통화는 이어집니다. `machineDetection`과 함께 쓸 수 없습니다.

            누른 번호는 응답과 통화 기록에 남지 않습니다.

        record : typing.Optional[bool]
            이 통화를 녹음할지입니다. 생략하면 다음 설정을 따릅니다.
            - `from`에 내 번호를 넣었으면 그 번호의 설정
            - `original_caller`와 `customer_mobile`은 고객의 전화가 들어온 내 번호의 설정
            - `from` 없는 `shared_010`은 계정의 설정

            계정의 통화 녹음이 꺼져 있으면 `true`여도 녹음하지 않습니다. 실제로 녹음하는지는 응답의 `recording.enabled`에 있습니다.

        machine_detection : typing.Optional[CreateCallsRequestMachineDetection]
            자동응답기나 음성사서함이 받았는지 감지합니다. 생략하면 감지하지 않습니다. 부가서비스를 켜야 합니다.

            - `notify`: 결과만 알립니다. 통화는 계속됩니다. 결과는 `answeredBy`에 있습니다.
            - `hang_up`: 자동응답기나 음성사서함이면 끊습니다.

        metadata : typing.Optional[typing.Dict[str, str]]
            통화에 붙여 둘 값입니다. 주문번호처럼 이 통화가 무엇인지 적어 둘 때 씁니다.

            통화 하나를 조회할 때 그대로 돌려줍니다. 통화 목록에는 없고, 이 값으로 찾을 수 없습니다.

            - 50개, 전체 8KB까지입니다.
            - 이름은 1~40자, 값은 500자까지의 문자열입니다.
            - 만든 뒤에는 바꿀 수 없습니다. 통화 기록과 함께 12개월 뒤 지웁니다.

        status_callback : typing.Optional[CreateCallsRequestStatusCallback]
            통화 상태가 바뀔 때마다 알림을 받을 곳입니다. 알림의 내용과 확인 방법은 [통화 상태 웹훅](https://koreaaitel.com/docs/webhooks/status)에 있습니다.

            알림이 오지 않을 수도 있는 통화는 통화 조회로 확인하세요.
            - 고객이 걸어 오지 않아 `expired`가 된 통화
            - 고객이 걸어 왔지만 우리 쪽 오류로 이어 걸지 못한 통화
            - 결과를 알 수 없어 나중에 정리된 통화. 걸고 40분이 지나도 알림이 없으면 조회하세요.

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
        CallDetailV3
            통화를 만들었습니다. 상대가 받았다는 뜻은 아닙니다.  걸지 못한 통화도 `201`일 수 있습니다. 이때 `status`는 `failed`이고 이유는 `failureCode`에 있습니다.  이유를 해결하고 다시 걸 때는 새 `Idempotency-Key`를 넣으세요. 같은 키로는 처음 응답을 다시 받습니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.calls.create(
            idempotency_key="\\"00000000-0000-4000-8000-000000000001\\"",
            to="+821000000000",
            from_="+827000000000",
            handler={
                "type": "agent",
                "agent": {
                    "agent_id": "cmagent0001"
                }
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
            CreateCallsRequest,
            to=to,
            handler=handler,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "caller_id_mode": caller_id_mode,
                        "call_token": call_token,
                        "ring_timeout_seconds": ring_timeout_seconds,
                        "max_duration_seconds": max_duration_seconds,
                        "send_digits": send_digits,
                        "record": record,
                        "machine_detection": machine_detection,
                        "metadata": metadata,
                        "status_callback": status_callback,
                    }.items()
                    if v is not SENTINEL
                }
            ),
        )
        Validator(CreateCallsRequest).validate(request_body, "request_body")
        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/calls",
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
            CallDetailV3,
            self._parse_response(
                serialized_request,
                response,
                lambda response: (
                    CallDetailV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(CallDetailV3, response)
                ),
            ),
        )

    @cast_models
    def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> CallDetailV3:
        """
        통화 하나를 조회합니다.

        목록에 없는 네 가지를 더 줍니다.
        - `transfers`: 전환을 시도한 기록 전체
        - `callerAccess`: 발신자가 먼저 걸어야 하는 통화의 접속번호
        - `failureCode`: 통화를 만들었지만 걸지 못한 이유
        - `metadata`: 통화를 걸 때 붙인 값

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
            self._parse_response(
                serialized_request,
                response,
                lambda response: (
                    CallDetailV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(CallDetailV3, response)
                ),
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
        started_after: Optional[dt.datetime] = SENTINEL,
        started_before: Optional[dt.datetime] = SENTINEL,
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

    def create(
        self,
        *,
        to: str,
        handler: CreateCallsRequestHandler,
        from_: Optional[str] = SENTINEL,
        caller_id_mode: Optional[CreateCallsRequestCallerIdMode] = SENTINEL,
        call_token: Optional[str] = SENTINEL,
        ring_timeout_seconds: Optional[int] = SENTINEL,
        max_duration_seconds: Optional[int] = SENTINEL,
        send_digits: Optional[str] = SENTINEL,
        record: Optional[bool] = SENTINEL,
        machine_detection: Optional[CreateCallsRequestMachineDetection] = SENTINEL,
        metadata: Optional[Dict[str, str]] = SENTINEL,
        status_callback: Optional[CreateCallsRequestStatusCallback] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[CallDetailV3]:
        data = CallsClient.create(
            self._client,
            to=to,
            handler=handler,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "caller_id_mode": caller_id_mode,
                        "call_token": call_token,
                        "ring_timeout_seconds": ring_timeout_seconds,
                        "max_duration_seconds": max_duration_seconds,
                        "send_digits": send_digits,
                        "record": record,
                        "machine_detection": machine_detection,
                        "metadata": metadata,
                        "status_callback": status_callback,
                        "idempotency_key": idempotency_key,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response=self._client._last_response)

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
        started_after: Optional[dt.datetime] = SENTINEL,
        started_before: Optional[dt.datetime] = SENTINEL,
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

    def create(  # type: ignore[override]
        self,
        *,
        to: str,
        handler: CreateCallsRequestHandler,
        from_: Optional[str] = SENTINEL,
        caller_id_mode: Optional[CreateCallsRequestCallerIdMode] = SENTINEL,
        call_token: Optional[str] = SENTINEL,
        ring_timeout_seconds: Optional[int] = SENTINEL,
        max_duration_seconds: Optional[int] = SENTINEL,
        send_digits: Optional[str] = SENTINEL,
        record: Optional[bool] = SENTINEL,
        machine_detection: Optional[CreateCallsRequestMachineDetection] = SENTINEL,
        metadata: Optional[Dict[str, str]] = SENTINEL,
        status_callback: Optional[CreateCallsRequestStatusCallback] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> Awaitable[CallDetailV3]:
        """
        전화를 한 통 겁니다.

        두 가지를 정하세요.
        - 어떤 번호로 걸지: `from`. 내 번호가 아니면 `callerIdMode`도 넣으세요.
        - 상대가 받으면 무엇이 통화를 처리할지: `handler`

        `201`은 통화를 만들었다는 뜻입니다. 상대가 받았는지는 `GET /v3/calls/{callId}`나 `statusCallback`으로 확인하세요.

        **두 번 걸지 않으려면**
        - 통화마다 새 `Idempotency-Key`를 넣으세요. 응답이 없거나 `5xx`면 같은 키로 다시 요청하세요.
        - 키는 24시간 동안 유지됩니다. 그 뒤에 같은 키로 요청하면 새로 겁니다.
        - 키 없이 요청했다면 1분쯤 기다린 뒤 통화 목록에서 확인하세요. 받는 번호와 시작 시각으로 찾습니다.
        - `customer_mobile`은 키를 꼭 넣으세요. 고객을 기다리는 통화는 목록에 나오지 않습니다.

        Parameters
        ----------
        to : str
            전화를 받을 번호입니다.

            `+821012345678`, `01012345678`, `010-1234-5678`, `15880000` 형식을 모두 받습니다. 해외 번호는 `+`로 시작해야 합니다.

            - `from`이 국내 번호이면 해외로 걸 때 계정 승인이 필요합니다.
            - `from`이 `+1` 번호이면 미국과 캐나다로만 걸 수 있습니다.

        handler : CreateCallsRequestHandler
            상대가 받은 뒤 통화를 처리할 곳입니다. `type`에 종류를 넣고, 같은 이름의 필드에 내용을 넣으세요.

            `sdk_agent`는 `from`이 있으면 `type`만 넣습니다.

        from_ : typing.Optional[str]
            발신번호입니다. 형식은 `to`와 같습니다. 응답의 `from`에도 이 번호가 나옵니다.

            보통 이 계정의 번호를 넣습니다. 다른 번호로 걸려면 `callerIdMode`를 함께 넣으세요.

            [통화 발신번호 표기](https://koreaaitel.com/docs/presentation-numbers)를 연결한 번호이면 상대에게 그 표기 번호가 보입니다. 응답에는 나오지 않습니다.

        caller_id_mode : typing.Optional[CreateCallsRequestCallerIdMode]
            상대에게 어떤 번호를 표시할지입니다. 생략하면 `account_number`입니다.

            - `account_number`: 이 계정의 번호. `from`을 꼭 넣으세요.
            - `shared_010`: 공용 010 번호 중 하나. 표시된 번호는 `presentedFrom`에 있습니다. 다른 방식은 `presentedFrom`이 `null`입니다. `from`은 생략할 수 있습니다.
            - `original_caller`: 걸려 온 통화의 발신자 번호. `from` 대신 `callToken`을 넣으세요.
            - `customer_mobile`: 내 서비스를 쓰는 고객의 휴대전화 번호. `from`에 그 010 번호를 넣으세요.

            `account_number`가 아닌 방식은 계정마다 먼저 열어야 하고, 국내 번호로만 걸 수 있습니다.

            **`original_caller`로 걸 때**
            - 걸려 온 통화와 따로 새 통화를 겁니다. 두 통화는 저절로 이어지지 않습니다.
            - 두 통화의 소리를 잇는 일은 내 서버에서 해야 합니다. [CallToken](https://koreaaitel.com/docs/call-token)을 참고하세요.

            **`customer_mobile`로 걸 때**
            1. 응답의 `status`는 `awaiting_caller`이고 접속번호는 `callerAccess`에 있습니다.
            2. 접속번호를 고객에게 보여 주세요. 고객은 `from` 휴대전화로 3분 안에 접속번호로 걸어야 합니다.
            3. 고객이 걸면 확인한 뒤 같은 `callId`로 `to`에 겁니다. 걸지 않으면 `expired`로 끝납니다.

            `shared_010`에 이 계정의 번호를 `from`으로 넣으면 그 번호의 통화로 남습니다. 생략하면 응답의 `from`에도 공용 010 번호가 나옵니다.

        call_token : typing.Optional[str]
            걸려 온 통화의 웹훅에서 받은 `CallToken`입니다. `callerIdMode`가 `original_caller`일 때만 넣습니다.

            그 통화가 이어지는 동안에만 쓸 수 있습니다. 표시할 번호는 이 값으로 정해집니다.

        ring_timeout_seconds : typing.Optional[int]
            상대가 받기를 기다리는 시간(초)입니다. 1~600이고 생략하면 30입니다. 지나면 `no_answer`로 끝납니다.

        max_duration_seconds : typing.Optional[int]
            최대 통화 시간(초)입니다. 30~43200이고, 생략하면 제한하지 않습니다.

            상대가 받은 때부터 셉니다. 대기와 전환 중에도 셉니다. 실제로는 몇 초 차이가 날 수 있습니다. 시간이 되면 안내 없이 끊고 `hangup.cause`는 `max_duration_reached`입니다.

        send_digits : typing.Optional[str]
            상대가 받으면 누를 번호입니다. 내선이나 ARS 메뉴로 연결할 때 씁니다. 최대 32자입니다.

            - `0`~`9`, `*`, `#`: 누를 번호. 하나는 꼭 있어야 합니다. `#`은 상대 ARS가 요구할 때만 넣으세요.
            - `w`: 0.5초 기다림. 첫 번호를 놓치지 않게 앞에 넣는 것이 좋습니다.

            다 누른 뒤에 `handler`가 시작합니다. 누르지 못해도 통화는 이어집니다. `machineDetection`과 함께 쓸 수 없습니다.

            누른 번호는 응답과 통화 기록에 남지 않습니다.

        record : typing.Optional[bool]
            이 통화를 녹음할지입니다. 생략하면 다음 설정을 따릅니다.
            - `from`에 내 번호를 넣었으면 그 번호의 설정
            - `original_caller`와 `customer_mobile`은 고객의 전화가 들어온 내 번호의 설정
            - `from` 없는 `shared_010`은 계정의 설정

            계정의 통화 녹음이 꺼져 있으면 `true`여도 녹음하지 않습니다. 실제로 녹음하는지는 응답의 `recording.enabled`에 있습니다.

        machine_detection : typing.Optional[CreateCallsRequestMachineDetection]
            자동응답기나 음성사서함이 받았는지 감지합니다. 생략하면 감지하지 않습니다. 부가서비스를 켜야 합니다.

            - `notify`: 결과만 알립니다. 통화는 계속됩니다. 결과는 `answeredBy`에 있습니다.
            - `hang_up`: 자동응답기나 음성사서함이면 끊습니다.

        metadata : typing.Optional[typing.Dict[str, str]]
            통화에 붙여 둘 값입니다. 주문번호처럼 이 통화가 무엇인지 적어 둘 때 씁니다.

            통화 하나를 조회할 때 그대로 돌려줍니다. 통화 목록에는 없고, 이 값으로 찾을 수 없습니다.

            - 50개, 전체 8KB까지입니다.
            - 이름은 1~40자, 값은 500자까지의 문자열입니다.
            - 만든 뒤에는 바꿀 수 없습니다. 통화 기록과 함께 12개월 뒤 지웁니다.

        status_callback : typing.Optional[CreateCallsRequestStatusCallback]
            통화 상태가 바뀔 때마다 알림을 받을 곳입니다. 알림의 내용과 확인 방법은 [통화 상태 웹훅](https://koreaaitel.com/docs/webhooks/status)에 있습니다.

            알림이 오지 않을 수도 있는 통화는 통화 조회로 확인하세요.
            - 고객이 걸어 오지 않아 `expired`가 된 통화
            - 고객이 걸어 왔지만 우리 쪽 오류로 이어 걸지 못한 통화
            - 결과를 알 수 없어 나중에 정리된 통화. 걸고 40분이 지나도 알림이 없으면 조회하세요.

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
        CallDetailV3
            통화를 만들었습니다. 상대가 받았다는 뜻은 아닙니다.  걸지 못한 통화도 `201`일 수 있습니다. 이때 `status`는 `failed`이고 이유는 `failureCode`에 있습니다.  이유를 해결하고 다시 걸 때는 새 `Idempotency-Key`를 넣으세요. 같은 키로는 처음 응답을 다시 받습니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.calls.create(
                idempotency_key="\\"00000000-0000-4000-8000-000000000001\\"",
                to="+821000000000",
                from_="+827000000000",
                handler={
                    "type": "agent",
                    "agent": {
                        "agent_id": "cmagent0001"
                    }
                },
            )


        asyncio.run(main())
        """
        return to_async(super().create)(
            to=to,
            handler=handler,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "caller_id_mode": caller_id_mode,
                        "call_token": call_token,
                        "ring_timeout_seconds": ring_timeout_seconds,
                        "max_duration_seconds": max_duration_seconds,
                        "send_digits": send_digits,
                        "record": record,
                        "machine_detection": machine_detection,
                        "metadata": metadata,
                        "status_callback": status_callback,
                        "idempotency_key": idempotency_key,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )

    def get(  # type: ignore[override]
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> Awaitable[CallDetailV3]:
        """
        통화 하나를 조회합니다.

        목록에 없는 네 가지를 더 줍니다.
        - `transfers`: 전환을 시도한 기록 전체
        - `callerAccess`: 발신자가 먼저 걸어야 하는 통화의 접속번호
        - `failureCode`: 통화를 만들었지만 걸지 못한 이유
        - `metadata`: 통화를 걸 때 붙인 값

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
        started_after: Optional[dt.datetime] = SENTINEL,
        started_before: Optional[dt.datetime] = SENTINEL,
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

    async def create(
        self,
        *,
        to: str,
        handler: CreateCallsRequestHandler,
        from_: Optional[str] = SENTINEL,
        caller_id_mode: Optional[CreateCallsRequestCallerIdMode] = SENTINEL,
        call_token: Optional[str] = SENTINEL,
        ring_timeout_seconds: Optional[int] = SENTINEL,
        max_duration_seconds: Optional[int] = SENTINEL,
        send_digits: Optional[str] = SENTINEL,
        record: Optional[bool] = SENTINEL,
        machine_detection: Optional[CreateCallsRequestMachineDetection] = SENTINEL,
        metadata: Optional[Dict[str, str]] = SENTINEL,
        status_callback: Optional[CreateCallsRequestStatusCallback] = SENTINEL,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[CallDetailV3]:
        data = await AsyncCallsClient.create(
            self._client,
            to=to,
            handler=handler,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {
                        "from_": from_,
                        "caller_id_mode": caller_id_mode,
                        "call_token": call_token,
                        "ring_timeout_seconds": ring_timeout_seconds,
                        "max_duration_seconds": max_duration_seconds,
                        "send_digits": send_digits,
                        "record": record,
                        "machine_detection": machine_detection,
                        "metadata": metadata,
                        "status_callback": status_callback,
                        "idempotency_key": idempotency_key,
                    }.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response=self._client._last_response)

    async def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[CallDetailV3]:
        data = await AsyncCallsClient.get(
            self._client, call_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)
