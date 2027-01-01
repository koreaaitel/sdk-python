"""Lazy model exports.

Names are resolved on first attribute access via PEP 562 ``__getattr__``,
then cached in module globals. Avoids the multi-second eager-import cost
on SDKs with thousands of generated models.
"""

import importlib
import threading
import typing

import pydantic

from .utils import base_model as _base_model

if typing.TYPE_CHECKING:
    from .call_list_v3 import CallListV3 as CallListV3
    from .call_status_filter import CallStatusFilter as CallStatusFilter
    from .call_direction_filter import CallDirectionFilter as CallDirectionFilter
    from .create_calls_request import (
        CreateCallsRequest as CreateCallsRequest,
        CreateCallsRequestCallerIdMode as CreateCallsRequestCallerIdMode,
        CreateCallsRequestHandler as CreateCallsRequestHandler,
        CreateCallsRequestMachineDetection as CreateCallsRequestMachineDetection,
        CreateCallsRequestStatusCallback as CreateCallsRequestStatusCallback,
        CreateCallsRequestHandlerType as CreateCallsRequestHandlerType,
        CreateCallsRequestHandlerVoiceml as CreateCallsRequestHandlerVoiceml,
        CreateCallsRequestHandlerVoicemlMethod as CreateCallsRequestHandlerVoicemlMethod,
        CreateCallsRequestHandlerVoicemlFallbackMethod as CreateCallsRequestHandlerVoicemlFallbackMethod,
        CreateCallsRequestHandlerAgent as CreateCallsRequestHandlerAgent,
        CreateCallsRequestHandlerAgentVariablesValue as CreateCallsRequestHandlerAgentVariablesValue,
        CreateCallsRequestHandlerCallFlow as CreateCallsRequestHandlerCallFlow,
        CreateCallsRequestHandlerCallFlowVariablesValue as CreateCallsRequestHandlerCallFlowVariablesValue,
        CreateCallsRequestHandlerSdkAgent as CreateCallsRequestHandlerSdkAgent,
        CreateCallsRequestStatusCallbackEventsItem as CreateCallsRequestStatusCallbackEventsItem,
    )
    from .call_detail_v3 import (
        CallDetailV3 as CallDetailV3,
        CallDetailV3Status as CallDetailV3Status,
        CallDetailV3Direction as CallDetailV3Direction,
        CallDetailV3AnsweredBy as CallDetailV3AnsweredBy,
        CallDetailV3Recording as CallDetailV3Recording,
        CallDetailV3Hangup as CallDetailV3Hangup,
        CallDetailV3Transfer as CallDetailV3Transfer,
        CallDetailV3CallerAccess as CallDetailV3CallerAccess,
        CallDetailV3TransfersItem as CallDetailV3TransfersItem,
        CallDetailV3RecordingStatus as CallDetailV3RecordingStatus,
        CallDetailV3HangupSource as CallDetailV3HangupSource,
        CallDetailV3TransferStatus as CallDetailV3TransferStatus,
    )
    from .create_transcripts_request import (
        CreateTranscriptsRequest as CreateTranscriptsRequest,
    )
    from .transcript_v3 import (
        TranscriptV3 as TranscriptV3,
        TranscriptV3Status as TranscriptV3Status,
    )
    from .transcript_detail_v3 import (
        TranscriptDetailV3 as TranscriptDetailV3,
        TranscriptDetailV3Status as TranscriptDetailV3Status,
        TranscriptDetailV3SegmentsItem as TranscriptDetailV3SegmentsItem,
    )
    from .message_list_v3 import MessageListV3 as MessageListV3
    from .message_status_filter import MessageStatusFilter as MessageStatusFilter
    from .message_type_filter import MessageTypeFilter as MessageTypeFilter
    from .message_text_format_filter import (
        MessageTextFormatFilter as MessageTextFormatFilter,
    )
    from .message_direction_filter import (
        MessageDirectionFilter as MessageDirectionFilter,
    )
    from .create_messages_request import (
        CreateMessagesRequest as CreateMessagesRequest,
        CreateMessagesRequestType as CreateMessagesRequestType,
        CreateMessagesRequestText as CreateMessagesRequestText,
        CreateMessagesRequestAlimtalk as CreateMessagesRequestAlimtalk,
        CreateMessagesRequestFallback as CreateMessagesRequestFallback,
        CreateMessagesRequestTextFormat as CreateMessagesRequestTextFormat,
        CreateMessagesRequestFallbackType as CreateMessagesRequestFallbackType,
        CreateMessagesRequestFallbackText as CreateMessagesRequestFallbackText,
    )
    from .message_v3 import (
        MessageV3 as MessageV3,
        MessageV3Status as MessageV3Status,
        MessageV3Type as MessageV3Type,
        MessageV3Direction as MessageV3Direction,
        MessageV3Text as MessageV3Text,
        MessageV3Alimtalk as MessageV3Alimtalk,
        MessageV3BrandMessage as MessageV3BrandMessage,
        MessageV3TextFormat as MessageV3TextFormat,
        MessageV3TextMediaItem as MessageV3TextMediaItem,
    )
    from .recording_v3 import (
        RecordingV3 as RecordingV3,
        RecordingV3Status as RecordingV3Status,
    )
    from .call_v3 import (
        CallV3 as CallV3,
        CallV3Status as CallV3Status,
        CallV3Direction as CallV3Direction,
        CallV3AnsweredBy as CallV3AnsweredBy,
        CallV3Recording as CallV3Recording,
        CallV3Hangup as CallV3Hangup,
        CallV3Transfer as CallV3Transfer,
        CallV3RecordingStatus as CallV3RecordingStatus,
        CallV3HangupSource as CallV3HangupSource,
        CallV3TransferStatus as CallV3TransferStatus,
    )
    from .error_v3 import (
        ErrorV3 as ErrorV3,
        ErrorV3ErrorsItem as ErrorV3ErrorsItem,
        ErrorV3Data as ErrorV3Data,
    )
    from .call_number_filter import CallNumberFilter as CallNumberFilter


# Names a model annotation can mention besides a model class. Pydantic re-evaluates an INHERITED
# annotation that needs a forward ref in the SUBCLASS's module, not the base's, so a fernMode
# `<Union>_<Variant>` subclass of a model declaring ``children: List[AstNodeInput]`` looks for
# ``List`` in the union's module -- which has no reason to import it. Supplying them through the
# rebuild namespace covers every such name at once. Module globals are layered on top, so a schema
# that happens to be named ``Field`` still wins.
_BUILTIN_NAMESPACE = {
    "typing": typing,
    "Annotated": typing.Annotated,
    "Any": typing.Any,
    "Dict": typing.Dict,
    "List": typing.List,
    "Literal": typing.Literal,
    "Optional": typing.Optional,
    "Union": typing.Union,
    "Field": pydantic.Field,
    "TypeAdapter": pydantic.TypeAdapter,
    "UniqueItems": _base_model.UniqueItems,
}

_MODEL_TO_MODULE = {
    "CallListV3": "call_list_v3",
    "CallStatusFilter": "call_status_filter",
    "CallDirectionFilter": "call_direction_filter",
    "CreateCallsRequest": "create_calls_request",
    "CreateCallsRequestCallerIdMode": "create_calls_request",
    "CreateCallsRequestHandler": "create_calls_request",
    "CreateCallsRequestMachineDetection": "create_calls_request",
    "CreateCallsRequestStatusCallback": "create_calls_request",
    "CreateCallsRequestHandlerType": "create_calls_request",
    "CreateCallsRequestHandlerVoiceml": "create_calls_request",
    "CreateCallsRequestHandlerVoicemlMethod": "create_calls_request",
    "CreateCallsRequestHandlerVoicemlFallbackMethod": "create_calls_request",
    "CreateCallsRequestHandlerAgent": "create_calls_request",
    "CreateCallsRequestHandlerAgentVariablesValue": "create_calls_request",
    "CreateCallsRequestHandlerCallFlow": "create_calls_request",
    "CreateCallsRequestHandlerCallFlowVariablesValue": "create_calls_request",
    "CreateCallsRequestHandlerSdkAgent": "create_calls_request",
    "CreateCallsRequestStatusCallbackEventsItem": "create_calls_request",
    "CallDetailV3": "call_detail_v3",
    "CallDetailV3Status": "call_detail_v3",
    "CallDetailV3Direction": "call_detail_v3",
    "CallDetailV3AnsweredBy": "call_detail_v3",
    "CallDetailV3Recording": "call_detail_v3",
    "CallDetailV3Hangup": "call_detail_v3",
    "CallDetailV3Transfer": "call_detail_v3",
    "CallDetailV3CallerAccess": "call_detail_v3",
    "CallDetailV3TransfersItem": "call_detail_v3",
    "CallDetailV3RecordingStatus": "call_detail_v3",
    "CallDetailV3HangupSource": "call_detail_v3",
    "CallDetailV3TransferStatus": "call_detail_v3",
    "CreateTranscriptsRequest": "create_transcripts_request",
    "TranscriptV3": "transcript_v3",
    "TranscriptV3Status": "transcript_v3",
    "TranscriptDetailV3": "transcript_detail_v3",
    "TranscriptDetailV3Status": "transcript_detail_v3",
    "TranscriptDetailV3SegmentsItem": "transcript_detail_v3",
    "MessageListV3": "message_list_v3",
    "MessageStatusFilter": "message_status_filter",
    "MessageTypeFilter": "message_type_filter",
    "MessageTextFormatFilter": "message_text_format_filter",
    "MessageDirectionFilter": "message_direction_filter",
    "CreateMessagesRequest": "create_messages_request",
    "CreateMessagesRequestType": "create_messages_request",
    "CreateMessagesRequestText": "create_messages_request",
    "CreateMessagesRequestAlimtalk": "create_messages_request",
    "CreateMessagesRequestFallback": "create_messages_request",
    "CreateMessagesRequestTextFormat": "create_messages_request",
    "CreateMessagesRequestFallbackType": "create_messages_request",
    "CreateMessagesRequestFallbackText": "create_messages_request",
    "MessageV3": "message_v3",
    "MessageV3Status": "message_v3",
    "MessageV3Type": "message_v3",
    "MessageV3Direction": "message_v3",
    "MessageV3Text": "message_v3",
    "MessageV3Alimtalk": "message_v3",
    "MessageV3BrandMessage": "message_v3",
    "MessageV3TextFormat": "message_v3",
    "MessageV3TextMediaItem": "message_v3",
    "RecordingV3": "recording_v3",
    "RecordingV3Status": "recording_v3",
    "CallV3": "call_v3",
    "CallV3Status": "call_v3",
    "CallV3Direction": "call_v3",
    "CallV3AnsweredBy": "call_v3",
    "CallV3Recording": "call_v3",
    "CallV3Hangup": "call_v3",
    "CallV3Transfer": "call_v3",
    "CallV3RecordingStatus": "call_v3",
    "CallV3HangupSource": "call_v3",
    "CallV3TransferStatus": "call_v3",
    "ErrorV3": "error_v3",
    "ErrorV3ErrorsItem": "error_v3",
    "CallNumberFilter": "call_number_filter",
    "ErrorV3Data": "error_v3",
}

_REBUILD_NAMES = frozenset(
    {
        "CallListV3",
        "CreateCallsRequest",
        "CreateCallsRequestHandler",
        "CreateCallsRequestStatusCallback",
        "CallDetailV3",
        "CallDetailV3Recording",
        "CallDetailV3Hangup",
        "CallDetailV3Transfer",
        "CallDetailV3CallerAccess",
        "CallDetailV3TransfersItem",
        "CreateTranscriptsRequest",
        "TranscriptV3",
        "TranscriptDetailV3",
        "TranscriptDetailV3SegmentsItem",
        "MessageListV3",
        "CreateMessagesRequest",
        "CreateMessagesRequestText",
        "CreateMessagesRequestAlimtalk",
        "CreateMessagesRequestFallback",
        "MessageV3",
        "MessageV3Text",
        "MessageV3Alimtalk",
        "MessageV3BrandMessage",
        "RecordingV3",
        "CallV3",
        "CallV3Recording",
        "CallV3Hangup",
        "CallV3Transfer",
    }
)

_INTERNAL_NAMES = frozenset(
    {
        "ErrorV3Data",
    }
)

__all__ = [name for name in _MODEL_TO_MODULE if name not in _INTERNAL_NAMES]

_rebuilt = False


class _CompletionState(threading.local):
    def __init__(self):
        self.pending = []
        self.running = False


_completion = _CompletionState()
_unsettled: typing.List[typing.Any] = []


def _load(name):
    module = _MODEL_TO_MODULE.get(name)
    if module is None:
        return None
    obj = getattr(importlib.import_module("." + module, __name__), name)
    globals()[name] = obj
    return obj


def _rebuild(cls, ns):
    """Rebuild ``cls``, loading on demand whatever its forward refs still need.

    A deferred model can forward-reference a name that is not itself a
    BaseModel — a module-level ``Union`` alias is the common case — and
    no amount of rebuilding the BaseModels brings that alias into ``ns``.
    Pydantic names the one it is missing, so load exactly that and retry
    rather than eagerly importing every model, which is the cost this
    module exists to avoid.

    ``PydanticUndefinedAnnotation`` carries ``.name``; the ``name in ns``
    guard is what terminates the loop, since ``_load`` either adds the
    name or there is nothing more to try. The bound on the iteration count
    is a second belt: it holds even if a future pydantic reports a name
    that never equals the key inserted for it, which would otherwise hang
    an SDK rather than fail it.
    """
    for _ in range(len(_MODEL_TO_MODULE) + 1):
        try:
            # _types_namespace is mandatory: pydantic resolves forward refs
            # against caller-frame locals by default, but we're calling from
            # inside a helper — the names live in this module's globals.
            cls.model_rebuild(_types_namespace=ns)
            return
        except pydantic.PydanticUndefinedAnnotation as missing:
            name = missing.name
            if name in ns:
                return
            try:
                obj = _load(name)
            except Exception:
                return
            if obj is None:
                return
            ns[name] = obj
        except Exception:
            return


def _ensure_rebuilt():
    """Resolve forward refs across every BaseModel in one batched pass.

    Individual model files import their cross-references inside a
    ``TYPE_CHECKING`` block, so at runtime each file's globals contain
    only itself. ``model_rebuild()`` walks the call stack to find
    forward-ref names — calling it from this module once every
    BaseModel has been loaded into our globals is what lets pydantic
    resolve circular refs (the same shape the prior eager-import form
    relied on). Enums, Union types, and error models stay lazy until a
    rebuild asks for one.
    """
    global _rebuilt
    if _rebuilt:
        return
    _rebuilt = True
    for name in _REBUILD_NAMES:
        if name not in globals():
            try:
                _load(name)
            except Exception:
                pass
    ns = dict(_BUILTIN_NAMESPACE)
    ns.update(globals())
    for name in _REBUILD_NAMES:
        cls = globals().get(name)
        if cls is None:
            continue
        _rebuild(cls, ns)


def _complete_models(*classes):
    """Finish the models of an import cycle, called from the bottom of each model's own file.

    A model in a cycle defers its partners to ``TYPE_CHECKING``, so imported by its own submodule
    path it is left half-built and the first ``model_validate`` raises "not fully defined". This
    loads the partners its references name, through ``_rebuild``, and rebuilds every class the
    files it pulled in handed over, so one cycle completes without loading the rest of the package.
    A file imported while a completion is running on the same thread only queues its classes; the
    outermost call settles them all. Each thread completes what it imported itself, so no thread
    waits on another while holding a module's import lock. A class that could not finish yet,
    because a union alias it names was still mid-import, is kept and retried by the next outermost
    call.
    """
    pending = _completion.pending
    pending.extend(classes)
    if _completion.running:
        return
    _completion.running = True
    try:
        ns = dict(_BUILTIN_NAMESPACE)
        ns.update(globals())
        while _unsettled:
            try:
                pending.append(_unsettled.pop())
            except IndexError:
                break
        while pending:
            settled = []
            while pending:
                cls = pending.pop()
                if not (isinstance(cls, type) and issubclass(cls, pydantic.BaseModel)):
                    continue
                ns.setdefault(cls.__name__, cls)
                settled.append(cls)
                _rebuild(cls, ns)
            for cls in settled:
                if not cls.__pydantic_complete__:
                    _rebuild(cls, ns)
                if not cls.__pydantic_complete__:
                    _unsettled.append(cls)
    finally:
        _completion.running = False


def __getattr__(name):
    if name not in _MODEL_TO_MODULE:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    obj = _load(name)
    if name in _REBUILD_NAMES:
        _ensure_rebuilt()
    return obj


def __dir__():
    return sorted(set(globals()).union(_MODEL_TO_MODULE))
