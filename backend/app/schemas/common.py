from typing import TypeVar, Generic, Optional, Any
from pydantic import BaseModel
from datetime import datetime

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    success: bool = True
    code: int = 200
    message: str = "Success"
    data: Optional[T] = None
    timestamp: int = None

    def __init__(self, **data):
        if "timestamp" not in data or data["timestamp"] is None:
            data["timestamp"] = int(datetime.utcnow().timestamp() * 1000)
        super().__init__(**data)


class ErrorResponse(BaseModel):
    success: bool = False
    code: int
    message: str
    error: Optional[dict] = None
    timestamp: int = None

    def __init__(self, **data):
        if "timestamp" not in data or data["timestamp"] is None:
            data["timestamp"] = int(datetime.utcnow().timestamp() * 1000)
        super().__init__(**data)


class PaginationParams(BaseModel):
    page: int = 1
    page_size: int = 20


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int
    total_pages: int
