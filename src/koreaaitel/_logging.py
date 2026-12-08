"""0.x 로거 이름(``clawops.*``) 설정이 1.0 에서도 효과가 있게 한다.

1.0 의 내부 로거는 ``koreaaitel.*`` 다. 0.x 사용자는 ``logging.getLogger("clawops")``·
``"clawops.agent"`` 에 레벨·핸들러를 걸었으므로, 두 이름의 로거를 한 줄로 엮는다::

    koreaaitel.agent.pipeline → clawops.agent.pipeline → koreaaitel.agent → clawops.agent
        → koreaaitel → clawops → root

``Logger.parent`` 만 바꾸므로 표준 ``logging`` 규칙이 그대로 적용된다 — 실효 레벨은 이 줄에서 처음
만나는 설정값이고, 기록은 ``propagate`` 가 끊기 전까지 줄 위 모든 핸들러로 간다. 같은 깊이에서는
``koreaaitel.*`` 설정이 앞선다.

``logging.config.dictConfig(disable_existing_loggers=True)`` 는 설정에 없는 기존 로거를 끈다.
설정에 ``clawops`` 만 적은 0.x 코드가 SDK import 뒤에 dictConfig 를 부르면 ``koreaaitel.*`` 가
꺼져 로그가 사라지므로, ``koreaaitel.*`` 로거는 짝인 ``clawops.*`` 로거까지 꺼졌을 때만 꺼진 것으로
본다.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Type

NEW = "koreaaitel"
LEGACY = "clawops"

SUFFIXES = ("", ".agent", ".agent.livekit", ".agent.pipeline", ".agent.prewarm", ".agent._recorder")
"""SDK 가 쓰는 로거 이름(``koreaaitel`` 뒤 부분). 새 로거 이름을 쓰면 여기에도 넣는다."""


class _LegacyAwareLogger(logging.Logger):
    """짝 로거(``clawops.*``)까지 꺼져야 꺼진 것으로 보는 ``koreaaitel.*`` 로거."""

    _kat_legacy: logging.Logger

    @property  # type: ignore[override]
    def disabled(self) -> bool:  # type: ignore[override]
        own = bool(self.__dict__.get("_kat_disabled", False))
        return own and bool(self._kat_legacy.disabled)

    @disabled.setter
    def disabled(self, value: bool) -> None:
        self.__dict__["_kat_disabled"] = value


_classes: Dict[type, Type[logging.Logger]] = {}


def _legacy_aware(logger: logging.Logger, legacy: logging.Logger) -> None:
    if not isinstance(logger, _LegacyAwareLogger):
        base = type(logger)
        cls = _classes.get(base)
        if cls is None:
            # 사용자가 setLoggerClass 로 바꾼 클래스도 그대로 둔다.
            cls = type(f"_LegacyAware{base.__name__}", (_LegacyAwareLogger, base), {})
            _classes[base] = cls
        own = logger.__dict__.pop("disabled", False)
        logger.__class__ = cls
        logger.disabled = own
    logger._kat_legacy = legacy  # type: ignore[attr-defined]


def install() -> None:
    root = logging.getLogger()
    # 먼저 모두 만든다 — 사이에 자리표시(PlaceHolder)가 남지 않아야 나중에 logging 이 parent 를 되돌리지 않는다.
    pairs: Dict[str, Any] = {s: (logging.getLogger(NEW + s), logging.getLogger(LEGACY + s)) for s in SUFFIXES}
    for suffix, (new, legacy) in pairs.items():
        new.parent = legacy
        legacy.parent = pairs[suffix.rsplit(".", 1)[0]][0] if suffix else root
        _legacy_aware(new, legacy)
    clear = getattr(logging.Logger.manager, "_clear_cache", None)
    if clear is not None:
        clear()
