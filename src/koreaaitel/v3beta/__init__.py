from typing import TYPE_CHECKING

from .client import (
    KoreaaitelApi as KoreaaitelApi,
    AsyncKoreaaitelApi as AsyncKoreaaitelApi,
)
from .net.environment import KoreaaitelApiEnvironment as KoreaaitelApiEnvironment
from .version import __version__ as __version__
from .errors import (
    BadRequestError as BadRequestError,
    ConflictError as ConflictError,
    ForbiddenError as ForbiddenError,
    InternalServerError as InternalServerError,
    NotFoundError as NotFoundError,
    PaymentRequiredError as PaymentRequiredError,
    ServiceUnavailableError as ServiceUnavailableError,
    TooManyRequestsError as TooManyRequestsError,
    UnauthorizedError as UnauthorizedError,
    UnprocessableEntityError as UnprocessableEntityError,
)

if TYPE_CHECKING:
    from .types import (
        CallListV3 as CallListV3,
        CallStatusFilter as CallStatusFilter,
        CallDirectionFilter as CallDirectionFilter,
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
        CreateTranscriptsRequest as CreateTranscriptsRequest,
        TranscriptV3 as TranscriptV3,
        TranscriptV3Status as TranscriptV3Status,
        TranscriptDetailV3 as TranscriptDetailV3,
        TranscriptDetailV3Status as TranscriptDetailV3Status,
        TranscriptDetailV3SegmentsItem as TranscriptDetailV3SegmentsItem,
        MessageListV3 as MessageListV3,
        MessageStatusFilter as MessageStatusFilter,
        MessageTypeFilter as MessageTypeFilter,
        MessageTextFormatFilter as MessageTextFormatFilter,
        MessageDirectionFilter as MessageDirectionFilter,
        CreateMessagesRequest as CreateMessagesRequest,
        CreateMessagesRequestType as CreateMessagesRequestType,
        CreateMessagesRequestText as CreateMessagesRequestText,
        CreateMessagesRequestAlimtalk as CreateMessagesRequestAlimtalk,
        CreateMessagesRequestFallback as CreateMessagesRequestFallback,
        CreateMessagesRequestTextFormat as CreateMessagesRequestTextFormat,
        CreateMessagesRequestFallbackType as CreateMessagesRequestFallbackType,
        CreateMessagesRequestFallbackText as CreateMessagesRequestFallbackText,
        MessageV3 as MessageV3,
        MessageV3Status as MessageV3Status,
        MessageV3Type as MessageV3Type,
        MessageV3Direction as MessageV3Direction,
        MessageV3Text as MessageV3Text,
        MessageV3Alimtalk as MessageV3Alimtalk,
        MessageV3BrandMessage as MessageV3BrandMessage,
        MessageV3TextFormat as MessageV3TextFormat,
        MessageV3TextMediaItem as MessageV3TextMediaItem,
        RecordingV3 as RecordingV3,
        RecordingV3Status as RecordingV3Status,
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
        ErrorV3 as ErrorV3,
        ErrorV3ErrorsItem as ErrorV3ErrorsItem,
        CallNumberFilter as CallNumberFilter,
    )

from . import types as _models


def __getattr__(name):
    """Falls back to the lazy ``.types`` registry for any name not re-exported above."""
    try:
        return getattr(_models, name)
    except AttributeError:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}") from None


def __dir__():
    return sorted(set(globals()) | set(dir(_models)))
