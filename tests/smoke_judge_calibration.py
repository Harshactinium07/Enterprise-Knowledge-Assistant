from deepeval.test_case import LLMTestCase

from evaluation.answer_metrics import (
    create_metrics,
    remove_citations
)


correctness = create_metrics()["correctness"]


cases = [

    {
        "label": "Perfect answer",
        "question": "How many sensors does AST-G220 support?",
        "expected": "96 sensors.",
        "actual": "96 sensors."
    },

    {
        "label": "Correct paraphrased answer",
        "question": "How many sensors does AST-G220 support?",
        "expected": "96 sensors.",
        "actual": "The AST-G220 supports 96 connected sensors [S1]."
    },

    {
        "label": "Partially correct answer",
        "question": "What is the warranty period of AST-G220?",
        "expected": "36 months from the delivery date.",
        "actual": "The warranty period is 36 months."
    },

    {
        "label": "Incorrect answer",
        "question": "How many sensors does AST-G220 support?",
        "expected": "96 sensors.",
        "actual": "AST-G220 supports 48 sensors."
    }

]


for case in cases:

    test_case = LLMTestCase(

        input=case["question"],

        expected_output=case["expected"],

        actual_output=remove_citations(
            case["actual"]
        )

    )

    correctness.measure(test_case)

    print("\nCase:", case["label"])

    print("Score:", correctness.score)

    print("Reason:", correctness.reason)