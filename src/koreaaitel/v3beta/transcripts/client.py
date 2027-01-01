from typing import Any, Optional, cast as _typing_cast, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.sentinel import SENTINEL
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types.utils.base_model import build_request_model
from ..types import CreateTranscriptsRequest, ErrorV3, TranscriptDetailV3, TranscriptV3
from ..net.transport.serializer import Serializer
from ..net.transport.http_response import HttpResponse
from ..net.transport.api_error import ApiError
from ..net.sdk_config import should_validate_response
from ..net.sdk_config import SdkConfig
from ..net.environment.environment import KoreaaitelApiEnvironment
from ..core.request_options import RequestOptions
from ..services.async_.utils.to_async import to_async
from typing import Awaitable


class TranscriptsClient(BaseService):
    """
    Fern-style resource client for TranscriptsClient.
    Exposes this resource's endpoints and, when the resource has sub-resources, lazy
    accessors to its child clients (`client.<parent>.<child>.method(...)`).
    Inherits authentication, base-url and request handling from BaseService.
    """

    def __init__(self, *args, **kwargs):
        """Initialize the resource client, its child clients and method-level configs."""
        super().__init__(*args, **kwargs)
        self._raw_client = self.with_raw_response
        self._create_config: SdkConfig = {}
        self._get_config: SdkConfig = {}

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
    def with_raw_response(self) -> "RawTranscriptsClient":
        """
        Returns a raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers) instead of
        the bare deserialized body.
        """
        return RawTranscriptsClient(self)

    @cast_models
    def create(
        self,
        *,
        call_id: str,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> Union[TranscriptV3, TranscriptV3]:
        """
        통화 녹음을 글로 옮기는 작업(전사)을 시작합니다.

        시간이 걸리는 작업이라 응답에는 통화 내용이 없고 현재 상태만 있습니다. 결과는 `GET /v3/transcripts/{callId}`로 확인하세요.

        **같은 통화를 다시 요청하면**
        - 처리 중이거나 이미 끝난 전사는 새로 시작하지 않습니다. `200`과 현재 상태를 줍니다.
        - 처리하다 실패한 전사(`transcription_failed`)는 다시 시작하고 `201`을 줍니다. 더 시도할 수 없으면 `409 retry_limit_exceeded`입니다.
        - 녹음이 없거나 소리가 없어 실패한 전사는 `422`입니다.

        **요금**
        - 통화마다 전사가 끝났을 때 한 번만 나옵니다. 여러 번 요청해도 다시 나오지 않습니다.
        - 실패한 전사와 말소리가 없는 통화는 요금이 나오지 않습니다.

        Parameters
        ----------
        call_id : str
            전사할 통화의 ID입니다. 끝난 통화만 전사할 수 있습니다.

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
        typing.Union[TranscriptV3, TranscriptV3]
            이미 처리 중이거나 끝난 전사입니다. 새로 시작하지 않았습니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.transcripts.create(
            idempotency_key="\\"00000000-0000-4000-8000-000000000001\\"",
            call_id="CA0123456789abcdef",
        )
        """

        Validator(str).is_optional().is_nullable().validate(
            idempotency_key, "idempotency_key"
        )

        resolved_config = self._get_resolved_config(
            self._create_config, request_options
        )

        request_body = build_request_model(CreateTranscriptsRequest, call_id=call_id)
        Validator(CreateTranscriptsRequest).validate(request_body, "request_body")
        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/transcripts",
                [self.get_access_token(resolved_config)],
                resolved_config,
            )
            .add_header("Idempotency-Key", idempotency_key)
            .add_error(400, ErrorV3)
            .add_error(401, ErrorV3)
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
        if status == 200:
            return _typing_cast(
                Union[TranscriptV3, TranscriptV3],
                self._parse_response(
                    serialized_request,
                    response,
                    lambda response: (
                        TranscriptV3.model_validate(response)
                        if should_validate_response(resolved_config)
                        else construct_lenient(TranscriptV3, response)
                    ),
                ),
            )
        if status == 201:
            return _typing_cast(
                Union[TranscriptV3, TranscriptV3],
                self._parse_response(
                    serialized_request,
                    response,
                    lambda response: (
                        TranscriptV3.model_validate(response)
                        if should_validate_response(resolved_config)
                        else construct_lenient(TranscriptV3, response)
                    ),
                ),
            )
        raise ApiError("Error on deserializing the response.", status, response)

    @cast_models
    def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> TranscriptDetailV3:
        """
        통화 전사의 상태와 내용을 조회합니다.

        처리 중이거나 실패한 전사도 `200`입니다. `status`로 구분하세요.
        - `pending`: 처리 중입니다. 몇 초 간격으로 다시 조회하세요. 대부분 1분 안에 끝납니다.
        - `completed`: 끝났습니다. 내용은 `segments`에 있습니다.
        - `failed`: 실패했습니다. 이유는 `failureCode`에 있습니다.

        Parameters
        ----------
        call_id : str
            전사를 조회할 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        TranscriptDetailV3
            전사의 상태와 내용입니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.transcripts.get(
            call_id="CA0123456789abcdef",
        )
        """

        Validator(str).validate(call_id, "call_id")

        resolved_config = self._get_resolved_config(self._get_config, request_options)

        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/transcripts/{{callId}}",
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
            TranscriptDetailV3,
            self._parse_response(
                serialized_request,
                response,
                lambda response: (
                    TranscriptDetailV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(TranscriptDetailV3, response)
                ),
            ),
        )


class RawTranscriptsClient:
    """
    Raw-response client for TranscriptsClient.

    Each method delegates to the matching :class:`TranscriptsClient` method and wraps the result in
    an ``HttpResponse[T]`` so callers can read ``.data`` alongside ``.status_code`` and
    ``.headers``.
    """

    def __init__(self, client: TranscriptsClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    def create(
        self,
        *,
        call_id: str,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[Union[TranscriptV3, TranscriptV3]]:
        data = TranscriptsClient.create(
            self._client,
            call_id=call_id,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {"idempotency_key": idempotency_key}.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response=self._client._last_response)

    def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[TranscriptDetailV3]:
        data = TranscriptsClient.get(
            self._client, call_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)


class AsyncTranscriptsClient(TranscriptsClient):
    """
    Async wrapper for TranscriptsClient. Mirrors the sync client's endpoints (awaitable) and, for a
    resource with sub-resources, its lazy child accessors (returning the async child clients).
    """

    @property
    def with_raw_response(self) -> "AsyncRawTranscriptsClient":  # type: ignore[override]
        """
        Returns an async raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers).
        """
        return AsyncRawTranscriptsClient(self)

    def create(  # type: ignore[override]
        self,
        *,
        call_id: str,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> Awaitable[Union[TranscriptV3, TranscriptV3]]:
        """
        통화 녹음을 글로 옮기는 작업(전사)을 시작합니다.

        시간이 걸리는 작업이라 응답에는 통화 내용이 없고 현재 상태만 있습니다. 결과는 `GET /v3/transcripts/{callId}`로 확인하세요.

        **같은 통화를 다시 요청하면**
        - 처리 중이거나 이미 끝난 전사는 새로 시작하지 않습니다. `200`과 현재 상태를 줍니다.
        - 처리하다 실패한 전사(`transcription_failed`)는 다시 시작하고 `201`을 줍니다. 더 시도할 수 없으면 `409 retry_limit_exceeded`입니다.
        - 녹음이 없거나 소리가 없어 실패한 전사는 `422`입니다.

        **요금**
        - 통화마다 전사가 끝났을 때 한 번만 나옵니다. 여러 번 요청해도 다시 나오지 않습니다.
        - 실패한 전사와 말소리가 없는 통화는 요금이 나오지 않습니다.

        Parameters
        ----------
        call_id : str
            전사할 통화의 ID입니다. 끝난 통화만 전사할 수 있습니다.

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
        typing.Union[TranscriptV3, TranscriptV3]
            이미 처리 중이거나 끝난 전사입니다. 새로 시작하지 않았습니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.transcripts.create(
                idempotency_key="\\"00000000-0000-4000-8000-000000000001\\"",
                call_id="CA0123456789abcdef",
            )


        asyncio.run(main())
        """
        return to_async(super().create)(
            call_id=call_id,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {"idempotency_key": idempotency_key}.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )

    def get(  # type: ignore[override]
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> Awaitable[TranscriptDetailV3]:
        """
        통화 전사의 상태와 내용을 조회합니다.

        처리 중이거나 실패한 전사도 `200`입니다. `status`로 구분하세요.
        - `pending`: 처리 중입니다. 몇 초 간격으로 다시 조회하세요. 대부분 1분 안에 끝납니다.
        - `completed`: 끝났습니다. 내용은 `segments`에 있습니다.
        - `failed`: 실패했습니다. 이유는 `failureCode`에 있습니다.

        Parameters
        ----------
        call_id : str
            전사를 조회할 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        TranscriptDetailV3
            전사의 상태와 내용입니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.transcripts.get(
                call_id="CA0123456789abcdef",
            )


        asyncio.run(main())
        """
        return to_async(super().get)(call_id, request_options=request_options)


class AsyncRawTranscriptsClient:
    """
    Async raw-response client for AsyncTranscriptsClient.
    """

    def __init__(self, client: AsyncTranscriptsClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    async def create(
        self,
        *,
        call_id: str,
        idempotency_key: Optional[str] = SENTINEL,
        request_options: Optional[RequestOptions] = None,
    ) -> HttpResponse[Union[TranscriptV3, TranscriptV3]]:
        data = await AsyncTranscriptsClient.create(
            self._client,
            call_id=call_id,
            **dict[str, Any](
                {
                    k: v
                    for k, v in {"idempotency_key": idempotency_key}.items()
                    if v is not SENTINEL
                }
            ),
            request_options=request_options,
        )
        return HttpResponse(data=data, response=self._client._last_response)

    async def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[TranscriptDetailV3]:
        data = await AsyncTranscriptsClient.get(
            self._client, call_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)
