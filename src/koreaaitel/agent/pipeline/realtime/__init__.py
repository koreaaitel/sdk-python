from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._openai import OpenAIRealtime
    from ._gemini import GeminiRealtime
    from ._gpt_live import GPTLive, GPTLiveDelegation

__all__ = ["OpenAIRealtime", "GeminiRealtime", "GPTLive", "GPTLiveDelegation"]

_LAZY = {
    "OpenAIRealtime": "._openai",
    "GeminiRealtime": "._gemini",
    "GPTLive": "._gpt_live",
    "GPTLiveDelegation": "._gpt_live",
}


def __getattr__(name: str):
    if name in _LAZY:
        mod = importlib.import_module(_LAZY[name], __name__)
        return getattr(mod, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
