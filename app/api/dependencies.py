from functools import lru_cache

from app.agent.model import ModelAdapter, OpenAIModel
from app.config import settings


@lru_cache(maxsize=1)
def get_model() -> ModelAdapter:
    return OpenAIModel(settings)
