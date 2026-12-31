import json
import sys

from evaluation.answer_metrics import (
    create_metrics,
    evaluate_answer
)


with open(sys.argv[1], "r", encoding="utf-8") as file:

    records = [
        json.loads(line)
        for line in file
        if line.strip()
    ]


record = next(
    item for item in records
    if item["id"] == "Q005"
)

metrics = create_metrics()


print("\n--- Correct grounded answer ---")

correct_result = evaluate_answer(
    result=record,
    metrics=metrics
)

print(correct_result["scores"])
print(correct_result["reasons"])


print("\n--- Incorrect answer ---")

incorrect_record = {
    **record,
    "actual_answer": "The AST-G220 supports 48 connected sensors."
}

incorrect_result = evaluate_answer(
    result=incorrect_record,
    metrics=metrics
)

print(incorrect_result["scores"])
print(incorrect_result["reasons"])

print("\n--- Unsupported additional claim ---")

unsupported_record = {
    **record,
    "actual_answer": (
        "AST-G220 supports 96 connected sensors "
        "and has a waterproof enclosure."
    )
}

unsupported_result = evaluate_answer(
    result=unsupported_record,
    metrics=metrics
)

print(unsupported_result["scores"])
print(unsupported_result["reasons"])