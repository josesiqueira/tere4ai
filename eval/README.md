# eval/ : MILESTONE4 Evaluation Harness

Evaluation assets for MILESTONE4 (docs/architecture.md Sections 12
and 14, DEC-11). Code lives in `src/tere4ai/eval/` (harness.py,
strategies.py, metrics.py); this directory holds the config of record, the
gold data, and the results artifacts.

Formatting rule: never use em dashes, and never use en dashes as a
sentence break.

## Contents

- `config_evaluated.yaml`: the model configuration of record (DEC-07). A
  live eval run refuses to start unless the loaded model config matches
  this file exactly on generator and judge model.
- `gold/gold_seed.json`: 10 hand-authored seed items on the high-risk core
  (6 classification including the Article 6(3) candidate and the
  unknown-flags edge case, 2 retrieval, 2 QA). Every `gold_citations` id
  was verified to exist in `data/graph_dumps/layer1.json` before the file
  was written. Each item's `gold` is one annotator's label until two
  annotators have labelled it under the protocol (`labels` is empty).
  As of 2026-11-26 (B184, DEC-32): the facts of the classification items
  were rewritten in the facts of DEC-32 (the file's description lists each
  change). The model conditions print an item's facts in the prompt as
  "Known facts" (`_item_question` in `src/tere4ai/eval/strategies.py`), so a
  run after this date is not comparable item for item with the runs
  recorded before it.
- `gold/ANNOTATION_PROTOCOL.md`: how the seed grows to the 60 to 80 item
  gold set, the two independent labels on every case and the adjudication
  of their disagreements (agreement statistic before adjudication), and
  how judge FA/FR gold labels are assigned. A label comes from the Act,
  never from the classifier the ablation scores.
- `gold/benchmark_sample.json`: a frozen 47-item sample of the REF-15
  benchmark (see below), with full provenance.
- `results/`: results artifacts written by the harness. Names are
  deterministic (graph build id plus a digest of the strategy set), never
  timestamped, so a re-run of the same configuration overwrites the same
  file.

## REF-15 benchmark: FOUND and verified (2026-07-08)

The dataset behind "AI Act Evaluation Benchmark: An Open, Transparent, and
Reproducible Evaluation Dataset for NLP and RAG Systems" (arXiv:2603.09435,
Davvetas, Papademas, Ziouvelou, Karkaletsis) exists and is public:

- Repository: https://github.com/davidath/ai-act-evaluation-benchmark
- Files: `scenarios.json` (339 scenario items) and `qa_pairs.json`
  (137 QA items). Dataset license: CC BY 4.0 (scripts: Apache 2.0).
- Scenario item format: `role`, `intended_use`, `system_type`,
  `input_data`, `domain`, `related_articles` (article numbers),
  `obligations` (free-text list), `risk_level` (prohibited 70, high-risk
  86, limited 84, minimal 99).
- QA item format: `question`, `answer`, `relevant_article` (one number).

`gold/benchmark_sample.json` freezes a deterministic sample (first 8
scenarios per risk level in file order plus the first 15 QA pairs, 47
items) verbatim, with the source file sha256 checksums and retrieval date
in its `provenance` block. `harness.load_benchmark_items` parses this real
format. The references.md [VERIFY] tag on REF-15 can be considered
resolved for existence and format; the exact published metrics still need
checking against the paper before citation.

### Coverage against the high-risk core (measured over the full files)

Measured on the full 339 scenarios (`related_articles`) and 137 QA pairs,
not the sample:

- Well covered: Articles 5 (137 scenario refs), 6 (222), 9 to 15 (each 26
  to 149), 16 to 22, 26, 27 (109), 50 (242), 72 (70), 73 (72). QA pairs
  additionally touch Articles 3, 8 to 31 and others at 1 to 7 items each.
- Gaps relevant to us: Article 7 (Annex III amendment power) has ZERO
  references in either file; Articles 23 to 25 are nearly absent from
  scenarios. Citations are at ARTICLE granularity only: the benchmark
  never cites paragraphs, points, or annex items, so it cannot measure
  our sub-article citation precision; the hand-built gold set does that.
- Scenario descriptions are free text. Mapping them into our structured
  `system_features` schema is annotation work; the loader therefore keeps
  them as `system_text` with `system_features: null`, and the graph
  strategies honestly return `undetermined` for such items until the mapping
  is annotated. Do not let any code guess that mapping.

## The ablation ladder (Section 12)

Six conditions, uniform interface, in `src/tere4ai/eval/strategies.py`:

1. `plain_llm`: generator only; the prompt holds the question only.
2. `vector_rag`: naive in-process TF-IDF retrieval over Layer 1 node texts
   (paragraphs, points, annex items, recitals), top-k passages as context.
   This is deliberately the weak baseline. Practitioner write-ups report
   around 38 percent for vector-only RAG, but that figure is non-citable
   (the source was dropped from the register in the 2026-07 consolidation):
   we never quote it as evidence and run our own baseline instead.
3. `graph_no_judge`: deterministic classification plus norm context with
   the build judge IGNORED (accepted, rejected, and needs_human_review
   norms are all offered).
4. `graph_build_judge`: as 3, but only judge-accepted norms are offered.
5. `graph_full`: as 4, plus the runtime grounding judge gating every
   generated answer (unverifiable citations withheld, verdict attached,
   non-accepted answers degraded to requires_human_review).
6. `graph_runtime_judge`: as 3 (every extracted norm offered, the build
   judge ignored), plus the runtime grounding judge of 5: the runtime judge
   without the build judge (B126). It takes the `@vN` prompt-version suffix
   `graph_full` takes. Whether a condition calls the runtime judge is
   answered by `strategies.uses_runtime_judge`, never by its name.

Metrics (`src/tere4ai/eval/metrics.py`): risk classification accuracy,
citation completeness, hallucinated citation rate, judge false-accept and
false-reject rates, P/R/F1 helpers.

`scripts/run_ablations.py` reports every measure for each answer key apart,
under `by_answer_key` in each strategy's summary (B126): `hand_made` (the
hand-made legal test set, items `gold:`) and `benchmark` (the published
benchmark, items `bench:`, agreement with its own labels only). Each block
holds classification (correct, total, accuracy, abstained), citation
completeness by exact node id, the hallucinated citation rate over that
key's answers with the citations emitted, and for the benchmark the
article-level citation completeness. A case the protocol marks contested
(`contested: true`) is in no measure of this summary (errors still counts
its failed call): it is listed under `contested` with each answer, unscored,
and `items_contested` counts it (B149). The pooled keys
(`risk_accuracy_overall`, `citation_completeness`,
`hallucinated_citation_rate`, `citations_emitted_total` and the per-set
blocks) are kept for the readers of the July summaries.

## The declared analysis (spec G D-G84, B150)

E6's analysis is declared before the main run in `eval/e6_declaration.json`, and every run record carries its digest. The pilot run comes first, on a random sample of the development set (the REF-15 items outside the frozen sample) with the frozen sample's composition, 8 scenarios per risk level and 15 question pairs, drawn by the declaration's seed, 20261011 (B150 Q10):

    .venv/bin/python scripts/build_full_benchmark_payload.py --development-set
    .venv/bin/python scripts/elicit_benchmark_features.py --benchmark data/snapshots/benchmark/development_payload.json --out eval/gold/development_features.json
    TERE4AI_LIVE_TESTS=1 .venv/bin/python scripts/run_ablations.py --development-set            # the first run
    TERE4AI_LIVE_TESTS=1 .venv/bin/python scripts/run_ablations.py --development-set --repeat-of <first run>   # four times
    .venv/bin/python scripts/analyse_ablations.py --group <first run> --pilot

The facts of the full benchmark's 339 scenarios elicited with prompt v10 on the served build (2026-11-28, 339 calls, 0 failed) are `eval/gold/benchmark_features_full_v10.json`; a run over the full benchmark names them with `--benchmark data/snapshots/benchmark/full_payload.json --features eval/gold/benchmark_features_full_v10.json`. `eval/gold/benchmark_features.json` and `benchmark_features_full.json` stay records of tag v2.0.0-beta.1 (ruling P21, B184 ruling R16) and are refused by the run.

As of 2026-12-01 (B187, DEC-34): the prompt of record is elicit_features v11, so `eval/gold/benchmark_features_full_v10.json` and `eval/gold/development_features.json`, both elicited with v10, are kept and are refused by a run that names them until the facts are elicited again with v11 (a paid run, asked of the owner separately). The sentence above that names the v10 facts for a run over the full benchmark is of its day.

As of 2026-12-01 (B191, DEC-35): the prompt of record is elicit_features v12, frozen after it except for a defect against the table of facts, so facts elicited with v11 or earlier are refused by a run that names them until the facts are elicited again with v12 (a paid run, asked of the owner separately); the sentence above that names v11 is of its day. The examples of the Commission's guidelines on prohibited AI practices and of the Commission's guidelines on Article 50 are in `eval/gold/guideline_examples.json`, one record per example and fact; no script reads them yet.

As of 2026-12-02 (B193): `scripts/elicit_benchmark_features.py --elicitor-model claude-fable-5-2` elicits the same scenarios with the same prompt through claude-fable-5-2 (its declared row: effort high, temperature N/A, JSON mode N/A), a comparison set beside the facts the generator of record elicits, never the facts of record; how the two sets are compared is the owner's decision and is not decided. Without `--out` it writes `eval/gold/benchmark_features_<benchmark>_<prompt version>_<model>.json`, the benchmark part being the `--benchmark` file's stem without `_payload` (`full` for the full payload); an `--out` whose name does not hold the model id, and an output that exists with no checkpoint beside it, are refused before any call, so it never writes over another run's facts. Every entry and the output name the model that elicited, and a refusal or a reply cut by max_tokens is recorded on its item (`stops_by_item`) with no facts. The system prompt is sent with the 5 minute prompt cache, priced at the row's `cache_write_5m` and `cache_read` in `config/model_prices.json`, so the run goes one call at a time: `--max-in-flight 1` is required. Before every request, retries included, the client refuses one whose worst case would bring the spend past `--max-usd`. The worst case is an upper bound, not an estimate: the output part is 32,000 tokens at the output price (1.28 USD for claude-fable-5-2), and the input part is the request's UTF-8 byte count (system prompt plus scenario) plus 2,000 tokens for the request's framing, at the cache write price, since no token is shorter than one byte. For prompt v12 rendered over the build of `data/graph_dumps` (81,457 bytes) and the full benchmark's longest scenario (404 bytes), that is 0.84 USD, so the reserve is about 2.12 USD per request, and `--dry-run` prints it for the build it is run on; an attempt that failed is counted, with its reported usage or, when none was reported, as its input at the cache write price. `--dry-run` prints the priced plan with the cache read and with no call reading it, for three reasoning shares, and makes no model call. The full benchmark's run is

    .venv/bin/python scripts/elicit_benchmark_features.py --benchmark data/snapshots/benchmark/full_payload.json --elicitor-model claude-fable-5-2 --max-in-flight 1 --max-usd <amount>

a paid run, started only on the owner's word with its amount.

It reports the count N. The main run is a first run and N minus 1 repetitions with `--repeat-of <first run>`, then `scripts/analyse_ablations.py --group <first run> --pilot-analysis <pilot analysis record>`. A repetition runs the classification cases of conditions 3 to 6 once (in the first run); the analysis refuses a group whose runs differ in build, items, models, prompt versions or declaration, and reports the benchmark's three contrasts with no test, the four measures over the repetitions as the mean with the standard deviation beside it (a run that emitted no citation left out of the hallucinated citation rate and counted, B161 Q2), and each runtime judge interval with the resamples it left out (B150 Q8, Q9, Q11).

The hand-made test set's agreement (`scripts/draft_gold_candidates.py agreement`) gives Cohen's kappa for each kind and a 95% bootstrap interval beside every figure (B149 Q3, Q4); a kappa resample that gives no kappa is left out and counted, the interval labelled conditional at 1 to 25 of 1000 left out and not given above 25 (B161 Q1, Jose: "Same rule as E6").

## Running offline (default, no model calls)

Offline is the default everywhere; no code path calls a model unless both
gates below are set. The CLI smoke run uses a clearly labelled offline
stub client whose output can never be mistaken for a model answer:

    .venv/bin/python -m tere4ai.eval.harness --strategies plain_llm,graph_build_judge

Unit tests inject `FakeClient` (scripted) and never touch a network:

    .venv/bin/python -m pytest tests/unit/test_eval_metrics.py tests/unit/test_eval_harness.py -q

## Running live (costs money)

A live run requires ALL of:

1. the explicit `--live` flag (or `run_eval(..., live=True)`),
2. the environment gate `TERE4AI_LIVE_TESTS=1`,
3. a fully configured `.env` (TERE4AI_GENERATOR_MODEL, TERE4AI_JUDGE_MODEL,
   OPENAI_API_KEY, ANTHROPIC_API_KEY) and a row for each of the two models in
   `config/model_parameters.json` naming its documentation page and read day
   (spec F D-F29), and
4. the loaded config matching `eval/config_evaluated.yaml` exactly on
   generator and judge model (DEC-07 config guard; the run raises
   EvalConfigMismatch otherwise and writes nothing).

    TERE4AI_LIVE_TESTS=1 .venv/bin/python -m tere4ai.eval.harness --live

Cost note: one full ladder over the 10 seed items is roughly 10 items x 6
strategies = 60 generator calls plus 10 x 2 runtime-judge calls (graph_full
and graph_runtime_judge); over the benchmark sample add 47 x 6 generator
and 47 x 2 judge calls more. Budget accordingly and prefer strategy
subsets while iterating.

## Honesty rules for this directory

- Never fabricate benchmark results, metrics, or dataset items. The
  benchmark sample is verbatim from the source repository, checksummed.
- Results artifacts record the exact models used; offline artifacts are
  labelled `"mode": "offline"` and contain stub or fake text only.
- The EU-to-HLEG mappings consumed anywhere in evaluation are
  LLM-generated and not expert-validated; surface that caveat when
  reporting.

## Run 2 findings (2026-07-09)

Elicited features (DEC-13) plus requirements-citation wiring changed the
ladder: graph strategies went from blanket abstention (0/32) to 18/32
correct on free-text scenarios with abstentions down to 4, and checkable
citation completeness rose from 0.02 to 0.38 while plain_llm still emits
zero checkable citations. Of the 14 remaining mismatches, 7 are
minimal-vs-Article-50 taxonomy disagreements (arguably our classifier is
the more Act-faithful reading), 4 are honest abstentions, 3 are real
over-classifications traced to elicited flags (see
results/ELICITATION_ERRORS.md once generated). Full analysis:
results/RUN2_ANALYSIS.md. Treat single-run deltas of a few items as within
inference backend variance until the repeat-run study (task 60) bounds it.

## Full-benchmark run findings (2026-07-10/11, task 27)

The full REF-15 run (all 339 scenarios + 137 QA pairs + 10 gold seed,
prompt v2 elicitation, 0 errors over 2,926 model calls) confirms the run-2
pattern at 10x scale: plain_llm 207/339 with zero checkable citations vs
the graph ladder 144/339 with 0.45 article-level citation completeness and
a measured 0.000 hallucinated-citation rate over ~4,380 emitted citations.
The dominant graph loss is one cell: 88 gold-minimal items predicted
limited_risk (the Article 50 taxonomy disagreement from run 2, now
the priority annotation set). Measured spend exceeded the dry-run
estimate: judge 9.63 USD vs the 5.33 USD quote (band exceeded; chars/4
under-counts legal text). Full analysis: results/FULL_RUN_ANALYSIS.md;
generated matrices: ../docs/ablation_deepdive_full.md; artifacts:
results/ablation_full_checkpoint.jsonl and ablation_full_summary.json.

## Variance study findings (2026-07-11, task 60)

A full repeat of the ladder (same items, same frozen features, cost
approved) measured inference-backend-side nondeterminism at temperature 0: the
graph conditions flipped 0 of 345 risk labels (deterministic
classification empirically confirmed, citation Jaccard 0.95 to 0.97),
while plain_llm flipped 43 of 345 (12.5 percent, accuracy 0.617 to
0.652) and vector_rag 51 (14.8 percent). Treat single-run LLM-baseline
deltas of about a dozen items as noise. Generated report:
../docs/variance_study.md; artifacts: results/ablation_variance_*.
