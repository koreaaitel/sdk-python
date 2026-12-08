"""KAT Voice API의 공식 Python SDK.

Example::

    from koreaaitel import KAT

    client = KAT(api_key="sk_...", account_id="AC1a2b3c4d")
    call = client.calls.create(
        to="01012345678", from_="07052358010",
        url="https://my-app.com/twiml",
    )
    print(call.call_id)
"""

from typing import TYPE_CHECKING

from . import _logging
from ._client import AsyncKAT, KAT
from ._exceptions import (
    APIConnectionError,
    APIError,
    APIResponseValidationError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    KATError,
    KATErrorCode,
    ConflictError,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ServiceUnavailableError,
    UnprocessableEntityError,
)
from ._version import __version__
from .webhooks import WebhookVerificationError

__all__ = [
    "KAT",
    "AsyncKAT",
    "KATError",
    "KATErrorCode",
    "APIError",
    "APIStatusError",
    "APIConnectionError",
    "APITimeoutError",
    "APIResponseValidationError",
    "BadRequestError",
    "AuthenticationError",
    "PermissionDeniedError",
    "NotFoundError",
    "ConflictError",
    "UnprocessableEntityError",
    "RateLimitError",
    "InternalServerError",
    "ServiceUnavailableError",
    "WebhookVerificationError",
    "__version__",
]

# 0.x 로거 이름(clawops.*)에 건 레벨·핸들러도 내부 로거(koreaaitel.*)에 적용되게 엮는다.
_logging.install()

_locals = locals()
for _name in __all__:
    if not _name.startswith("__"):
        try:
            _locals[_name].__module__ = "koreaaitel"
        except (TypeError, AttributeError):
            pass

# 0.x 이름(ClawOps·AsyncClawOps·ClawOpsError·ClawOpsErrorCode)은 __all__ 에 넣지 않고 계속 동작만 한다.
# 타입 검사기에는 같은 객체의 별칭으로 보이고, 실행 중에는 __getattr__ 가 경고와 함께 같은 객체를 준다.
if TYPE_CHECKING:
    ClawOps = KAT
    AsyncClawOps = AsyncKAT
    ClawOpsError = KATError
    ClawOpsErrorCode = KATErrorCode
else:
    from ._compat import legacy_attr as _legacy_attr

    def __getattr__(name):
        return _legacy_attr(__name__, name)
