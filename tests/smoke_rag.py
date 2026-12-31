from enterprise_knowledge_assistant.rag import ask


result = ask(
    question="How many annual leaves do employees receive?",
    role="employee"
)

print("\nQuestion:", result["question"])

print("\nRole:", result["role"])

print("\nAnswer:", result["answer"])

print("\nRetrieved sources:")

for source in result["sources"]:

    print(
        f"[{source['source_id']}]",
        source["title"],
        source["document_version_id"]
    )

print(
    "\nRetrieval latency:",
    round(result["retrieval_latency"], 2)
)

print(
    "Generation latency:",
    round(result["generation_latency"], 2)
)

print(
    "Total latency:",
    round(result["total_latency"], 2)
)