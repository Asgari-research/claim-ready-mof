#!/usr/bin/env python3
"""R1.5 / R2.4: what the ARC-MOF metadata can support as chemical or structural holdout groups.

Reads the ARC-MOF topology, cluster and diversity files and the metal-centred RACs, and reports, for
the structures of the adsorption tasks and of the descriptor table:

- coverage: how many structures have each label, matched by name with the ``.cif`` suffix and the
  ``_repeat`` suffix of the adsorption files removed;
- topology: ``Crystalnet`` and ``likely topology``, their agreement, the number of topologies and
  the group-size distribution;
- clusters (``geo``, ``flig``, ``mc``, ``func``): number of clusters, share of negative cluster IDs
  (which look like unclustered singletons; to confirm from the ARC-MOF documentation), group sizes;
- a candidate metal label from the RAC ``mc-Z-0-all`` (for one metal type this is Z squared, so its
  square root is the atomic number; a non-integer root suggests several metal types). This reading
  of the RAC definition must be checked before it is used.

Counts and label names only; no structure names are written.

Usage (from the repository root)::

    python revision/scripts/arc_holdout_metadata.py --data-root ~/crmof_data --out revision/audits/arc_holdout_metadata
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ARC = Path("data_raw") / "arc_mof"
FILES = {
    "topology": ARC / "topology" / "all_topology_lists.csv",
    "geo_clusters": ARC / "clusters" / "geo_clusters.csv",
    "flig_clusters": ARC / "clusters" / "flig_clusters.csv",
    "mc_clusters": ARC / "clusters" / "mc_clusters.csv",
    "func_clusters": ARC / "clusters" / "func_clusters.csv",
    "mc_diverse_set": ARC / "diversity_sets" / "mc_diverse_set.csv",
    "func_diverse_set": ARC / "diversity_sets" / "func_diverse_set.csv",
}
REFERENCE = {"adsorption (post_comb_vsa_co2)": ARC / "adsorption" / "post_comb_vsa_co2.csv",
             "descriptors (racs)": ARC / "descriptors" / "racs.csv"}
SYMBOLS = ("H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr "
           "Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta "
           "W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr").split()
SIZE_BINS = [0, 1, 4, 9, 49, 499, np.inf]
SIZE_LABELS = ["1", "2-4", "5-9", "10-49", "50-499", "500+"]


def norm(s: pd.Series) -> pd.Series:
    """Structure name without ``.cif`` and without the ``_repeat`` suffix of the adsorption-task files."""
    return s.astype(str).str.strip().str.replace(r"\.cif$", "", regex=True).str.replace(r"_repeat$", "", regex=True)


def name_col(cols) -> str:
    for c in ("Name", "filename", "Filename", "name"):
        if c in cols:
            return c
    raise ValueError(f"no structure-name column in {list(cols)[:8]}")


def size_dist(groups: pd.Series) -> dict:
    sizes = groups.value_counts()
    b = pd.cut(sizes, SIZE_BINS, labels=SIZE_LABELS).value_counts().reindex(SIZE_LABELS, fill_value=0)
    return {"groups": int(sizes.size), "largest_group": int(sizes.max()) if len(sizes) else 0,
            "median_group": float(sizes.median()) if len(sizes) else 0.0,
            **{f"groups_size_{k}": int(v) for k, v in b.items()}}


def run(root: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    refs = {}
    for label, rel in REFERENCE.items():
        p = root / rel
        cols = pd.read_csv(p, nrows=0).columns
        refs[label] = set(norm(pd.read_csv(p, usecols=[name_col(cols)])[name_col(cols)]))
    cov, groups, top = [], [], []
    for key, rel in FILES.items():
        p = root / rel
        if not p.exists():
            cov.append({"file": key, "status": "missing"})
            continue
        df = pd.read_csv(p, low_memory=False)
        nc = "Name" if key == "topology" and "Name" in df.columns else name_col(df.columns)
        df["_name"] = norm(df[nc])
        dup = int(df["_name"].duplicated().sum())
        row = {"file": key, "status": "ok", "rows": len(df), "distinct_structures": int(df["_name"].nunique()),
               "duplicate_names": dup}
        names = set(df["_name"])
        for label, ref in refs.items():
            row[f"covers_{label}"] = len(ref & names)
            row[f"of_{label}"] = len(ref)
        if "Database" in df.columns:
            for k, v in df["Database"].astype(str).value_counts().items():
                row[f"database_{k}"] = int(v)
        cov.append(row)
        one = df.drop_duplicates("_name")
        if key == "topology":
            for col in [c for c in ("Crystalnet", "likely topology") if c in one.columns]:
                lab = one[col].astype(str).str.strip().replace({"": np.nan, "nan": np.nan})
                g = {"file": key, "label": col, "missing": int(lab.isna().sum()), **size_dist(lab.dropna())}
                groups.append(g)
                for name, n in lab.value_counts().head(15).items():
                    top.append({"file": key, "label": col, "value": name, "structures": int(n)})
            if {"Crystalnet", "likely topology"} <= set(one.columns):
                a, b = one["Crystalnet"].astype(str).str.strip(), one["likely topology"].astype(str).str.strip()
                groups.append({"file": key, "label": "Crystalnet == likely topology", "agree": int((a == b).sum()),
                               "disagree": int((a != b).sum())})
        elif "cluster_id" in one.columns:
            cid = pd.to_numeric(one["cluster_id"], errors="coerce")
            pos = cid[cid >= 0]
            groups.append({"file": key, "label": "cluster_id", "missing": int(cid.isna().sum()),
                           "negative_ids": int((cid < 0).sum()), "negative_ids_distinct": int(cid[cid < 0].nunique()),
                           **size_dist(pos)})
    racs = root / REFERENCE["descriptors (racs)"]
    head = pd.read_csv(racs, nrows=0).columns
    metal = pd.DataFrame()
    if "mc-Z-0-all" in head:
        r = pd.read_csv(racs, usecols=[name_col(head), "mc-Z-0-all"])
        v = pd.to_numeric(r["mc-Z-0-all"], errors="coerce")
        z = np.sqrt(v.where(v > 0))
        integer = (z - z.round()).abs() < 1e-6
        zi = z.round().where(integer)
        lab = zi.map(lambda x: SYMBOLS[int(x) - 1] if pd.notna(x) and 1 <= x <= len(SYMBOLS) else np.nan)
        metal = lab.value_counts().rename_axis("candidate_metal").rename("structures").reset_index()
        groups.append({"file": "racs mc-Z-0-all", "label": "candidate metal (sqrt integer)", "missing": int(v.isna().sum()),
                       "zero_or_negative": int((v <= 0).sum()), "non_integer_root": int((~integer & z.notna()).sum()),
                       **size_dist(lab.dropna())})
    cov_df, grp_df, top_df = pd.DataFrame(cov), pd.DataFrame(groups), pd.DataFrame(top)
    cov_df.to_csv(out / "coverage.csv", index=False)
    grp_df.to_csv(out / "group_sizes.csv", index=False)
    top_df.to_csv(out / "top_topologies.csv", index=False)
    metal.to_csv(out / "candidate_metals.csv", index=False)
    write_report(out, cov_df, grp_df, top_df, metal, refs)
    return {"files": len(cov_df), "groups": len(grp_df)}


def write_report(out, cov, grp, top, metal, refs):
    md = ["# ARC-MOF metadata for chemical and structural holdouts (R1.5, R2.4)", "",
          "Written by `revision/scripts/arc_holdout_metadata.py`. Structures are matched by name with `.cif` and the `_repeat`",
          "suffix of the adsorption files removed.",
          "Counts and label names only. Negative cluster IDs and the RAC-based metal label are interpretations to check",
          "against the ARC-MOF documentation before any holdout uses them.", "",
          "## Coverage", "", "| File | Rows | Distinct structures | Duplicate names | " +
          " | ".join(f"Covers {k}" for k in refs) + " |", "|---|---:|---:|---:|" + "---|" * len(refs)]
    for _, r in cov.iterrows():
        if r.get("status") != "ok":
            md.append(f"| {r['file']} | missing | | | " + " | " * len(refs))
            continue
        cells = [f"{int(r[f'covers_{k}']):,} of {int(r[f'of_{k}']):,}" for k in refs]
        md.append(f"| {r['file']} | {int(r['rows']):,} | {int(r['distinct_structures']):,} | {int(r['duplicate_names']):,} | " + " | ".join(cells) + " |")
    md += ["", "## Groups", "", "| File | Label | Groups | Largest | Median | Size 1 | 2-4 | 5-9 | 10-49 | 50-499 | 500+ | Other |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for _, r in grp.iterrows():
        if pd.isna(r.get("groups")):
            md.append(f"| {r['file']} | {r['label']} | | | | | | | | | | agree {int(r['agree']):,}, disagree {int(r['disagree']):,} |")
            continue
        other = []
        for k in ("missing", "negative_ids", "zero_or_negative", "non_integer_root"):
            if k in r and pd.notna(r[k]):
                other.append(f"{k.replace('_', ' ')} {int(r[k]):,}")
        md.append(f"| {r['file']} | {r['label']} | {int(r['groups']):,} | {int(r['largest_group']):,} | {r['median_group']:g} | " +
                  " | ".join(f"{int(r[f'groups_size_{k}']):,}" for k in SIZE_LABELS) + f" | {'; '.join(other)} |")
    if not top.empty:
        md += ["", "## Most common topologies", "", "| Label | Topology | Structures |", "|---|---|---:|"]
        md += [f"| {r['label']} | {r['value']} | {int(r['structures']):,} |" for _, r in top.iterrows()]
    if not metal.empty:
        md += ["", "## Candidate metal from the RAC `mc-Z-0-all` (to verify)", "", "| Metal | Structures |", "|---|---:|"]
        md += [f"| {r['candidate_metal']} | {int(r['structures']):,} |" for _, r in metal.head(25).iterrows()]
    md.append("")
    (out / "HOLDOUT_METADATA.md").write_text("\n".join(md), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("revision/audits/arc_holdout_metadata"))
    a = ap.parse_args(argv)
    res = run(a.data_root.expanduser().resolve(), a.out)
    print(f"files: {res['files']}; group summaries: {res['groups']}")
    print((a.out / "HOLDOUT_METADATA.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
