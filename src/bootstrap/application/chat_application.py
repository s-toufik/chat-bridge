import traceback
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from pycraftcore.web.asgi import ASGIApp
from pycraftcore.web.schema import ApiSettings

from bootstrap.application.fastapi.fastapi_api import create_fastapi_api
from bootstrap.configuration.settings import ProcessSettings
from bootstrap.constant import SERVER_NAME
from bootstrap.container.chat_container import ChatContainer
from src import APPLICATION_VERSION


@asynccontextmanager
async def _lifespan(container: ChatContainer) -> AsyncGenerator[None]:
    try:
        await container.boot()
    except Exception as exception:
        container.logging.critical(
            "Chat container failed to boot:\n" + "".join(traceback.format_exception(exception))
        )
        raise

    try:
        yield
    finally:
        await container.stop()


def create_chat_application(settings: ProcessSettings | None = None) -> ASGIApp:
    process_settings = settings or ProcessSettings.for_role(SERVER_NAME)
    container = ChatContainer(process_settings)
    server = container.server

    api = ApiSettings(
        title=server.name,
        version=APPLICATION_VERSION,
        base_path=server.base_path,
        root_path=server.root_path,
        docs=server.docs,
        cors_origins=server.cors_origins,
    )
    return create_fastapi_api(
        api,
        lifespan=lambda: _lifespan(container),
        list_chat_models=lambda: container.list_chat_models,
        stream_reply=lambda: container.stream_reply,
        actuator=container.actuator,
        logger=container.logging,
    )
