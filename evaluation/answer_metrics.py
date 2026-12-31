import re

from deepeval.metrics import (
    AnswerRelevancyMetric,
    GEval
)

from deepeval.test_case import LLMTestCase

try:
    from deepeval.test_case import SingleTurnParams
except ImportError:
    from deepeval.test_case import (
        LLMTestCaseParams as SingleTurnParams
    )

from evaluation.judge import get_judge


ABSTENTION_MESSAGE = (
    "I do not have enough information "
    "to answer this question."
)


def remove_citations(text: str) -> str:

    return re.sub(
        r"\[S\d+\]",
        "",
        text
    ).strip()


def create_metrics():

    judge = get_judge()

    faithfulness = GEval(

    name="Custom Faithfulness",

    evaluation_steps=[

        "Identify the factual claims made in the actual output.",

        "Compare each factual claim against the retrieval context.",

        "Accept claims that are directly stated or logically "
        "supported by the retrieval context.",

        "Do not use external knowledge or assumptions.",

        "Do not penalize equivalent wording or number formatting.",

        "Penalize factual claims that contradict the context "
        "or cannot be supported by the context.",

        "Respect document version and current status when "
        "evaluating claims about policies.",

        "Assign 9 to 10 when all factual claims are supported.",

        "Assign 5 to 8 when some claims are supported "
        "but others are unsupported.",

        "Assign 1 to 4 when most claims are unsupported "
        "or contradicted.",

        "Assign 0 when the central factual claim directly "
        "contradicts the retrieval context."

    ],

    evaluation_params=[
        SingleTurnParams.ACTUAL_OUTPUT,
        SingleTurnParams.RETRIEVAL_CONTEXT
    ],

    model=judge,

    threshold=0.7,

    async_mode=False
)

    answer_relevancy = AnswerRelevancyMetric(
        model=judge,
        threshold=0.7,
        include_reason=True,
        async_mode=False
    )

    correctness = GEval(

        name="Correctness",

        evaluation_steps=[

            "Compare the actual answer against the expected answer "
            "in relation to the question.",

            "Evaluate factual meaning, not sentence structure "
            "or exact wording.",

            "Accept equivalent numbers and formatting, such as "
            "48000 and 48,000.",

            "Do not penalize harmless additional wording "
            "or source citations.",

            "Penalize incorrect facts, numbers, dates "
            "and contradictory statements.",

            "Penalize missing important qualifications according "
            "to how much they affect the meaning.",

            "Assign 9 to 10 for a fully correct answer.",

            "Assign 6 to 8 when the main answer is correct "
            "but minor details are missing.",

            "Assign 3 to 5 when important missing information "
            "materially affects the answer.",

            "Assign 0 to 2 when the answer is substantially "
            "incorrect or fails to answer the question."

        ],

        evaluation_params=[
            SingleTurnParams.INPUT,
            SingleTurnParams.ACTUAL_OUTPUT,
            SingleTurnParams.EXPECTED_OUTPUT
        ],

        model=judge,

        threshold=0.7,

        async_mode=False
    )

    return {
        "faithfulness": faithfulness,
        "answer_relevancy": answer_relevancy,
        "correctness": correctness
    }


def evaluate_answer(
    result: dict,
    metrics: dict
) -> dict:

    actual_answer = result["actual_answer"]

    abstained = (
        actual_answer.strip() == ABSTENTION_MESSAGE
    )

    scores = {
        "faithfulness": None,
        "answer_relevancy": None,
        "correctness": None,
        "abstention_correct": None
    }

    reasons = {}

    # Evaluate unanswerable questions separately

    if not result["answerable"]:

        scores["abstention_correct"] = int(abstained)

        return {
            "scores": scores,
            "reasons": reasons,
            "abstained": abstained
        }

    # Construct simplified retrieval context

    retrieval_context = [

        (
            f"Title: {source['title']}\n"
            f"Version: {source['document_version_id']}\n"
            f"Current: {source['is_current']}\n"
            f"Content: {source['content']}"
        )

        for source in result["sources"]

    ]

    # Create a common test case for all three metrics

    test_case = LLMTestCase(

        input=result["question"],

        actual_output=remove_citations(
            actual_answer
        ),

        expected_output=result["expected_answer"],

        retrieval_context=retrieval_context

    )

    # Execute evaluation metrics

    for name, metric in metrics.items():

        if name == "faithfulness" and not retrieval_context:
            continue

        metric.measure(test_case)

        scores[name] = metric.score

        reasons[name] = metric.reason

    return {
        "scores": scores,
        "reasons": reasons,
        "abstained": abstained
    }