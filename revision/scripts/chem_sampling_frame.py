#!/usr/bin/env python3
"""R1.2 / R2.1: describe the sampling frame for the independent chemistry validation.

Reads the row-level chemistry-trust table of a pipeline run (``processed/trust_flags.csv``) and
writes the counts the validation protocol needs to fix its strata and sample sizes. Counts only:
no identifiers, formulas or other row content are written.

Outputs (in ``--out``):

- ``frame_by_stratum.csv``: rows and distinct identifiers per resource, trust regime, charge-balance
  status and metal class;
- ``frame_by_resource_regime.csv``: the same per resource and trust regime only;
- ``metal_count_by_resource.csv``: rows by number of metals detected (multi-metal records);
- ``evidence_coverage.csv``: share of rows with each kind of evidence observable, per resource;
- ``cross_resource_ids.csv``: identifiers that occur in one, two or more resources;
- ``allocation_examples.csv``: proportional and capped-equal allocations over resource and trust
  regime for illustrative totals, with design weights (for discussion; the protocol decides);
- ``SAMPLING_FRAME.md``: a readable summary.

Usage (from the repository root)::

    python revision/scripts/chem_sampling_frame.py --trust ~/crmof_runs/rerun_20261127_csd601/processed/trust_flags.csv \\
        --out revision/audits/chem_sampling_frame
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

COLS = ["resource", "trust_regime_row", "charge_balance_status", "metal_family_primary", "n_metals_detected",
        "primary_id", "formula_observable", "metal_observable", "oxidation_state_observable", "charge_observable",
        "curation_observable", "chemistry_trust_tier_row"]
GROUPS = {
    "alkali": "Li Na K Rb Cs Fr", "alkaline_earth": "Be Mg Ca Sr Ba Ra",
    "transition_3d": "Sc Ti V Cr Mn Fe Co Ni Cu Zn", "transition_4d": "Y Zr Nb Mo Tc Ru Rh Pd Ag Cd",
    "transition_5d": "Hf Ta W Re Os Ir Pt Au Hg", "lanthanide": "La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu",
    "actinide": "Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr", "main_group": "Al Ga In Tl Ge Sn Pb Sb Bi Po",
}
CLASS_OF = {el.lower(): g for g, els in GROUPS.items() for el in els.split()}
TOTALS = (150, 300)


def metal_class(v) -> str:
    s = str(v).strip()
    if s in ("", "nan", "not_observable"):
        return "not_observable"
    return CLASS_OF.get(s.lower(), "other")


def load(path: Path) -> pd.DataFrame:
    if path.suffix == ".parquet":
        df = pd.read_parquet(path)
        return df[[c for c in COLS if c in df.columns]]
    head = pd.read_csv(path, nrows=0).columns
    return pd.read_csv(path, usecols=[c for c in COLS if c in head], low_memory=False)


def allocate(sizes: pd.Series, total: int) -> tuple[pd.Series, pd.Series]:
    prop = (sizes / sizes.sum() * total).round().astype(int).clip(lower=0)
    prop = np.minimum(prop, sizes)
    eq = pd.Series(0, index=sizes.index)
    left, open_ = total, sizes.index.tolist()
    while left > 0 and open_:
        share = max(left // len(open_), 1)
        for k in list(open_):
            add = min(share, sizes[k] - eq[k], left)
            eq[k] += add
            left -= add
            if eq[k] >= sizes[k]:
                open_.remove(k)
            if left == 0:
                break
    return prop.astype(int), eq.astype(int)


def run(trust: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    t = load(trust)
    for c in ["trust_regime_row", "charge_balance_status"]:
        if c not in t.columns:
            t[c] = "missing_column"
    t["metal_class"] = t["metal_family_primary"].map(metal_class) if "metal_family_primary" in t else "not_observable"
    has_id = "primary_id" in t.columns
    keys = ["resource", "trust_regime_row", "charge_balance_status", "metal_class"]

    def agg(df, by):
        g = df.groupby(by, dropna=False)
        r = g.size().rename("rows").to_frame()
        if has_id:
            r["distinct_ids"] = g["primary_id"].nunique()
        return r.reset_index().sort_values(by)

    strat = agg(t, keys)
    strat.to_csv(out / "frame_by_stratum.csv", index=False)
    rr = agg(t, ["resource", "trust_regime_row"])
    rr.to_csv(out / "frame_by_resource_regime.csv", index=False)
    if "n_metals_detected" in t:
        nm = t.assign(metals=pd.to_numeric(t["n_metals_detected"], errors="coerce").fillna(0).astype(int).clip(upper=3)
                      .map({0: "0", 1: "1", 2: "2", 3: "3+"}))
        mc = nm.groupby(["resource", "metals"]).size().unstack(fill_value=0).reset_index()
    else:
        mc = pd.DataFrame()
    mc.to_csv(out / "metal_count_by_resource.csv", index=False)
    ev = [c for c in ["formula_observable", "metal_observable", "oxidation_state_observable", "charge_observable",
                      "curation_observable"] if c in t.columns]
    cov = t.groupby("resource")[ev].agg(lambda s: s.astype(str).str.lower().isin(["true", "1"]).mean()).round(4)
    cov.insert(0, "rows", t.groupby("resource").size())
    cov.reset_index().to_csv(out / "evidence_coverage.csv", index=False)
    if has_id:
        per = t.dropna(subset=["primary_id"]).groupby("primary_id")["resource"].nunique()
        cross = per.clip(upper=3).map({1: "1", 2: "2", 3: "3+"}).value_counts().rename_axis("resources").rename("distinct_ids")
        cross = cross.reset_index().sort_values("resources")
    else:
        cross = pd.DataFrame()
    cross.to_csv(out / "cross_resource_ids.csv", index=False)
    sizes = rr.set_index(["resource", "trust_regime_row"])["rows"]
    alloc = []
    for n in TOTALS:
        prop, eq = allocate(sizes, n)
        for k in sizes.index:
            alloc.append({"total": n, "resource": k[0], "trust_regime_row": k[1], "frame_rows": int(sizes[k]),
                          "proportional_n": int(prop[k]), "capped_equal_n": int(eq[k]),
                          "capped_equal_weight": round(sizes[k] / eq[k], 2) if eq[k] else None})
    al = pd.DataFrame(alloc)
    al.to_csv(out / "allocation_examples.csv", index=False)
    write_report(out, t, rr, mc, cov, cross, al, trust.name)
    return {"rows": len(t), "strata": len(strat), "resource_regimes": len(rr)}


def write_report(out, t, rr, mc, cov, cross, al, src):
    md = ["# Sampling frame for the independent chemistry validation (R1.2, R2.1)", "",
          f"Written by `revision/scripts/chem_sampling_frame.py` from `{src}` of the run named in the commit message.",
          "Counts only; no identifiers or row content. The frame is the row-level chemistry-trust table: "
          f"{len(t):,} rows" + (f", {t['primary_id'].nunique():,} distinct identifiers." if "primary_id" in t else "."), "",
          "Metal classes group `metal_family_primary` (the first metal the rules detect) by block of the periodic table.",
          "The allocation examples are for discussion only; the protocol fixes the strata, totals and weights.", "",
          "## Rows by resource and trust regime", "", "| Resource | Trust regime | Rows | Distinct IDs |", "|---|---|---:|---:|"]
    for _, r in rr.iterrows():
        md.append(f"| {r['resource']} | {r['trust_regime_row']} | {int(r['rows']):,} | {int(r.get('distinct_ids', 0)):,} |")
    md += ["", "## Charge-balance status and metal class by resource", ""]
    for col in ["charge_balance_status", "metal_class"]:
        x = t.groupby(["resource", col]).size().unstack(fill_value=0)
        md += [f"**{col}**", "", "| Resource | " + " | ".join(map(str, x.columns)) + " |",
               "|---|" + "---:|" * len(x.columns)]
        for res, row in x.iterrows():
            md.append(f"| {res} | " + " | ".join(f"{int(v):,}" for v in row) + " |")
        md.append("")
    if not mc.empty:
        md += ["## Number of metals detected per row", "", "| Resource | " + " | ".join(mc.columns[1:]) + " |",
               "|---|" + "---:|" * (len(mc.columns) - 1)]
        for _, r in mc.iterrows():
            md.append(f"| {r['resource']} | " + " | ".join(f"{int(r[c]):,}" for c in mc.columns[1:]) + " |")
        md.append("")
    md += ["## Evidence observable per row (share of rows)", "", "| Resource | Rows | " + " | ".join(cov.columns[1:]) + " |",
           "|---|---:|" + "---:|" * (len(cov.columns) - 1)]
    for res, r in cov.iterrows():
        md.append(f"| {res} | {int(r['rows']):,} | " + " | ".join(f"{r[c]:.3f}" for c in cov.columns[1:]) + " |")
    if not cross.empty:
        md += ["", "## Identifiers shared between resources", "", "| Resources containing the identifier | Distinct IDs |", "|---|---:|"]
        md += [f"| {r['resources']} | {int(r['distinct_ids']):,} |" for _, r in cross.iterrows()]
    md += ["", "## Allocation examples (resource x trust regime)", "",
           "Proportional allocation follows the frame; capped-equal gives each stratum the same number up to its size, "
           "with the design weight frame rows / sampled rows.", "",
           "| Total | Resource | Trust regime | Frame rows | Proportional | Capped equal | Weight |", "|---:|---|---|---:|---:|---:|---:|"]
    for _, r in al.iterrows():
        w = "" if pd.isna(r["capped_equal_weight"]) else f"{r['capped_equal_weight']:,}"
        md.append(f"| {r['total']} | {r['resource']} | {r['trust_regime_row']} | {r['frame_rows']:,} | {r['proportional_n']} | {r['capped_equal_n']} | {w} |")
    md.append("")
    (out / "SAMPLING_FRAME.md").write_text("\n".join(md), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trust", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("revision/audits/chem_sampling_frame"))
    a = ap.parse_args(argv)
    res = run(a.trust.expanduser(), a.out)
    print(f"frame rows: {res['rows']:,}; strata: {res['strata']}; resource x regime cells: {res['resource_regimes']}")
    print((a.out / "SAMPLING_FRAME.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
