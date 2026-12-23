# Results

| Cohort | Recorded episodes and scores |
|---|---|
| [Model prefixes](model_prefix/) | All 20 autonomous Static runs and both arms for the 10 qualifying tasks. See [paired scores](model_prefix/paired_scores.csv) and the [summary](model_prefix/summary.json). |
| [Clean Oracle prefixes](clean_oracle/) | Both arms for the other 10 tasks. See [paired scores](clean_oracle/paired_scores.csv) and the [summary](clean_oracle/paired_summary.json). |

Task subdirectories contain the raw histories. Oracle `Static.json` files are synthetic replay fixtures. The [failure analysis](analysis.md) covers downstream-update counts, representative traces and the supplementary Static observations.

The [exploratory pilot](pilot/README.md) contains the earlier Garden/Brook example and is separate from the reported results.

Run `python3 verify_findings.py` from the repository root to replay these records offline.

[Trace analysis](trace-analysis.md) distinguishes automated counts from manual coding of the saved reasoning. Run `python3 trace_analysis.py` from the repository root to recompute the automated counts.
