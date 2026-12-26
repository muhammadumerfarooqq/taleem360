"""Every error leaves the server in the one format of docs/API.md, with no paths or stack traces."""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message
        self.headers = headers


def error_response(status: int, code: str, message: str, headers: dict[str, str] | None = None) -> JSONResponse:
    return JSONResponse({"error": {"code": code, "message": message}}, status_code=status, headers=headers)


def install_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApiError)
    async def api_error(_: Request, e: ApiError):
        return error_response(e.status, e.code, e.message, e.headers)

    @app.exception_handler(RequestValidationError)
    async def bad_request(_: Request, __: RequestValidationError):
        return error_response(400, "invalid_request", "The request is not valid.")

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, e: HTTPException):
        if e.status_code == 404:
            return error_response(404, "not_found", "This address does not exist.")
        return error_response(e.status_code, "invalid_request", "The request is not valid.")

    @app.exception_handler(Exception)
    async def unexpected(_: Request, __: Exception):
        return error_response(500, "server_error", "Something went wrong on the server.")
