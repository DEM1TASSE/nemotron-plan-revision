# Nemotron plan revision benchmark

When an offer becomes unavailable, does Nemotron still submit a compatible plan if it must revise downstream choices?

[Two-page writeup](take-home-writeup.pdf) · [Failure analysis](plan-revision-results.md)

| Correct prefix | Local | Revision |
|---|---:|---:|
| Model-generated | 10/10 | 7/10 |
| Clean Oracle | 10/10 | 4/10 |

The 20 tasks cross five dependency graph structures with four domains. Each task compares local replacement with a replacement that requires downstream edits.

## Replay the reported results

Run from the repository root with Python 3.10+. The command replays the bundled trajectories offline.

```sh
python3 verify_findings.py
```

[Tasks](benchmark/tasks/) · [Model-prefix scores](benchmark/runs/paired_scores.csv) · [Oracle-prefix scores](benchmark/oracle_prefixes/paired_scores.csv) · [Training examples](benchmark/training_examples.jsonl) · [Harness and sampling guide](benchmark/README.md)

## Generate and score new rollouts

Set `OPENROUTER_API_KEY` in your environment. Run all 20 tasks into a new directory:

```sh
python3 rerun_benchmark.py --out new-rollouts
```

For a smaller end-to-end check, add `--tasks C1`. The command samples Static, runs both paired arms from eligible model prefixes, and generates clean Oracle prefixes for the remaining tasks before sampling their paired arms. It writes raw logs, scores and summaries under `new-rollouts/model_prefix/` and `new-rollouts/clean_oracle/` (when needed). The same command resumes an interrupted run. The default ceiling is 450 HTTP attempts per rerun directory, including retries.

Offline replay verifies the exact published counts. Resampling verifies the protocol and scorer with new model responses. Success counts and the eligible prefix split can vary across API runs, including at temperature 0. The saved logs include the model identifier and provider returned for each model call.
