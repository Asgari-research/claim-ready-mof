"""Tests for revision/scripts/csd_release_compare.py on synthetic runs and sheets."""
import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("csd_release_compare", ROOT / "revision" / "scripts" / "csd_release_compare.py")
cr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cr)


def make_run(base: Path, n_rows: int, value: float):
    (base / "tables").mkdir(parents=True)
    (base / "source_data").mkdir(parents=True)
    pd.DataFrame({"resource": ["A", "B"], "score": [1.0, 2.0]}).to_csv(base / "tables" / "same.csv", index=False)
    pd.DataFrame({"resource": [f"r{i}" for i in range(n_rows)], "score": [value] * n_rows}).to_csv(
        base / "source_data" / "changed.csv", index=False)


def make_sheets(base: Path, ids):
    base.mkdir(parents=True)
    for name in cr.SHEETS:
        pd.DataFrame({"Refcode": ids, "x": range(len(ids))}).to_csv(base / name, index=False)


def test_report_counts_tables_and_identifiers(tmp_path):
    make_run(tmp_path / "ref", 3, 1.0)
    make_run(tmp_path / "new", 4, 1.5)
    (tmp_path / "ref" / "tables" / "ml_only.csv").write_text("a,b\n1,2\n")
    (tmp_path / "ref" / "tables" / "empty.csv").write_text("")
    (tmp_path / "new" / "tables" / "empty.csv").write_text("\n")
    make_sheets(tmp_path / "s601", ["AAA", "BBB", "CCC"])
    make_sheets(tmp_path / "snow", ["AAA", "BBB", "DDD", "EEE"])
    out = tmp_path / "out"
    assert cr.main(["--ref", str(tmp_path / "ref"), "--new", str(tmp_path / "new"), "--sheets-ref", str(tmp_path / "s601"),
                    "--sheets-new", str(tmp_path / "snow"), "--out", str(out)]) == 0
    t = pd.read_csv(out / "tables.csv").set_index("table")
    assert t.loc["tables/same.csv", "status"] == "IDENTICAL"
    assert t.loc["source_data/changed.csv", "status"] == "DIFFERENT"
    assert t.loc["tables/ml_only.csv", "status"] == "ONLY_IN_REFERENCE"
    assert t.loc["tables/empty.csv", "status"] == "EMPTY_IN_BOTH"
    s = pd.read_csv(out / "sheets.csv")
    assert (s.ids_shared == 2).all() and (s.ids_only_6_01 == 1).all() and (s.ids_only_current == 2).all()
    text = (out / "CSD_RELEASE_COMPARISON.md").read_text()
    for code in ("AAA", "DDD", "r3"):
        assert code not in text and code not in (out / "tables.csv").read_text() + (out / "sheets.csv").read_text()
