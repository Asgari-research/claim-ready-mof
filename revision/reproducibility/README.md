# Reconstructed-input reruns (November 2026)

The historical run (Python 3.11.15, Windows) read 509 input files from a local `data_raw/` folder
that is not distributed. These reruns rebuild that folder from public sources and rerun the frozen
pipeline unchanged on Linux, then compare every archived figure-source table in
`reproduce/figures/data/` with the rerun outputs.

Runs 1–3 are **reconstructed-input reruns**: five inputs differ from the historical copy. Run 4 adds
the historical CSD 6.01 sheets, so only the private inventory file differs (see "Remaining input gaps").

## How to repeat

```bash
python tools/fetch_historical_inputs.py --work ~/mof_fetch --data-root ~/crmof_data
python src/chemistry_ready_mof_analysis_pipeline_v2_2_claim_ready_sciml_visual_final.py \
    --data-root ~/crmof_data --out-dir ~/crmof_runs/rerun \
    --save-mode balanced --ram-mode light --comprehensive-level thorough \
    --n-jobs 1 --random-seed 42 --force
python tools/compare_reproducibility.py --rerun ~/crmof_runs/rerun --build-publication-assets
```

The data root must not contain the words checked by the historical path rules
(`ion`, `ncr`, `salt`, `charged`, `asr`, `fsr`, `check`, `valid`, ...); see "Install-folder
effect" below. `--build-publication-assets` runs `src/make_publication_assets_v2_3.py` on a
copy of the run's `tables/` and `source_data/`, which writes the main-figure panel tables.

## Runs

| Run | Inputs matched (of 509) | Data root contains `ion` | Pipeline time |
|---|---|---|---|
| 1 | 503 (no `clean_data.csv`) | yes | 24 h 34 min |
| 2 | 504 | yes | about 24 h |
| 3 | 504 | no | 16 h 36 min |
| 4 | 508 (CSD 6.01 sheets from the authors) | no | 34 h 19 min |

All 13 pipeline stages completed in each run, and all 31 key outputs recorded in
`provenance/historical_pipeline_state_summary.json` were produced.

## Result of run 3 (30 archived tables)

| Status | Tables |
|---|---:|
| IDENTICAL | 15 |
| CLOSE | 4 |
| DIFFERENT | 8 |
| BLOCKED | 3 |

- **IDENTICAL:** Figure 1; Figure 2b, 2c; Figure 3a, 3d; Figure 4b; Figure 5a/b, 5c, 5d; Figure 6a, 6b, 6c;
  the headline endpoint summary; the style sheet; SI Table S15.
- **CLOSE:** SI Table S1 (508 of 509 files; the private inventory file is absent), S2 (682,446 of
  682,496 values), S6 (59,957 of 60,000 values) and S8 (399 of 400 values).
- **DIFFERENT:** Figure 2a, 2d, 3b, 3c, 4a, 4c (both copies) and SI Table S3. Every differing value
  is in a row derived from the CSD MOF Collection (41,537 rows here versus 39,982 historically), or is a
  resource rank in Figure 4c that moves because the CSD-derived score moved. The "Other/unknown"
  score in Figure 4c also moves slightly, most likely because the private inventory file is absent.
- **BLOCKED:** SI Tables S0, S0b, S0c need `PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt`.

The 43 differing S6 values are top-k recovery for HistGradientBoosting, each a change of one or
two structures in about 600 test structures. They are the same in runs 2 and 3, so they do not come
from the inputs or the folder; they are consistent with floating-point differences between the
historical Windows build and Linux.

`SI_headline_endpoint_repeated_summary` is not written by any script in the repository. It equals
the per-endpoint mean and SD of SI Table S6 over repeats (to 1e-15 on the archived tables), and the
comparison rebuilds it that way.

## Result of run 4 (30 archived tables)

Run 4 used the same code, settings and data root as run 3, with the four CSD MOF Collection sheets
replaced by the historical CSD 6.01 copies obtained from the authors (sizes, row counts and column
statistics equal SI Tables S1–S3). Only `PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt` was missing.
All 13 of 13 stages completed.

| Status | Tables |
|---|---:|
| IDENTICAL | 23 |
| CLOSE | 2 |
| DIFFERENT | 2 |
| BLOCKED | 3 |

- **IDENTICAL:** Figure_1_framework, Figure_2a_resource_summary, Figure_2b_modality_presence, Figure_2c_missingness_composition, Figure_2d_readiness_scores, Figure_3a_domain_evidence_observability, Figure_3b_validation_observability_regimes, Figure_3c_charge_status, Figure_3d_representative_rule_cards, Figure_4a_claim_readiness_map, Figure_4b_claim_risk_matrix, Figure_5ab_selected_endpoint_cases, Figure_5c_descriptor_family_comparison, Figure_5d_ranking_percentile, Figure_6a_decision_rules, Figure_6b_reporting_checklist, Figure_6c_use_case_recommendations, SI_headline_endpoint_repeated_summary, publication_figure_style_sheet, SI_Table_S15_representative_rule_cards, SI_Table_S2_complete_column_level_profile, SI_Table_S3_join_accounting, SI_Table_S8_trust_flags_by_metal.
- **CLOSE:** SI_Table_S1_complete_file_level_profile, SI_Table_S6_complete_model_results.
- **DIFFERENT:** Figure_4c_score_weight_sensitivity, Figure_4c_score_sensitivity.
- **BLOCKED:** SI_Table_S0_inventory_resource_role_format_summary, SI_Table_S0b_inventory_folder_summary, SI_Table_S0c_inventory_example_files.

| Table | Status | Comparison |
|---|---|---|
| Figure_4c_score_weight_sensitivity | DIFFERENT | 30 of 35 values; rows 7 → 7 |
| Figure_4c_score_sensitivity | DIFFERENT | 30 of 35 values; rows 7 → 7 |
| SI_Table_S0_inventory_resource_role_format_summary | BLOCKED: needs PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt (private) | — |
| SI_Table_S0b_inventory_folder_summary | BLOCKED: needs PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt (private) | — |
| SI_Table_S0c_inventory_example_files | BLOCKED: needs PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt (private) | — |
| SI_Table_S1_complete_file_level_profile | CLOSE | 16,256 of 16,256 values; rows 509 → 508 |
| SI_Table_S6_complete_model_results | CLOSE | 59,957 of 60,000 values; rows 3000 → 3000 |

Every table that does not depend on the private inventory file reproduces exactly, except 43 of
60,000 values in SI Table S6. Those are ranking metrics (top-$k$ recovery and NDCG) for
HistGradientBoosting that differ by one or two structures, identically in reruns 2, 3 and 4. The V8
check below rules out thread count and package versions as the cause. The two Figure 4c
tables differ only through the "Other/unknown" resource, whose score includes the missing inventory
file; the small shifts in the mean ranks of ARC-MOF and CoRE MOF 2025 follow from it, because ranks
are relative. SI Table S1 lacks only that file's row, and SI Tables S0, S0b and S0c cannot be built
without it.

Per-table summaries, value-level differences and logs: `rerun3/` and `rerun4/` in this folder.

## V8: determinism and thread count (`v8_omp4/`)

A full rerun on the rerun-4 inputs and settings with `OMP_NUM_THREADS=4` instead of 1
(1 d 15 h 32 min) reproduces rerun 4 exactly in all 27 compared tables, including all 60,000 SI
Table S6 values (`v8_omp4/REPORT_vs_run4.md`). Compared with the archive it gives the same result as
rerun 4: 23 IDENTICAL, 2 CLOSE, 2 DIFFERENT, 3 BLOCKED (`v8_omp4/REPORT_vs_archive.md`).

The pipeline is therefore deterministic on this platform, and the 43 S6 values are a stable
difference from the archive. All 43 are HistGradientBoosting ranking metrics: NDCG at 10 % (25),
top-10 % recovery (14) and top-5 % recovery (4); 41 on random and 2 on descriptor-grouped splits; all
on ARC-MOF adsorption tasks. Median relative difference 0.36 %, maximum 22 %. RMSE, MAE, R² and
Spearman agree exactly. The archive (`provenance/historical_run_environment.json`,
`environment/requirements-historical-pinned.txt`) and the reruns (`*/pip_freeze.txt`) use the same
NumPy 2.4.6, pandas 3.0.3, scikit-learn 1.9.0 and SciPy 1.17.1.

Explanation, confirmed by the tie check: `topk()` and `ndcg()` in the frozen pipeline select the top k with
`np.argsort`, whose order among equal values is not fixed, and HistGradientBoosting predicts identical
values for many structures, so which tied structures fall inside the top k can differ between
platforms. Spearman uses tie-averaged ranks and is unaffected, which matches the pattern.

Tie check (`../audits/s6_tie_check/`): a full rerun with `topk()` and `ndcg()` wrapped to return the frozen
values and log every tie at the cut-off reproduced rerun 4 exactly (S6 identical in all 3,000 rows; 23
identical, 2 close, 2 different, 3 blocked against the archive). All 43 archived values lie within the range
that the tied predictions or targets allow. Ties at the cut-off affect 75.8 % of HistGradientBoosting
ranking-metric evaluations.

## Install-folder effect (reviewer comment R1.2)

`row_flags()` marks a file as an ionic context if its **absolute path** contains `ion`, `charged`,
`salt` or `ncr`, and `role_of()` assigns `curation_or_validation` on similar substrings. In runs 1
and 2 the data root was under `.../Documents/Professional/...`, and "profess**ion**al" contains
`ion`. As a result:

- every one of 278,492 chemistry-trust rows was treated as ionic;
- non-zero charges became `charged_context` instead of `nonzero_charge_uncertain`, so MOSAEC-DB lost
  its `flagged_or_inconsistent` rows (SI Table S8: 200 -> 159 rows) and the rule cards changed
  (SI Table S15: 32 -> 24 rows);
- about 7,240 of 22,016 SI Table S2 rows changed role to `curation_or_validation`.

Run 3 used the same code and inputs from a neutral folder and restored S8, S15 and Figure 3d.
The behaviour is pinned by `tests/test_historical_known_issues.py::test_R1_2_*`; the corrected rule
(`revision/claimready_fixes/ionic_context.py`) considers only whole tokens inside the data root.

## Remaining input gaps

| File | Status |
|---|---|
| CSD MOF Collection `Framework details.csv`, `Frameworks with hydrogen added.csv`, `Charged frameworks.csv`, `Suspect chemistry frameworks.csv` | Runs 1–3: public copies are a newer CSD release. Run 4: historical 6.01 copies from the authors (not redistributed; CC BY-NC-SA 4.0) |
| `PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt` | Private inventory of the original archive; still missing. Needed for SI Tables S0, S0b, S0c and one S1 row |
