# Input data manifest

The historical run read 509 table-like files from a local `<DATA_ROOT>/data_raw/` folder that is not
distributed with this repository. `tools/fetch_historical_inputs.py` rebuilds that folder from the
sources below, and `tools/build_data_manifest.py` wrote this manifest from that rebuild after re-checking every file in the data root.
No third-party data is stored in the repository: only names, sizes, checksums and record metadata.

Result: **508 of 509 files** match the historical byte size; 0 differ in size, 0 are missing and 1 is not public.

## Directory convention

Pass the folder that **contains** `data_raw/` to the pipeline as `--data-root`. Keep the fetch working
folder (downloads, extraction) outside it, because the pipeline profiles every table under its data root.
The data root path must not contain words the historical path rules search for, such as `ion`, `ncr`,
`salt`, `charged`, `check` or `valid` (see `revision/reproducibility/README.md`).

```
<DATA_ROOT>/data_raw/{arc_mof,core_mof_2024,core_mof_2025,csd_mof_collection,mofsimplify,mosaec_db,qmof}/
```

## Sources

| Source | Folder | Version | DOI / location | Licence | Downloaded | Files OK / expected |
|---|---|---|---|---|---|---|
| ARC-MOF v7 | `arc_mof` | ARC-MOF v7 | 10.5281/zenodo.16802743 | cc-by-4.0 | 2026-11-23 | 21 / 21 |
| CoRE MOF 2024 v1.1 | `core_mof_2024` | 1.1 | 10.5281/zenodo.15055758 | cc-by-4.0 | 2026-11-23 | 395 / 395 |
| CoRE MOF 2025 v1.0 | `core_mof_2025` | 1.0 | 10.5281/zenodo.15621349 | cc-by-4.0 | 2026-11-23 | 2 / 2 |
| MOSAEC-DB v1.0.0-release | `mosaec_db` | 1.0.0-release | 10.5281/zenodo.15808197 | cc-by-nc-sa-4.0 | 2026-11-23 | 21 / 21 |
| MOFSimplify v1.2.0 | `mofsimplify` | 1.2.0 | 10.5281/zenodo.5737968 | cc-by-4.0 | 2026-11-23 | 55 / 55 |
| clean_data.csv (ARC-MOF-derived benchmark table, Asgari-research/mof-chemical-holdouts) | `arc_mof` | commit cf6ca6f2549932f1af7ee25db884ad2d7322c9a4 | https://github.com/Asgari-research/mof-chemical-holdouts/raw/cf6ca6f2549932f1af7ee25db884ad2d7322c9a4/data/clean_data.zip | MIT |  | 1 / 1 |
| QMOF Database (Figshare v18) | `qmof` | v18 | 10.6084/m9.figshare.13147324.v18 | CC BY 4.0 | 2026-11-23 | 7 / 7 |
| CSD MOF Collection 6.01 (4 CSV sheets) | `csd_mof_collection` | CSD MOF Collection 6.01 (4 CSV sheets) | CCDC CSD MOF Collection, CSD release 6.01 (copy of the historical download from the authors) | CC BY-NC-SA 4.0 (stated in the collection README; not redistributed here) | 2026-11-27 | 4 / 4 |
| CoRE MOF CSD-modified files (20250227) | `csd_mof_collection` | CoRE MOF CSD-modified files (20250227) | https://www.ccdc.cam.ac.uk/support-and-resources/downloads/ | CCDC terms (check before redistribution) |  | 2 / 2 |
| Archive inventory file (PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt) | `(root)` | Archive inventory file (PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt) | original author's archive | not applicable |  | 0 / 1 |

Assumptions per source are in `data_manifest_sources.csv` (column `assumptions`); archive sizes,
MD5 and SHA-256 in `downloaded_files`. Per-file sizes, SHA-256 and archive members are in
`data_manifest_files.csv`. The historical run recorded sizes only, so files are matched by size.

## Unresolved

| File | Status | Expected bytes | Found bytes |
|---|---|---:|---:|
| `PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt` | NOT_PUBLIC | 5260283 |  |

## Regenerate

```bash
python tools/fetch_historical_inputs.py --work ~/mof_fetch --data-root ~/crmof_data
python tools/build_data_manifest.py --work ~/mof_fetch --data-root ~/crmof_data --out docs
```
