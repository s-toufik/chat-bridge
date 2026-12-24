from collections.abc import Callable, Coroutine
from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response

from chat.domain.exception.agent_refused import AgentRefused

type Handler = Callable[[Request, Any], Coroutine[Any, Any, Response]]


def error_response(status: int, kind: str, message: str) -> JSONResponse:
    return JSONResponse(
        {"error": {"message": message, "type": kind, "code": status}}, status_code=status
    )


def openai_error(status: int, kind: str) -> Handler:
    async def handle(_request: Request, exception: Exception) -> Response:
        return error_response(status, kind, str(exception))

    return handle


async def refused(_request: Request, exception: AgentRefused) -> Response:
    return error_response(exception.status, "agent_refused", str(exception))


async def invalid_request(_request: Request, exception: RequestValidationError) -> Response:
    messages = "; ".join(str(error["msg"]) for error in exception.errors())
    return error_response(422, "invalid_request_error", messages or "Invalid request")
