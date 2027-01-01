import random
import re

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Generator, Optional, Tuple
from time import sleep
from urllib.parse import unquote, urlsplit
from .base_handler import BaseHandler
from ...transport.request import Request
from ...transport.response import Response
from ...transport.api_error import ApiConnectionError, ApiError, ApiTimeoutError
from ...transport.request_error import RequestError

# Statuses that say the server never ran the request, so even a write can be sent again.
_NOT_RUN_STATUSES = {408, 429}
_WRITE_METHODS = {"POST", "PATCH"}
# What requests, urllib3 and httpx raise when the connection was never opened.
_NOT_CONNECTED_ERRORS = {
    "ConnectTimeout",
    "ConnectTimeoutError",
    "NewConnectionError",
    "NameResolutionError",
    "ConnectError",
}


def _target(url: str) -> Tuple[str, str, int, str]:
    """
    Where a URL sends a request, ignoring the spelling differences between HTTP libraries.
    """
    parts = urlsplit(url)
    default_port = 443 if parts.scheme == "https" else 80
    return (
        parts.scheme,
        parts.hostname or "",
        parts.port or default_port,
        unquote(parts.path) or "/",
    )


class RetryHandler(BaseHandler):
    """
    Handler for retrying requests.
    Supports configurable retry attempts, exponential backoff with jitter, and specific status codes or HTTP methods to retry.

    :ivar int _max_attempts: The maximum number of attempts, the first request included.
    :ivar int _delay_in_milliseconds: The initial delay between retry attempts in milliseconds.
    :ivar int _max_delay_in_milliseconds: The maximum delay between retry attempts in milliseconds (caps exponential backoff).
    :ivar float _backoff_factor: Multiplier for exponential backoff.
    :ivar int _jitter_in_milliseconds: Maximum random jitter in milliseconds to add to retry delays.
    :ivar set[int] | None _status_codes_to_retry: Specific HTTP status codes to retry (None triggers default: 5xx + 408, 429).
    :ivar set[str] _http_methods_to_retry: HTTP methods that are allowed to be retried.
    """

    def __init__(self):
        """
        Initialize a new instance of RetryHandler.
        """
        super().__init__()
        self._max_attempts = 3
        self._delay_in_milliseconds = 150
        self._max_delay_in_milliseconds = 5000
        self._max_retry_after_delay_in_milliseconds = 60000
        self._backoff_factor = 2
        self._jitter_in_milliseconds = 50
        self._status_codes_to_retry = None
        self._http_methods_to_retry = {
            m.upper() for m in ["GET", "PUT", "DELETE", "HEAD", "OPTIONS"]
        }

    def handle(
        self, request: Request
    ) -> Tuple[Optional[Response], Optional[RequestError]]:
        """
        Retry the request based on configured retry settings.
        Implements exponential backoff with optional jitter between retry attempts.
        Per-request retry config (via request.config['retry']) overrides SDK defaults.

        :param Request request: The request to retry.
        :return: The response and any error that occurred.
        :rtype: Tuple[Optional[Response], Optional[RequestError]]
        :raises RequestError: If the handler chain is incomplete.
        """
        if self._next_handler is None:
            raise RequestError("Handler chain is incomplete")

        retry_config = (request.config or {}).get("retry") or {}
        # "attempts" counts retries, so the first request is not part of it.
        max_attempts = retry_config.get("attempts", self._max_attempts - 1)
        # Sending a multipart body drops its Content-Type header, which a retry needs again.
        headers = dict(request.headers or {})

        response, error = self._next_handler.handle(request)

        try_count = 0
        while try_count < max_attempts and self._should_retry(error, request):
            self._delay(try_count, request, error)
            request.headers = dict(headers)
            response, error = self._next_handler.handle(request)
            try_count += 1

        return response, error

    def stream(
        self, request: Request
    ) -> Generator[Tuple[Optional[Response], Optional[RequestError]], None, None]:
        """
        Retry the request based on configured retry settings.
        Implements exponential backoff with optional jitter between retry attempts.
        Per-request retry config (via request.config['retry']) overrides SDK defaults.

        :param Request request: The request to retry.
        :return: The response and any error that occurred.
        :rtype: Generator[Tuple[Optional[Response], Optional[RequestError]], None, None]
        :raises RequestError: If the handler chain is incomplete.
        """
        if self._next_handler is None:
            raise RequestError("Handler chain is incomplete")

        try:
            retry_config = (request.config or {}).get("retry") or {}
            max_attempts = retry_config.get("attempts", self._max_attempts - 1)
            # A dropped stream is not resumed either when retries are off.
            request.retries_off = max_attempts <= 0
            headers = dict(request.headers or {})
            try_count = 0
            delivered = False
            stream = self._next_handler.stream(request)
            while True:
                response, error = next(stream)
                # A retry reopens the stream from byte 0, so once a frame has reached the caller a
                # retry would replay what they already hold and corrupt anything they concatenate.
                if (
                    not delivered
                    and try_count < max_attempts
                    and self._should_retry(error, request)
                ):
                    self._delay(try_count, request, error)
                    try_count += 1
                    request.headers = dict(headers)
                    stream = self._next_handler.stream(request)  # Retry the request
                else:
                    # An exhausted retry budget is not the end of the stream: every event is
                    # yielded, and only the inner generator running out ends iteration (the
                    # StopIteration below). Breaking here on the attempt count instead truncated
                    # a stream to one event whenever retries were disabled.
                    delivered = delivered or error is None
                    yield response, error

        except StopIteration:
            pass

    def _delay(
        self, try_count: int, request: Request, error: Optional[ApiError] = None
    ) -> None:
        """
        Calculate and apply delay before next retry attempt.
        A server rate-limit timing header (Retry-After / X-RateLimit-Reset) on the error,
        when present, overrides the computed exponential backoff; otherwise exponential
        backoff (capped at max delay, with optional jitter) is used.
        Per-request retry config overrides SDK defaults.

        :param int try_count: Current retry attempt number (0-indexed).
        :param Request request: The request being retried, used to read per-request retry config.
        :param Optional[ApiError] error: The error that triggered the retry (carries headers).
        """
        retry_config = (request.config or {}).get("retry") or {}
        max_retry_after = retry_config.get(
            "max_retry_after_delay_ms", self._max_retry_after_delay_in_milliseconds
        )
        header_delay_ms = self._retry_after_delay(error, max_retry_after)
        if header_delay_ms is not None:
            sleep(header_delay_ms / 1000)
            return

        base_delay = retry_config.get("delay_ms", self._delay_in_milliseconds)
        max_delay = retry_config.get("max_delay_ms", self._max_delay_in_milliseconds)
        backoff_factor = retry_config.get("backoff_factor", self._backoff_factor)
        jitter = retry_config.get("jitter_ms", self._jitter_in_milliseconds)

        # Calculate exponential backoff: initialDelay * (backoffFactor ^ try_count)
        delay = base_delay * (backoff_factor**try_count)

        # Cap at max delay
        delay = min(delay, max_delay)

        # Add jitter: random value between 0 and jitter_ms, never past the cap
        if jitter > 0:
            delay = min(delay + random.uniform(0, jitter), max_delay)

        # Convert to seconds and sleep
        sleep(delay / 1000)

    def _retry_after_delay(
        self, error: Optional[ApiError], max_retry_after_ms: float
    ) -> Optional[float]:
        """
        Return the server-directed retry delay (in milliseconds) from rate-limit response
        headers, honoring Retry-After (delta-seconds or HTTP-date) and, when absent,
        X-RateLimit-Reset (epoch seconds), clamped to max_retry_after_ms. Returns None when
        no usable header is present so the caller falls back to exponential backoff.

        :param Optional[ApiError] error: The error that triggered the retry.
        :param float max_retry_after_ms: Upper bound for a server-directed delay.
        :return: The delay in milliseconds, or None to use exponential backoff.
        :rtype: Optional[float]
        """
        headers = getattr(getattr(error, "response", None), "headers", None)
        if headers is None or max_retry_after_ms <= 0:
            return None

        # retry-after-ms (milliseconds) is a non-standard but finer-grained hint some APIs
        # send (e.g. OpenAI); it takes precedence over the whole-second Retry-After.
        retry_after_ms = headers.get("retry-after-ms")
        if retry_after_ms is not None and re.fullmatch(
            r"\d+(\.\d+)?", str(retry_after_ms).strip()
        ):
            return min(float(str(retry_after_ms).strip()), max_retry_after_ms)

        seconds = self._parse_retry_after(headers.get("Retry-After"))
        if seconds is not None:
            return min(max(seconds * 1000, 0), max_retry_after_ms)

        # X-RateLimit-Reset is interpreted as epoch seconds (the common convention).
        reset = headers.get("X-RateLimit-Reset")
        if reset is not None and str(reset).strip() != "":
            try:
                epoch = float(reset)
            except (TypeError, ValueError):
                epoch = None
            if epoch is not None:
                delta_ms = epoch * 1000 - datetime.now(timezone.utc).timestamp() * 1000
                if delta_ms > 0:
                    return min(delta_ms, max_retry_after_ms)

        return None

    def _parse_retry_after(self, value: Optional[str]) -> Optional[float]:
        """
        Parse a Retry-After header value: an integer/float number of seconds, or an
        HTTP-date (a past date yields 0). Returns the delay in seconds, or None if the
        value is empty or unparseable.

        :param Optional[str] value: The raw Retry-After header value.
        :return: The delay in seconds, or None.
        :rtype: Optional[float]
        """
        if value is None:
            return None
        trimmed = str(value).strip()
        if trimmed == "":
            return None
        if re.fullmatch(r"\d+(\.\d+)?", trimmed):
            return float(trimmed)
        # Parsing and the timestamp math both run under the guard: a pathological but
        # well-formed HTTP-date (e.g. year 9999) can raise OverflowError/OSError from
        # timestamp(), and a malformed value can raise beyond TypeError/ValueError. A bad
        # server header must never crash the retry layer, so treat any failure as "no delay".
        try:
            parsed = parsedate_to_datetime(trimmed)
            if parsed is None:
                return None
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            delta = parsed.timestamp() - datetime.now(timezone.utc).timestamp()
        except (TypeError, ValueError, OverflowError, OSError):
            return None
        return delta if delta > 0 else 0.0

    def _should_retry(self, error: Optional[ApiError], request: Request) -> bool:
        """
        Determine whether the request should be retried based on status code and HTTP method.
        By default, retries all 5xx server errors and specific 4xx client errors (408 Timeout, 429 Rate Limit).
        Per-request retry config overrides SDK defaults for status codes and HTTP methods.
        A method listed for retries, and a POST or PATCH carrying the idempotency key header its
        operation declares, is retried on every retryable status and whenever no response arrives.
        Any other POST or PATCH is retried only when the server cannot have run it, and any other
        method not at all.

        :param Optional[ApiError] error: The error from the previous handler.
        :param Request request: The request being retried.
        :return: True if the request should be retried, False otherwise.
        :rtype: bool
        """
        if not error:
            return False

        retry_config = (request.config or {}).get("retry") or {}

        request_http_methods = retry_config.get("http_methods_to_retry")
        if request_http_methods is not None:
            should_retry_method = request.method.upper() in {
                m.upper() for m in request_http_methods
            }
        else:
            should_retry_method = request.method.upper() in self._http_methods_to_retry
        is_write = request.method.upper() in _WRITE_METHODS
        should_retry_method = should_retry_method or (
            is_write and self._has_idempotency_key(request)
        )

        if isinstance(error, (ApiTimeoutError, ApiConnectionError)):
            return should_retry_method or (
                is_write and self._never_connected(error, request)
            )

        if error.status is None:
            return False

        # Check if status code is retryable
        request_status_codes = retry_config.get("status_codes_to_retry")
        if request_status_codes is not None:
            should_retry_status = error.status in request_status_codes
        elif self._status_codes_to_retry is not None:
            should_retry_status = error.status in self._status_codes_to_retry
        else:
            # Default: retry 5xx, 408 (Timeout), 429 (Rate Limit)
            should_retry_status = (
                error.status >= 500 or error.status == 408 or error.status == 429
            )

        # A redirect was the server's answer to the request, so a later 408 or 429 does not show it never ran.
        not_run = error.status in _NOT_RUN_STATUSES and not getattr(
            error, "redirected", False
        )
        return should_retry_status and (should_retry_method or (is_write and not_run))

    @staticmethod
    def _has_idempotency_key(request: Request) -> bool:
        """
        Whether the request carries a value for one of the headers under which the server
        deduplicates its operation.

        :param Request request: The request being retried.
        :return: True if an idempotency key is being sent.
        :rtype: bool
        """
        key_headers = {name.lower() for name in request.idempotency_key_headers}
        return any(
            name.lower() in key_headers and value
            for name, value in (request.headers or {}).items()
        )

    @staticmethod
    def _never_connected(error: ApiError, request: Request) -> bool:
        """
        Whether the connection was never opened, so nothing was sent.

        :param ApiError error: The transport error.
        :param Request request: The request being retried.
        :return: True if the server cannot have received the request.
        :rtype: bool
        """
        cause = getattr(error, "cause", None)
        # A failure on anything but the request that was sent follows a redirect, so the request did arrive.
        # A DPoP call follows no redirect; there the other request is its token request, sent first.
        redirectable = "dispatch" not in vars(request)
        for item in (cause, getattr(cause, "__cause__", None)) if redirectable else ():
            try:
                sent = getattr(item, "request", None)
            except RuntimeError:  # httpx raises it when no request is attached
                continue
            if sent is not None and (
                sent.method != request.method.upper()
                or _target(str(sent.url)) != _target(request.url)
            ):
                return False
        args = getattr(cause, "args", None)
        # requests raises its own error over urllib3's, or over that of a caller's httpx client.
        underlying = (
            cause,
            getattr(cause, "__cause__", None),
            getattr(args[0], "reason", None) if args else None,
        )
        return any(type(item).__name__ in _NOT_CONNECTED_ERRORS for item in underlying)
