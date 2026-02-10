from typing import Any

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    details: Any = None


class MetaData(BaseModel):
    page: int | None = None
    per_page: int | None = None
    total: int | None = None
    total_pages: int | None = None


class ApiResponse(BaseModel):
    success: bool
    code: str
    message: str
    data: Any = None
    meta: MetaData | None = None
    error: ErrorDetail | None = None


def success_response(
    data: Any = None,
    message: str = "Request processed successfully",
    code: str = "SUCCESS",
    meta: MetaData | None = None,
) -> dict:
    return ApiResponse(
        success=True,
        code=code,
        message=message,
        data=data,
        meta=meta,
        error=None,
    ).model_dump()


def error_response(
    code: str = "INTERNAL_ERROR",
    message: str = "An unexpected error occurred",
    details: Any = None,
) -> dict:
    return ApiResponse(
        success=False,
        code=code,
        message=message,
        data=None,
        meta=None,
        error=ErrorDetail(details=details),
    ).model_dump()
