import datetime as dt
from enum import Enum
from typing import Any
from ...types.utils.base_model import BaseModel


def serialize_datetime(value: dt.datetime) -> str:
    """
    Serializes a datetime as ISO 8601, with the timezone it carries.

    A naive datetime is read as local time. UTC ends in "Z"; any other zone is an offset from UTC,
    such as +05:30.

    :param datetime value: The datetime to serialize.
    :return: The ISO 8601 string.
    :rtype: str
    """
    if value.tzinfo is None:
        value = value.astimezone()
    if value.utcoffset() == dt.timedelta(0):
        return value.isoformat().replace("+00:00", "Z")
    return value.isoformat()


def extract_original_data(data: Any) -> Any:
    """
    Extracts the original data from internal models and enums.

    Supports both Pydantic models (model_dump_original) and legacy models (_map).

    :param Any data: The data to be extracted.
    :return: The extracted data.
    :rtype: Any
    """
    if data is None:
        return None

    data_type = type(data)

    if issubclass(data_type, BaseModel):
        # Pydantic models: use model_dump_original()
        if hasattr(data, "model_dump_original"):
            # A model's dump keeps its datetime and date fields as Python objects.
            return extract_original_data(data.model_dump_original())
        # Legacy models: use _map()
        elif hasattr(data, "_map"):
            return data._map()
        # Fallback: try to convert to dict
        else:
            return dict(data)

    # A datetime is also a date, so it goes first.
    if issubclass(data_type, dt.datetime):
        return serialize_datetime(data)

    if issubclass(data_type, dt.date):
        return data.isoformat()

    if issubclass(data_type, Enum):
        return data.value

    if issubclass(data_type, dict):
        return {key: extract_original_data(value) for key, value in data.items()}

    if issubclass(data_type, list):
        return [extract_original_data(item) for item in data]

    return data
