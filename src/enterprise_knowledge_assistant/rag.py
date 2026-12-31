import json

from time import perf_counter

from enterprise_knowledge_assistant.retrieval.retriever import (
    retrieve_chunks
)

from enterprise_knowledge_assistant.generation.llm import (
    get_llm
)

from enterprise_knowledge_assistant.generation.prompts import (
    SYSTEM_PROMPT
)


def ask(question: str, role: str) -> dict:

    start = perf_counter()

    results = retrieve_chunks(
        query=question,
        role=role
    )

    retrieval_end = perf_counter()

    sources = []

    for index, (document, score) in enumerate(
        results,
        start=1
    ):

        sources.append({
            "source_id": f"S{index}",
            "document_id": document.metadata["document_id"],
            "document_version_id": document.metadata[
                "document_version_id"
            ],
            "chunk_id": document.metadata["chunk_id"],
            "title": document.metadata["title"],
            "page_number": document.metadata["page_number"],
            "is_current": document.metadata["is_current"],
            "score": score,
            "content": document.page_content
        })

    context = json.dumps(
        sources,
        ensure_ascii=False,
        indent=2
    )

    if not sources:

        answer = (
            "I do not have enough information "
            "to answer this question."
        )

    else:

        llm = get_llm()

        response = llm.invoke([
            ("system", SYSTEM_PROMPT),
            (
                "human",
                f"""
Context:
{context}

Question:
{question}
"""
            )
        ])

        answer = response.content

    end = perf_counter()

    return {
        "question": question,
        "role": role,
        "answer": answer,
        "sources": sources,
        "retrieval_latency": retrieval_end - start,
        "generation_latency": end - retrieval_end,
        "total_latency": end - start
    }