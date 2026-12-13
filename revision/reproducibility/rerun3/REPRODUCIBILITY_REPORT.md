# Reproducibility comparison

Rerun: `~/crmof_runs/rerun_20261125_pathsafe`  
Archive: `reproduce/figures/data` (30 tables)

Tolerances: IDENTICAL = every shared value equal (numbers within rel 1e-6) and same rows/columns; CLOSE = at least 99% of values within rel 1e-3 and at most 1% unmatched rows. Timing and file-date columns (e.g. read_seconds, modified_time) are ignored and listed per table in reproducibility_summary.csv.

| Status | Tables |
|---|---:|
| IDENTICAL | 15 |
| DIFFERENT | 8 |
| CLOSE | 4 |
| BLOCKED | 3 |

| Table | Status | Rows (archived → rerun) | Values identical / compared | Attributed to |
|---|---|---|---|---|
| Figure_1_framework | IDENTICAL | 5 → 5 | 10 / 10 |  |
| Figure_2a_resource_summary | DIFFERENT | 6 → 6 | 16 / 18 | CSD MOF Collection: newer public release |
| Figure_2b_modality_presence | IDENTICAL | 6 → 6 | 36 / 36 |  |
| Figure_2c_missingness_composition | IDENTICAL | 30 → 30 | 60 / 60 |  |
| Figure_2d_readiness_scores | DIFFERENT | 6 → 6 | 80 / 84 | CSD MOF Collection: newer public release |
| Figure_3a_domain_evidence_observability | IDENTICAL | 4 → 4 | 20 / 20 |  |
| Figure_3b_validation_observability_regimes | DIFFERENT | 8 → 8 | 15 / 16 | CSD MOF Collection: newer public release |
| Figure_3c_charge_status | DIFFERENT | 8 → 8 | 15 / 16 | CSD MOF Collection: newer public release |
| Figure_3d_representative_rule_cards | IDENTICAL | 3 → 3 | 21 / 21 |  |
| Figure_4a_claim_readiness_map | DIFFERENT | 6 → 6 | 98 / 102 | CSD MOF Collection: newer public release |
| Figure_4b_claim_risk_matrix | IDENTICAL | 35 → 35 | 70 / 70 |  |
| Figure_4c_score_weight_sensitivity | DIFFERENT | 7 → 7 | 28 / 35 | CSD MOF Collection: newer public release |
| Figure_5ab_selected_endpoint_cases | IDENTICAL | 5 → 5 | 35 / 35 |  |
| Figure_5c_descriptor_family_comparison | IDENTICAL | 4 → 4 | 16 / 16 |  |
| Figure_5d_ranking_percentile | IDENTICAL | 2382 → 2382 | 25 / 25 |  |
| Figure_6a_decision_rules | IDENTICAL | 5 → 5 | 15 / 15 |  |
| Figure_6b_reporting_checklist | IDENTICAL | 9 → 9 | 9 / 9 |  |
| Figure_6c_use_case_recommendations | IDENTICAL | 5 → 5 | 10 / 10 |  |
| SI_headline_endpoint_repeated_summary | IDENTICAL | 10 → 10 | 190 / 190 |  |
| publication_figure_style_sheet | IDENTICAL | 21 → 21 | 84 / 84 |  |
| Figure_4c_score_sensitivity | DIFFERENT | 7 → 7 | 28 / 35 | CSD MOF Collection: newer public release |
| SI_Table_S0_inventory_resource_role_format_summary | BLOCKED: needs PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt (private) | — | — |  |
| SI_Table_S0b_inventory_folder_summary | BLOCKED: needs PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt (private) | — | — |  |
| SI_Table_S0c_inventory_example_files | BLOCKED: needs PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt (private) | — | — |  |
| SI_Table_S15_representative_rule_cards | IDENTICAL | 32 → 32 | 10 / 10 |  |
| SI_Table_S1_complete_file_level_profile | CLOSE | 509 → 508 | 16235 / 16256 | CSD MOF Collection: newer public release; private inventory file not public |
| SI_Table_S2_complete_column_level_profile | CLOSE | 22016 → 22016 | 682446 / 682496 | CSD MOF Collection: newer public release |
| SI_Table_S3_join_accounting | DIFFERENT | 349 → 349 | 3791 / 3839 | CSD MOF Collection: newer public release |
| SI_Table_S6_complete_model_results | CLOSE | 3000 → 3000 | 59957 / 60000 |  |
| SI_Table_S8_trust_flags_by_metal | CLOSE | 200 → 200 | 399 / 400 | CSD MOF Collection: newer public release |

Per-table details: `reproducibility_summary.csv`; largest differences: `diffs/<table>.csv`.
