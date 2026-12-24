from typing import Literal

from pydantic import BaseModel

from chat.domain.model.agent import Agent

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
    def from_domain(cls, agents: tuple[Agent, ...]) -> ModelListSchema:
        return cls(
            data=[
                ModelSchema(id=agent.name, name=agent.title, description=agent.description)
                for agent in agents
            ]
        )
