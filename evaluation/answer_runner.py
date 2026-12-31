import json
import argparse

from pathlib import Path
from datetime import datetime, timezone

from evaluation.answer_metrics import (
    create_metrics,
    evaluate_answer
)

from enterprise_knowledge_assistant.config import (
    settings
)


def run_answer_evaluation(
    input_path: Path,
    limit: int | None = None
):

    with open(input_path, "r", encoding="utf-8") as file:

        results = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    if limit is not None:
        results = results[:limit]

    metrics = create_metrics()

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = input_path.with_name(
        f"judged_{input_path.stem}_{timestamp}.jsonl"
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        for index, result in enumerate(
            results,
            start=1
        ):

            print(
                f"\nEvaluating {index}/{len(results)}:",
                result["id"]
            )

            evaluation = evaluate_answer(
                result=result,
                metrics=metrics
            )

            result["answer_metrics"] = evaluation["scores"]

            result["evaluation_reasons"] = evaluation["reasons"]

            result["abstained"] = evaluation["abstained"]

            result["judge_model"] = settings.llm_model

            result["evaluator_version"] = "v2_calibrated_geval"

            file.write(
                json.dumps(
                    result,
                    ensure_ascii=False
                ) + "\n"
            )

            file.flush()

            print(
                "Scores:",
                result["answer_metrics"]
            )

    print("\nResults saved to:", output_path)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "input_path",
        type=Path
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=None
    )

    args = parser.parse_args()

    run_answer_evaluation(
        input_path=args.input_path,
        limit=args.limit
    )