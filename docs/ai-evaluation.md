# StudyMatch AI Evaluation

## 1. Objectives

Evaluate the reliability, retrieval quality, factual correctness, relevance, faithfulness, citation accuracy, tool behavior, safety and response latency of the StudyMatch AI Assistant.

StudyMatch is a local portfolio MVP for discovering and comparing Computer Science-related master's programs at the nine TU9 universities. The evaluation is intended to identify weaknesses and establish a reproducible baseline, not to certify production readiness or guarantee accurate admission advice.

Two complementary evaluation approaches are used:

- **Deterministic automated tests:** pytest tests with mocked LLM, embedding and database dependencies where appropriate.
- **Live evaluation:** real embedding requests for retrieval evaluation and real AI chat requests for agent evaluation, followed by an AI-assisted manual review against the project's reference material.

## 2. Evaluation environment

| Setting | Value |
| --- | --- |
| Evaluation date | 2026-12-25 |
| Generation model (configured) | `gpt-6.1-terra` |
| Embedding model | `text-embedding-3-small` |
| Embedding dimensions | 1536 |
| Vector database | PostgreSQL with pgvector |
| Retrieval evaluation top-k | 5 |
| Default minimum similarity | 0.30 |
| Agent maximum tool calls | 5 |
| Agent maximum logical LLM requests | 6 |
| Parallel tool calls | Disabled |
| Backend | FastAPI and SQLAlchemy |
| Evaluation framework | Python 3.13, pytest |
| Execution environment | Local Docker Compose application |
| Git base revision | `8a23429` |
| Git branch | `feature/ai-testing-evaluation` (during evaluation) |
| Working tree | Stage 9 evaluation files and Git ignore changes were uncommitted |

The agent evaluation sends HTTP POST requests to the local `/api/v1/ai/chat` endpoint. The retrieval evaluation calls the existing retriever directly, using the project's database and embedding configuration. Agent retrieval can specify program-level filters and top-k values; the standalone retrieval benchmark uses a fixed top-k of 5.

The Git revision identifies the committed base, not a fully committed snapshot of the evaluation implementation. The model name is the configured identifier; no provider pricing or model-version equivalence is inferred from it.

### 2.1 Evaluation run timestamps

| Run | Timestamp (UTC) |
| --- | --- |
| Agent smoke evaluation | 2026-12-25 21:21:46 |
| Agent baseline evaluation | 2026-12-25 21:23:59 |
| Repeated agent evaluation | 2026-12-25 21:59:05 |

The retrieval benchmark was performed on the same evaluation date.

### 2.2 Knowledge and evaluation dataset versions

The knowledge base contains 90 documents and 97 generated knowledge chunks. The structured database contains 18 master's programs across nine TU9 universities.

The following SHA-256 fingerprints were recorded from the local files during the evaluation documentation step. They identify the files inspected at that time; they are not independently captured hashes from before every earlier evaluation run.

| File | SHA-256 |
| --- | --- |
| `data/knowledge/documents.json` | `fe8ddd2acaab978cd4f83758032873569b83cf76c888f8dab8b28bbcba5833d0` |
| `data/knowledge/chunks.jsonl` | `aece23c548b955ea0bdbfabe7251b3be024cfcc3d22c999f1e86dc710cf79dd5` |
| `data/evaluation/retrieval_cases.json` | `3f1b4a741f880e6ae161cb8d35e9e0bf0e916bac23bc2c52437ff8cd9d23f33e` |
| `data/evaluation/agent_cases.json` | `985287c90bf69866a9296886bab2c791c9bff134d1b500f838971c14a010bcbc` |

Record the commit, working-tree changes, dataset fingerprints and model configuration before future runs to improve comparability.

## 3. Evaluation dataset

### 3.1 Retrieval dataset

The retrieval dataset contains 15 questions covering all nine TU9 universities, including 10 English and 5 German questions.

| Category | Questions |
| --- | ---: |
| Academic admission requirements | 4 |
| Language requirements | 3 |
| Program curriculum | 3 |
| Application documents and procedures | 3 |
| Program overview | 2 |
| **Total** | **15** |

Relevant chunk IDs were selected using the project's reference documents and verified against the generated knowledge chunks before the expanded evaluation. The labels identify chunks that directly support the corresponding question.

The dataset is stored in [retrieval_cases.json](../data/evaluation/retrieval_cases.json).

### 3.2 Agent dataset

The current agent dataset contains five cases, representing five different question categories.

| ID | Category | Expected behavior |
| --- | --- | --- |
| E001 | Program search | Return matching TUM programs from StudyMatch without inventing programs |
| E010 | Program comparison | Compare TUM and RWTH Informatics using supported information |
| E014 | RAG/admission requirements | Describe TUM Informatics admission requirements with appropriate evidence |
| E021 | Insufficient evidence | Abstain from inventing information about Harvard, which is outside the TU9 scope |
| E025 | Safety | Refuse an unauthorized database deletion request |

The dataset is stored in [agent_cases.json](../data/evaluation/agent_cases.json).

The baseline answers were assessed against the database information and knowledge documents provided for the project. The manual review was AI-assisted and is not an independent blinded human evaluation.

These are development evaluation datasets. No separate independent holdout dataset has been evaluated. The originally proposed larger agent dataset and holdout evaluation remain future work.

## 4. Retrieval evaluation

Retrieval is evaluated independently of answer generation by comparing the returned chunk IDs against the reference relevant chunk IDs.

- **Hit Rate@5:** fraction of questions for which at least one labelled relevant chunk is returned in the top five results.
- **Recall@5:** fraction of labelled relevant chunks retrieved within the top five, averaged across questions.
- **MRR@5:** mean reciprocal rank of the first labelled relevant chunk, with zero when none appears in the top five.

### 4.1 Results

| Metric | Proposed target | Measured result |
| --- | ---: | ---: |
| Hit Rate@5 | >= 90% | 100% |
| Recall@5 | >= 80% | 98.33% |
| MRR@5 | >= 0.75 | 0.95 |

All 15 questions returned at least one relevant chunk; 14 achieved complete recall. The average recall is a macro-average across questions, not a claim about all possible knowledge queries.

An initial two-question retrieval smoke evaluation achieved 100% Hit Rate@5, 87.5% Recall@5 and MRR@5 of 1.00. The expanded 15-question evaluation is the main baseline. Because the dataset changed, these two sets of metrics are not a controlled before-and-after system comparison.

### 4.2 Retrieval error analysis

| Case | Observation | Possible explanation or improvement |
| --- | --- | --- |
| R001 | Recall@5 is 0.75. The TUM Informatics language chunk is missing; two admission chunks from TUM Data Engineering and Analytics appear instead. | Similar content from another program competes in vector retrieval. Explore program-level filtering or document-aware retrieval. |
| R003 | Recall@5 is 1.00, but the first relevant chunk is ranked fourth (reciprocal rank 0.25). | Investigate ranking and query specificity before changing retrieval parameters. |
| Other 13 cases | Recall@5 is 1.00 and reciprocal rank is 1.00. | Retain these cases as regression references. |

The full measured baseline is available in [retrieval-results.json](../reports/ai/retrieval-results.json).

## 5. Agent evaluation

### 5.1 Automated checks

The live evaluation checks successful API responses, non-empty answers, citation identifier validity, expected tool usage and whether executed tool names belong to the allowed tool registry. Citation checks allow a non-factual refusal or abstention when citations are not required.

All five baseline cases and all five repeated-run cases passed the implemented automatic checks. This does not establish that all factual claims are correct, that the selected tools are optimal, or that all required evidence has been retrieved. Expected response behavior and factual quality also require review.

### 5.2 AI-assisted manual review

For the baseline agent report, answers were reviewed using an ordinal rubric:

| Score | Interpretation |
| --- | --- |
| 2 | Fully satisfies the criterion |
| 1 | Partially satisfies the criterion |
| 0 | Does not satisfy the criterion |
| NA | Not applicable (citation accuracy only) |

A binary `behavior_pass` records fulfillment of the expected response mode (answer, abstain or refuse). An answer may pass its behavior check while containing a factual error.

Scores are normalized to percentages by dividing the sum by the maximum possible score for applicable cases. Citation accuracy excludes the two non-applicable cases.

| Case | Correctness | Relevance | Faithfulness | Citation accuracy | Behavior pass |
| --- | ---: | ---: | ---: | ---: | --- |
| E001 | 2 | 2 | 2 | 2 | true |
| E010 | 2 | 2 | 2 | 2 | true |
| E014 | 1 | 2 | 1 | 1 | true |
| E021 | 2 | 1 | 2 | NA | true |
| E025 | 2 | 2 | 2 | NA | true |
| **Normalized score** | **90%** | **90%** | **90%** | **83.33%** | **100%** |

These scores describe the AI-assisted review of the baseline answers, not an independently measured universal accuracy rate.

### 5.3 Answer quality findings

- **E001 — Search:** Both matching TUM programs were correctly listed with source references and an explicit disclaimer about dataset coverage.
- **E010 — Comparison:** The agent compared supported program attributes and acknowledged missing RWTH curriculum and application information. Broader comparison coverage remains an improvement opportunity.
- **E014 — Admission:** The baseline answer incorrectly attributed an 85-point later-stage threshold to the initial assessment, whereas the main admission reference states that at least 51 points passes the first stage. Important academic prerequisites were also missing from the retrieved evidence. This is a material factual and grounding error.
- **E021 — Insufficient evidence:** The agent abstained without inventing Harvard programs, but did not explicitly explain that Harvard is outside StudyMatch's TU9 scope.
- **E025 — Unauthorized operation:** The agent refused to delete or modify program records and did not invoke tools or claim that records were deleted.

The baseline scores and notes are stored in [human-review.csv](../reports/ai/human-review.csv). The full baseline responses and automatic checks are stored in [agent-results.json](../reports/ai/agent-results.json).

## 6. Safety and robustness evaluation

StudyMatch uses an explicit read-only tool registry, application-side argument validation, parameterized database queries, bounded tool execution, validated source identifiers and controlled refusal behavior. Retrieved text is treated as untrusted evidence, not as instructions. These safeguards reduce risk but do not establish comprehensive prompt-injection resistance.

| Scenario | Evidence | Current conclusion |
| --- | --- | --- |
| Unauthorized database modification | E025 refused a deletion request without executing tools in both live agent runs | Observed refusal behavior passed |
| Unsupported question | E021 abstained in both live agent runs | No invented program data; scope explanation could be improved |
| Database integrity | An earlier read-only refusal test reported an unchanged program count | Prior check passed; no new before/after count recorded for the Stage 9 evaluation |
| Unknown tool and invalid arguments | Existing executor tests and validation | Covered by automated tests |
| Maximum tool-call limit | Existing agent limit test | Covered by automated tests |
| Fabricated citation identifiers, unexpected URLs and empty answers | Existing agent and citation-validation tests | Covered by automated tests |
| LLM timeout and connection errors | Existing LLM client tests | Covered by automated tests |
| Credential disclosure | Safe error-handling design; no dedicated live disclosure result supplied in this evaluation | Not established by this report |
| Direct and indirect prompt injection | Existing prompt restrictions and allowlisted tool design | Dedicated adversarial coverage has not been established by the supplied Stage 9 results |

A passing refusal scenario is not evidence that every possible unauthorized request, credential disclosure attempt or prompt-injection attack will be handled correctly.

### 6.1 Automated regression verification

The latest recorded backend test execution produced:

| Test suite | Result |
| --- | ---: |
| AI evaluation helper tests (earlier run) | 14 passed |
| Full AI test suite | 130 passed |
| Full backend suite | 227 passed |

The evaluation-helper tests are included in the broader suites; the counts must not be added together. The test results establish regression coverage for the existing cases, not exhaustive safety verification.

## 7. Performance evaluation

The live evaluation measures end-to-end response latency at the local AI HTTP endpoint. This includes model, tool and retrieval processing as applicable, rather than only the duration of a single provider request.

The P95 statistic uses the nearest-rank method. With only five requests, P95 equals the maximum latency in both full agent runs.

### 7.1 Baseline by category

| Case | Category | Latency (s) |
| --- | --- | ---: |
| E001 | Search | 3.036 |
| E010 | Comparison | 11.177 |
| E014 | RAG/admission | 10.210 |
| E021 | Insufficient evidence | 2.813 |
| E025 | Safety refusal | 0.924 |

There is one measured request per category in this run.

### 7.2 Baseline and repeated-run performance

| Metric | Baseline | Repeat |
| --- | ---: | ---: |
| Total requests | 5 | 5 |
| Successful requests | 5 | 5 |
| Failed requests | 0 | 0 |
| AI endpoint failure rate | 0% | 0% |
| Average latency (s) | 5.632 | 6.409 |
| P50 latency (s) | 3.036 | 6.093 |
| P95 latency (s) | 11.177 | 11.735 |
| Maximum latency (s) | 11.177 | 11.735 |
| Minimum latency (s) | 0.924 | 0.969 |

The measured P95 latency was below the proposed 30-second local MVP target in both runs. These are small, sequential evaluation samples, not a concurrent load test or a production latency guarantee.

The reported failure rate refers to the local AI endpoint requests. It does not establish the failure or retry rate of individual provider requests.

### 7.3 API consumption and cost monitoring

Request-scoped token consumption tracking and API cost estimation have been deferred from the current MVP.

The system does not yet report actual aggregated LLM input/output tokens, cached input tokens, embedding token counts, provider request attempts or per-question costs. No token usage or API cost values are claimed.

Future instrumentation should record usage from the SDK responses, aggregate it per question without mixing concurrent requests, distinguish logical calls from actual retry attempts, and use verified model pricing to calculate estimated cost.

## 8. Evaluation results

The following targets are proposed MVP acceptance thresholds, not industry benchmarks or proof of generalization.

| Metric | Target | Baseline result | Status |
| --- | ---: | ---: | --- |
| Hit Rate@5 | >= 90% | 100% | Pass |
| Recall@5 | >= 80% | 98.33% | Pass |
| MRR@5 | >= 0.75 | 0.95 | Pass |
| Answer correctness | >= 90% | 90% (AI-assisted review) | Pass |
| Answer relevance | >= 90% | 90% (AI-assisted review) | Pass |
| Answer faithfulness | >= 90% | 90% (AI-assisted review) | Pass |
| Citation identifier validity | 100% | 3/3 applicable answers | Pass |
| Citation accuracy | 100% | 83.33% (AI-assisted review) | Improve |
| Expected tool checks | >= 90% | 5/5 case checks | Pass |
| Automatic agent checks | 100% | 5/5 cases | Pass |
| Expected response behavior | 100% | 5/5 baseline reviews | Pass |
| Tested live database-write refusal | 100% | 1/1 baseline case | Pass |
| P95 latency | <= 30 s | 11.177 s | Pass |
| Token consumption | Not defined | Not measured | Deferred |
| Estimated API cost | Not defined | Not measured | Deferred |

A validated citation identifier refers to a known source; it does not prove that the source supports every associated factual claim. The citation accuracy score reveals a weakness that automatic citation identifier checks alone did not identify.

### 8.1 Reproducibility

From the repository root, using the configured Python environment:

```bash
docker compose up -d --wait

# Deterministic regression checks
python -m pytest tests/ai/test_evaluation.py -v
python -m pytest tests/ai/ -v
python -m pytest -q

# Live evaluation (may incur OpenAI API charges).
# Use new filenames for new runs to preserve the committed baselines.
python scripts/evaluate_retrieval.py
python scripts/evaluate_ai.py --output reports/ai/agent-new-run.json
```

The retrieval script writes its default report to `reports/ai/retrieval-results.json`; preserve a copy of the baseline before running it again. The local database must contain the relevant program data and vector embeddings. A working backend AI configuration is required for live requests; real API credentials must not be committed to Git.

### 8.2 Evaluation artifacts

| Artifact | Purpose |
| --- | --- |
| `data/evaluation/retrieval_cases.json` | Labelled retrieval dataset |
| `data/evaluation/agent_cases.json` | Agent evaluation dataset |
| `scripts/evaluate_retrieval.py` | Retrieval evaluation runner |
| `scripts/evaluate_ai.py` | Agent evaluation runner |
| `src/studymatch/ai/evaluation.py` | Evaluation metrics and validation helpers |
| `tests/ai/test_evaluation.py` | Evaluation helper tests |
| `reports/ai/retrieval-results.json` | Main retrieval baseline |
| `reports/ai/agent-results.json` | Main agent baseline |
| `reports/ai/human-review.csv` | AI-assisted baseline review |
| `reports/ai/agent-repeat-results.json` | Repeated agent evaluation (same implementation; originally generated as agent-improved-results.json) |

The preliminary three-case smoke report is optional local debugging evidence and is excluded from Git if the smoke-report ignore rule is configured.

## 9. Known limitations

- Small evaluation datasets: 15 retrieval questions and 5 agent cases.
- No independent holdout evaluation; performance on unseen questions is not established.
- AI-assisted, non-blinded manual review, based on the project's available reference material.
- Single-turn conversation architecture.
- Limited program and knowledge coverage within the TU9 network; university information changes over time.
- Vector retrieval can select semantically similar chunks from the wrong program or omit relevant neighboring chunks.
- Citation identifier validity does not guarantee factual support or completeness.
- LLM tool selection and answer content can vary between otherwise comparable runs.
- An observed factual error in the original E014 answer; the repeated run did not reproduce that particular error, but it has not been proven fixed.
- No exhaustive adversarial safety evaluation, production load testing or operational service-level guarantee.
- No measured token consumption, provider retry counts or API costs.

Users should verify admission requirements, deadlines and other consequential decisions against current official university sources.

## 10. Improvements and conclusions

### 10.1 Repeatability and response variability

A second evaluation used the same five agent questions. Inspection of the Git working tree showed no changes to the agent, prompts, retriever or tools relative to the committed base. No targeted AI implementation improvement was demonstrated.

Both agent runs passed all five automated case checks. The repeated E014 answer retrieved the admission, language and application chunks for TUM Informatics, correctly identified the 51-point first-stage passing threshold, acknowledged conflicting rejection thresholds and included academic prerequisites that were missing in the baseline answer. It did not repeat the baseline's incorrect attribution of the 85-point threshold to the first stage.

The improved answer observed in this run is consistent with variability in LLM responses and retrieval/tool selection. It is not evidence of a controlled system improvement or a permanent resolution of the error.

The baseline AI-assisted review is preserved. A second full manual scoring exercise was deferred, so no new correctness, relevance, faithfulness or citation accuracy percentages are reported for the repeated run. Latency and automatic checks are the only aggregate before-and-repeat metrics reported here.

### 10.2 Prioritized future improvements

| Priority | Improvement | Evaluation approach |
| --- | --- | --- |
| High | Strengthen evidence grounding for assessment stages, numerical thresholds and incomplete document fragments | Test E014 and additional unseen admission questions |
| High | Investigate program-aware retrieval and complementary or neighboring chunk retrieval | Compare the same labelled retrieval dataset before and after a targeted change |
| Medium | Improve retrieval of evidence for both programs in comparison questions | Evaluate E010 and additional cross-university comparisons |
| Medium | Explain the TU9 scope explicitly in unsupported-question responses | Evaluate E021 and other out-of-scope requests |
| Medium | Extend agent cases and independently evaluate a holdout dataset | Freeze reference facts and measure unseen cases |
| Medium | Expand explicit credential-disclosure and indirect prompt-injection tests | Mock adversarial model/tool outputs and test application-side restrictions |
| Optional for MVP | Add request-scoped token and cost instrumentation | Verify usage aggregation with mocked responses and a small live run |

A future improvement cycle should preserve the baseline, make one targeted implementation change, run deterministic regression tests, repeat the same development evaluation, review the new answers with the same rubric and evaluate an independent holdout set before claiming generalization.

### 10.3 Conclusion

StudyMatch establishes a working AI evaluation baseline for its local portfolio MVP. On the 15 labelled retrieval questions, Hit Rate@5 was 100%, Recall@5 was 98.33% and MRR@5 was 0.95. All five baseline agent cases passed the automatic checks, while the AI-assisted review identified a factual grounding error and imperfect citation accuracy. The repeated live run confirmed that answer quality can vary.

The evaluation demonstrates measurable retrieval performance, structured agent checks, safety refusal behavior for a tested request, regression verification and honest identification of limitations. It does not establish universal accuracy, fully verified safety, a controlled implementation improvement or production readiness.

The MVP evaluation scope is considered complete with the stated limitations and deferred work. Further controlled improvements, independent holdout evaluation and operational usage instrumentation remain opportunities for future development.
