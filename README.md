# Nemotron plan revision benchmark

Given a correct draft, does Nemotron still submit a compatible plan when replacing an unavailable offer requires downstream edits?

| Deliverable | Contents |
|---|---|
| [Code](code/) | Evaluation harness and training examples |
| [Tasks](tasks/) | 20 probe tasks with catalogs, tool definitions and reference plans |
| [Results](results/) | [Failure analysis](results/analysis.md), score tables, raw traces and replay logs |
| [Writeup](writeup/take-home-writeup.pdf) | Two-page report covering the hypothesis, method, findings and improvement plan |

| Correct prefix | Local | Revision |
|---|---:|---:|
| Model-generated | 10/10 | 7/10 |
| Clean Oracle | 10/10 | 4/10 |

## Reproduce

Use Python 3.10+. Replay the saved traces and verify the published counts offline:

```sh
python3 verify_findings.py
```

To sample all 20 tasks again, set `OPENROUTER_API_KEY` and run:

```sh
python3 rerun_benchmark.py --out new-rollouts
```

Use `--tasks C1` for a one-task end-to-end check. Fresh sampling runs Static, then Local and Revision from qualifying model prefixes or clean Oracle prefixes. It scores the new rollouts into a separate directory and resumes from saved checkpoints if interrupted. Offline replay reproduces the published numbers exactly. Fresh inference can yield different outcomes and a different prefix split.

[Harness and sampling details](code/README.md) · [Model-prefix scores](results/model_prefix/paired_scores.csv) · [Oracle-prefix scores](results/clean_oracle/paired_scores.csv)

### Run one setting at a time

Use the same output directory to share the prefix. The task list can differ per command.

```sh
python3 rerun_benchmark.py --setting static --tasks C1 T4 --out trial
python3 rerun_benchmark.py --setting local --tasks C1 --out trial
python3 rerun_benchmark.py --setting revision --tasks T4 --out trial
```

Local and Revision reuse the task's valid Static prefix or generate a clean Oracle prefix when Static failed. To start either arm directly with a clean Oracle prefix, pass `--prefix oracle`. Read the individual run scores in `scores.csv` under the relevant output cohort. `paired_scores.csv` is populated after both arms finish.

### Score saved files or directories

```sh
python3 eval.py results/model_prefix/C1/Revision.json
python3 eval.py results --setting revision --tasks C1 T4
```

Each command returns JSON with counts and per-rollout scores. Local and Revision replay use the accompanying `Prefix.json` beside the rollout. With a single input file, use `--prefix PATH` if the prefix lives elsewhere. Recursive directory evaluation excludes synthetic Oracle Static fixtures from the counts.

[Trace analysis](results/trace-analysis.md) distinguishes automated counts from manual coding of the saved reasoning. Run `python3 trace_analysis.py` from the repository root to recompute the automated counts.
