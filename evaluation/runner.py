import json

from pathlib import Path
from statistics import mean
from datetime import datetime, timezone

from enterprise_knowledge_assistant.rag import ask

from enterprise_knowledge_assistant.config import settings

from evaluation.retrieval_metrics import (
    evaluate_retrieval
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

BENCHMARK_PATH = (
    PROJECT_ROOT / "evaluation" / "benchmark.json"
)

EXPERIMENTS_DIR = PROJECT_ROOT / "experiments"


def load_benchmark() -> list[dict]:

    with open(
        BENCHMARK_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


def run_evaluation() -> list[dict]:

    benchmark = load_benchmark()

    results = []

    EXPERIMENTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = (
        EXPERIMENTS_DIR /
        f"baseline_results_{timestamp}.jsonl"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        for index, test_case in enumerate(
            benchmark,
            start=1
        ):

            print(
                f"\nEvaluating {index}/{len(benchmark)}:",
                test_case["id"]
            )

            rag_result = ask(
                question=test_case["question"],
                role=test_case["role"]
            )

            metrics = evaluate_retrieval(
                sources=rag_result["sources"],
                test_case=test_case,
                k=settings.top_k
            )

            result = {
                **test_case,

                "actual_answer": rag_result["answer"],

                "sources": rag_result["sources"],

                "retrieval_metrics": metrics,

                "retrieval_latency": rag_result[
                    "retrieval_latency"
                ],

                "generation_latency": rag_result[
                    "generation_latency"
                ],

                "total_latency": rag_result[
                    "total_latency"
                ],

                "top_k": settings.top_k
            }

            results.append(result)

            file.write(
                json.dumps(
                    result,
                    ensure_ascii=False
                ) + "\n"
            )

            file.flush()

            print("Question:", test_case["question"])

            print("Answer:", rag_result["answer"])

            print("Retrieval metrics:", metrics)

            print(
                "Total latency:",
                round(result["total_latency"], 2)
            )

    print("\nResults saved to:", output_path)

    return results

def summarize_results(results: list[dict]) -> dict:

    metric_mapping = {
        "precision_at_k": "mean_precision_at_k",
        "recall_at_k": "mean_recall_at_k",
        "hit_at_k": "hit_rate_at_k",
        "reciprocal_rank": "mrr",
        "version_hit_at_k": "version_accuracy",
        "unauthorized_hit": "unauthorized_retrieval_rate"
    }

    summary = {
        "total_test_cases": len(results),
        "top_k": settings.top_k
    }

    for metric, summary_name in metric_mapping.items():

        values = [
            result["retrieval_metrics"][metric]

            for result in results

            if result["retrieval_metrics"][metric]
            is not None
        ]

        summary[summary_name] = (
            round(mean(values), 4)
            if values
            else None
        )

        summary[f"{summary_name}_test_count"] = len(values)

    latency_fields = [
        "retrieval_latency",
        "generation_latency",
        "total_latency"
    ]

    for field in latency_fields:

        values = [
            result[field]
            for result in results
        ]

        summary[f"mean_{field}"] = (
            round(mean(values), 4)
            if values
            else None
        )

    return summary


if __name__ == "__main__":

    results = run_evaluation()

    summary = summarize_results(results)

    print("\n" + "=" * 50)

    print("BASELINE EVALUATION SUMMARY")

    print("=" * 50)

    print(
        json.dumps(
            summary,
            indent=4
        )
    )