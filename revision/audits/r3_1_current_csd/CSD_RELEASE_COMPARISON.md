# R3.1: corrected workflow on the current public CSD MOF Collection

Written by `revision/scripts/csd_release_compare.py`. Two runs of the corrected workflow (machine-learning
stages skipped) that differ only in the four CSD MOF Collection sheets: reference v2_corrected_20261201 on the historical
CSD 6.01 sheets, and a run on the sheets the CCDC distributes today, placed at the same paths so that every
file keeps its resource, role and ionic-context label. No CSD rows or identifiers are stored here.

## Sheets

| Sheet | Rows 6.01 | Rows current | Same columns | Identifiers shared / only 6.01 / only current |
|---|---:|---:|---|---|
| Framework details.csv | 15,450 | 16,666 | yes | 15,171 / 279 / 1,495 |
| Charged frameworks.csv | 2,309 | 2,191 | yes | 2,033 / 276 / 158 |
| Frameworks with hydrogen added.csv | 4,411 | 4,673 | yes | 4,314 / 97 / 359 |
| Suspect chemistry frameworks.csv | 1,010 | 1,205 | yes | 1,000 / 10 / 205 |

## Tables

| Status | Tables |
|---|---:|
| IDENTICAL | 29 |
| DIFFERENT | 18 |
| CLOSE | 7 |
| IDENTICAL (no numeric columns) | 5 |
| ERROR: EmptyDataError | 1 |

Tables that are not identical:

| Table | Status | Rows ref -> new | Cells identical / compared | Largest relative difference |
|---|---|---|---|---|
| `source_data/FINAL_OUTPUT_MANIFEST.csv` | DIFFERENT | 1,133 -> 1,131 | 5,146 / 6,786 | 0.0987 |
| `source_data/Table_1_publication_resource_atlas_clean.csv` | DIFFERENT | 6 -> 6 | 64 / 66 | 0.0389 |
| `source_data/figure_panel_source_data/Figure_2a_resource_file_scale.csv` | CLOSE | 508 -> 508 | 12 / 15 |  |
| `source_data/figure_panel_source_data/Figure_2a_resource_scale.csv` | CLOSE | 508 -> 508 | 16,235 / 16,256 | 0.193 |
| `source_data/figure_panel_source_data/Figure_2c_missingness.csv` | CLOSE | 22,016 -> 22,016 | 154,019 / 154,021 | 0.193 |
| `source_data/figure_panel_source_data/Figure_2d_resource_scores.csv` | DIFFERENT | 7 -> 7 | 94 / 98 | 0.0389 |
| `source_data/figure_panel_source_data/Figure_2d_scale_trust.csv` | DIFFERENT | 7 -> 7 | 94 / 98 | 0.0389 |
| `source_data/figure_panel_source_data/Figure_3b_trust_regime_summary.csv` | DIFFERENT | 7 -> 7 | 13 / 14 | 0.0481 |
| `source_data/figure_panel_source_data/Figure_3b_trust_regimes.csv` | DIFFERENT | 7 -> 7 | 13 / 14 | 0.0481 |
| `source_data/figure_panel_source_data/Figure_3c_charge_status.csv` | DIFFERENT | 7 -> 7 | 13 / 14 | 0.0481 |
| `source_data/figure_panel_source_data/Figure_3c_charge_status_summary.csv` | DIFFERENT | 7 -> 7 | 13 / 14 | 0.0481 |
| `source_data/figure_panel_source_data/Figure_4a_resource_scores_uncertainty.csv` | DIFFERENT | 7 -> 7 | 53 / 56 | 0.0481 |
| `source_data/figure_panel_source_data/Figure_4c_score_sensitivity.csv` | DIFFERENT | 7 -> 7 | 33 / 35 | 0.00229 |
| `source_data/publication_asset_index.csv` | DIFFERENT | 207 -> 207 | 787 / 828 | 0.0378 |
| `tables/main/Main_Table_1_publication_resource_atlas_clean.csv` | DIFFERENT | 6 -> 6 | 64 / 66 | 0.0389 |
| `tables/main/Main_Table_1_resource_atlas.csv` | DIFFERENT | 6 -> 6 | 64 / 66 | 0.0389 |
| `tables/main/Main_Table_1_resource_profile_and_scores.csv` | DIFFERENT | 7 -> 7 | 94 / 98 | 0.0389 |
| `tables/main/Main_Table_8_descriptor_family_comparison_joined_cases.csv` | ERROR: EmptyDataError |  |  |  |
| `tables/si/SI_Table_S10_identifier_duplicates.csv` | DIFFERENT | 168 -> 168 | 1,489 / 1,512 | 0.193 |
| `tables/si/SI_Table_S11_descriptor_family_profile.csv` | CLOSE | 8,107 -> 8,107 | 56,742 / 56,742 | 0 |
| `tables/si/SI_Table_S1_complete_file_level_profile.csv` | CLOSE | 508 -> 508 | 16,235 / 16,256 | 0.193 |
| `tables/si/SI_Table_S23_resource_score_uncertainty.csv` | DIFFERENT | 7 -> 7 | 53 / 56 | 0.0481 |
| `tables/si/SI_Table_S2_complete_column_level_profile.csv` | CLOSE | 22,016 -> 22,016 | 682,446 / 682,496 | 0.193 |
| `tables/si/SI_Table_S3_join_accounting.csv` | DIFFERENT | 349 -> 349 | 3,791 / 3,839 | 0.5 |
| `tables/si/SI_Table_S5_resource_and_subset_scores.csv` | DIFFERENT | 7 -> 7 | 94 / 98 | 0.0389 |
| `tables/si/SI_Table_S8_trust_flags_by_metal.csv` | CLOSE | 200 -> 200 | 399 / 400 | 0.0481 |

`tables.csv` and `sheets.csv` hold the full comparison.
