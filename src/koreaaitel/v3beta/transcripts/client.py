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
        통화 하나의 전사를 만듭니다. 바로 끝나지 않으므로 응답은 전사의 현재 상태입니다.

        전사는 통화마다 하나이고 요금도 한 번만 나옵니다. 이미 처리 중이거나 끝난 통화를 다시 요청하면 새로 만들지 않고 `200` 과 현재 상태를 줍니다.

        Parameters
        ----------
        call_id : str
            전사할 통화의 ID입니다.

        idempotency_key : typing.Optional[str]
            같은 요청을 안전하게 다시 보내기 위한 고유값입니다. UUID를 권합니다. 24시간 유지됩니다.

            - 같은 키와 같은 본문으로 다시 보내면 처음의 상태 코드와 본문을 그대로 줍니다.
            - 처음 요청을 처리하는 중이면 `409 idempotency_in_progress` 입니다.
            - 본문이 다르면 `422 idempotency_key_reused` 입니다.
            - `4xx`·`5xx` 로 끝난 요청은 키를 쓴 것으로 치지 않습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        typing.Union[TranscriptV3, TranscriptV3]
            이미 처리 중이거나 끝난 전사입니다. 새로 만들지 않았습니다.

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
            .set_body(request_body)
        )

        response, status, _ = self.send_request(serialized_request)
        if status in {200, 201} and response in (b"", ""):
            return _typing_cast(Union[TranscriptV3, TranscriptV3], None)
        if status == 200:
            return _typing_cast(
                Union[TranscriptV3, TranscriptV3],
                (
                    None
                    if response in (b"", "")
                    else (
                        TranscriptV3.model_validate(response)
                        if should_validate_response(resolved_config)
                        else construct_lenient(TranscriptV3, response)
                    )
                ),
            )
        if status == 201:
            return _typing_cast(
                Union[TranscriptV3, TranscriptV3],
                (
                    None
                    if response in (b"", "")
                    else (
                        TranscriptV3.model_validate(response)
                        if should_validate_response(resolved_config)
                        else construct_lenient(TranscriptV3, response)
                    )
                ),
            )
        raise ApiError("Error on deserializing the response.", status, response)

    @cast_models
    def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> TranscriptDetailV3:
        """
        통화 하나의 전사 상태와 내용을 조회합니다. 전사를 요청한 적이 없으면 `404 transcript_not_found` 입니다.

        Parameters
        ----------
        call_id : str
            통화 ID

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        TranscriptDetailV3
            전사의 상태와 내용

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
            (
                None
                if response in (b"", "")
                else (
                    TranscriptDetailV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(TranscriptDetailV3, response)
                )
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
        통화 하나의 전사를 만듭니다. 바로 끝나지 않으므로 응답은 전사의 현재 상태입니다.

        전사는 통화마다 하나이고 요금도 한 번만 나옵니다. 이미 처리 중이거나 끝난 통화를 다시 요청하면 새로 만들지 않고 `200` 과 현재 상태를 줍니다.

        Parameters
        ----------
        call_id : str
            전사할 통화의 ID입니다.

        idempotency_key : typing.Optional[str]
            같은 요청을 안전하게 다시 보내기 위한 고유값입니다. UUID를 권합니다. 24시간 유지됩니다.

            - 같은 키와 같은 본문으로 다시 보내면 처음의 상태 코드와 본문을 그대로 줍니다.
            - 처음 요청을 처리하는 중이면 `409 idempotency_in_progress` 입니다.
            - 본문이 다르면 `422 idempotency_key_reused` 입니다.
            - `4xx`·`5xx` 로 끝난 요청은 키를 쓴 것으로 치지 않습니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        typing.Union[TranscriptV3, TranscriptV3]
            이미 처리 중이거나 끝난 전사입니다. 새로 만들지 않았습니다.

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
        통화 하나의 전사 상태와 내용을 조회합니다. 전사를 요청한 적이 없으면 `404 transcript_not_found` 입니다.

        Parameters
        ----------
        call_id : str
            통화 ID

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        TranscriptDetailV3
            전사의 상태와 내용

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
