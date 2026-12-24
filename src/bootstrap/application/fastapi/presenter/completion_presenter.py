import json
import time
import uuid
from collections.abc import AsyncGenerator
from contextlib import aclosing
from typing import Any

from chat.domain.model.reply_part import ReplyPart, ReplyPartKind

CHUNK: str = "chat.completion.chunk"
COMPLETION: str = "chat.completion"
ASSISTANT: str = "assistant"
STOP: str = "stop"
DONE: bytes = b"data: [DONE]\n\n"
DELTA_FIELDS: dict[ReplyPartKind, str] = {
    ReplyPartKind.THINKING: "reasoning_content",
    ReplyPartKind.TEXT: "content",
}


class CompletionPresenter:
    def __init__(self, model: str) -> None:
        self._model = model
        self._id = f"chatcmpl-{uuid.uuid4().hex}"
        self._created = int(time.time())

    async def frames(self, parts: AsyncGenerator[ReplyPart]) -> AsyncGenerator[bytes]:
        yield self._chunk({"role": ASSISTANT, "content": ""})
        async with aclosing(parts) as stream:
            async for part in stream:
                yield self._chunk({DELTA_FIELDS[part.kind]: part.text})
        yield self._chunk({}, finish_reason=STOP)
        yield DONE

    async def whole(self, parts: AsyncGenerator[ReplyPart]) -> dict[str, Any]:
        said: list[str] = []
        async with aclosing(parts) as stream:
            async for part in stream:
                if part.kind is ReplyPartKind.TEXT:
                    said.append(part.text)
        return {
            "id": self._id,
            "object": COMPLETION,
            "created": self._created,
            "model": self._model,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": ASSISTANT, "content": "".join(said)},
                    "finish_reason": STOP,
                }
            ],
        }

    def _chunk(self, delta: dict[str, str], finish_reason: str | None = None) -> bytes:
        body = {
            "id": self._id,
            "object": CHUNK,
            "created": self._created,
            "model": self._model,
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish_reason}],
        }
        return f"data: {json.dumps(body, ensure_ascii=False)}\n\n".encode()
