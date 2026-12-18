#!/usr/bin/env python3
"""Summarise a tie-check run: are the 43 archived S6 values within the range that tied predictions allow?

Reads ``<run>/tie_check/tie_diagnostics.csv`` (from ``tie_check_runner.py``) and the list of S6 values that
differ from the archive (``revision/reproducibility/v8_omp4/diffs_vs_archive/SI_Table_S6_complete_model_results.csv``).
For each differing value it reports the frozen value of this run, the range over tie orders, and whether the
archived value lies in that range. It also reports how often ties at the cut-off occur, by model.

Usage (from the repository root)::

    python revision/scripts/tie_check_report.py --run OUT --out revision/audits/s6_tie_check
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DIFFS = ROOT / "revision" / "reproducibility" / "v8_omp4" / "diffs_vs_archive" / "SI_Table_S6_complete_model_results.csv"
KEYS = ["feature_source", "source_table", "target_column", "model", "split_type", "repeat", "metric"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--diffs", type=Path, default=DIFFS)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    d = pd.read_csv(a.run.expanduser() / "tie_check" / "tie_diagnostics.csv", low_memory=False)
    d["repeat"] = pd.to_numeric(d["repeat"], errors="coerce")
    d["lo"] = d[["exact_min", "random_min"]].min(axis=1)
    d["hi"] = d[["exact_max", "random_max"]].max(axis=1)
    d["lo"] = d["lo"].fillna(d["value_frozen"])
    d["hi"] = d["hi"].fillna(d["value_frozen"])
    d["tie_sensitive"] = d["hi"] > d["lo"] + 1e-12

    x = pd.read_csv(a.diffs)
    x["metric"] = x["kind"].str.replace("value differs: ", "", regex=False).str.strip()
    x["feature_source"] = np.where(x["feature_source"].astype(str).str.startswith("descriptor"), "descriptor_joined", "table_local")
    x["repeat"] = pd.to_numeric(x["repeat"], errors="coerce")
    m = x.merge(d, on=KEYS, how="left", suffixes=("", "_diag"))
    m["matches_rerun"] = np.isclose(m["value_frozen"], m["rerun"], rtol=0, atol=1e-12)
    m = m.sort_values("matches_rerun", ascending=False).drop_duplicates(subset=KEYS + ["archived"], keep="first")
    m["archived_in_tie_range"] = (m["archived"] >= m["lo"] - 1e-12) & (m["archived"] <= m["hi"] + 1e-12)
    cols = KEYS + ["archived", "rerun", "value_frozen", "value_stable", "lo", "hi", "pred_ties_at_cutoff",
                   "pred_needed_from_ties", "target_ties_at_cutoff", "unique_predictions", "n", "k", "archived_in_tie_range"]
    a.out.mkdir(parents=True, exist_ok=True)
    m[cols].to_csv(a.out / "s6_differences_vs_tie_range.csv", index=False)
    prev = d.groupby("model").agg(calls=("metric", "size"), tie_sensitive=("tie_sensitive", "sum")).reset_index()
    prev["share"] = prev["tie_sensitive"] / prev["calls"]
    prev.to_csv(a.out / "tie_prevalence_by_model.csv", index=False)

    found = int(m["value_frozen"].notna().sum())
    same = int(m["matches_rerun"].sum())
    inside = int(m["archived_in_tie_range"].sum())
    lines = ["# S6 tie check", "",
             f"Diagnostics: {len(d):,} metric calls from `{a.run.name}`.",
             f"Differing S6 values: {len(x)}; matched to a diagnostic row: {found}; frozen value equal to the rerun value: {same}.",
             f"Archived value inside the range allowed by tied predictions or targets: **{inside} of {len(x)}**.", "",
             "## Ties at the top-k cut-off, by model", "", "| Model | Metric calls | Tie-sensitive | Share |", "|---|---:|---:|---:|"]
    for _, r in prev.iterrows():
        lines.append(f"| {r.model} | {r.calls:,} | {int(r.tie_sensitive):,} | {r.share:.1%} |")
    lines += ["", "Per-value details: `s6_differences_vs_tie_range.csv`. A value is tie-sensitive when some order of the tied",
              "predictions or targets at the cut-off gives a different metric (exact bounds for top-k recovery when the target",
              "has no tie at its cut-off; otherwise the range over 200 random tie orders, which is a lower bound on the full range)."]
    (a.out / "S6_TIE_CHECK.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
