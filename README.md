# Nemotron plan revision benchmark

Given a correct draft, does Nemotron still submit a compatible plan when replacing an unavailable offer requires downstream edits?

| Deliverable | Contents |
|---|---|
| [Code](code/) | Evaluation harness, [20 probe tasks](code/tasks/), and training examples |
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
