#!/usr/bin/env python3
"""R1.2: reconcile the file-level V2 audit with the row-level chemistry-trust table.

The file audit (``revision/audits/v2_file_audit``) finds 163 files whose ionic context changes under
the corrected rule, but only two resources change in the chemistry-trust table of the corrected-rule
run. This script explains the difference file by file, using the chemistry-trust table of a run with
the frozen rules (rerun 4):

* which of the 163 files are scanned by the chemistry-trust stage at all, and how many rows each
  contributes (the stage scans only prioritised resources and roles, with a row cap per file);
* whether the rows of the scanned files add up to the row changes seen in the corrected-rule run;
* the charge status of those rows, which decides whether the ionic flag can change any label.

Usage (from the repository root)::

    python revision/scripts/v2_trust_reconciliation.py \
        --trust ~/crmof_runs/rerun_20261127_csd601/processed/trust_flags.csv \
        --data-root ~/crmof_data --out revision/audits/v2_reconciliation
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "revision" / "audits" / "v2_file_audit" / "v2_file_classification.csv"
XTAB = ROOT / "revision" / "audits" / "v2_sensitivity" / "v2_trust_status_by_resource.csv"


def rel(p: str, root: str) -> str:
    s = str(p).replace("\\", "/")
    r = root.replace("\\", "/").rstrip("/") + "/"
    return s[len(r):] if s.startswith(r) else s


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--trust", type=Path, required=True)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--audit", type=Path, default=AUDIT)
    ap.add_argument("--xtab", type=Path, default=XTAB)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    root = str(a.data_root.expanduser().resolve())

    cols = ["source_file", "file_path", "resource", "likely_ionic_context_from_file", "charge_balance_status", "trust_regime_row"]
    head = pd.read_csv(a.trust.expanduser(), nrows=0).columns
    t = pd.read_csv(a.trust.expanduser(), usecols=[c for c in cols if c in head], low_memory=False)
    au = pd.read_csv(a.audit)
    if "file_path" in t.columns:
        t["relative_path"] = t["file_path"].map(lambda s: rel(s, root))
    else:
        names = au.assign(name=au["relative_path"].str.split("/").str[-1])
        unique = names.drop_duplicates("name", keep=False).set_index("name")["relative_path"]
        t["relative_path"] = t["source_file"].map(unique).fillna(t["source_file"])
    au["changed"] = au["root_relative__ionic_context"].astype(bool) & ~au["corrected__ionic_context"].astype(bool)

    per = t.groupby("relative_path").agg(trust_rows=("source_file", "size"),
                                         trust_resource=("resource", "first"),
                                         ionic_flag_true_rows=("likely_ionic_context_from_file", lambda s: int(s.astype(str).str.lower().eq("true").sum())),
                                         charge_observable_rows=("charge_balance_status", lambda s: int((s != "not_observable").sum()))).reset_index()
    m = au.merge(per, on="relative_path", how="outer", indicator=True)
    unmatched = m[m["_merge"] == "right_only"]
    m = m[m["_merge"] != "right_only"].drop(columns="_merge")
    for c in ["trust_rows", "ionic_flag_true_rows", "charge_observable_rows"]:
        m[c] = m[c].fillna(0).astype(int)
    m["scanned"] = m["trust_rows"] > 0
    a.out.mkdir(parents=True, exist_ok=True)
    keep = ["relative_path", "archived_resource", "archived_role", "rows", "changed", "scanned", "trust_rows",
            "ionic_flag_true_rows", "charge_observable_rows"]
    m[keep].sort_values(["changed", "scanned", "archived_resource"], ascending=[False, False, True]).to_csv(a.out / "file_reconciliation.csv", index=False)

    ch = m[m["changed"]]
    by = ch.groupby("archived_resource").agg(files_changed=("relative_path", "size"), file_rows=("rows", "sum"),
                                             files_scanned=("scanned", "sum"), trust_rows=("trust_rows", "sum"),
                                             trust_rows_ionic_true=("ionic_flag_true_rows", "sum"),
                                             trust_rows_charge_observable=("charge_observable_rows", "sum")).reset_index()
    tot = by.drop(columns="archived_resource").sum()
    by.to_csv(a.out / "reconciliation_by_resource.csv", index=False)

    expected = None
    if a.xtab.exists():
        x = pd.read_csv(a.xtab)
        x = x[(x.field == "likely_ionic_context_from_file") & (x.value.astype(str).str.lower() == "true")]
        expected = int(-(x["change"].clip(upper=0)).sum())

    lines = ["# Reconciliation of the V2 file audit with the chemistry-trust table (R1.2)", "",
             f"Chemistry-trust table: `{a.trust.name}` from the frozen-rule run ({len(t):,} rows, {t['relative_path'].nunique()} source files).",
             f"Files whose ionic context changes under the corrected rule: {int(m['changed'].sum())} (file audit).", "",
             "| Resource | Files changed | Rows in files | Files scanned by the trust stage | Trust rows from those files | of which ionic in frozen run | of which charge observable |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for _, r in by.iterrows():
        lines.append(f"| {r.archived_resource} | {r.files_changed} | {int(r.file_rows):,} | {r.files_scanned} | {r.trust_rows:,} | {r.trust_rows_ionic_true:,} | {r.trust_rows_charge_observable:,} |")
    lines.append(f"| **Total** | {int(tot.files_changed)} | {int(tot.file_rows):,} | {int(tot.files_scanned)} | {int(tot.trust_rows):,} | {int(tot.trust_rows_ionic_true):,} | {int(tot.trust_rows_charge_observable):,} |")
    lines += ["", f"Trust rows from changed files that were ionic in the frozen run: {int(tot.trust_rows_ionic_true):,}."]
    if expected is not None:
        ok = expected == int(tot.trust_rows_ionic_true)
        lines.append(f"Ionic-to-not-ionic row changes observed in the corrected-rule run (v2_sensitivity): {expected:,}. "
                     + ("These agree, so every changed trust row is accounted for by a changed file." if ok else "THESE DIFFER; check file_reconciliation.csv."))
    lines.append(f"Trust-table source files not found in the file audit: {len(unmatched)}.")
    (a.out / "RECONCILIATION.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
