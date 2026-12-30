from functools import lru_cache

from backend.agent.model import ModelAdapter, OpenAIModel
from backend.config import settings


@lru_cache(maxsize=1)
def get_model() -> ModelAdapter:
    return OpenAIModel(settings)
