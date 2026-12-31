# Enterprise Knowledge Assistant
## Baseline RAG Evaluation Report

### Experiment

- Name: baseline_semantic_k2
- Date: 31 December 2026
- Benchmark size: 12 questions
- Answerable questions: 10
- Unanswerable questions: 2

### Configuration

| Parameter | Value |
|---|---|
| LLM | Qwen3 4B Instruct |
| Embedding model | BAAI/bge-large-en-v1.5 |
| Embedding dimension | 1024 |
| Vector database | Qdrant Local |
| Retrieval method | Semantic search |
| Similarity measure | Cosine |
| Chunk size | 500 characters |
| Chunk overlap | 100 characters |
| Top-K | 2 |
| Temperature | 0.0 |
| Judge model | Qwen3 4B Instruct |
| Evaluator | v2_calibrated_geval |

### Retrieval Results

| Metric | Score | Test count |
|---|---:|---:|
| Precision@2 | 0.50 | 10 |
| Recall@2 | 1.00 | 10 |
| Hit Rate@2 | 1.00 | 10 |
| MRR | 1.00 | 10 |
| Version Hit Rate | 1.00 | 2 |
| Unauthorized Retrieval Rate | 0.00 | 1 |

### Answer Evaluation

| Metric | Score | Test count |
|---|---:|---:|
| Custom G-Eval Faithfulness | 0.99 | 10 |
| Answer Relevancy | 1.00 | 10 |
| Mean Correctness Score | 0.77 | 10 |
| Abstention Accuracy | 1.00 | 2 |

### Latency

| Metric | Seconds |
|---|---:|
| Mean Retrieval Latency | 4.5256 |
| Mean Generation Latency | 3.4601 |
| Mean Total Latency | 7.9858 |

### Observations

- The expected logical document was retrieved at rank
  one for all ten answerable questions.

- Document version retrieval succeeded in both
  designated version-sensitive tests.

- No forbidden document was retrieved in the single
  explicitly labeled unauthorized retrieval test.

- Both unanswerable questions returned the expected
  abstention response.

- Mean correctness was lower than faithfulness,
  indicating possible answer completeness issues.

### Limitations

- The benchmark currently contains only 12 questions.

- Precision measures distinct relevant documents
  relative to available chunk retrieval slots.

- Document-level retrieval success does not guarantee
  retrieval of every necessary passage.

- The generator and evaluation judge use the same
  small language model.

- Faithfulness uses a custom G-Eval metric.

- Calibration was performed using a limited number
  of controlled examples.

- Security test coverage is limited.

- Initial model-loading overhead is included in
  latency measurements.

- Some configuration values were recorded during
  experiment registration rather than inference.

### Future Work

- Expand the evaluation benchmark.
- Add BM25 keyword retrieval.
- Implement hybrid retrieval using RRF.
- Add cross-encoder reranking.
- Improve answer completeness.
- Validate source citations.
- Implement comprehensive security testing.
- Measure cold-start and warm-start latency.