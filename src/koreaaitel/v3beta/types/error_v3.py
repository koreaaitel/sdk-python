from __future__ import annotations
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from .utils.base_error import BaseError
from .utils.base_model import BaseModel


class ErrorV3ErrorsItem(BaseModel):
    """ErrorV3ErrorsItem

    :param path: 틀린 값의 위치입니다. 예: `/query/limit`, `/body/callId`
    :type path: str
    :param message: 왜 틀렸는지 알려 주는 설명입니다.
    :type message: str
    """

    path: str = Field(
        description="틀린 값의 위치입니다. 예: `/query/limit`, `/body/callId`"
    )
    message: str = Field(description="왜 틀렸는지 알려 주는 설명입니다.")


# Pydantic validation model for ErrorV3
class ErrorV3Data(BaseModel):
    """ErrorV3

    :param error: 사람이 읽는 오류 설명입니다. 문구는 바뀔 수 있으니 코드에서 비교하지 마세요.
    :type error: str
    :param code: 오류의 종류입니다. 코드에서 오류를 구분할 때는 이 값을 쓰세요. 새 값이 추가될 수 있습니다. 모르는 값이면 HTTP 상태 코드로 처리하세요.
    :type code: str
    :param errors: 틀린 값의 목록입니다. `code`가 `invalid_input`일 때만 있습니다., defaults to None
    :type errors: List[ErrorV3ErrorsItem], optional
    """

    error: str = Field(
        description="사람이 읽는 오류 설명입니다. 문구는 바뀔 수 있으니 코드에서 비교하지 마세요."
    )
    code: str = Field(
        description="오류의 종류입니다. 코드에서 오류를 구분할 때는 이 값을 쓰세요. 새 값이 추가될 수 있습니다. 모르는 값이면 HTTP 상태 코드로 처리하세요."
    )
    errors: Optional[List[ErrorV3ErrorsItem]] = Field(
        default=None,
        description="틀린 값의 목록입니다. `code`가 `invalid_input`일 때만 있습니다.",
    )


# Error exception class
class ErrorV3(BaseError):
    """ErrorV3

    :param error: 사람이 읽는 오류 설명입니다. 문구는 바뀔 수 있으니 코드에서 비교하지 마세요.
    :type error: str
    :param code: 오류의 종류입니다. 코드에서 오류를 구분할 때는 이 값을 쓰세요. 새 값이 추가될 수 있습니다. 모르는 값이면 HTTP 상태 코드로 처리하세요.
    :type code: str
    :param errors: 틀린 값의 목록입니다. `code`가 `invalid_input`일 때만 있습니다., defaults to None
    :type errors: List[ErrorV3ErrorsItem], optional
    """

    _model_class = ErrorV3Data
