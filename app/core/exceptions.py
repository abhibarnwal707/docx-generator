from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    def __init__(self, message: str, status_code: int = HTTPStatus.BAD_REQUEST, details: dict | None = None):
        self.message = message
        self.status_code = int(status_code)
        self.details = details or {}
        super().__init__(message)


class NotFoundException(AppException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message=message, status_code=HTTPStatus.NOT_FOUND)


class ValidationException(AppException):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message=message, status_code=HTTPStatus.UNPROCESSABLE_ENTITY, details=details)


class ProcessingException(AppException):
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message=message, status_code=HTTPStatus.INTERNAL_SERVER_ERROR, details=details)


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppException)
    async def handle_app_exception(_: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"message": exc.message, "details": exc.details},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_exception(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            content={"message": "Internal server error", "details": {"error": str(exc)}},
        )
