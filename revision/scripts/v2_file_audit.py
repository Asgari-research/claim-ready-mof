#!/usr/bin/env python3
"""V2 file-level audit: how the classification of each input file changes with the rule variant.

For every file listed in SI Table S1 this computes resource, subtype, role and ionic context
(see ``revision/claimready_fixes/path_rules.py``) under four scenarios, using only the file paths:

``hist_neutral``   frozen rules, data installed under a neutral folder (as in reruns 3 and 4)
``hist_install``   frozen rules, data installed under a folder whose name contains ``ion``
                   (as in reruns 1 and 2, ``.../Documents/Professional/...``)
``root_relative``  frozen rules applied to the path inside the data root
``corrected``      root-relative rules with the token-aware ionic test and no ``ncr`` keyword

Rows are counted from ``true_rows`` (or ``n_profiled_rows``) in the S1 table, and every summary
uses the same denominators: all 509 files and all their rows, broken down by the archived resource.
The ionic context only affects files that produce chemistry-trust rows, so file and row counts
for ``ionic_context`` are upper bounds; the corrected runner gives the effect on the trust table.

Usage (from the repository root)::

    python revision/scripts/v2_file_audit.py --out revision/audits/v2_file_audit
    python revision/scripts/v2_file_audit.py --s1 RUN/tables/si/SI_Table_S1_complete_file_level_profile.csv --out DIR
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "revision"))
from claimready_fixes.path_rules import classify  # noqa: E402

SRC = ROOT / "src" / "chemistry_ready_mof_analysis_pipeline_v2_2_claim_ready_sciml_visual_final.py"
S1 = ROOT / "reproduce" / "figures" / "data" / "si" / "SI_Table_S1_complete_file_level_profile.csv"
NEUTRAL_ROOT = "/data/mof_inputs"
INSTALL_ROOT = "/home/user/Documents/Professional/MOFML/Data"
FIELDS = ("resource", "resource_subtype", "role", "ionic_context")
SCENARIOS = {
    "hist_neutral": (NEUTRAL_ROOT, "historical"),
    "hist_install": (INSTALL_ROOT, "historical"),
    "root_relative": (INSTALL_ROOT, "root_relative"),
    "corrected": (INSTALL_ROOT, "corrected"),
}
COMPARISONS = {
    "install_folder_effect": ("hist_neutral", "hist_install"),
    "root_relative_vs_neutral": ("hist_neutral", "root_relative"),
    "corrected_vs_root_relative": ("root_relative", "corrected"),
}


def load_historical():
    name = "historical_pipeline"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, SRC)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def audit(s1: pd.DataFrame, hist) -> pd.DataFrame:
    rows = []
    rel = s1["relative_path"].astype(str).str.replace("\\", "/", regex=False)
    nrows = pd.to_numeric(s1.get("true_rows"), errors="coerce")
    if "n_profiled_rows" in s1:
        nrows = nrows.fillna(pd.to_numeric(s1["n_profiled_rows"], errors="coerce"))
    for i, r in enumerate(rel):
        rec = {"relative_path": r, "rows": int(nrows.iloc[i]) if pd.notna(nrows.iloc[i]) else 0,
               "archived_resource": s1["resource"].iloc[i], "archived_role": s1["role"].iloc[i]}
        for name, (root, variant) in SCENARIOS.items():
            out = classify(hist, f"{root}/{r}", root, variant)
            rec.update({f"{name}__{k}": v for k, v in out.items()})
        rows.append(rec)
    return pd.DataFrame(rows)


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for comp, (a, b) in COMPARISONS.items():
        for field in FIELDS:
            changed = df[f"{a}__{field}"] != df[f"{b}__{field}"]
            for res, g in df.groupby("archived_resource"):
                ch = changed.loc[g.index]
                out.append({"comparison": comp, "field": field, "resource": res,
                            "files_total": len(g), "files_changed": int(ch.sum()),
                            "rows_total": int(g["rows"].sum()), "rows_changed": int(g.loc[ch, "rows"].sum())})
            out.append({"comparison": comp, "field": field, "resource": "All",
                        "files_total": len(df), "files_changed": int(changed.sum()),
                        "rows_total": int(df["rows"].sum()), "rows_changed": int(df.loc[changed, "rows"].sum())})
    s = pd.DataFrame(out)
    s["files_changed_pct"] = (100 * s["files_changed"] / s["files_total"]).round(2)
    s["rows_changed_pct"] = (100 * s["rows_changed"] / s["rows_total"].where(s["rows_total"] > 0)).round(2)
    return s


def transitions(df: pd.DataFrame, a: str, b: str, field: str) -> pd.DataFrame:
    t = df[df[f"{a}__{field}"] != df[f"{b}__{field}"]]
    return (t.groupby(["archived_resource", f"{a}__{field}", f"{b}__{field}"])
             .agg(files=("relative_path", "size"), rows=("rows", "sum")).reset_index()
             .rename(columns={f"{a}__{field}": "from", f"{b}__{field}": "to"}))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--s1", default=str(S1), help="SI Table S1 file-level profile (default: archived table)")
    ap.add_argument("--out", required=True, help="output folder")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    hist = load_historical()
    df = audit(pd.read_csv(a.s1, low_memory=False), hist)
    df.to_csv(out / "v2_file_classification.csv", index=False)
    summary = summarise(df)
    summary.to_csv(out / "v2_summary_by_resource.csv", index=False)
    lines = ["# V2 file-level classification audit", "",
             f"Files: {len(df)}; rows: {int(df['rows'].sum()):,}. Source: `{Path(a.s1).name}`.", "",
             "Sanity check: the frozen rules under a neutral folder reproduce the archived resource for "
             f"{int((df['hist_neutral__resource'] == df['archived_resource']).sum())} of {len(df)} files and the archived role for "
             f"{int((df['hist_neutral__role'] == df['archived_role']).sum())} of {len(df)} files.", ""]
    for comp in COMPARISONS:
        s = summary[(summary.comparison == comp) & (summary.resource == "All")]
        lines += [f"## {comp}", "", "| Field | Files changed | Rows changed |", "|---|---:|---:|"]
        lines += [f"| {r.field} | {r.files_changed} of {r.files_total} ({r.files_changed_pct}%) | "
                  f"{r.rows_changed:,} of {r.rows_total:,} ({r.rows_changed_pct}%) |" for r in s.itertuples()]
        lines.append("")
        for field in ("role", "ionic_context"):
            t = transitions(df, *COMPARISONS[comp], field)
            if len(t):
                t.to_csv(out / f"v2_transitions_{comp}_{field}.csv", index=False)
                lines += [f"Changes in `{field}`:", "", "| Resource | From | To | Files | Rows |", "|---|---|---|---:|---:|"]
                lines += [f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} | {r[4]:,} |" for r in t.itertuples(index=False)]
                lines.append("")
    lines += ["Per-resource counts with the same denominators: `v2_summary_by_resource.csv`. Per-file decisions: "
              "`v2_file_classification.csv`.", ""]
    (out / "V2_FILE_AUDIT.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:4]))
    print(f"Wrote {out / 'V2_FILE_AUDIT.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
