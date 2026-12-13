# Reproducibility comparison

Rerun: `~/crmof_runs/v2_corrected_20261201`  
Archive: `reproduce/figures/data` (26 tables)

Tolerances: IDENTICAL = every shared value equal (numbers within rel 1e-6) and same rows/columns; CLOSE = at least 99% of values within rel 1e-3 and at most 1% unmatched rows. Timing and file-date columns (e.g. read_seconds, modified_time) are ignored and listed per table in reproducibility_summary.csv.

| Status | Tables |
|---|---:|
| IDENTICAL | 19 |
| NOT_FOUND_IN_RERUN | 7 |

| Table | Status | Rows (archived → rerun) | Values identical / compared | Attributed to |
|---|---|---|---|---|
| Figure_1_framework | IDENTICAL | 5 → 5 | 10 / 10 |  |
| Figure_2a_resource_summary | IDENTICAL | 6 → 6 | 18 / 18 |  |
| Figure_2b_modality_presence | IDENTICAL | 6 → 6 | 36 / 36 |  |
| Figure_2c_missingness_composition | IDENTICAL | 30 → 30 | 60 / 60 |  |
| Figure_2d_readiness_scores | IDENTICAL | 6 → 6 | 84 / 84 |  |
| Figure_3a_domain_evidence_observability | IDENTICAL | 4 → 4 | 20 / 20 |  |
| Figure_3b_validation_observability_regimes | IDENTICAL | 8 → 8 | 16 / 16 |  |
| Figure_3c_charge_status | IDENTICAL | 8 → 8 | 16 / 16 |  |
| Figure_3d_representative_rule_cards | IDENTICAL | 3 → 3 | 21 / 21 |  |
| Figure_4a_claim_readiness_map | IDENTICAL | 6 → 6 | 102 / 102 |  |
| Figure_4b_claim_risk_matrix | IDENTICAL | 35 → 35 | 70 / 70 |  |
| Figure_4c_score_weight_sensitivity | IDENTICAL | 7 → 7 | 35 / 35 |  |
| Figure_5ab_selected_endpoint_cases | NOT_FOUND_IN_RERUN | — | — |  |
| Figure_5c_descriptor_family_comparison | NOT_FOUND_IN_RERUN | — | — |  |
| Figure_5d_ranking_percentile | NOT_FOUND_IN_RERUN | — | — |  |
| Figure_6a_decision_rules | NOT_FOUND_IN_RERUN | — | — |  |
| Figure_6b_reporting_checklist | NOT_FOUND_IN_RERUN | — | — |  |
| Figure_6c_use_case_recommendations | NOT_FOUND_IN_RERUN | — | — |  |
| publication_figure_style_sheet | IDENTICAL | 21 → 21 | 84 / 84 |  |
| Figure_4c_score_sensitivity | IDENTICAL | 7 → 7 | 35 / 35 |  |
| SI_Table_S15_representative_rule_cards | IDENTICAL | 32 → 32 | 10 / 10 |  |
| SI_Table_S1_complete_file_level_profile | IDENTICAL | 508 → 508 | 16256 / 16256 |  |
| SI_Table_S2_complete_column_level_profile | IDENTICAL | 22016 → 22016 | 682496 / 682496 |  |
| SI_Table_S3_join_accounting | IDENTICAL | 349 → 349 | 3839 / 3839 |  |
| SI_Table_S6_complete_model_results | NOT_FOUND_IN_RERUN | — | — |  |
| SI_Table_S8_trust_flags_by_metal | IDENTICAL | 200 → 200 | 400 / 400 |  |

Per-table details: `reproducibility_summary.csv`; largest differences: `diffs/<table>.csv`.
