from enterprise_knowledge_assistant.ingestion.loader import load_documents
from enterprise_knowledge_assistant.chunking.splitter import chunk_documents
from enterprise_knowledge_assistant.config import settings


documents = load_documents()

chunks = chunk_documents(documents)

print("Original documents:", len(documents))
print("Total chunks:", len(chunks))

print("\nFirst chunk:")
print(chunks[0].page_content)

print("\nMetadata:")
print(chunks[0].metadata)

chunk_ids = [chunk.metadata["chunk_id"] for chunk in chunks]

assert len(chunk_ids) == len(set(chunk_ids))

assert all(
    0 < len(chunk.page_content) <= settings.chunk_size
    for chunk in chunks
)

print("\nChunking test passed!")