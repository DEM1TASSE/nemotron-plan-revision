# Take-home submission · Dependency-aware plan revision

Start with [the two-page writeup](take-home-writeup.pdf) or [its Markdown source](take-home-writeup.md). The [companion analysis](plan-revision-results.md) contains the per-task failure audit and exploratory Static results.

| Item | Location |
|---|---|
| Twenty curated tasks with catalogs, tool definitions and reference traces | `tasks/*.json` |
| Simulator, sampler and replay scorer | `bench.py`, `sample.py`, `score.py` |
| Autonomous Static and model-prefix paired raw traces and scores | `runs/` |
| Clean Oracle prefixes, paired raw traces and scores | `oracle_prefixes/` |
| Two illustrative training records | `training_examples.jsonl` |

## Reproduce the reported results offline

Use Python 3.10+ from the submission directory. The harness uses the Python standard library. These commands replay the bundled records without model inference.

```sh
python3 test.py
python3 verify_findings.py
```

The autonomous group should reproduce Static 10/20 and paired Local 10/10 versus Revision 7/10. The clean Oracle group should reproduce Local 10/10 versus Revision 4/10. Compare `runs/paired_scores.csv` and `oracle_prefixes/paired_scores.csv` for per-task results. Oracle `Static.json` files are synthetic replay fixtures. Fresh is present as a reference condition in the task files.

## Sample again with OpenRouter

Use a separate extracted copy so the bundled records stay available. Set `OPENROUTER_API_KEY` in your environment. For a new autonomous run, move that copy's `runs/` directory aside and run:

```sh
mv runs recorded-runs
python3 sample.py --run --phase core
python3 score.py
```

The sampler runs Static and then forks the qualifying prefixes. Qualification can vary across fresh samples. For the original clean-Oracle cohort, leave its bundled manifest and `Prefix.json` files in place, move the existing `Local.json` and `Revision.json` responses out of `oracle_prefixes/<task>/` in the separate copy, then run `python3 oracle_prefixes/run_pairs.py --run`. Both samplers use the same local request ledger in `runs/requests/`.
