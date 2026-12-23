# Evaluation harness

`bench.py` defines the task generator and simulator. `sample.py` samples Static and eligible model-prefix pairs. `score.py` replays model traces. `oracle_prefixes/run_pairs.py` reruns or replays the clean Oracle pairs. Task files, scored results, and raw traces are bundled with the harness.

## Offline tests and replay

From this directory with Python 3.10+:

```sh
python3 test.py
python3 verify_findings.py
```

The autonomous group should yield Static 10/20 and paired Local 10/10 versus Revision 7/10. The clean Oracle group should yield Local 10/10 versus Revision 4/10. Oracle `Static.json` files are synthetic replay fixtures. Fresh is a reference condition in the task files.

## New inference

From the repository root, `python3 rerun_benchmark.py --out new-rollouts` runs both cohorts and scores them. The commands below are lower-level entry points for running individual phases.

Use a separate copy of this directory so the bundled responses remain available. Set `OPENROUTER_API_KEY` in the environment. For a new autonomous sample:

```sh
mv runs recorded-runs
python3 sample.py --run --phase core
python3 score.py
```

To resample the original clean Oracle cohort, keep its manifest and `Prefix.json` files. Move the existing `Local.json` and `Revision.json` responses aside in each `oracle_prefixes/<task>/`, then run `python3 oracle_prefixes/run_pairs.py --run`. Both samplers share the local request ledger under `runs/requests/`.
