# AI Release Eval

Compare two retrieval systems on identical labeled queries. A command-line report combines ranking changes, uncertainty, latency and individual regressions into a release recommendation.

## Reproduce the example

Python 3.9+ with no external dependencies.

```bash
python3 -m unittest -v
python3 evaluate.py sample.json -k 3 --budget 500 --tolerance 0.02
```

The example intentionally exits with code 2. Its ten synthetic queries show a +0.50 change in MRR@3, entirely from the spelling variants. The sample is too small to pass automatically. Generate the input with [Hybrid RAG Search](https://github.com/vikramarts23-design/hybrid-rag-search/blob/main/benchmark.py). The latency values are fixtures, not measured performance.

## Input contract

Supply a JSON array of paired observations. Each row needs a unique string id, nonempty relevant ID list, ranked baseline and candidate ID lists, and nonnegative candidate_ms. An optional group identifies a reporting slice. Empty predictions are allowed and score zero.

## Decision logic

For each query, subtract baseline reciprocal rank from candidate reciprocal rank at cutoff K. Resample these paired deltas 2,000 times with seed 42. Report a percentile interval, per-group means, losing query IDs and nearest-rank p95 latency.

| Exit | Decision | Rule in priority order |
| --- | --- | --- |
| 1 | Hold | Latency exceeds budget or the entire interval is below the tolerated quality floor |
| 2 | Review | Fewer than 30 rows or the lower bound crosses below the floor |
| 0 | Pass | Remaining cases |

The default floor is −0.02 MRR. These are example policy choices. The bootstrap assumes independent queries. Repeated intents can understate uncertainty, and the sample contains related pairs. Group results are descriptive only. This checks retrieval quality, not generated answer accuracy.

Independent portfolio project developed with AI assistance.
