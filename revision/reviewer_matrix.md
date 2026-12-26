# Reviewer matrix (computational items)

Status values: PENDING EVIDENCE · IN PROGRESS · HANDED OFF · ACCEPTED · NEEDS CHANGES · BLOCKED.
Owners are proposals until confirmed at the first coordination meeting.

| ID | Demand (short) | Proposed lead | Evidence so far | Status |
|---|---|---|---|---|
| E1 / R3.3 | Executed 100–200 MOF open example, raw → figure | Uzair; Shayan accepts | Reruns 3, 4 and V8 from rebuilt inputs: 23 identical, 2 close, 2 different (inventory file), 3 blocked; deterministic across thread counts (`reproducibility/README.md`, `handoff/README.md`); open subset example not yet built | IN PROGRESS |
| R1.2 | Validate heuristic chemistry classification | Natalia design; Shayan chemistry; Uzair code | File audit of 509 inputs (`audits/v2_file_audit/`): 163 files change ionic context under the corrected rule; corrected-rule run leaves all 19 chemistry tables identical (`audits/v2_sensitivity/`); stratified chemical check to agree | HANDED OFF |
| R1.3 | Same-cohort descriptor comparison (Fig 5C) | Uzair; Shayan verifies | Families joined separately confirmed (`test_R1_3_*`) | PENDING EVIDENCE |
| R1.4 | End-to-end traceability | Uzair; Natalia + Shayan review | First-row join loses conditions (`test_R1_4_*`); condition-preserving join in `claimready_fixes/condition_keys.py` | IN PROGRESS |
| R1.5 | Dedup + realistic generalisation | Uzair; Shayan verifies | Tied values split across quantile groups (`test_R1_5_*`); tie-safe groups + leakage checks in `claimready_fixes/splits.py` | IN PROGRESS |
| R2.2 | Identifier normalisation / duplicates | Natalia design; Shayan; Uzair code | `sym_stripped` false match shown (`test_R2_2_*`) | IN PROGRESS |
| R2.3 | Feature selection before splitting | Uzair; Natalia + Shayan interpret | Pre-split screening confirmed (`test_R2_3_*`); train-only pipeline in `claimready_fixes/screening.py` | IN PROGRESS |
| R2.4 | Stronger grouped holdout | Natalia + Shayan define; Uzair runs | Needs metal/topology/family metadata | PENDING EVIDENCE |
| R2.6 | S(g1) and adsorption conditions | Shayan; Uzair trace checks | Row-level trace of the paired ARC-MOF files (`audits/v3_sg1_trace/SG1_TRACE.md`): S(g1) is the selectivity of the file's own gas over the other, the two files are reciprocal, values agree with the uptake ratio within the reported uncertainty, zero uptakes are recorded as 0 or empty; the historical first-row join kept the lower-pressure condition | IN PROGRESS (trace done; physical definition and corrected target with Shayan) |
| R3.1 | Free CSD MOF compatibility + data manifest | Uzair | Acquisition file `docs/ACQUISITION.yaml` (sources, versions, checksums, extraction paths, manual steps); data manifest in `docs/DATA_MANIFEST.md` (508 of 509 inputs match the historical file sizes; historical checksums were not recorded); the public CSD MOF Collection is a newer release, so the historical 6.01 sheets were obtained from the authors and reproduce every dependent table (rerun 4) | HANDED OFF |
| R3.2 | Folder READMEs | Uzair; Natalia reviews | `revision/README.md` added | IN PROGRESS |
| R3.4 | Directory naming conventions + tests | Uzair; Shayan + Natalia | Root-relative token rules with tests (`claimready_fixes/path_rules.py`, `tests/test_path_rules.py`); folder conventions in `docs/INPUT_LAYOUT.md`, kept current by `tests/test_input_layout.py` | IN PROGRESS |
