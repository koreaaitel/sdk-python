from __future__ import annotations
import typing
from pydantic import Field
from typing import Optional
from typing import Any
from .utils.base_model import BaseModel

RecordingV3Status = typing.Union[typing.Literal["pending", "completed"], typing.Any]


class RecordingV3(BaseModel):
    """RecordingV3

    :param call_id: 녹음한 통화의 ID입니다. 녹음은 통화마다 하나입니다.
    :type call_id: str
    :param status: 녹음 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 아직 받을 수 없음. 통화 중이거나 파일을 저장하고 있습니다. - `completed`: 받을 수 있음 `pending`이었어도 통화가 끝난 뒤 녹음이 없으면 `404 recording_not_found`로 바뀝니다.
    :type status: RecordingV3Status
    """

    call_id: str = Field(
        validation_alias="callId",
        serialization_alias="callId",
        description="녹음한 통화의 ID입니다. 녹음은 통화마다 하나입니다.",
    )
    status: RecordingV3Status = Field(
        description="녹음 상태입니다. 새 값이 추가될 수 있습니다. - `pending`: 아직 받을 수 없음. 통화 중이거나 파일을 저장하고 있습니다. - `completed`: 받을 수 있음 `pending`이었어도 통화가 끝난 뒤 녹음이 없으면 `404 recording_not_found`로 바뀝니다."
    )
