from qdrant_client import models
from langchain_core.documents import Document

from enterprise_knowledge_assistant.config import settings

from enterprise_knowledge_assistant.embeddings.embedding_model import (
    get_embeddings
)

from enterprise_knowledge_assistant.retrieval.vector_store import (
    get_qdrant_client
)


def retrieve_chunks(
    query: str,
    role: str,
    top_k: int | None = None
) -> list[tuple[Document, float]]:

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if role not in ["employee", "manager", "hr", "admin"]:
        raise ValueError(f"Invalid role: {role}")

    k = settings.top_k if top_k is None else top_k

    if k <= 0:
        raise ValueError("top_k must be positive")

    embedding_model = get_embeddings()

    query_vector = embedding_model.embed_query(query)

    client = get_qdrant_client()

    try:

        response = client.query_points(
            collection_name=settings.qdrant_collection,
            query=query_vector,
            limit=k,
            with_payload=True,
            with_vectors=False,
            query_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.allowed_roles",
                        match=models.MatchValue(
                            value=role
                        )
                    )
                ]
            )
        )

        results = []

        for point in response.points:

            payload = point.payload

            metadata = payload["metadata"]

            if role not in metadata["allowed_roles"]:
                raise PermissionError(
                    "Unauthorized document retrieved"
                )

            document = Document(
                id=str(point.id),
                page_content=payload["page_content"],
                metadata=metadata
            )

            results.append(
                (document, point.score)
            )

        return results

    finally:

        client.close()