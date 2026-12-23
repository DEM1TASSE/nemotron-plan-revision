# Code and probe dataset

| Path | Role |
|---|---|
| `tasks/` | 20 task files with tool schemas, catalogs and reference traces |
| `bench.py`, `graphs.json`, `inventory.py` | Task generation and simulator |
| `sample.py`, `oracle_prefixes/` | Sampling and clean Oracle prefixes |
| `score.py`, `verify_findings.py` | Offline scoring and verification |
| `training_examples.jsonl` | Two illustrative supervised training records |

From the repository root, use Python 3.10+:

```sh
python3 code/test.py
python3 verify_findings.py
```

The first command runs simulator and sampler tests with mock responses. The second replays the bundled experiments under `results/`.

`python3 rerun_benchmark.py --out new-rollouts` is the main entry point for new inference. Set `OPENROUTER_API_KEY` first. The historical records stay in `results/`. New episodes, per-arm scores and summaries go into `new-rollouts/model_prefix/` and, if needed, `new-rollouts/clean_oracle/`. Both cohorts in a rerun share its local request cap of 450 HTTP attempts, including retries.
