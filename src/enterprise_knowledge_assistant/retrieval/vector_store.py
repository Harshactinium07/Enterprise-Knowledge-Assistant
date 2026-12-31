from qdrant_client import QdrantClient, models
from langchain_core.documents import Document

from enterprise_knowledge_assistant.config import settings


def get_qdrant_client() -> QdrantClient:

    return QdrantClient(
        path=str(settings.qdrant_path)
    )

def create_collection(client: QdrantClient):

    if not client.collection_exists(
        collection_name=settings.qdrant_collection
    ):

        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=models.VectorParams(
                size=settings.embedding_dim,
                distance=models.Distance.COSINE
            )
        )

    else:

        config = client.get_collection(
            collection_name=settings.qdrant_collection
        ).config.params.vectors

        if (
            not isinstance(config, models.VectorParams)
            or config.size != settings.embedding_dim
            or config.distance != models.Distance.COSINE
        ):
            raise ValueError("Incompatible collection configuration")


def store_embeddings(
    client: QdrantClient,
    embedded_chunks: list[tuple[Document, list[float]]]
):

    points = []

    for chunk, vector in embedded_chunks:

        point = models.PointStruct(
            id=chunk.metadata["chunk_id"],
            vector=vector,
            payload={
                "page_content": chunk.page_content,
                "metadata": chunk.metadata
            }
        )

        points.append(point)

    if points:

        client.upsert(
            collection_name=settings.qdrant_collection,
            points=points,
            wait=True
        )