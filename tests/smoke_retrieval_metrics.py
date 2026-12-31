from evaluation.retrieval_metrics import (
    evaluate_retrieval
)


sources = [
    {
        "document_id": "D4",
        "document_version_id": "D4:v1"
    },
    {
        "document_id": "D1",
        "document_version_id": "D1:v1"
    },
    {
        "document_id": "D5",
        "document_version_id": "D5:v1"
    },
    {
        "document_id": "D3",
        "document_version_id": "D3:v1"
    },
    {
        "document_id": "D6",
        "document_version_id": "D6:v1"
    }
]

test_case = {
    "expected_document_ids": ["D1", "D2", "D3"]
}

metrics = evaluate_retrieval(
    sources=sources,
    test_case=test_case,
    k=5
)

for metric, value in metrics.items():

    print(f"{metric}: {value}")

assert metrics["precision_at_k"] == 0.4

assert metrics["recall_at_k"] == 2 / 3

assert metrics["hit_at_k"] == 1

assert metrics["reciprocal_rank"] == 0.5

print("\nRetrieval metrics test passed!")