import importlib
import typing

if typing.TYPE_CHECKING:
    from .client import TranscriptsClient, AsyncTranscriptsClient

__all__ = ["TranscriptsClient", "AsyncTranscriptsClient"]

# The client loads on first use: validating a response imports this namespace's `types`, which
# must not pull in every client that namespace has.
_CLIENT_NAMES = ["TranscriptsClient", "AsyncTranscriptsClient"]


def __getattr__(name: str) -> typing.Any:
    if name in _CLIENT_NAMES:
        value = getattr(importlib.import_module(".client", __name__), name)
        globals()[name] = value
        return value
    if name in ["client"]:
        return importlib.import_module("." + name, __name__)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> typing.List[str]:
    return sorted(set(globals()).union(__all__))
