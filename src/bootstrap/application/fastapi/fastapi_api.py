from collections.abc import AsyncGenerator, Callable
from contextlib import AbstractAsyncContextManager, asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute, iter_route_contexts
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from pycraftcore.logger.port import Logger
from pycraftcore.web.actuator import ACTUATOR_PATH, Actuator
from pycraftcore.web.schema import ApiSettings
from pycraftcore.web_fastapi import actuator_router, create_app

from bootstrap.application.fastapi.openai_error import invalid_request, openai_error, refused
from bootstrap.application.fastapi.router.chat_router import chat_router
from chat.application.port.inbound.list_chat_models_port import ListChatModelsPort
from chat.application.port.inbound.stream_reply_port import StreamReplyPort
from chat.domain.exception.agent_refused import AgentRefused
from chat.domain.exception.agent_unavailable import AgentUnavailable
from chat.domain.exception.invalid_turn import InvalidTurn
from chat.domain.exception.missing_credentials import MissingCredentials
from chat.domain.exception.unknown_agent import UnknownAgent
from chat.domain.exception.unknown_model import UnknownModel


def create_fastapi_api(
    api: ApiSettings,
    *,
    lifespan: Callable[[], AbstractAsyncContextManager[None]],
    list_chat_models: Callable[[], ListChatModelsPort],
    stream_reply: Callable[[], StreamReplyPort],
    actuator: Actuator,
    logger: Logger,
) -> FastAPI:
    app: FastAPI = create_app(
        api,
        routes=[chat_router(list_chat_models, stream_reply), actuator_router(actuator)],
        lifespan=lambda: _logging_routes(lifespan, app, logger),
        exception_handlers={
            InvalidTurn: openai_error(400, "invalid_request_error"),
            MissingCredentials: openai_error(401, "authentication_error"),
            UnknownAgent: openai_error(404, "model_not_found"),
            UnknownModel: openai_error(404, "model_not_found"),
            AgentRefused: refused,
            AgentUnavailable: openai_error(502, "agent_unavailable"),
            RequestValidationError: invalid_request,
        },
    )
    FastAPIInstrumentor.instrument_app(
        app, excluded_urls=ACTUATOR_PATH, exclude_spans=["receive", "send"]
    )
    return app


@asynccontextmanager
async def _logging_routes(
    lifespan: Callable[[], AbstractAsyncContextManager[None]], app: FastAPI, logger: Logger
) -> AsyncGenerator[None]:
    async with lifespan():
        for route in iter_route_contexts(app.routes):
            if isinstance(route.route, APIRoute):
                methods = " ".join(sorted(set(route.methods or ()) - {"OPTIONS", "HEAD"}))
                logger.info(f"Route {methods} {route.path} included")
        yield
