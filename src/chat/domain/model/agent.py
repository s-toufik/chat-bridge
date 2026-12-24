from dataclasses import dataclass

from chat.domain.exception.unknown_model import UnknownModel


@dataclass(frozen=True, slots=True)
class Agent:
    name: str
    description: str
    default_model: str
    models: tuple[str, ...] = ()

    @property
    def title(self) -> str:
        return self.name.replace("-", " ").title()

    @property
    def accepted_models(self) -> tuple[str, ...]:
        return self.models or (self.default_model,)

    def accepts(self, model: str) -> bool:
        return model in self.accepted_models

    def model_for(self, requested: str | None, preferred: str | None) -> str:
        if requested is not None:
            if not self.accepts(requested):
                raise UnknownModel(f"Agent '{self.name}' has no model '{requested}'")
            return requested
        if preferred is not None and self.accepts(preferred):
            return preferred
        return self.default_model
