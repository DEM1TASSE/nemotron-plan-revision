# Code and probe dataset

- [Tasks](../tasks/) contains the 20 probes, tool schemas, catalogs and reference traces.
- [Harness](harness/) has four modules: the environment, rollout sampler, scorer and Oracle generator. [catalog.json](harness/catalog.json) contains the task templates, prompt text, attribute display names and inventory inputs.
- [Training examples](training_examples.jsonl) contains two illustrative supervised training records.

Use Python 3.10+ from the repository root:

```sh
python3 code/tests/test.py
python3 verify_findings.py
```

The first command tests the simulator and sampler with mock responses. The second replays the bundled experiments under `results/`. To generate and score new rollouts, set `OPENROUTER_API_KEY` and run `python3 rerun_benchmark.py --out new-rollouts`.
