# Proposed validation experiments

Each experiment changes one thing relative to the reference rerun and reports the effect on the
published tables and figures. The frozen `src/` is never edited: corrected behaviour comes from
`revision/claimready_fixes/` and is applied by a revision runner that writes to its own output folder.

**Reference:** reconstructed-input rerun 3 (`revision/reproducibility/README.md`): 15 tables identical,
4 close, 8 different only through the newer CSD sheets, 3 blocked. Every experiment is compared with
both the archived tables and this reference using `tools/compare_reproducibility.py`.

**Order:** V0 and V1 settle the baseline. V2–V6 each isolate one reviewer issue and can run in
parallel once V0 is agreed. V7 combines the accepted fixes into the revised results.

| ID | Question | Change | Inputs | Outputs | Accept when | Reviewer IDs | Cost |
|---|---|---|---|---|---|---|---|
| V0 | Is rerun 3 the agreed baseline? | None | Rebuilt `data_raw/` (504/509), rerun 3 outputs | Signed-off comparison report; data manifest | Shayan accepts the remaining differences as input-only | E1, R3.1 | Done; review only |
| V1 | Does the code reproduce exactly with the historical inputs? | Use the historical CSD 6.01 sheets (and the inventory file when available) | 4 CSD 6.01 sheets from the authors (received); `PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt` (still missing) | Comparison report for rerun 4 (`reproducibility/README.md`) | All tables IDENTICAL except those that need the inventory file, and S6 top-k recovery within platform noise | E1, R3.1 | ~17 h run (rerun 4) |
| V2 | How much do the chemistry labels depend on the path rule? | Token-aware, data-root-relative ionic rule; NCR not ionic | Rerun 3 inputs; `ionic_context.py` | Files whose ionic flag changes (`compare_rules`); deltas in S8, S15, Fig 3b–3d, Fig 2d/4a | Every changed file reviewed by Shayan; deltas reported per resource | R1.2, R3.4 | Chemistry stage only (~10 min) |
| V3 | Does keeping every condition row change the joined targets? | Condition-preserving keys and exact-ID joins instead of first-row `drop_duplicates` | Rerun 3 inputs; `condition_keys.py` | Collision audit (rows per key, targets that disagree); deltas in S3, S16, S18 and joined row counts | No silent row loss; every collision listed | R1.4, R2.2, R2.6 | Join stage (~10 min) + ML subset |
| V4 | Are tied target values kept in one quantile group? | Tie-safe quantile groups | Rerun 3 joined tables; `splits.py` | Count of tied values split across groups (historical vs fixed); S6 metrics for affected endpoints | Zero tied values split; metric deltas reported | R1.5 | ML subset (hours) |
| V5 | Does feature screening before splitting inflate scores? | Screening fitted on training folds only | Rerun 3 joined tables; `screening.py` | Paired S6 metrics (historical vs train-only) per endpoint; Fig 5a/5b/5c regenerated | Deltas with repeat-level spread; conclusions in the text re-checked | R2.3 | ML stage (~13 h) |
| V6 | Do descriptor families compare on the same structures? | Restrict each comparison to the shared cohort | Rerun 3 descriptor tables | Same-cohort Fig 5c and S19; cohort sizes per family | Every family pair evaluated on identical structure sets | R1.3 | ML subset (hours) |
| V7 | Revised results | Apply the fixes accepted in V2–V6 together | Rerun 3 inputs (or V1 inputs if available) | Revised tables and figures; comparison with the archive and with each single-fix run | Each change in the paper traced to one experiment | All above | Full run (~17 h) |
| V8 | How large is platform noise? | Rerun the ML stage with a different thread count / BLAS | Rerun 3 inputs | Spread of S6 metrics across runs | Used as the tolerance when calling a V2–V7 change real | E1 | ML stage (~13 h) |

## Notes

- V2–V6 run only the stages they affect, starting from the rerun-3 intermediate tables where possible.
- The data root for every run must avoid the path words the historical rules search for (V2 removes this
  dependence for the corrected rule only).
- Grouped holdouts by metal, topology or family (R2.4) need metadata that the historical inputs do not
  carry; they are left out until Natalia and Shayan define the groups.

## Status, 8 December 2026

| ID | Status | Result |
|---|---|---|
| V0 | Superseded by V1 | Rerun 4 proposed as the reference in place of rerun 3 |
| V1 | Done except the inventory file | Rerun 4: 23 identical, 2 close, 2 different, 3 blocked; every difference attributed (`reproducibility/README.md`) |
| V2 | Done (file and table level) | 163 files change ionic context; all 19 chemistry tables identical; chemical check to agree (`audits/`) |
| V3 to V6 | Not started | Need the definitions listed in `handoff/README.md` |
| V7 | Not started | Follows V3 to V6 |
| V8 | Done | Deterministic; thread count has no effect; all 43 remaining S6 values lie within the tie-order range (`audits/s6_tie_check`) |

V8 found no run-to-run spread, so the tolerance for calling a V2 to V7 change real is exact agreement
with the reference run on the same platform.
