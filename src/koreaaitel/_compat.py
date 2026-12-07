"""0.x(``clawops``) 사용자 코드가 1.0 에서도 그대로 돌게 하는 옛 이름 별칭.

1.0 에서 클래스 이름의 ``ClawOps`` 가 ``KAT`` 로 바뀌었다. 옛 이름은 공개 목록(``__all__``)에는
없지만 모듈 ``__getattr__``(PEP 562)로 계속 찾을 수 있고, 새 이름과 **같은 객체**를 돌려준다 —
``isinstance``·``except ClawOpsError`` 가 그대로 맞는다. 찾을 때마다 ``DeprecationWarning`` 만 낸다.
"""

from __future__ import annotations

import sys
import warnings
from typing import Any, Dict

LEGACY_NAMES: Dict[str, str] = {
    "ClawOps": "KAT",
    "AsyncClawOps": "AsyncKAT",
    "ClawOpsError": "KATError",
    "ClawOpsErrorCode": "KATErrorCode",
    "ClawOpsAgent": "KATAgent",
    "ClawOpsAgentOptions": "KATAgentOptions",
    "ClawOpsPhoneTools": "KATPhoneTools",
    "ClawOpsAudioInput": "KATAudioInput",
    "ClawOpsAudioOutput": "KATAudioOutput",
}
"""0.84.0 에 있던 ``ClawOps*`` 공개 이름 → 1.0 이름."""


def legacy_attr(module_name: str, name: str) -> Any:
    """``module_name`` 모듈에서 옛 이름 ``name`` 을 새 이름 객체로 찾는다.

    옛 이름이 아니거나 이 모듈에 새 이름이 없으면 ``AttributeError`` 를 던진다(모듈 ``__getattr__``
    규약). 경고는 옛 이름을 쓴 사용자 코드 줄을 가리킨다.
    """
    new = LEGACY_NAMES.get(name)
    missing = AttributeError(f"module {module_name!r} has no attribute {name!r}")
    if new is None:
        raise missing
    try:
        value = getattr(sys.modules[module_name], new)
    except AttributeError:
        raise missing from None
    # `from koreaaitel import ClawOps` 는 import 장치(_handle_fromlist)가 hasattr 로 한 번 먼저 묻고,
    # 그 뒤 사용자 코드가 값을 가져간다. 경고는 사용자 코드 쪽 한 번만 낸다.
    caller = sys._getframe(2) if hasattr(sys, "_getframe") else None
    if caller is not None and caller.f_code.co_filename.startswith("<frozen importlib"):
        return value
    warnings.warn(
        f"{name} 의 새 이름은 {new} 입니다(KAT 로 바뀜). 옛 이름도 계속 동작하며, 새 코드에는 {new} 사용을 권장합니다. "
        f"({name} was renamed to {new}; the old name keeps working.)",
        DeprecationWarning,
        # 1: 여기, 2: 모듈 __getattr__, 3: 옛 이름을 쓴 사용자 코드.
        stacklevel=3,
    )
    return value
