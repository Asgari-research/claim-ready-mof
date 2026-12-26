"""Tests for revision/scripts/v3_sg1_trace.py on synthetic paired ARC-MOF files."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("v3_sg1_trace", ROOT / "revision" / "scripts" / "v3_sg1_trace.py")
tr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tr)

CONDS = {"post_comb_vsa": ((0.15, 0.75), (0.015, 0.075)), "pre_comb_4040": ((16, 24), (0.4, 0.6)),
         "landfill": ((3.2, 4.4), (0.26, 0.01)), "methane_purification": ((1, 9), (0.1, 0.9))}


def write_task(base: Path, task: str, ga: str, gb: str, n: int, rng, zero_first: bool):
    rows_a, rows_b = [], []
    for i in range(n):
        for p0, p1 in CONDS[task]:
            qa = 0.0 if (zero_first and i == 0) else float(rng.uniform(0.1, 5))
            qb = float(rng.uniform(0.01, 1))
            sa = (qa / qb) / (p0 / p1)
            sb = np.nan if qa == 0 else (qb / qa) / (p1 / p0)
            common = {"filename": f"m{i}", "T/K": 298.0, "p(g0)": p0, "p(g1)": p1}
            rows_a.append({**common, "p/bar": p0, "f/bar": p0 * 0.999, "mmol/g": qa, "molc/uc": qa * 2, "S(g1)": float(f"{sa:.4g}"), "S(g1)_err": 0.01 * sa + 0.1})
            rows_b.append({**common, "p/bar": p1, "f/bar": p1 * 0.999, "mmol/g": qb, "molc/uc": qb * 2, "S(g1)": sb if np.isnan(sb) else float(f"{sb:.4g}"), "S(g1)_err": 0.1})
    pd.DataFrame(rows_a).to_csv(base / f"{task}_{ga}.csv", index=False)
    pd.DataFrame(rows_b).to_csv(base / f"{task}_{gb}.csv", index=False)


@pytest.fixture()
def data_root(tmp_path):
    base = tmp_path / "data" / "data_raw" / "arc_mof" / "adsorption"
    base.mkdir(parents=True)
    rng = np.random.default_rng(3)
    for task, (ga, gb) in tr.TASKS.items():
        write_task(base, task, ga, gb, 50, rng, zero_first=(task == "post_comb_vsa"))
    return tmp_path / "data"


def test_definition_direction_and_reciprocal(data_root, tmp_path):
    res = tr.run(data_root, tmp_path / "out")
    p = res["pairs"]
    assert res["files"] == 8
    assert (p["paired_rows"] == 50).all()
    assert (p["reciprocal_within_0.01"] == p["reciprocal_testable"]).all()
    assert (p["a_own_over_other_within_0.01"] == p["a_own_over_other_testable"]).all()
    assert (p["b_own_over_other_within_0.01"] == p["b_own_over_other_testable"]).all()
    assert (p["a_other_over_own_within_0.01"] < p["a_other_over_own_testable"]).all()
    assert (p["a_own_over_other_within_2err"] == p["a_own_over_other_err_testable"]).all()
    report = (tmp_path / "out" / "SG1_TRACE.md").read_text()
    assert "Within 2 x S(g1)_err" in report and "| zero | positive | zero | missing |" in report


def test_zero_uptake_cases_and_roles(data_root, tmp_path):
    tr.run(data_root, tmp_path / "out")
    f = pd.read_csv(tmp_path / "out" / "sg1_files.csv")
    post = f[f.task == "post_comb_vsa"].set_index("gas")
    assert post.loc["CO2", "gas_is"] == "g0" and post.loc["N2", "gas_is"] == "g1"
    assert post.loc["CO2", "S_zero"] == 2 and post.loc["N2", "S_missing"] == 2
    u = pd.read_csv(tmp_path / "out" / "sg1_undefined.csv")
    z = u[(u.task == "post_comb_vsa") & (u.uptake_a == "zero")]
    assert set(z.S_a) == {"zero"} and set(z.S_b) == {"missing"} and z.rows.sum() == 2


def test_first_row_kept_and_no_names(data_root, tmp_path):
    tr.run(data_root, tmp_path / "out")
    k = pd.read_csv(tmp_path / "out" / "sg1_first_row_kept.csv")
    post = k[(k.task == "post_comb_vsa") & (k.gas == "CO2")]
    assert post.groupby("scope")["structures"].sum().eq(50).all()
    assert set(post["p(g0)"]) == {0.15}
    for f in (tmp_path / "out").iterdir():
        assert "m17" not in f.read_text()
