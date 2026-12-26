# S6 tie check

Diagnostics: 12,000 metric calls from `rerun_20261214_tiecheck`.
Differing S6 values: 43; matched to a diagnostic row: 43; frozen value equal to the rerun value: 43.
Archived value inside the range allowed by tied predictions or targets: **43 of 43**.

## Ties at the top-k cut-off, by model

| Model | Metric calls | Tie-sensitive | Share |
|---|---:|---:|---:|
| dummy | 2,800 | 2,800 | 100.0% |
| extratrees | 2,800 | 558 | 19.9% |
| hgb | 2,000 | 1,515 | 75.8% |
| randomforest | 1,600 | 465 | 29.1% |
| ridge | 2,800 | 545 | 19.5% |

Per-value details: `s6_differences_vs_tie_range.csv`. A value is tie-sensitive when some order of the tied
predictions or targets at the cut-off gives a different metric (exact bounds for top-k recovery when the target
has no tie at its cut-off; otherwise the range over 200 random tie orders, which is a lower bound on the full range).
