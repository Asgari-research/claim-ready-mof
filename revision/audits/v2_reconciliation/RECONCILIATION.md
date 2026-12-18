# Reconciliation of the V2 file audit with the chemistry-trust table (R1.2)

Chemistry-trust table: `trust_flags.csv` from the frozen-rule run (277,276 rows, 242 source files).
Files whose ionic context changes under the corrected rule: 163 (file audit).

| Resource | Files changed | Rows in files | Files scanned by the trust stage | Trust rows from those files | of which ionic in frozen run | of which charge observable |
|---|---:|---:|---:|---:|---:|---:|
| ARC-MOF | 9 | 5,032,728 | 0 | 0 | 0 | 0 |
| CSD-derived context | 5 | 37,673 | 2 | 25,285 | 25,285 | 0 |
| CoRE MOF 2024 | 148 | 53,315 | 1 | 9 | 9 | 0 |
| CoRE MOF 2025 metadata | 1 | 3 | 0 | 0 | 0 | 0 |
| **Total** | 163 | 5,123,719 | 3 | 25,294 | 25,294 | 0 |

Trust rows from changed files that were ionic in the frozen run: 25,294.
Ionic-to-not-ionic row changes observed in the corrected-rule run (v2_sensitivity): 25,294. These agree, so every changed trust row is accounted for by a changed file.
Trust-table source files not found in the file audit: 0.
