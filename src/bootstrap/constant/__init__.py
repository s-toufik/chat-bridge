from typing import Final

SERVER_NAME: Final[str] = "chat-bridge"
MODELS_PATH: Final[str] = "/v1/models"
COMPLETIONS_PATH: Final[str] = "/v1/chat/completions"
CHAT_ID_HEADER: Final[str] = "X-OpenWebUI-Chat-Id"
HEARTBEAT_SECONDS: Final[float] = 15.0

__all__ = ["CHAT_ID_HEADER", "COMPLETIONS_PATH", "HEARTBEAT_SECONDS", "MODELS_PATH", "SERVER_NAME"]
