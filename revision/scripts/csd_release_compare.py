#!/usr/bin/env python3
"""R3.1: effect of the current public CSD MOF Collection on the corrected workflow.

Compares two pipeline output folders that differ only in the four CSD MOF Collection sheets: a
reference run on the historical CSD 6.01 sheets and a run on the sheets the CCDC distributes today
(same rules, settings and other inputs). Writes, without any CSD rows or identifiers:

- ``sheets.csv``: size, SHA-256, rows and columns of each sheet in both releases, and how many
  identifiers (first column) are shared, only in 6.01 or only in the current release;
- ``tables.csv``: every table under ``tables/`` and ``source_data/`` of the reference run, compared
  with the same file of the new run (status, rows, cells compared and identical, largest relative
  difference), using the comparison rules of ``tools/compare_reproducibility.py``;
- ``CSD_RELEASE_COMPARISON.md``: a readable summary.

Usage (from the repository root)::

    python revision/scripts/csd_release_compare.py --ref ~/crmof_runs/REF --new ~/crmof_runs/NEW \\
        --sheets-ref DIR_6_01 --sheets-new DIR_CURRENT --out revision/audits/r3_1_current_csd
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("compare_reproducibility", ROOT / "tools" / "compare_reproducibility.py")
cmp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cmp)

SHEETS = ["Framework details.csv", "Charged frameworks.csv", "Frameworks with hydrogen added.csv",
          "Suspect chemistry frameworks.csv"]
TABLE_DIRS = ("tables", "source_data")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_sheet(p: Path) -> pd.DataFrame:
    for enc in ("utf-8", "latin-1"):
        try:
            return pd.read_csv(p, low_memory=False, encoding=enc)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"cannot read {p.name}")


def sheet_rows(ref_dir: Path, new_dir: Path) -> pd.DataFrame:
    out = []
    for name in SHEETS:
        a, b = ref_dir / name, new_dir / name
        if not a.exists() or not b.exists():
            raise FileNotFoundError(f"{name} missing in {'6.01' if not a.exists() else 'current'} sheets")
        da, db = read_sheet(a), read_sheet(b)
        ida = set(da.iloc[:, 0].astype(str).str.strip().str.upper())
        idb = set(db.iloc[:, 0].astype(str).str.strip().str.upper())
        out.append({"sheet": name, "bytes_6_01": a.stat().st_size, "bytes_current": b.stat().st_size,
                    "sha256_6_01": sha256(a), "sha256_current": sha256(b), "identical_file": sha256(a) == sha256(b),
                    "rows_6_01": len(da), "rows_current": len(db), "cols_6_01": da.shape[1], "cols_current": db.shape[1],
                    "same_columns": list(da.columns) == list(db.columns), "id_column": str(da.columns[0]),
                    "ids_shared": len(ida & idb), "ids_only_6_01": len(ida - idb), "ids_only_current": len(idb - ida)})
    return pd.DataFrame(out)


def table_files(run: Path) -> dict:
    out = {}
    for d in TABLE_DIRS:
        base = run / d
        if base.exists():
            for p in sorted(base.rglob("*.csv")):
                out[str(p.relative_to(run))] = p
    return out


def compare_tables(ref: Path, new: Path) -> pd.DataFrame:
    a, b = table_files(ref), table_files(new)
    rows = []
    for rel in sorted(set(a) | set(b)):
        if rel not in b:
            rows.append({"table": rel, "status": "ONLY_IN_REFERENCE"})
            continue
        if rel not in a:
            rows.append({"table": rel, "status": "ONLY_IN_NEW"})
            continue
        empty = [p.stat().st_size <= 1 or not p.read_text(errors="ignore").strip() for p in (a[rel], b[rel])]
        if any(empty):
            status = "EMPTY_IN_BOTH" if all(empty) else ("EMPTY_IN_REFERENCE" if empty[0] else "EMPTY_IN_NEW")
            rows.append({"table": rel, "status": status})
            continue
        try:
            res, _ = cmp.compare_table(Path(rel).stem, cmp.load(a[rel]), cmp.load(b[rel]))
        except Exception as e:
            rows.append({"table": rel, "status": f"ERROR: {type(e).__name__}"})
            continue
        res = {k: v for k, v in res.items() if k != "attributed_to"}
        res["table"] = rel
        rows.append(res)
    df = pd.DataFrame(rows)
    keep = ["table", "status", "rows_archived", "rows_rerun", "alignment", "rows_matched", "rows_only_archived",
            "rows_only_rerun", "cells_compared", "cells_identical", "cells_close", "max_rel_diff", "cols_only_archived",
            "cols_only_rerun"]
    df = df.reindex(columns=keep).rename(columns=lambda c: c.replace("archived", "ref").replace("rerun", "new"))
    return df


def report(out: Path, sheets: pd.DataFrame, tables: pd.DataFrame, ref_label: str) -> str:
    md = ["# R3.1: corrected workflow on the current public CSD MOF Collection", "",
          "Written by `revision/scripts/csd_release_compare.py`. Two runs of the corrected workflow (machine-learning",
          f"stages skipped) that differ only in the four CSD MOF Collection sheets: reference {ref_label} on the historical",
          "CSD 6.01 sheets, and a run on the sheets the CCDC distributes today, placed at the same paths so that every",
          "file keeps its resource, role and ionic-context label. No CSD rows or identifiers are stored here.", "",
          "## Sheets", "", "| Sheet | Rows 6.01 | Rows current | Same columns | Identifiers shared / only 6.01 / only current |",
          "|---|---:|---:|---|---|"]
    for _, r in sheets.iterrows():
        md.append(f"| {r['sheet']} | {r['rows_6_01']:,} | {r['rows_current']:,} | {'yes' if r['same_columns'] else 'no'} | "
                  f"{r['ids_shared']:,} / {r['ids_only_6_01']:,} / {r['ids_only_current']:,} |")
    md += ["", "## Tables", "", "| Status | Tables |", "|---|---:|"]
    for s, n in tables["status"].value_counts().items():
        md.append(f"| {s} | {n} |")
    changed = tables[~tables["status"].isin(["IDENTICAL", "IDENTICAL (no numeric columns)", "EMPTY_IN_BOTH"])]
    md += ["", "Tables that are not identical:", ""]
    if len(changed):
        md += ["| Table | Status | Rows ref -> new | Cells identical / compared | Largest relative difference |", "|---|---|---|---|---|"]
        for _, r in changed.iterrows():
            rows = "" if pd.isna(r["rows_ref"]) else f"{int(r['rows_ref']):,} -> {int(r['rows_new']):,}"
            cells = "" if pd.isna(r["cells_compared"]) else f"{int(r['cells_identical']):,} / {int(r['cells_compared']):,}"
            mx = "" if pd.isna(r["max_rel_diff"]) else f"{float(r['max_rel_diff']):.3g}"
            md.append(f"| `{r['table']}` | {r['status']} | {rows} | {cells} | {mx} |")
    else:
        md.append("None.")
    md += ["", "`tables.csv` and `sheets.csv` hold the full comparison.", ""]
    text = "\n".join(md)
    (out / "CSD_RELEASE_COMPARISON.md").write_text(text, encoding="utf-8")
    return text


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref", type=Path, required=True, help="output folder of the run on the 6.01 sheets")
    ap.add_argument("--new", type=Path, required=True, help="output folder of the run on the current sheets")
    ap.add_argument("--sheets-ref", type=Path, required=True)
    ap.add_argument("--sheets-new", type=Path, required=True)
    ap.add_argument("--ref-label", default="run")
    ap.add_argument("--out", type=Path, default=Path("revision/audits/r3_1_current_csd"))
    a = ap.parse_args(argv)
    a.out.mkdir(parents=True, exist_ok=True)
    sheets = sheet_rows(a.sheets_ref.expanduser(), a.sheets_new.expanduser())
    tables = compare_tables(a.ref.expanduser(), a.new.expanduser())
    sheets.to_csv(a.out / "sheets.csv", index=False)
    tables.to_csv(a.out / "tables.csv", index=False)
    print(report(a.out, sheets, tables, a.ref_label))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
