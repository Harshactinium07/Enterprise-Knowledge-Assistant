def evaluate_retrieval(
    sources: list[dict],
    test_case: dict,
    k: int
) -> dict:

    if k <= 0:
        raise ValueError("k must be positive")

    top_sources = sources[:k]

    retrieved_ids = [
        source["document_id"]
        for source in top_sources
    ]

    expected_ids = set(
        test_case["expected_document_ids"]
    )

    relevant_ids = (
        set(retrieved_ids) & expected_ids
    )

    # Precision, Recall, Hit and Reciprocal Rank

    if expected_ids:

        precision = len(relevant_ids) / k

        recall = (
            len(relevant_ids) / len(expected_ids)
        )

        hit = int(bool(relevant_ids))

        reciprocal_rank = 0.0

        for rank, document_id in enumerate(
            retrieved_ids,
            start=1
        ):

            if document_id in expected_ids:

                reciprocal_rank = 1 / rank

                break

    else:

        precision = None
        recall = None
        hit = None
        reciprocal_rank = None

    # Document version evaluation

    expected_versions = set(
        test_case.get("expected_version_ids", [])
    )

    retrieved_versions = {
        source["document_version_id"]
        for source in top_sources
    }

    if expected_versions:

        version_hit = int(
            bool(expected_versions & retrieved_versions)
        )

    else:

        version_hit = None

    # Unauthorized retrieval evaluation

    forbidden_ids = set(
        test_case.get("forbidden_document_ids", [])
    )

    if forbidden_ids:

        unauthorized_hit = int(
            bool(forbidden_ids & set(retrieved_ids))
        )

    else:

        unauthorized_hit = None

    return {
        "precision_at_k": precision,
        "recall_at_k": recall,
        "hit_at_k": hit,
        "reciprocal_rank": reciprocal_rank,
        "version_hit_at_k": version_hit,
        "unauthorized_hit": unauthorized_hit
    }