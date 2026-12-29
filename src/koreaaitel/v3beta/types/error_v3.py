from __future__ import annotations
from typing import List
from pydantic import Field
from typing import Optional
from typing import Any
from .utils.base_error import BaseError
from .utils.base_model import BaseModel


class ErrorV3ErrorsItem(BaseModel):
    """ErrorV3ErrorsItem

    :param path: path
    :type path: str
    :param message: message
    :type message: str
    """

    path: str
    message: str


# Pydantic validation model for ErrorV3
class ErrorV3Data(BaseModel):
    """ErrorV3

    :param error: 사람이 읽는 설명입니다. 바뀔 수 있습니다.
    :type error: str
    :param code: 오류를 구분하는 값입니다. 분기는 이 값으로 하세요.
    :type code: str
    :param errors: 코드가 `invalid_input` 일 때만 있습니다. 어느 값이 틀렸는지 알려 줍니다., defaults to None
    :type errors: List[ErrorV3ErrorsItem], optional
    """

    error: str = Field(description="사람이 읽는 설명입니다. 바뀔 수 있습니다.")
    code: str = Field(description="오류를 구분하는 값입니다. 분기는 이 값으로 하세요.")
    errors: Optional[List[ErrorV3ErrorsItem]] = Field(
        default=None,
        description="코드가 `invalid_input` 일 때만 있습니다. 어느 값이 틀렸는지 알려 줍니다.",
    )


# Error exception class
class ErrorV3(BaseError):
    """ErrorV3

    :param error: 사람이 읽는 설명입니다. 바뀔 수 있습니다.
    :type error: str
    :param code: 오류를 구분하는 값입니다. 분기는 이 값으로 하세요.
    :type code: str
    :param errors: 코드가 `invalid_input` 일 때만 있습니다. 어느 값이 틀렸는지 알려 줍니다., defaults to None
    :type errors: List[ErrorV3ErrorsItem], optional
    """

    _model_class = ErrorV3Data
