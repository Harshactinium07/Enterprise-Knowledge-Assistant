from time import perf_counter

from enterprise_knowledge_assistant.ingestion.loader import load_documents
from enterprise_knowledge_assistant.chunking.splitter import chunk_documents
from enterprise_knowledge_assistant.embeddings.encoder import (
    generate_chunk_embeddings
)


documents = load_documents()

chunks = chunk_documents(documents)

start = perf_counter()

embedded_chunks = generate_chunk_embeddings(chunks)

end = perf_counter()

print("Total chunks:", len(chunks))
print("Total embeddings:", len(embedded_chunks))

chunk, vector = embedded_chunks[0]

print("Chunk ID:", chunk.metadata["chunk_id"])
print("Embedding dimension:", len(vector))

print(f"Total embedding time: {end - start:.2f} seconds")
print("Embedding test passed!")