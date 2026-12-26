"""The tie-check wrappers return the frozen metric values and measure the tie range correctly."""
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "revision" / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _frozen_topk(y, p, frac):
    n = len(y); k = max(1, int(math.ceil(frac * n)))
    return len(set(np.argsort(y)[-k:]) & set(np.argsort(p)[-k:])) / k


def _frozen_ndcg(y, p, frac=.1):
    n = len(y); k = max(1, int(math.ceil(frac * n))); gain = y - np.nanmin(y)
    order = np.argsort(p)[::-1][:k]; ideal = np.argsort(y)[::-1][:k]; disc = np.log2(np.arange(2, k + 2))
    den = np.sum(gain[ideal] / disc)
    return float(np.sum(gain[order] / disc) / den) if den > 0 else np.nan


class _Mod:
    topk = staticmethod(_frozen_topk)
    ndcg = staticmethod(_frozen_ndcg)


def test_wrappers_return_frozen_values_and_bound_ties(tmp_path):
    T = _load("tie_check_runner")
    mod = _Mod()
    rec = T.Recorder(tmp_path / "d.csv")
    T.patch(mod, rec)

    def run_ml():
        label, target, mn, split, rep = "tbl", "S(g1)", "hgb", "random", 0
        rng = np.random.default_rng(1)
        y = rng.normal(size=500)
        p = np.round(y + rng.normal(scale=.5, size=500), 1)
        return y, p, [mod.topk(y, p, .05), mod.topk(y, p, .10), mod.ndcg(y, p, .10)]

    y, p, got = run_ml()
    rec.fh.close()
    assert got == [_frozen_topk(y, p, .05), _frozen_topk(y, p, .10), _frozen_ndcg(y, p, .10)]
    d = pd.read_csv(tmp_path / "d.csv")
    assert list(d.metric) == ["top_5pct_recovery", "top_10pct_recovery", "ndcg_10pct"]
    assert (d.source_table == "tbl").all() and (d.model == "hgb").all()
    t = d[d.metric != "ndcg_10pct"]
    assert ((t.exact_min <= t.value_frozen) & (t.value_frozen <= t.exact_max)).all()
    assert ((t.exact_min <= t.random_min + 1e-12) & (t.random_max <= t.exact_max + 1e-12)).all()


def test_root_invariance_audit_passes(tmp_path):
    R = _load("v2_root_invariance")
    assert R.main(["--out", str(tmp_path)]) == 0
    res = pd.read_csv(tmp_path / "root_invariance.csv")
    assert res[res.variant != "historical"].files_differing_from_neutral_root.sum() == 0
    assert res[res.variant == "historical"].files_differing_from_neutral_root.sum() > 0
