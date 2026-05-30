"""
Unified API response helpers.
"""

from typing import Any

from fastapi.responses import JSONResponse


def success_response(
    data: Any = None,
    message: str = "ok",
    status_code: int = 200,
) -> JSONResponse:
    """Return a standardized success JSON response."""
    body: dict[str, Any] = {"code": 0, "message": message}
    if data is not None:
        body["data"] = data
    return JSONResponse(content=body, status_code=status_code)


def error_response(
    message: str = "error",
    error_code: str = "UNKNOWN",
    status_code: int = 400,
) -> JSONResponse:
    """Return a standardized error JSON response."""
    return JSONResponse(
        content={"code": -1, "message": message, "error_code": error_code},
        status_code=status_code,
    )


def paginated_response(
    items: list[Any],
    total: int,
    page: int,
    page_size: int,
) -> JSONResponse:
    """Return a paginated success response."""
    return success_response(
        data={
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        }
    )
