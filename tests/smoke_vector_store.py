from enterprise_knowledge_assistant.ingestion.loader import load_documents
from enterprise_knowledge_assistant.chunking.splitter import chunk_documents
from enterprise_knowledge_assistant.embeddings.encoder import (
    generate_chunk_embeddings
)
from enterprise_knowledge_assistant.retrieval.vector_store import (
    get_qdrant_client,
    create_collection,
    store_embeddings
)
from enterprise_knowledge_assistant.config import settings


documents = load_documents()

chunks = chunk_documents(documents)

embedded_chunks = generate_chunk_embeddings(chunks)

client = get_qdrant_client()

try:

    create_collection(client)

    store_embeddings(client, embedded_chunks)

finally:

    client.close()


# Reopen the database to verify persistence
client = get_qdrant_client()

try:

    count = client.count(
        collection_name=settings.qdrant_collection,
        exact=True
    ).count

    print("Total chunks:", len(chunks))
    print("Stored points:", count)

    assert count == len(chunks)

    print("Persistent storage test passed!")

finally:

    client.close()