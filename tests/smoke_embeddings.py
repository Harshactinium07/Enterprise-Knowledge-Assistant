from time import perf_counter

from enterprise_knowledge_assistant.embeddings.embedding_model import get_embeddings
from enterprise_knowledge_assistant.config import settings


embeddings = get_embeddings()

start = perf_counter()

vector = embeddings.embed_query(
    "How many annual leaves do employees receive?"
)

end = perf_counter()

print("Embedding dimension:", len(vector))
print("First 5 values:", vector[:5])
print(f"Latency: {end - start:.2f} seconds")

assert len(vector) == settings.embedding_dim