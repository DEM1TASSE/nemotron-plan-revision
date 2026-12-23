# Results

[Analysis](analysis.md) · [Task and trajectory index](analysis.md#task-and-trajectory-index) · [Failure transcripts](analysis.md#revision-failure-audit) · [Writeup](../writeup/take-home-writeup.md)

| Cohort | Recorded episodes and scores |
|---|---|
| [Model prefixes](model_prefix/) | All 20 autonomous Static runs and both arms for the 10 qualifying tasks. See [paired scores](model_prefix/paired_scores.csv) and the [summary](model_prefix/summary.json). |
| [Clean Oracle prefixes](clean_oracle/) | Both arms for the other 10 tasks. See [paired scores](clean_oracle/paired_scores.csv) and the [summary](clean_oracle/paired_summary.json). |

The [index](analysis.md#task-and-trajectory-index) links to each task definition, the model’s Static run, the shared prefix and both branches. Oracle `Static.json` files are synthetic replay fixtures. The [travel pilot](pilot/README.md) is separate from the 60 scored runs.

The published summary records 232 HTTP reservations. The trajectories contain 231 saved model responses. Per-request timestamps are runtime bookkeeping and are omitted from this snapshot. New runs maintain their own request counters.

See [reproduction instructions](../README.md#reproduce) to replay or resample the benchmark.
