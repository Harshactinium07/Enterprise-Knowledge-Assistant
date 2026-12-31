import json
import argparse
import hashlib

from pathlib import Path
from statistics import mean
from datetime import datetime, timezone

from enterprise_knowledge_assistant.config import (
    settings
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

BENCHMARK_PATH = (
    PROJECT_ROOT / "evaluation" / "benchmark.json"
)

SUMMARY_DIR = (
    PROJECT_ROOT / "experiments" / "summaries"
)


def load_results(path: Path) -> list[dict]:

    with open(path, "r", encoding="utf-8") as file:

        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def calculate_average(values: list) -> float | None:

    valid_values = [
        value
        for value in values
        if value is not None
    ]

    if not valid_values:
        return None

    return round(mean(valid_values), 4)


def aggregate_metrics(results: list[dict]) -> dict:

    summary = {}

    metric_groups = {
        "retrieval_metrics": {
            "precision_at_k": "precision_at_k",
            "recall_at_k": "recall_at_k",
            "hit_at_k": "hit_rate_at_k",
            "reciprocal_rank": "mrr",
            "version_hit_at_k": "version_accuracy",
            "unauthorized_hit": "unauthorized_retrieval_rate"
        },

        "answer_metrics": {
            "faithfulness": "faithfulness",
            "answer_relevancy": "answer_relevancy",
            "correctness": "correctness",
            "abstention_correct": "abstention_accuracy"
        }
    }

    for group, metrics in metric_groups.items():

        for metric, output_name in metrics.items():

            values = [
                result[group][metric]
                for result in results
            ]

            summary[output_name] = {
                "score": calculate_average(values),

                "test_count": sum(
                    value is not None
                    for value in values
                )
            }

    return summary


def aggregate_latency(results: list[dict]) -> dict:

    fields = [
        "retrieval_latency",
        "generation_latency",
        "total_latency"
    ]

    return {

        f"mean_{field}": calculate_average([
            result[field]
            for result in results
        ])

        for field in fields

    }


def validate_results(results: list[dict]) -> None:

    with open(
        BENCHMARK_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        benchmark = json.load(file)

    expected_cases = {
        case["id"]: case
        for case in benchmark
    }

    result_ids = [
        result["id"]
        for result in results
    ]

    if len(result_ids) != len(set(result_ids)):

        raise ValueError("Duplicate test cases found")

    if set(result_ids) != set(expected_cases):

        raise ValueError(
            "Results do not cover the complete benchmark"
        )

    for result in results:

        expected_case = expected_cases[result["id"]]

        for key, value in expected_case.items():

            if result.get(key) != value:

                raise ValueError(
                    f"Benchmark mismatch: {result['id']} - {key}"
                )

    for field in [
        "top_k",
        "judge_model",
        "evaluator_version"
    ]:

        values = {
            result[field]
            for result in results
        }

        if len(values) != 1:

            raise ValueError(
                f"Inconsistent configuration: {field}"
            )


def save_experiment(
    input_path: Path,
    experiment_name: str
) -> dict:

    results = load_results(input_path)

    validate_results(results)

    first_result = results[0]

    experiment = {

        "experiment_name": experiment_name,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "results_file": input_path.name,

        "benchmark_sha256": hashlib.sha256(
            BENCHMARK_PATH.read_bytes()
        ).hexdigest(),

        "results_sha256": hashlib.sha256(
            input_path.read_bytes()
        ).hexdigest(),

        "total_test_cases": len(results),

        "configuration": {

            "retrieval_method": "semantic_search",

            "distance_metric": "cosine",

            "llm_model": settings.llm_model,

            "embedding_model": settings.embedding_model,

            "embedding_dim": settings.embedding_dim,

            "chunk_size": settings.chunk_size,

            "chunk_overlap": settings.chunk_overlap,

            "temperature": settings.temperature,

            "top_k": first_result["top_k"],

            "judge_model": first_result["judge_model"],

            "evaluator_version": first_result[
                "evaluator_version"
            ],

            "faithfulness_metric": "custom_geval",

            "config_source": (
                "Current settings at registration; "
                "top_k and judge settings from saved results"
            )
        },

        "metrics": aggregate_metrics(results),

        "latency_seconds": aggregate_latency(results)
    }

    SUMMARY_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = SUMMARY_DIR / (
        f"{input_path.stem}.summary.json"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            experiment,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(json.dumps(experiment, indent=4))

    print("\nExperiment saved to:", output_path)

    return experiment


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "input_path",
        type=Path
    )

    parser.add_argument(
        "--name",
        required=True
    )

    args = parser.parse_args()

    save_experiment(
        input_path=args.input_path,
        experiment_name=args.name
    )