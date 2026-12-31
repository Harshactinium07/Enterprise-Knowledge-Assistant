from langchain_core.documents import Document

from enterprise_knowledge_assistant.embeddings.embedding_model import (
    get_embeddings
)
from enterprise_knowledge_assistant.config import settings


def generate_chunk_embeddings(
    chunks: list[Document]
) -> list[tuple[Document, list[float]]]:

    if not chunks:
        return []

    embeddings = get_embeddings()

    texts = [chunk.page_content for chunk in chunks]

    vectors = embeddings.embed_documents(texts)

    if len(vectors) != len(chunks):
        raise ValueError("Embedding count mismatch")

    for vector in vectors:

        if len(vector) != settings.embedding_dim:
            raise ValueError("Invalid embedding dimension")

    return list(zip(chunks, vectors))