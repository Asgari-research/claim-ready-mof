#!/usr/bin/env python3
"""Run the frozen pipeline and record how tied predictions affect the ranking metrics (E1, R1.4).

43 of the 60,000 values of SI Table S6 differ between the archived Windows run and every Linux
rerun. All are ranking metrics (top-k recovery and NDCG) of HistGradientBoosting. ``topk()`` and
``ndcg()`` in the frozen code select the top k with ``np.argsort``, whose order among equal values is
not fixed, so when several test structures share the prediction (or target value) at the top-k cut-off,
the metric depends on the sort implementation.

This runner loads the frozen file as a module and wraps ``topk`` and ``ndcg``. Each wrapper returns the
frozen value unchanged, so every output of the run is the same as an unpatched run, and also writes one
diagnostic row per call to ``<out-dir>/tie_check/tie_diagnostics.csv``:

* the model, table, target, split and repeat of the call (read from the caller's variables);
* n, k, the number of predictions and target values tied at the cut-off;
* the metric under a stable sort, the exact minimum and maximum of top-k recovery over all orders of
  the tied predictions (when the target has no tie at its cut-off), and the minimum, maximum and mean
  over 200 random tie orders of both predictions and targets.

``src/`` is not edited. Usage (from the repository root)::

    python revision/scripts/tie_check_runner.py -- --data-root ~/crmof_data --out-dir OUT \
        --save-mode balanced --ram-mode light --comprehensive-level thorough --n-jobs 1 --random-seed 42 --force
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "chemistry_ready_mof_analysis_pipeline_v2_2_claim_ready_sciml_visual_final.py"
N_RANDOM = 200
FIELDS = ["feature_source", "source_table", "feature_table", "target_column", "model", "split_type", "repeat", "metric",
          "n", "k", "value_frozen", "value_stable", "pred_ties_at_cutoff", "pred_needed_from_ties", "target_ties_at_cutoff",
          "target_needed_from_ties", "unique_predictions", "exact_min", "exact_max", "random_min", "random_max", "random_mean"]


def load_pipeline():
    spec = importlib.util.spec_from_file_location("tiecheck_pipeline", SRC)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["tiecheck_pipeline"] = mod
    spec.loader.exec_module(mod)
    return mod


def cutoff(v: np.ndarray, k: int):
    t = np.sort(v)[::-1][k - 1]
    above = int((v > t).sum())
    tied = int((v == t).sum())
    return t, above, tied, k - above


def topk_value(y_order, p_order, k):
    return len(set(y_order[-k:]) & set(p_order[-k:])) / k


def ndcg_value(y, order_desc, k):
    gain = y - np.nanmin(y)
    ideal = np.argsort(y)[::-1][:k]
    disc = np.log2(np.arange(2, k + 2))
    den = np.sum(gain[ideal] / disc)
    return float(np.sum(gain[order_desc[:k]] / disc) / den) if den > 0 else np.nan


class Recorder:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.fh = open(path, "w", newline="")
        self.w = csv.DictWriter(self.fh, fieldnames=FIELDS)
        self.w.writeheader()
        self.rng = np.random.default_rng(20261214)

    def context(self):
        f = sys._getframe(3).f_locals
        return {"feature_source": "descriptor_joined" if "feature_tag" in f else "table_local",
                "source_table": f.get("label", ""), "feature_table": f.get("feature_tag", ""),
                "target_column": f.get("target", ""), "model": f.get("mn", ""),
                "split_type": f.get("split", ""), "repeat": f.get("rep", "")}

    def record(self, metric, y, p, frac, frozen):
        y = np.asarray(y, dtype=float)
        p = np.asarray(p, dtype=float)
        n = len(y)
        row = self.context()
        row.update(metric=metric, n=n, value_frozen=frozen)
        if n == 0 or np.isnan(y).any() or np.isnan(p).any():
            self.w.writerow(row)
            return
        k = max(1, int(math.ceil(frac * n)))
        _, ap, tp, needp = cutoff(p, k)
        _, ay, ty, needy = cutoff(y, k)
        row.update(k=k, pred_ties_at_cutoff=tp, pred_needed_from_ties=needp, target_ties_at_cutoff=ty,
                   target_needed_from_ties=needy, unique_predictions=int(len(np.unique(p))))
        if metric == "ndcg_10pct":
            row["value_stable"] = ndcg_value(y, np.argsort(-p, kind="stable"), k)
            amb = len(np.unique(p[np.argsort(-p, kind="stable")[:k]])) < k or tp > needp
        else:
            row["value_stable"] = topk_value(np.argsort(y, kind="stable"), np.argsort(p, kind="stable"), k)
            amb = tp > needp or ty > needy
            if ty <= needy:
                top_y = set(np.argsort(y)[-k:])
                tp_cut = np.sort(p)[::-1][k - 1]
                A = set(np.flatnonzero(p > tp_cut))
                B = set(np.flatnonzero(p == tp_cut))
                base = len(A & top_y)
                bt = len(B & top_y)
                row["exact_min"] = (base + max(0, needp - (len(B) - bt))) / k
                row["exact_max"] = (base + min(needp, bt)) / k
        if amb:
            vals = []
            for _ in range(N_RANDOM):
                ry = np.lexsort((self.rng.random(n), y))
                rp = np.lexsort((self.rng.random(n), p))
                vals.append(ndcg_value(y, rp[::-1], k) if metric == "ndcg_10pct" else topk_value(ry, rp, k))
            row.update(random_min=float(np.min(vals)), random_max=float(np.max(vals)), random_mean=float(np.mean(vals)))
        self.w.writerow(row)
        self.fh.flush()


def patch(mod, rec: Recorder):
    orig_topk, orig_ndcg = mod.topk, mod.ndcg
    names = {0.01: "top_1pct_recovery", 0.05: "top_5pct_recovery", 0.1: "top_10pct_recovery"}

    def topk(y, p, frac):
        v = orig_topk(y, p, frac)
        try:
            rec.record(names.get(round(frac, 2), f"top_{frac}"), y, p, frac, v)
        except Exception as e:
            print(f"tie-check: recording failed: {e}", file=sys.stderr)
        return v

    def ndcg(y, p, frac=.1):
        v = orig_ndcg(y, p, frac)
        try:
            rec.record("ndcg_10pct", y, p, frac, v)
        except Exception as e:
            print(f"tie-check: recording failed: {e}", file=sys.stderr)
        return v

    mod.topk, mod.ndcg = topk, ndcg


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    pipe_args = argv[argv.index("--") + 1:] if "--" in argv else argv
    out = Path(pipe_args[pipe_args.index("--out-dir") + 1]).expanduser()
    mod = load_pipeline()
    rec = Recorder(out / "tie_check" / "tie_diagnostics.csv")
    patch(mod, rec)
    (out / "tie_check" / "tie_check.json").write_text(json.dumps(
        {"wrapped": ["topk", "ndcg"], "returns": "frozen values unchanged", "random_tie_orders": N_RANDOM,
         "src": str(SRC.relative_to(ROOT))}, indent=2))
    print("Tie check: topk and ndcg wrapped; frozen values returned unchanged", flush=True)
    return mod.main(pipe_args) or 0


if __name__ == "__main__":
    raise SystemExit(main())
