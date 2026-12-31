from time import perf_counter

from enterprise_knowledge_assistant.retrieval.retriever import (
    retrieve_chunks
)


query = "What is the retention review budget for AST-E417?"

role = "hr"

start = perf_counter()

results = retrieve_chunks(
    query=query,
    role=role
)

end = perf_counter()

print("Query:", query)
print("Role:", role)
print("Retrieved chunks:", len(results))

for index, (document, score) in enumerate(
    results,
    start=1
):

    print(f"\n--- Result {index} ---")

    print("Title:", document.metadata["title"])

    print("Version:", document.metadata["version"])

    print("Score:", round(score, 4))

    print("Content:", document.page_content)

    assert role in document.metadata["allowed_roles"]

assert results, "No documents retrieved"

print("\nRetrieval latency:", round(end - start, 2))

print("Retrieval test passed!")