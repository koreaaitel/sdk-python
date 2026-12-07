"""환경변수 읽기. 1.0 에서 접두사가 ``KAT_`` 로 바뀌었고, 이전 이름도 계속 읽는다."""

from __future__ import annotations

import os

def _env(name: str) -> str | None:
    """KAT_<name> 을 먼저, 없으면 이전 이름 KOREAAITEL_<name>·CLAWOPS_<name> 을 차례로 읽는다."""
    for prefix in ("KAT_", "KOREAAITEL_", "CLAWOPS_"):
        value = os.environ.get(prefix + name)
        if value is not None:
            return value
    return None
