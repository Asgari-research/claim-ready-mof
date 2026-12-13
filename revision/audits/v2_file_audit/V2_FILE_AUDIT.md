# V2 file-level classification audit

Files: 509; rows: 11,789,082. Source: `SI_Table_S1_complete_file_level_profile.csv`.

Sanity check: the frozen rules under a neutral folder reproduce the archived resource for 509 of 509 files and the archived role for 509 of 509 files.

## install_folder_effect

| Field | Files changed | Rows changed |
|---|---:|---:|
| resource | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| resource_subtype | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| role | 93 of 509 (18.27%) | 827,713 of 11,789,082 (7.02%) |
| ionic_context | 335 of 509 (65.82%) | 6,641,105 of 11,789,082 (56.33%) |

Changes in `role`:

| Resource | From | To | Files | Rows |
|---|---|---|---:|---:|
| ARC-MOF | duplicate_or_diversity | curation_or_validation | 2 | 169,999 |
| ARC-MOF | general_metadata | curation_or_validation | 1 | 263,744 |
| CoRE MOF 2024 | general_metadata | curation_or_validation | 21 | 18,681 |
| CoRE MOF 2025 metadata | general_metadata | curation_or_validation | 1 | 10 |
| MOSAEC-DB | general_metadata | curation_or_validation | 12 | 289,469 |
| Other/unknown | general_metadata | curation_or_validation | 52 | 16,804 |
| QMOF | quantum_properties | curation_or_validation | 4 | 69,006 |

Changes in `ionic_context`:

| Resource | From | To | Files | Rows |
|---|---|---|---:|---:|
| ARC-MOF | False | True | 13 | 5,518,190 |
| CoRE MOF 2024 | False | True | 244 | 69,613 |
| CoRE MOF 2025 metadata | False | True | 1 | 10 |
| MOSAEC-DB | False | True | 14 | 916,319 |
| Other/unknown | False | True | 56 | 19,333 |
| QMOF | False | True | 7 | 117,640 |

## root_relative_vs_neutral

| Field | Files changed | Rows changed |
|---|---:|---:|
| resource | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| resource_subtype | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| role | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| ionic_context | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |

## corrected_vs_root_relative

| Field | Files changed | Rows changed |
|---|---:|---:|
| resource | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| resource_subtype | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| role | 0 of 509 (0.0%) | 0 of 11,789,082 (0.0%) |
| ionic_context | 163 of 509 (32.02%) | 5,123,719 of 11,789,082 (43.46%) |

Changes in `ionic_context`:

| Resource | From | To | Files | Rows |
|---|---|---|---:|---:|
| ARC-MOF | True | False | 9 | 5,032,728 |
| CSD-derived context | True | False | 5 | 37,673 |
| CoRE MOF 2024 | True | False | 148 | 53,315 |
| CoRE MOF 2025 metadata | True | False | 1 | 3 |

Per-resource counts with the same denominators: `v2_summary_by_resource.csv`. Per-file decisions: `v2_file_classification.csv`.
