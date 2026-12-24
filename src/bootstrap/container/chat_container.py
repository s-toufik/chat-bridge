from functools import cached_property

from pycraftcore.application_configuration import ApplicationConfiguration
from pycraftcore.application_configuration.model import AsgiServer
from pycraftcore.logger.port import Logger
from pycraftcore.web.actuator import Actuator

from bootstrap.di.chat_di import ChatDI
from chat.application.use_case.list_chat_models import ListChatModels
from chat.application.use_case.stream_reply import StreamReply
from src import (
    APPLICATION_AUTHORS_EMAIL,
    APPLICATION_DEPLOYMENT_ENVIRONMENT,
    APPLICATION_NAME,
    APPLICATION_VERSION,
)


class ChatContainer(ChatDI):
    _ready: bool = False

    @property
    def logging(self) -> Logger:
        return self._logging

    @property
    def application_configuration(self) -> ApplicationConfiguration:
        return self._configuration

    @property
    def server(self) -> AsgiServer:
        return self._server

    @cached_property
    def list_chat_models(self) -> ListChatModels:
        return ListChatModels(self._agent_directory, self._model_menu)

    @cached_property
    def stream_reply(self) -> StreamReply:
        return StreamReply(
            self._agent_directory, self._agent_gateway, self._server_parameters.default_model
        )

    @cached_property
    def actuator(self) -> Actuator:
        return Actuator(
            name=APPLICATION_NAME,
            version=APPLICATION_VERSION,
            environment=APPLICATION_DEPLOYMENT_ENVIRONMENT,
            authors=APPLICATION_AUTHORS_EMAIL,
            is_ready=lambda: self._ready,
        )

    async def boot(self) -> None:
        _ = self._telemetry_provider
        _ = self._server_parameters
        _ = self._agent_http
        self._ready = True
        self.logging.info(
            f"Chat bridge booted for agents: {', '.join(self._server_parameters.agents.names)}"
        )

    async def stop(self) -> None:
        self._ready = False
        await self._close_agent_http()
        await self._shutdown_telemetry()
        self.logging.info("Chat bridge shut down")
