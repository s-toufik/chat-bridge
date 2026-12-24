import uuid
from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse, Response
from pycraftcore.web.sse import with_heartbeat
from pycraftcore.web_fastapi import event_stream

from bootstrap.application.fastapi.presenter.completion_presenter import CompletionPresenter
from bootstrap.application.fastapi.schema.chat_completion_schema import (
    ChatCompletionRequestSchema,
)
from bootstrap.application.fastapi.schema.model_list_schema import ModelListSchema
from bootstrap.constant import CHAT_ID_HEADER, COMPLETIONS_PATH, HEARTBEAT_SECONDS, MODELS_PATH
from chat.application.port.inbound.list_chat_models_port import ListChatModelsPort
from chat.application.port.inbound.stream_reply_port import StreamReplyPort
from chat.domain.model.bearer_token import BearerToken

CHAT_TAG: str = "Chat"


def chat_router(
    list_chat_models: Callable[[], ListChatModelsPort],
    stream_reply: Callable[[], StreamReplyPort],
) -> APIRouter:
    router = APIRouter(tags=[CHAT_TAG])

    @router.get(MODELS_PATH)
    async def models() -> ModelListSchema:
        return ModelListSchema.from_domain(await list_chat_models().handle())

    @router.post(COMPLETIONS_PATH, response_model=None)
    async def completions(
        body: ChatCompletionRequestSchema,
        authorization: Annotated[str | None, Header()] = None,
        chat_id: Annotated[str | None, Header(alias=CHAT_ID_HEADER)] = None,
    ) -> Response:
        token = BearerToken.from_authorization(authorization)
        turn = body.to_turn(chat_id or str(uuid.uuid4()))
        parts = await stream_reply().handle(turn, token)
        presenter = CompletionPresenter(body.model)
        if body.stream:
            return event_stream(with_heartbeat(presenter.frames(parts), HEARTBEAT_SECONDS))
        return JSONResponse(await presenter.whole(parts))

    return router
