from typing import Any, Optional, cast as _typing_cast, Generator, Union
from ..services.utils.validator import Validator
from ..services.utils.base_service import BaseService
from ..types.utils.cast_models import cast_models
from ..types.utils.base_model import construct_lenient
from ..types import ErrorV3, RecordingV3
from ..net.transport.serializer import Serializer
from ..net.transport.http_response import HttpResponse
from ..net.sdk_config import should_validate_response
from ..net.sdk_config import SdkConfig
from ..net.environment.environment import KoreaaitelApiEnvironment
from ..core.request_options import RequestOptions
from ..services.async_.utils.to_async import to_async
from typing import Awaitable, AsyncGenerator
import asyncio
import threading


class RecordingsClient(BaseService):
    """
    Fern-style resource client for RecordingsClient.
    Exposes this resource's endpoints and, when the resource has sub-resources, lazy
    accessors to its child clients (`client.<parent>.<child>.method(...)`).
    Inherits authentication, base-url and request handling from BaseService.
    """

    def __init__(self, *args, **kwargs):
        """Initialize the resource client, its child clients and method-level configs."""
        super().__init__(*args, **kwargs)
        self._raw_client = self.with_raw_response
        self._get_config: SdkConfig = {}
        self._download_config: SdkConfig = {}

    def set_get_config(self, config: SdkConfig):
        """
        Sets method-level configuration for get.

        :param SdkConfig config: Configuration dictionary to override service-level defaults.
        :return: The service instance for method chaining.
        """
        self._get_config = config
        return self

    def set_download_config(self, config: SdkConfig):
        """
        Sets method-level configuration for download.

        :param SdkConfig config: Configuration dictionary to override service-level defaults.
        :return: The service instance for method chaining.
        """
        self._download_config = config
        return self

    @property
    def with_raw_response(self) -> "RawRecordingsClient":
        """
        Returns a raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers) instead of
        the bare deserialized body.
        """
        return RawRecordingsClient(self)

    @cast_models
    def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> RecordingV3:
        """
        통화 녹음의 상태를 조회합니다. 파일은 `GET /v3/recordings/{callId}/content`로 받습니다.

        저장 중인 녹음도 `200`입니다. `status`로 구분하세요.
        - `pending`: 통화 중이면 끝난 뒤에 조회하세요. 끝난 통화는 대부분 1초 안에 받을 수 있습니다.
        - `completed`: 파일을 받을 수 있습니다.

        통화가 끝난 뒤 녹음이 없으면 `404 recording_not_found`로 바뀝니다. 그때는 더 조회하지 마세요.

        녹음 파일은 90일 동안 보관합니다. 콘솔에서 보관 기간을 12개월로 늘리거나 더 짧게 줄일 수 있습니다.

        Parameters
        ----------
        call_id : str
            녹음을 조회할 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        RecordingV3
            녹음의 상태입니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        client.recordings.get(
            call_id="CA0123456789abcdef",
        )
        """

        Validator(str).validate(call_id, "call_id")

        resolved_config = self._get_resolved_config(self._get_config, request_options)

        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/recordings/{{callId}}",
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
            RecordingV3,
            self._parse_response(
                serialized_request,
                response,
                lambda response: (
                    RecordingV3.model_validate(response)
                    if should_validate_response(resolved_config)
                    else construct_lenient(RecordingV3, response)
                ),
            ),
        )

    @cast_models
    def download(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> Generator[bytes, None, None]:
        """
        통화 녹음 파일(WAV)을 받습니다. SDK가 파일 주소로 이동해 파일 내용을 돌려줍니다.

        녹음을 저장하고 있으면 `409 recording_not_ready` 오류가 납니다. `recordings.get`의 `status`로 먼저 확인할 수 있습니다.

        Parameters
        ----------
        call_id : str
            녹음을 받을 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        typing.Iterator[bytes]
            녹음 파일(WAV)입니다.

        Examples
        --------
        from koreaaitel import KoreaaitelApi

        client = KoreaaitelApi(
            token="YOUR_TOKEN",
        )
        response = client.recordings.download(
            call_id="CA0123456789abcdef",
        )
        for chunk in response:
            print(chunk)
        """

        Validator(str).validate(call_id, "call_id")

        resolved_config = self._get_resolved_config(
            self._download_config, request_options
        )

        serialized_request = (
            Serializer(
                f"{self._resolve_base_url(resolved_config) or KoreaaitelApiEnvironment.DEFAULT.url}/v3/recordings/{{callId}}/content",
                [self.get_access_token(resolved_config)],
                resolved_config,
            )
            .add_path("callId", call_id)
            .add_error(400, ErrorV3)
            .add_error(401, ErrorV3)
            .add_error(403, ErrorV3)
            .add_error(404, ErrorV3)
            .add_error(409, ErrorV3)
            .add_error(429, ErrorV3)
            .add_error(500, ErrorV3)
            .add_error(503, ErrorV3)
            .serialize()
            .set_method("GET")
            .set_binary_download()
        )

        for response, _, _ in self.stream_request(serialized_request):
            yield response


class RawRecordingsClient:
    """
    Raw-response client for RecordingsClient.

    Each method delegates to the matching :class:`RecordingsClient` method and wraps the result in
    an ``HttpResponse[T]`` so callers can read ``.data`` alongside ``.status_code`` and
    ``.headers``.
    """

    def __init__(self, client: RecordingsClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[RecordingV3]:
        data = RecordingsClient.get(
            self._client, call_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)

    def download(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[Generator[bytes, None, None]]:
        _call_client = self._client._for_one_call()
        data = RecordingsClient.download(
            _call_client, call_id, request_options=request_options
        )
        return HttpResponse(
            data=data, response_source=lambda: _call_client._last_response
        )


class AsyncRecordingsClient(RecordingsClient):
    """
    Async wrapper for RecordingsClient. Mirrors the sync client's endpoints (awaitable) and, for a
    resource with sub-resources, its lazy child accessors (returning the async child clients).
    """

    @property
    def with_raw_response(self) -> "AsyncRawRecordingsClient":  # type: ignore[override]
        """
        Returns an async raw-response client whose methods mirror this resource but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers).
        """
        return AsyncRawRecordingsClient(self)

    def get(  # type: ignore[override]
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> Awaitable[RecordingV3]:
        """
        통화 녹음의 상태를 조회합니다. 파일은 `GET /v3/recordings/{callId}/content`로 받습니다.

        저장 중인 녹음도 `200`입니다. `status`로 구분하세요.
        - `pending`: 통화 중이면 끝난 뒤에 조회하세요. 끝난 통화는 대부분 1초 안에 받을 수 있습니다.
        - `completed`: 파일을 받을 수 있습니다.

        통화가 끝난 뒤 녹음이 없으면 `404 recording_not_found`로 바뀝니다. 그때는 더 조회하지 마세요.

        녹음 파일은 90일 동안 보관합니다. 콘솔에서 보관 기간을 12개월로 늘리거나 더 짧게 줄일 수 있습니다.

        Parameters
        ----------
        call_id : str
            녹음을 조회할 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        RecordingV3
            녹음의 상태입니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            await client.recordings.get(
                call_id="CA0123456789abcdef",
            )


        asyncio.run(main())
        """
        return to_async(super().get)(call_id, request_options=request_options)

    def download(  # type: ignore[override]
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> AsyncGenerator[bytes, None]:
        """
        통화 녹음 파일(WAV)을 받습니다. SDK가 파일 주소로 이동해 파일 내용을 돌려줍니다.

        녹음을 저장하고 있으면 `409 recording_not_ready` 오류가 납니다. `recordings.get`의 `status`로 먼저 확인할 수 있습니다.

        Parameters
        ----------
        call_id : str
            녹음을 받을 통화의 ID입니다.

        request_options : typing.Optional[RequestOptions]
            Request-specific configuration.

        Returns
        -------
        typing.AsyncIterator[bytes]
            녹음 파일(WAV)입니다.

        Examples
        --------
        import asyncio

        from koreaaitel import AsyncKoreaaitelApi

        client = AsyncKoreaaitelApi(
            token="YOUR_TOKEN",
        )


        async def main() -> None:
            async for chunk in client.recordings.download(
                call_id="CA0123456789abcdef",
            ):
                print(chunk)


        asyncio.run(main())
        """
        sync_generator = super().download(call_id, request_options=request_options)

        async def async_generator():
            exhausted = object()
            closing = threading.Event()

            def pull():
                try:
                    return next(sync_generator, exhausted)
                finally:
                    if closing.is_set():
                        sync_generator.close()

            try:
                while True:
                    item = await asyncio.to_thread(pull)
                    if item is exhausted:
                        return
                    yield item
            finally:
                closing.set()
                try:
                    sync_generator.close()
                except ValueError as error:
                    if "already executing" not in str(error):
                        raise

        return async_generator()


class AsyncRawRecordingsClient:
    """
    Async raw-response client for AsyncRecordingsClient.
    """

    def __init__(self, client: AsyncRecordingsClient):
        self._client = client
        self._client_wrapper = client._client_wrapper

    async def get(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[RecordingV3]:
        data = await AsyncRecordingsClient.get(
            self._client, call_id, request_options=request_options
        )
        return HttpResponse(data=data, response=self._client._last_response)

    def download(
        self, call_id: str, *, request_options: Optional[RequestOptions] = None
    ) -> HttpResponse[AsyncGenerator[bytes, None]]:
        _call_client = self._client._for_one_call()
        data = AsyncRecordingsClient.download(
            _call_client, call_id, request_options=request_options
        )
        return HttpResponse(
            data=data, response_source=lambda: _call_client._last_response
        )
