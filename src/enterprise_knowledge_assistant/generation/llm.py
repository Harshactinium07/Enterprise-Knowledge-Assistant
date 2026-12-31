from langchain_ollama import ChatOllama
from enterprise_knowledge_assistant.config import settings


def get_llm() -> ChatOllama:
    return ChatOllama(
        model=settings.llm_model,
        base_url=settings.ollama_base_url,
        temperature=settings.temperature,
        num_ctx=4096
    )