#!/usr/bin/env python3
"""R2.6: trace the ARC-MOF ``S(g1)`` column from the paired gas files of each separation task.

Every ARC-MOF adsorption task has one file per gas of a binary mixture, for example
``post_comb_vsa_co2.csv`` and ``post_comb_vsa_n2.csv``. Each file has one row per structure and
operating condition, with the uptake of that gas (``mmol/g``, ``molc/uc``), the partial pressures of
both gases (``p(g0)``, ``p(g1)``), the pressure and fugacity of the file's own gas (``p/bar``,
``f/bar``) and a selectivity column ``S(g1)``. This script pairs the rows of the two files of a task
on structure name and condition and tests, on the source rows only:

- which gas each file describes (``p/bar`` equal to ``p(g0)`` or to ``p(g1)``);
- whether ``S(g1)`` in one file is the reciprocal of ``S(g1)`` in the other;
- whether ``S(g1)`` equals the adsorbed mole ratio divided by the gas-phase ratio,
  ``(q_own / q_other) / (p_own / p_other)``, and in which direction (own gas over the other, or
  the reverse), with partial pressures and with fugacities;
- how zero uptakes give zero, missing or infinite ``S(g1)`` values;
- which condition the first row of each structure has, within the first 120,000 rows the historical
  pipeline reads in ``light`` mode and in the whole file, because the historical join keeps the
  first row per structure.

Only counts and summary statistics are written; no source rows or structure names.

Usage (from the repository root)::

    python revision/scripts/v3_sg1_trace.py --data-root ~/crmof_data --out revision/audits/v3_sg1_trace
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

import numpy as np
import pandas as pd

TASKS = {
    "post_comb_vsa": ("co2", "n2"),
    "pre_comb_4040": ("co2", "h2"),
    "landfill": ("co2", "ch4"),
    "methane_purification": ("co2", "ch4"),
}
COLS = ["filename", "T/K", "p/bar", "f/bar", "mmol/g", "molc/uc", "S(g1)", "S(g1)_err", "p(g0)", "p(g1)"]
KEY = ["filename", "T/K", "p(g0)", "p(g1)"]
HISTORICAL_ROW_CAP = 120_000
TOLS = (1e-3, 1e-2, 5e-2)


def find_file(data_root: Path, task: str, gas: str) -> Path:
    want = re.sub(r"[-_ ]", "", f"{task}_{gas}.csv").lower()
    base = data_root / "data_raw" / "arc_mof"
    hits = [p for p in base.rglob("*.csv") if re.sub(r"[-_ ]", "", p.name).lower() == want]
    if len(hits) != 1:
        raise FileNotFoundError(f"expected one file for {task}/{gas} under {base}, found {len(hits)}")
    return hits[0]


def read(path: Path) -> pd.DataFrame:
    head = pd.read_csv(path, nrows=0).columns
    use = [c for c in COLS if c in head]
    missing = sorted(set(COLS) - set(use) - {"molc/uc", "S(g1)_err", "f/bar"})
    if missing:
        raise ValueError(f"{path.name}: missing columns {missing}")
    df = pd.read_csv(path, usecols=use, low_memory=False)
    for c in use:
        if c != "filename":
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def state(s: pd.Series) -> pd.Series:
    out = pd.Series("positive", index=s.index)
    out[s == 0] = "zero"
    out[s < 0] = "negative"
    out[np.isinf(s)] = "infinite"
    out[s.isna()] = "missing"
    return out


def within(a: pd.Series, b: pd.Series, tol: float) -> pd.Series:
    return (a - b).abs() <= tol * b.abs()


def rel_quantiles(a: pd.Series, b: pd.Series, prefix: str) -> dict:
    ok = np.isfinite(a) & np.isfinite(b) & (b != 0)
    r = ((a[ok] - b[ok]).abs() / b[ok].abs())
    q = r.quantile([0.5, 0.9, 0.99, 1.0]) if len(r) else pd.Series([np.nan] * 4, index=[0.5, 0.9, 0.99, 1.0])
    return {f"{prefix}_n": int(ok.sum()), f"{prefix}_rel_p50": q[0.5], f"{prefix}_rel_p90": q[0.9],
            f"{prefix}_rel_p99": q[0.99], f"{prefix}_rel_max": q[1.0]}


def gas_role(df: pd.DataFrame) -> str:
    p = df["p/bar"]
    g0 = within(p, df["p(g0)"], 1e-9).mean()
    g1 = within(p, df["p(g1)"], 1e-9).mean()
    if g0 == 1 and g1 < 1:
        return "g0"
    if g1 == 1 and g0 < 1:
        return "g1"
    if g0 == 1 and g1 == 1:
        return "g0_and_g1_equal"
    return f"unclear (p/bar = p(g0) in {g0:.3f}, = p(g1) in {g1:.3f} of rows)"


def file_summary(task, gas, path, df) -> dict:
    per = df.groupby("filename").size()
    s = state(df["S(g1)"])
    return {"task": task, "gas": gas.upper(), "file": path.name, "rows": len(df),
            "structures": int(per.size), "rows_per_structure": "; ".join(f"{k}: {v}" for k, v in per.value_counts().sort_index().items()),
            "conditions": int(df.groupby(["T/K", "p(g0)", "p(g1)"]).ngroups), "gas_is": gas_role(df),
            "duplicate_keys": int(df.duplicated(KEY).sum()),
            **{f"S_{k}": int((s == k).sum()) for k in ["positive", "zero", "missing", "infinite", "negative"]},
            "uptake_zero": int((df["mmol/g"] == 0).sum()), "uptake_missing": int(df["mmol/g"].isna().sum())}


def condition_rows(task, gas, df) -> pd.DataFrame:
    g = df.groupby(["T/K", "p(g0)", "p(g1)", "p/bar"]).agg(rows=("filename", "size"),
                                                           S_median=("S(g1)", "median"),
                                                           uptake_median_mmol_g=("mmol/g", "median")).reset_index()
    g.insert(0, "gas", gas.upper())
    g.insert(0, "task", task)
    return g


def first_row_kept(task, gas, df) -> pd.DataFrame:
    out = []
    for scope, part in [(f"first {HISTORICAL_ROW_CAP:,} rows", df.head(HISTORICAL_ROW_CAP)), ("whole file", df)]:
        first = part.drop_duplicates("filename", keep="first")
        c = first.groupby(["p(g0)", "p(g1)"]).size().rename("structures").reset_index()
        c.insert(0, "scope", scope)
        c.insert(0, "gas", gas.upper())
        c.insert(0, "task", task)
        c["structures_in_scope"] = len(first)
        out.append(c)
    return pd.concat(out, ignore_index=True)


def pair(task, a_gas, b_gas, a, b):
    a = a.drop_duplicates(KEY, keep=False)
    b = b.drop_duplicates(KEY, keep=False)
    m = a.merge(b, on=KEY, how="outer", suffixes=("_a", "_b"), indicator=True)
    counts = m["_merge"].value_counts()
    m = m[m["_merge"] == "both"].copy()
    rows, undefined = [], []
    for cond, g in m.groupby(["T/K", "p(g0)", "p(g1)"]):
        qa, qb = g["mmol/g_a"], g["mmol/g_b"]
        pa, pb = g["p(g0)"], g["p(g1)"]
        sa, sb = g["S(g1)_a"], g["S(g1)_b"]
        with np.errstate(divide="ignore", invalid="ignore"):
            own_a = (qa / qb) / (pa / pb)
            rev_a = (qb / qa) / (pb / pa)
            own_b = rev_a
            prod = sa * sb
            r = {"task": task, "gas_a": a_gas.upper(), "gas_b": b_gas.upper(), "T/K": cond[0],
                 "p(g0)": cond[1], "p(g1)": cond[2], "paired_rows": len(g)}
            fin = np.isfinite(sa) & np.isfinite(sb) & (sa > 0) & (sb > 0)
            r["reciprocal_testable"] = int(fin.sum())
            for t in TOLS:
                r[f"reciprocal_within_{t:g}"] = int(within(prod[fin], pd.Series(1.0, index=prod[fin].index), t).sum())
            r.update(rel_quantiles(prod[fin], pd.Series(1.0, index=prod[fin].index), "reciprocal"))
            for name, calc, obs in [("a_own_over_other", own_a, sa), ("a_other_over_own", rev_a, sa),
                                    ("b_own_over_other", own_b, sb)]:
                ok = np.isfinite(calc) & np.isfinite(obs) & (obs > 0)
                r[f"{name}_testable"] = int(ok.sum())
                for t in TOLS:
                    r[f"{name}_within_{t:g}"] = int(within(obs[ok], calc[ok], t).sum())
                r.update(rel_quantiles(obs[ok], calc[ok], name))
                err = g["S(g1)_err_a" if name.startswith("a_") else "S(g1)_err_b"] if "S(g1)_err_a" in g else None
                if err is not None:
                    ok_e = ok & err.notna()
                    r[f"{name}_err_testable"] = int(ok_e.sum())
                    r[f"{name}_within_2err"] = int(((obs[ok_e] - calc[ok_e]).abs() <= 2 * err[ok_e]).sum())
            if "f/bar_a" in g and "f/bar_b" in g:
                fa, fb = g["f/bar_a"], g["f/bar_b"]
                calc = (qa / qb) / (fa / fb)
                ok = np.isfinite(calc) & np.isfinite(sa) & (sa > 0)
                r["a_fugacity_testable"] = int(ok.sum())
                for t in TOLS:
                    r[f"a_fugacity_within_{t:g}"] = int(within(sa[ok], calc[ok], t).sum())
                r.update(rel_quantiles(sa[ok], calc[ok], "a_fugacity"))
        rows.append(r)
        u = pd.DataFrame({"uptake_a": np.where(qa == 0, "zero", np.where(qa.isna(), "missing", "positive")),
                          "uptake_b": np.where(qb == 0, "zero", np.where(qb.isna(), "missing", "positive")),
                          "S_a": state(sa).values, "S_b": state(sb).values})
        u = u.value_counts().rename("rows").reset_index()
        u = u[(u["uptake_a"] != "positive") | (u["uptake_b"] != "positive") | (u["S_a"] != "positive") | (u["S_b"] != "positive")]
        for k, v in [("task", task), ("T/K", cond[0]), ("p(g0)", cond[1]), ("p(g1)", cond[2])][::-1]:
            u.insert(0, k, v)
        undefined.append(u)
    merge_counts = {"task": task, "paired": int(counts.get("both", 0)), f"only_{a_gas}": int(counts.get("left_only", 0)),
                    f"only_{b_gas}": int(counts.get("right_only", 0))}
    und = pd.concat(undefined, ignore_index=True) if undefined else pd.DataFrame()
    return pd.DataFrame(rows), und, merge_counts


def share(n, d):
    return f"{n:,} of {d:,} ({100 * n / d:.2f} %)" if d else "none testable"


def write_report(out: Path, files, pairs, merges, kept, undefined) -> None:
    md = ["# R2.6: S(g1) traced from the paired ARC-MOF source rows", "",
          "Written by `revision/scripts/v3_sg1_trace.py`. Counts only; no source rows are stored.", "",
          "Pairs are matched on structure name, temperature, `p(g0)` and `p(g1)`. `q` is the uptake in mmol/g of",
          "the gas named; the test `(q_own / q_other) / (p_own / p_other)` uses the partial pressures in the files.",
          "Tolerances are relative; the source values are rounded to about four significant figures.", "", "## Files", "",
          "| Task | Gas | Rows | Structures | Rows per structure | Conditions | `p/bar` is | S(g1) zero / missing / infinite |",
          "|---|---|---:|---:|---|---:|---|---|"]
    for r in files:
        md.append(f"| {r['task']} | {r['gas']} | {r['rows']:,} | {r['structures']:,} | {r['rows_per_structure']} | {r['conditions']} | "
                  f"`{r['gas_is']}` | {r['S_zero']:,} / {r['S_missing']:,} / {r['S_infinite']:,} |")
    md += ["", "## Pairing", "", "| Task | Paired rows | Only in first file | Only in second file |", "|---|---:|---:|---:|"]
    for m in merges:
        v = list(m.values())
        md.append(f"| {v[0]} | {v[1]:,} | {v[2]:,} | {v[3]:,} |")
    md += ["", "## Definition and direction (tolerance 1 %)", "",
           "| Task | Condition p(g0) / p(g1) bar | S_a x S_b = 1 | S_a = (q_a/q_b)/(p_a/p_b) | S_a = (q_b/q_a)/(p_b/p_a) | S_b = (q_b/q_a)/(p_b/p_a) | S_a with fugacities |",
           "|---|---|---|---|---|---|---|"]
    for _, r in pairs.iterrows():
        fug = share(int(r.get("a_fugacity_within_0.01", 0)), int(r.get("a_fugacity_testable", 0))) if "a_fugacity_testable" in r else "n/a"
        md.append(f"| {r['task']} ({r['gas_a']}/{r['gas_b']}) | {r['p(g0)']:g} / {r['p(g1)']:g} | "
                  f"{share(int(r['reciprocal_within_0.01']), int(r['reciprocal_testable']))} | "
                  f"{share(int(r['a_own_over_other_within_0.01']), int(r['a_own_over_other_testable']))} | "
                  f"{share(int(r['a_other_over_own_within_0.01']), int(r['a_other_over_own_testable']))} | "
                  f"{share(int(r['b_own_over_other_within_0.01']), int(r['b_own_over_other_testable']))} | {fug} |")
    md += ["", "Gas a is the first gas of the task (CO2) and b the second; the Files table shows which of `p(g0)` and `p(g1)`",
           "each file's own pressure equals. Column 4 tests S(g1) of file a as",
           "selectivity of a over b; column 5 as selectivity of b over a; column 6 S(g1) of file b as selectivity of b over a.",
           "Other tolerances and the quantiles of the relative differences are in `sg1_pairs.csv`.", "",
           "## Agreement within the reported uncertainty", "",
           "Share of rows where S(g1) of file a differs from `(q_a/q_b)/(p_a/p_b)` by at most twice its reported",
           "uncertainty `S(g1)_err` (rows with a reported uncertainty only):", "",
           "| Task | Condition p(g0) / p(g1) bar | Within 2 x S(g1)_err | Within 5 % |", "|---|---|---|---|"]
    for _, r in pairs.iterrows():
        if "a_own_over_other_err_testable" in r:
            md.append(f"| {r['task']} ({r['gas_a']}/{r['gas_b']}) | {r['p(g0)']:g} / {r['p(g1)']:g} | "
                      f"{share(int(r['a_own_over_other_within_2err']), int(r['a_own_over_other_err_testable']))} | "
                      f"{share(int(r['a_own_over_other_within_0.05']), int(r['a_own_over_other_testable']))} |")
    md += ["", "## Zero and undefined values", "",
           "How S(g1) is recorded when an uptake is zero (all tasks and conditions together):", "",
           "| Uptake a | Uptake b | S(g1) in file a | S(g1) in file b | Rows |", "|---|---|---|---|---:|"]
    if len(undefined):
        u = undefined.groupby(["uptake_a", "uptake_b", "S_a", "S_b"])["rows"].sum().reset_index()
        for _, r in u.iterrows():
            md.append(f"| {r['uptake_a']} | {r['uptake_b']} | {r['S_a']} | {r['S_b']} | {int(r['rows']):,} |")
    md += ["", "Per task and condition: `sg1_undefined.csv` (rows where everything is positive and finite are left out).", "",
           "## First row per structure", "",
           "The historical join keeps the first row of each structure. Number of structures whose first row has each",
           "condition:", "", "| Task | Gas | Scope | p(g0) / p(g1) bar | Structures | Of |", "|---|---|---|---|---:|---:|"]
    for _, r in kept.iterrows():
        md.append(f"| {r['task']} | {r['gas']} | {r['scope']} | {r['p(g0)']:g} / {r['p(g1)']:g} | {r['structures']:,} | {r['structures_in_scope']:,} |")
    md += ["", "## Files in this folder", "",
           "- `sg1_files.csv`: one row per source file.",
           "- `sg1_conditions.csv`: rows and medians per file and condition.",
           "- `sg1_pairs.csv`: every test, per task and condition, at relative tolerances of 0.1 %, 1 % and 5 %.",
           "- `sg1_undefined.csv`: zero, missing and infinite cases.",
           "- `sg1_first_row_kept.csv`: the condition of the first row per structure.", ""]
    (out / "SG1_TRACE.md").write_text("\n".join(md), encoding="utf-8")


def run(data_root: Path, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    files, conds, kept, pairs, unds, merges = [], [], [], [], [], []
    for task, (ga, gb) in TASKS.items():
        pa, pb = find_file(data_root, task, ga), find_file(data_root, task, gb)
        a, b = read(pa), read(pb)
        for gas, path, df in [(ga, pa, a), (gb, pb, b)]:
            files.append(file_summary(task, gas, path, df))
            conds.append(condition_rows(task, gas, df))
            kept.append(first_row_kept(task, gas, df))
        p, u, m = pair(task, ga, gb, a, b)
        pairs.append(p)
        unds.append(u)
        merges.append(m)
    pairs_df = pd.concat(pairs, ignore_index=True)
    kept_df = pd.concat(kept, ignore_index=True)
    pd.DataFrame(files).to_csv(out / "sg1_files.csv", index=False)
    pd.concat(conds, ignore_index=True).to_csv(out / "sg1_conditions.csv", index=False)
    pairs_df.to_csv(out / "sg1_pairs.csv", index=False)
    und_df = pd.concat(unds, ignore_index=True)
    und_df.to_csv(out / "sg1_undefined.csv", index=False)
    kept_df.to_csv(out / "sg1_first_row_kept.csv", index=False)
    write_report(out, files, pairs_df, merges, kept_df, und_df)
    return {"files": len(files), "pairs": pairs_df, "merges": merges}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-root", type=Path, required=True, help="folder that contains data_raw/")
    ap.add_argument("--out", type=Path, default=Path("revision/audits/v3_sg1_trace"))
    a = ap.parse_args(argv)
    res = run(a.data_root.expanduser().resolve(), a.out)
    print(f"files traced: {res['files']}")
    print((a.out / "SG1_TRACE.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
