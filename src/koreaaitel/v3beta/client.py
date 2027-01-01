import warnings
import requests
import logging
from typing import Any, Callable, Dict, Optional, TYPE_CHECKING, Union
from .net.environment import KoreaaitelApiEnvironment
from .services.utils.base_service import BaseService
from .net.sdk_config import SdkConfig, RetryConfig
from typing import Awaitable

if TYPE_CHECKING:
    from .core.httpx_session import HttpxSessionLike
    from .calls.client import CallsClient, AsyncCallsClient
    from .transcripts.client import TranscriptsClient, AsyncTranscriptsClient
    from .messages.client import MessagesClient, AsyncMessagesClient
    from .recordings.client import RecordingsClient, AsyncRecordingsClient


class KoreaaitelApi(BaseService):
    """
    Main SDK client for KoreaaitelApi (Fern nested resource layout).
    Exposes each top-level resource as a lazy accessor (`client.<resource>.method(...)`),
    threads a single configured transport down to every nested resource client, and binds
    any ungrouped (root) endpoints directly.
    """

    def __init__(
        self,
        *,
        token: Optional[Union[str, Callable[[], str]]] = None,
        _token_getter_override: Optional[Callable[[], str]] = None,
        base_url: Union[KoreaaitelApiEnvironment, str, None] = None,
        environment: Optional[KoreaaitelApiEnvironment] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[float] = None,
        timeout_ms: Optional[int] = None,
        http_client: Optional[requests.Session] = None,
        httpx_client: Optional[Any] = None,
        follow_redirects: bool = True,
        logger: Optional[logging.Logger] = None,
        retry: Optional["RetryConfig"] = None,
        max_retries: Optional[int] = None,
        stream_reconnection_enabled: Optional[bool] = None,
        max_stream_reconnection_attempts: Optional[int] = None,
    ):
        """Initializes the KoreaaitelApi SDK client."""
        if environment is not None and base_url is None:
            base_url = environment
        _resolved_url = (
            base_url.value
            if isinstance(base_url, KoreaaitelApiEnvironment)
            else base_url
        )
        super().__init__(
            base_url=_resolved_url,
            http_client=http_client,
            follow_redirects=follow_redirects,
            logger=logger,
        )
        self._calls: Any = None
        self._transcripts: Any = None
        self._messages: Any = None
        self._recordings: Any = None
        if max_retries is not None:
            retry = {**(retry or {}), "attempts": max_retries}
        if _token_getter_override is not None:
            token = _token_getter_override
        self.set_access_token(token)
        if httpx_client is not None:
            from .core.httpx_session import HttpxSession

            self.set_http_client(HttpxSession(httpx_client))
        self._custom_headers = headers
        self._given_base_url = base_url if isinstance(base_url, str) else None
        if headers:
            self.set_config(
                {
                    **self._service_config,
                    "additional_headers": {
                        **(self._service_config.get("additional_headers") or {}),
                        **headers,
                    },
                }
            )
        if timeout_ms is not None:
            warnings.warn(
                "`timeout_ms` is deprecated; use `timeout` (in seconds) instead.",
                DeprecationWarning,
                stacklevel=2,
            )
            timeout = timeout_ms / 1000 if timeout is None else timeout
        if timeout is None:
            timeout = 60
        self.set_timeout(timeout)
        if retry is not None:
            self.set_retry(retry)
        if stream_reconnection_enabled is not None:
            self.set_config(
                {
                    **self._service_config,
                    "stream_reconnection_enabled": stream_reconnection_enabled,
                }
            )
        if max_stream_reconnection_attempts is not None:
            self.set_config(
                {
                    **self._service_config,
                    "max_stream_reconnection_attempts": max_stream_reconnection_attempts,
                }
            )

    def set_base_url(self, base_url: Union[KoreaaitelApiEnvironment, str]):
        """
        Sets the base URL for the whole SDK, including every resource client already built.

        Resource clients are built lazily and cached holding a COPY of the root's base URL, so the
        inherited setter -- which only rebinds the receiver -- left an already-materialised child
        routing to the old host. Switching environment after one call had built a child kept
        sending that child's requests to the previous server, silently and with no error. Each
        child forwards to its own sub-resources in turn.

        :param base_url: The base URL to be set, as a string or an KoreaaitelApiEnvironment enum member.
        :return: The SDK instance.
        """
        super().set_base_url(base_url)
        if self._calls is not None:
            self._calls.set_base_url(base_url)
        if self._transcripts is not None:
            self._transcripts.set_base_url(base_url)
        if self._messages is not None:
            self._messages.set_base_url(base_url)
        if self._recordings is not None:
            self._recordings.set_base_url(base_url)

        return self

    def set_config(self, config: SdkConfig):
        """
        Sets service-level configuration for the whole SDK, including every resource client
        already built.

        Resource clients are built lazily and cached holding a reference to the root's config, and
        both this setter and `set_retry` REBIND `_service_config` rather than mutating it -- so a
        caller who touched a resource before reconfiguring the root got a silently stale child.
        The root wins: last writer overwrites, the same rule `set_base_url` and `set_timeout`
        follow, which keeps the root and its resources in exact agreement. Narrower scopes are
        untouched, because method-level config (`set_<method>_config`) and per-call
        `request_options` live in their own attributes and are never overwritten by this. Each
        child forwards to its own sub-resources in turn.

        :param SdkConfig config: Configuration dictionary to override SDK-level defaults.
        :return: The SDK instance.
        """
        super().set_config(config)
        if self._calls is not None:
            self._calls.set_config(config)
        if self._transcripts is not None:
            self._transcripts.set_config(config)
        if self._messages is not None:
            self._messages.set_config(config)
        if self._recordings is not None:
            self._recordings.set_config(config)

        return self

    def set_timeout(self, timeout: float):
        """
        Sets the timeout for the whole SDK, including every resource client already built.

        Resource clients are built lazily and cached with a COPY of the root's timeout baked into
        their request handler, so the inherited setter -- which only rebinds the receiver and
        rebuilds the receiver's handler -- left an already-materialised child on the old timeout.

        :param float timeout: The timeout (in seconds) to be set.
        :return: The SDK instance.
        """
        super().set_timeout(timeout)
        if self._calls is not None:
            self._calls.set_timeout(timeout)
        if self._transcripts is not None:
            self._transcripts.set_timeout(timeout)
        if self._messages is not None:
            self._messages.set_timeout(timeout)
        if self._recordings is not None:
            self._recordings.set_timeout(timeout)

        return self

    def set_http_client(self, http_client: Optional["HttpxSessionLike"]):
        """
        Sets a custom HTTP client for the whole SDK, including every resource client already
        built.

        Resource clients are built lazily and cached with a COPY of the root's http_client baked
        into their request handler, so the inherited setter -- which only rebinds the receiver and
        rebuilds the receiver's handler -- left an already-materialised child on the old client.

        :param http_client: A requests.Session-compatible client, used as-is. Pass None to fall
            back to the module-level requests API.
        :return: The SDK instance.
        """
        super().set_http_client(http_client)
        if self._calls is not None:
            self._calls.set_http_client(http_client)
        if self._transcripts is not None:
            self._transcripts.set_http_client(http_client)
        if self._messages is not None:
            self._messages.set_http_client(http_client)
        if self._recordings is not None:
            self._recordings.set_http_client(http_client)

        return self

    def set_follow_redirects(self, follow_redirects: bool):
        """
        Sets whether HTTP redirects (3xx responses) are followed automatically, for the whole
        SDK, including every resource client already built.

        :param bool follow_redirects: False to return a 3xx response as-is instead of following it.
        :return: The SDK instance.
        """
        super().set_follow_redirects(follow_redirects)
        if self._calls is not None:
            self._calls.set_follow_redirects(follow_redirects)
        if self._transcripts is not None:
            self._transcripts.set_follow_redirects(follow_redirects)
        if self._messages is not None:
            self._messages.set_follow_redirects(follow_redirects)
        if self._recordings is not None:
            self._recordings.set_follow_redirects(follow_redirects)

        return self

    def set_logging(self, logger: Optional[logging.Logger]):
        """
        Sets the logger requests/responses are written to, for the whole SDK, including every
        resource client already built.

        :param logger: A standard library logger. Pass None (the default) to disable logging.
            Authorization and Cookie header values are always redacted from logged output.
        :return: The SDK instance.
        """
        super().set_logging(logger)
        if self._calls is not None:
            self._calls.set_logging(logger)
        if self._transcripts is not None:
            self._transcripts.set_logging(logger)
        if self._messages is not None:
            self._messages.set_logging(logger)
        if self._recordings is not None:
            self._recordings.set_logging(logger)

        return self

    def set_access_token(self, access_token: Optional[Union[str, Callable[[], str]]]):
        """
        Sets the access token for the whole SDK, including every resource client already built.

        A child is constructed with a COPY of the root's default headers and is then cached, so
        the inherited setter -- which only mutates the receiver's own headers -- left an
        already-materialised child on the old token. Each child forwards to its own sub-resources
        in turn.

        :param access_token: The access token to be set.
        :return: The SDK instance.
        """
        super().set_access_token(access_token)
        if self._calls is not None:
            self._calls.set_access_token(access_token)
        if self._transcripts is not None:
            self._transcripts.set_access_token(access_token)
        if self._messages is not None:
            self._messages.set_access_token(access_token)
        if self._recordings is not None:
            self._recordings.set_access_token(access_token)

        return self

    @property
    def calls(self) -> "CallsClient":
        """Lazily construct and return the calls resource client."""
        if self._calls is None:
            from .calls.client import CallsClient

            _child = CallsClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._calls = _child
        return self._calls

    @property
    def transcripts(self) -> "TranscriptsClient":
        """Lazily construct and return the transcripts resource client."""
        if self._transcripts is None:
            from .transcripts.client import TranscriptsClient

            _child = TranscriptsClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._transcripts = _child
        return self._transcripts

    @property
    def messages(self) -> "MessagesClient":
        """Lazily construct and return the messages resource client."""
        if self._messages is None:
            from .messages.client import MessagesClient

            _child = MessagesClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._messages = _child
        return self._messages

    @property
    def recordings(self) -> "RecordingsClient":
        """Lazily construct and return the recordings resource client."""
        if self._recordings is None:
            from .recordings.client import RecordingsClient

            _child = RecordingsClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._recordings = _child
        return self._recordings

    @property
    def with_raw_response(self) -> "RawKoreaaitelApi":
        """
        Returns a raw-response client whose methods mirror this client's ROOT endpoints but return
        ``HttpResponse[T]`` (parsed body plus the raw status code and headers) instead of the bare
        deserialized body. Resource clients expose their own `with_raw_response`.
        """
        return RawKoreaaitelApi(self)


class RawKoreaaitelApi:
    """
    Raw-response client for KoreaaitelApi's root endpoints.

    Each method delegates to the matching :class:`KoreaaitelApi` method and wraps the result in an
    ``HttpResponse[T]`` so callers can read ``.data`` alongside ``.status_code`` and ``.headers``.
    A fully-grouped spec binds nothing to the root, so this is then a bare shell and the endpoints
    are reached through each resource client's own raw client.
    """

    def __init__(self, client: KoreaaitelApi):
        self._client = client


class AsyncKoreaaitelApi(KoreaaitelApi):
    """
    Async SDK client for KoreaaitelApi. Mirrors the sync client with awaitable endpoints and async
    resource accessors.
    """

    def __init__(
        self,
        *,
        token: Optional[Union[str, Callable[[], str]]] = None,
        _token_getter_override: Optional[Callable[[], str]] = None,
        base_url: Union[KoreaaitelApiEnvironment, str, None] = None,
        environment: Optional[KoreaaitelApiEnvironment] = None,
        headers: Optional[Dict[str, str]] = None,
        timeout: Optional[float] = None,
        timeout_ms: Optional[int] = None,
        http_client: Optional[requests.Session] = None,
        httpx_client: Optional[Any] = None,
        follow_redirects: bool = True,
        logger: Optional[logging.Logger] = None,
        retry: Optional["RetryConfig"] = None,
        max_retries: Optional[int] = None,
        stream_reconnection_enabled: Optional[bool] = None,
        max_stream_reconnection_attempts: Optional[int] = None,
        async_token: Optional[Callable[[], Awaitable[str]]] = None,
    ):
        """Initializes the async client; ``async_token`` is an async token supplier, which wins over ``token``."""
        if async_token is not None:
            token = async_token
        super().__init__(
            token=token,
            _token_getter_override=_token_getter_override,
            base_url=base_url,
            environment=environment,
            headers=headers,
            timeout=timeout,
            timeout_ms=timeout_ms,
            http_client=http_client,
            httpx_client=httpx_client,
            follow_redirects=follow_redirects,
            logger=logger,
            retry=retry,
            max_retries=max_retries,
            stream_reconnection_enabled=stream_reconnection_enabled,
            max_stream_reconnection_attempts=max_stream_reconnection_attempts,
        )

    @property
    def calls(self) -> "AsyncCallsClient":
        """Lazily construct and return the async calls resource client."""
        if self._calls is None:
            from .calls.client import AsyncCallsClient

            _child = AsyncCallsClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._calls = _child
        return self._calls

    @property
    def transcripts(self) -> "AsyncTranscriptsClient":
        """Lazily construct and return the async transcripts resource client."""
        if self._transcripts is None:
            from .transcripts.client import AsyncTranscriptsClient

            _child = AsyncTranscriptsClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._transcripts = _child
        return self._transcripts

    @property
    def messages(self) -> "AsyncMessagesClient":
        """Lazily construct and return the async messages resource client."""
        if self._messages is None:
            from .messages.client import AsyncMessagesClient

            _child = AsyncMessagesClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._messages = _child
        return self._messages

    @property
    def recordings(self) -> "AsyncRecordingsClient":
        """Lazily construct and return the async recordings resource client."""
        if self._recordings is None:
            from .recordings.client import AsyncRecordingsClient

            _child = AsyncRecordingsClient(base_url=self.base_url)
            _child._default_headers = self._default_headers.copy()
            _child._timeout = self._timeout
            _child._http_client = self._http_client
            _child._follow_redirects = self._follow_redirects
            _child._logger = self._logger
            _child._service_config = self._service_config
            _child._update_request_handler()
            self._recordings = _child
        return self._recordings

    @property
    def with_raw_response(self) -> "AsyncRawKoreaaitelApi":  # type: ignore[override]
        """
        Returns an async raw-response client whose methods mirror this client's ROOT endpoints but
        return ``HttpResponse[T]`` (parsed body plus the raw status code and headers).
        """
        return AsyncRawKoreaaitelApi(self)


class AsyncRawKoreaaitelApi:
    """
    Async raw-response client for AsyncKoreaaitelApi's root endpoints.
    """

    def __init__(self, client: AsyncKoreaaitelApi):
        self._client = client
