"""Tests for tools/build_data_manifest.py on a fake fetch folder (offline)."""
from __future__ import annotations

import csv
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def bm():
    spec = importlib.util.spec_from_file_location("build_data_manifest", ROOT / "tools" / "build_data_manifest.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture()
def work(bm, tmp_path):
    w = tmp_path / "fetch"
    (w / "downloads" / "arc_mof").mkdir(parents=True)
    (w / "downloads" / "arc_mof" / "RACs.csv").write_bytes(b"abc")
    (w / "downloads" / "arc_mof" / "clean_data.zip").write_bytes(b"zip")
    (w / "downloads" / "arc_mof" / "unrelated.txt").write_bytes(b"x")
    (w / "manual" / "csd_mof_collection").mkdir(parents=True)
    (w / "manual" / "csd_mof_collection" / "csd_mof_collection_601.zip").write_bytes(b"f")
    (w / "manual" / "csd_mof_collection" / "CSD_MOF_Collection.zip").write_bytes(b"newer")
    rows = []
    for m in bm.fetch.load_manifest(bm.fetch.DEFAULT_MANIFEST):
        status = "OK"
        if "CSD_MOF_Collection" in m["rel"] and "details" in m["rel"]:
            status = "SIZE_MISMATCH"
        if m["rel"].startswith("PROJECT_DATA_ARCHIVE"):
            status = "NOT_PUBLIC"
        rows.append({"relative_path": m["rel"], "status": status, "expected_bytes": m["size"],
                     "found_bytes": m["size"] if status == "OK" else 1, "source_file": "x", "sha256": "0" * 64})
    with (w / "input_verification_report.csv").open("w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)
    return w


def read(path):
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def test_manifest_files_and_sources(bm, work, tmp_path):
    res = bm.build(work, tmp_path / "out", offline=True)
    files = read(tmp_path / "out" / "data_manifest_files.csv")
    sources = {r["source_id"]: r for r in read(tmp_path / "out" / "data_manifest_sources.csv")}
    assert len(files) == 509
    assert res["files"] == {"OK": 507, "SIZE_MISMATCH": 1, "NOT_PUBLIC": 1}
    assert sum(int(r["historical_files"]) for r in sources.values()) == 509
    assert sources["clean_data"]["historical_files"] == "1"
    assert sources["clean_data"]["version"].startswith("commit cf6ca6f")
    assert sources["arc_mof"]["doi"] == "10.5281/zenodo.16802743"
    assert "RACs.csv (3 B, md5 900150983cd24fb0d6963f7d28e17f72" in sources["arc_mof"]["downloaded_files"]
    assert "unrelated" not in sources["arc_mof"]["downloaded_files"]
    assert "csd_mof_collection_601.zip" in sources["csd_mof_collection"]["downloaded_files"]
    assert "CSD_MOF_Collection.zip" not in sources["csd_mof_collection"]["downloaded_files"]
    assert sources["private_inventory"]["files_not_public"] == "1"


def test_markdown_lists_unresolved_files(bm, work, tmp_path):
    bm.build(work, tmp_path / "out", offline=True)
    md = (tmp_path / "out" / "DATA_MANIFEST.md").read_text()
    assert "**507 of 509 files**" in md
    assert "Framework details.csv` | SIZE_MISMATCH" in md
    assert "PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt` | NOT_PUBLIC" in md


def test_file_source_assignment(bm):
    assert bm.file_source("data_raw/arc_mof/clean_data/clean_data.csv") == "clean_data"
    assert bm.file_source("data_raw/arc_mof/RACs.csv") == "arc_mof"
    assert bm.file_source("data_raw/csd_mof_collection/x/CSD_MOF_Collection/Charged frameworks.csv") == "csd_mof_collection"
    assert bm.file_source("data_raw/csd_mof_collection/CR_data_CSD_modified_20250227.csv") == "core_csd_modified"
    assert bm.file_source("PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt") == "private_inventory"


def test_data_root_is_rechecked(bm, work, tmp_path):
    root = tmp_path / "data"
    manifest = bm.fetch.load_manifest(bm.fetch.DEFAULT_MANIFEST)
    csd = [m for m in manifest if "Framework details" in m["rel"]][0]
    p = root / csd["rel"]
    p.parent.mkdir(parents=True)
    p.write_bytes(b"0" * csd["size"])
    res = bm.build(work, tmp_path / "out", offline=True, data_root=root)
    files = {r["relative_path"]: r for r in read(tmp_path / "out" / "data_manifest_files.csv")}
    assert files[csd["rel"]]["status"] == "OK"
    assert len(files[csd["rel"]]["sha256"]) == 64
    assert res["files"]["MISSING"] == 507 and res["files"]["NOT_PUBLIC"] == 1
    assert "re-checking every file" in (tmp_path / "out" / "DATA_MANIFEST.md").read_text()
