"""TracingConfig — tracing 설정."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class TracingConfig:
    enabled: bool = True
    # 기본값은 0.x 그대로다 — service.name 으로 거르던 대시보드·경보가 1.0 에서도 맞아야 한다.
    service_name: str = "clawops-agent"
    tracer_provider: Any | None = None
