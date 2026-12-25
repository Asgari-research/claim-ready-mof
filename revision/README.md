# Revision workspace — Digital Discovery DD-ART-10-2026-000896

Work for the major revision lives here. The historical baseline is **frozen**:

- `src/` (historical analysis code) and `figures/` (canonical V6 artwork) are not edited.
  `tests/test_release_integrity.py` fails if either changes.
- New or corrected code goes in `revision/`, with tests in `tests/`.

## Layout

| Path | Purpose |
|---|---|
| `claimready_fixes/` | Corrected, tested helpers replacing reviewer-flagged behaviour (no edits to `src/`) |
| `reviewer_matrix.md` | Reviewer comment → owner → evidence → status |
| `logs/U0_feasibility.md` | U0 handoff: environment, reproducibility and missing-input report |
| `logs/live_definitions.md` | Which copy of each redefined function in `src/` actually runs |
| `reproducibility/README.md` | Reconstructed-input reruns and their comparison with the archived tables |
| `VALIDATION_PLAN.md` | Proposed sequence of validation experiments (inputs, outputs, acceptance) |
| `scripts/v2_file_audit.py` | V2: classification of every input file under the historical, root-relative and corrected path rules |
| `scripts/corrected_runner.py` | Runs the frozen pipeline with path-independent classification rules, without editing `src/` |
| `scripts/v2_root_invariance.py` | R3.4: classification of every input file under several install roots, per rule variant |
| `scripts/v2_trust_reconciliation.py` | R1.2: reconciles the file-level V2 audit with the row-level chemistry-trust table |
| `scripts/tie_check_runner.py` | Runs the frozen pipeline and records how tied predictions affect top-k recovery and NDCG, without changing any output |
| `scripts/input_layout_doc.py` | R3.4: writes `docs/INPUT_LAYOUT.md` (folder layout, labels, rules, names to avoid) from the inputs and the rules; `--check` tests it is current |
| `scripts/chem_sampling_frame.py` | R1.2, R2.1: counts of the chemistry-trust table by resource, trust regime, charge status and metal class, with illustrative allocations, for the independent validation protocol |
| `scripts/arc_holdout_metadata.py` | R1.5, R2.4: coverage and group sizes of the ARC-MOF topology, cluster and diversity labels and a candidate RAC-based metal label, for the holdout definitions |
| `scripts/tie_check_report.py` | Compares the S6 values that differ from the archive with the range that tied predictions allow |
| `scripts/csd_release_compare.py` | R3.1: compares the corrected workflow on the current public CSD MOF Collection sheets with the run on the 6.01 sheets (sheets and every output table; no CSD rows stored) |
| `scripts/v3_sg1_trace.py` | R2.6: traces the ARC-MOF `S(g1)` column from the paired gas files (definition, direction, zero and undefined cases, condition of the first row per structure) |
| `audits/` | Outputs of the validation experiments (V2 onwards) |
| `handoff/` | Handoff to Shayan and Natalia: status, figure-source status table, limitations, proposed manuscript and SI text |

Planned (per the master plan, created when work starts): `target_context/`,
`joins/`, `benchmarks/`, `example/`, `figures/`, `response/`.

## Run the checks

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_release.py
python -m pytest
python reproduce/figures/run_figures.py --allow-font-fallback
```

## Test groups

| File | What it shows |
|---|---|
| `tests/test_release_integrity.py` | Frozen source + figures match recorded hashes |
| `tests/test_historical_smoke.py` | Historical pipeline profiling stage runs |
| `tests/test_historical_known_issues.py` | Executable evidence of each reviewer-flagged behaviour in the frozen code (R1.2, R1.3, R1.4, R1.5, R2.2, R2.3) |
| `tests/test_revision_fixes.py` | Corrected helpers behave as specified |
| `tests/test_fetch_historical_inputs.py` | Input rebuild script: manifest, pinned sources, file placement, safe extraction |
| `tests/test_compare_reproducibility.py` | Rerun comparison: path normalisation, row alignment, tolerances, derived tables |
| `tests/test_build_data_manifest.py` | Data manifest: per-file and per-source rows, unresolved files |
| `tests/test_path_rules.py` | Root-relative and corrected file-classification rules do not depend on the install folder |
| `tests/test_corrected_runner.py` | The corrected runner changes the live rules in memory and leaves `src/` unchanged |
| `tests/test_input_layout.py` | Layout document is current; unknown names, extra folder levels and misleading names behave as documented |
| `tests/test_csd_release_compare.py` | Release comparison reports identical, changed and missing tables and identifier overlap without storing identifiers |
| `tests/test_sg1_trace.py` | S(g1) trace recovers a known definition and direction and counts zero uptakes on synthetic paired files |
| `tests/test_acquisition_file.py` | `docs/ACQUISITION.yaml` is current, covers all 509 inputs and parses as YAML |
| `tests/test_holdout_and_frame.py` | Sampling-frame counts and allocations, holdout coverage, cluster and metal summaries on synthetic inputs, without identifiers in the outputs |
| `tests/test_tie_check.py` | Tie-check wrappers return the frozen metric values and bound the tie range; root-invariance audit passes |

## Handoff rule

Each handoff to Shayan states: reviewer IDs; COMPLETE / PARTIAL / BLOCKED; commit;
input versions; commands; outputs; baseline comparison; tests; limitations; decision requested.
A passing test or merged PR is not scientific sign-off.
