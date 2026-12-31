from deepeval.models import OllamaModel

from enterprise_knowledge_assistant.config import (
    settings
)


def get_judge() -> OllamaModel:

    return OllamaModel(
        model=settings.llm_model,
        base_url=settings.ollama_base_url,
        temperature=0.0
    )