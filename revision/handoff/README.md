# Handoff to Shayan and Natalia, 8 December 2026

Manuscript: Digital Discovery DD-ART-10-2026-000896. Branch `test-ujaira02` (PR #2). Commits for the
results below: `97b864c` (rerun 4), `21ed9c8` (V2 sensitivity), `9417d8e` (V8). All runs use the frozen
`src/` (hash-checked by `tests/test_release_integrity.py`) with seed 42 and the settings in
`revision/reproducibility/README.md`.

## Status by reviewer item

| Item | Reviewer IDs | Status | Where |
|---|---|---|---|
| V0/V1 historical reproduction | E1, R3.1 | COMPLETE except the private inventory file | `revision/reproducibility/` (rerun3, rerun4, v8_omp4), `docs/DATA_MANIFEST.md` |
| V2 chemical classification audit | R1.2, R2.1, R3.4 | COMPLETE for the file and table level; chemical validation protocol to agree | `revision/audits/v2_file_audit/`, `revision/audits/v2_sensitivity/` |
| V8 platform and determinism check | E1 | COMPLETE; cause of the 43 S6 values still to confirm | `revision/reproducibility/v8_omp4/` |
| V3 identity and adsorption context | R1.4, R2.2, R2.6 | NOT STARTED; needs S(g1), ARC-MOF and condition definitions | `revision/VALIDATION_PLAN.md` |
| V4 to V6 ML validation | R1.3, R1.5, R2.3, R2.4 | NOT STARTED (proposed only); needs agreed holdout definitions and grouping metadata | `revision/VALIDATION_PLAN.md` |
| V7 integrated corrected results, second PR | all above | NOT STARTED; follows V3 to V6 | |
| Acquisition workflow, READMEs, 100 to 200 MOF example | R3.1 to R3.4, E1 | PARTIAL (manifest, fetch tool, revision README); example not built | `tools/fetch_historical_inputs.py`, `docs/DATA_MANIFEST.md` |

## Validation outputs

- **Inputs.** 508 of the 509 historical inputs rebuilt and matched to the historical file sizes (`docs/DATA_MANIFEST.md`), including the four CSD 6.01 sheets obtained from the authors. The historical run recorded sizes only, so byte identity with the original files cannot be shown; the SHA-256 values in the manifest are of the rebuilt files and fix them for future reruns. The private archive inventory `PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt` is the only missing input.
- **Rerun 4 against the archive** (30 figure-source tables): 23 IDENTICAL, 2 CLOSE, 2 DIFFERENT, 3 BLOCKED. Of the 27 tables compared, 25 are compared row by row on key columns and 2 (Figure 5d and SI Table S15) through column summaries, because they have no unique key. `figure_source_status.csv` lists every table, its archived source file, the comparison level and the result of each run.
- **Attribution of every remaining difference.**
  - SI Table S1: only the inventory file row is missing.
  - Figure 4c (both tables): 5 of 35 values. The Other/unknown score includes the inventory file; the mean ranks of ARC-MOF and CoRE MOF 2025 move with it because ranks are relative. Largest relative change 1.9 %.
  - SI Tables S0, S0b, S0c: built from the inventory file only.
  - SI Table S6: 43 of 60,000 values (see the limitations below).
- **V8.** A full rerun with `OMP_NUM_THREADS=4` instead of 1 reproduces rerun 4 exactly in all 27 compared tables, including all 60,000 S6 values. The pipeline is deterministic on this machine, and the thread count does not change any result.
- **V2.** On the 509 inputs, the historical absolute-path rules changed the role of 93 files and the ionic context of 335 files when the data sat under a folder named `Professional`. Root-relative rules remove this dependence. The corrected ionic rule (whole tokens, no `ncr`) changes the ionic context of 163 files (5,123,719 rows). Run with the corrected rules on the rerun-4 inputs, all 19 tables it produced are identical to rerun 4. At row level only the ionic-context flag changes (all 25,285 CSD-derived rows and 9 CoRE MOF 2024 rows); charge-balance status and trust regime do not change in any resource. In the frozen code the flag only matters for rows with a non-zero charge, where it decides between `charged_context` and `nonzero_charge_uncertain`; since no status changed, none of the re-labelled rows carries a non-zero charge.

## Figure-source data

The figure-source tables behind the published figures are in `reproduce/figures/data/main` and `reproduce/figures/data/si`. Rerun 4, V8 and the V2 corrected-rule run reproduce them as listed in `figure_source_status.csv`, so no figure-source table needs replacing at this stage. Revised figure-source data will come from V7, once V3 to V6 are agreed and run. The rerun outputs themselves stay on the workstation because they contain derived CSD data (CC BY-NC-SA 4.0).

## Manuscript drafts

`manuscript_drafts/` holds proposed manuscript and SI text for the revision. Responses to reviewers are drafted in the team's private response document, not in this repository. It is written against the current results only and should be checked against the exact reviewer wording and the V7 manuscript before it is merged. See `manuscript_drafts/README.md`.

## Outstanding checks and limitations

1. **Inventory file.** Needed to close S0, S0b, S0c, the S1 row and Figure 4c.
2. **43 S6 values.** All are HistGradientBoosting ranking metrics (NDCG 25, top-10 % recovery 14, top-5 % recovery 4), 41 on random splits and 2 on descriptor-grouped splits, all on ARC-MOF adsorption tasks. Median relative difference 0.36 %, maximum 22 %. RMSE, MAE, R² and Spearman agree exactly. The archive and the reruns use the same numpy, pandas, scikit-learn and scipy versions, so a package difference is ruled out, and V8 rules out thread count. `topk()` and `ndcg()` select the top k with `np.argsort`, whose order among equal values is not fixed, and HistGradientBoosting gives many structures identical predictions. The tie check (`revision/audits/s6_tie_check`) recorded every tie at the cut-off in a full rerun: all 43 archived values lie within the range allowed by tied predictions or targets, so tie order fully accounts for them. Ties at the cut-off affect 75.8 % of HistGradientBoosting ranking-metric evaluations (dummy 100 %, random forest 29.1 %, extra trees 19.9 %, ridge 19.5 %), which informs the tie-safe metrics in V4.
3. **V2 reconciliation.** The file audit flags 163 files, but only CSD-derived and CoRE MOF 2024 rows change in the chemistry-trust table. The likely reason is that the other flagged files do not enter the chemistry-trust stage; a row-level join will confirm it.
4. **Chemical validation of V2.** The audit shows which labels the path rules change. Whether the corrected labels are chemically right needs the independent stratified check that Natalia and Shayan offered to design.
5. **Scope of V2.** The ML stages were skipped in the V2 run, so the V2 effect on Figures 5 and 6 and on S6 has not been run. V7 will include it.

## Decisions requested

1. Accept rerun 4 as the reproduction of record, with the differences attributed above.
2. Agree the wording of the V2 conclusion and the stratified validation protocol.
3. Provide the S(g1), ARC-MOF and condition definitions (V3) and the holdout definitions and grouping metadata (V4 to V6).
4. Help obtain the inventory file.
