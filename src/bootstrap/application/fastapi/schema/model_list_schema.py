from typing import Literal

from pydantic import BaseModel

from chat.domain.model.chat_model import ChatModel

OWNER: str = "homelab"


class ModelSchema(BaseModel):
    id: str
    object: Literal["model"] = "model"
    created: int = 0
    owned_by: str = OWNER
    name: str
    description: str


class ModelListSchema(BaseModel):
    object: Literal["list"] = "list"
    data: list[ModelSchema]

    @classmethod
    def from_domain(cls, models: tuple[ChatModel, ...]) -> ModelListSchema:
        return cls(
            data=[
                ModelSchema(id=model.id, name=model.title, description=model.description)
                for model in models
            ]
        )
