#!/usr/bin/env python3
"""R3.4: do file classifications depend on where the data folder is installed?

Classifies every file listed in SI Table S1 under several install roots, including roots whose names
contain the historical trigger substrings (``ion``, ``ncr``, ``salt``, ``charged``) and a Windows-style
root, and counts, for each rule variant and field, the files whose label differs from the label under
a neutral root. A path-independent rule gives zero differences for every root.

Usage (from the repository root)::

    python revision/scripts/v2_root_invariance.py --out revision/audits/v2_root_invariance
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "revision"))
sys.path.insert(0, str(ROOT / "revision" / "scripts"))
from claimready_fixes.path_rules import VARIANTS, classify  # noqa: E402
from v2_file_audit import S1, load_historical  # noqa: E402

NEUTRAL = "/data/mof_inputs"
ROOTS = [
    NEUTRAL,
    "/home/user/Documents/Professional/MOFML/Data",
    "/srv/ionic_salts/charged_frameworks",
    "/mnt/ncr_collection/adsorption_station",
    "C:\\Users\\Ionela\\Salt Lake Station\\MOF data",
]
FIELDS = ("resource", "resource_subtype", "role", "ionic_context")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--s1", type=Path, default=S1)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    hist = load_historical()
    s1 = pd.read_csv(a.s1, low_memory=False)
    rel = s1["relative_path"].astype(str).str.replace("\\", "/", regex=False).tolist()
    labels = {}
    for variant in VARIANTS:
        for root in ROOTS:
            sep = "\\" if "\\" in root else "/"
            labels[(variant, root)] = [classify(hist, root + sep + r.replace("/", sep), root, variant) for r in rel]
    rows = []
    for variant in VARIANTS:
        base = labels[(variant, NEUTRAL)]
        for root in ROOTS[1:]:
            cur = labels[(variant, root)]
            for f in FIELDS:
                rows.append({"variant": variant, "root": root, "field": f, "files": len(rel),
                             "files_differing_from_neutral_root": sum(b[f] != c[f] for b, c in zip(base, cur))})
    res = pd.DataFrame(rows)
    a.out.mkdir(parents=True, exist_ok=True)
    res.to_csv(a.out / "root_invariance.csv", index=False)
    piv = res.pivot_table(index=["variant", "field"], columns="root", values="files_differing_from_neutral_root").reset_index()
    lines = ["# Install-root invariance of the file classification (R3.4)", "",
             f"{len(rel)} files from SI Table S1, each classified under {len(ROOTS)} install roots. Cells give the number of files",
             f"whose label differs from the label under the neutral root `{NEUTRAL}`.", "",
             "| Variant | Field | " + " | ".join(f"`{r}`" for r in ROOTS[1:]) + " |",
             "|---|---|" + "---:|" * (len(ROOTS) - 1)]
    for _, r in piv.iterrows():
        lines.append(f"| {r['variant']} | {r['field']} | " + " | ".join(str(int(r[c])) for c in ROOTS[1:]) + " |")
    ok = res[res.variant != "historical"].files_differing_from_neutral_root.sum() == 0
    lines += ["", "Root-relative and corrected rules: " + ("no file changes label under any root." if ok else "SOME FILES CHANGE LABEL; see root_invariance.csv.")]
    (a.out / "ROOT_INVARIANCE.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
