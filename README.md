# Nemotron plan revision benchmark

When an offer becomes unavailable, does Nemotron still submit a compatible plan if it must revise downstream choices?

[Two-page writeup](take-home-writeup.pdf) · [Failure analysis](plan-revision-results.md)

| Correct prefix | Local | Revision |
|---|---:|---:|
| Model-generated | 10/10 | 7/10 |
| Clean Oracle | 10/10 | 4/10 |

The 20 tasks cross five dependency graph structures with four domains. Each task compares local replacement with a replacement that requires downstream edits.

## Verify the results

Run from the repository root with Python 3.10+. The command replays the bundled trajectories offline.

```sh
python3 verify_findings.py
```

[Tasks](benchmark/tasks/) · [Model-prefix scores](benchmark/runs/paired_scores.csv) · [Oracle-prefix scores](benchmark/oracle_prefixes/paired_scores.csv) · [Training examples](benchmark/training_examples.jsonl) · [Harness and sampling guide](benchmark/README.md)
