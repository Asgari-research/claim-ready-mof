"""Tests for tools/write_acquisition_file.py and docs/ACQUISITION.yaml (R3.1)."""
import csv
import importlib.util
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("write_acquisition_file", ROOT / "tools" / "write_acquisition_file.py")
wa = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wa)


def test_file_is_current():
    assert wa.main(["--check"]) == 0


def test_every_source_and_file_is_covered():
    text = (ROOT / "docs" / "ACQUISITION.yaml").read_text(encoding="utf-8")
    rows = list(csv.DictReader((ROOT / "docs" / "data_manifest_sources.csv").open(encoding="utf-8")))
    for r in rows:
        assert f'- id: "{r["source_id"]}"' in text
    assert "historical_input_files: 509" in text
    folder_files = sum(int(n) for n in re.findall(r"files: (\d+)\}", text))
    assert folder_files == 509


def test_access_and_manual_steps():
    text = (ROOT / "docs" / "ACQUISITION.yaml").read_text(encoding="utf-8")
    blocks = {m.group(1): m.group(0) for m in re.finditer(r'  - id: "([^"]+)"[\s\S]*?(?=\n  - id: |\Z)', text)}
    assert "access: manual" in blocks["csd_mof_collection"] and "manual_steps:\n      - " in blocks["csd_mof_collection"]
    assert "access: not_public" in blocks["private_inventory"]
    assert "access: automatic" in blocks["arc_mof"] and "Zenodo record 16802743" in blocks["arc_mof"]
    for sha in re.findall(r'sha256: "([^"]*)"', text):
        assert re.fullmatch(r"[0-9a-f]{64}", sha)


def test_no_local_paths():
    text = (ROOT / "docs" / "ACQUISITION.yaml").read_text(encoding="utf-8")
    assert "/home/" not in text and "Users" not in text


def test_parses_as_yaml():
    yaml = pytest.importorskip("yaml")
    d = yaml.safe_load((ROOT / "docs" / "ACQUISITION.yaml").read_text(encoding="utf-8"))
    assert sum(s["historical_files"] for s in d["sources"]) == 509
    assert all(s["access"] in {"automatic", "manual", "not_public"} for s in d["sources"])


def test_readme_lists_every_dataset_with_version_source_and_date():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    block = readme.split(wa.START, 1)[1].split(wa.END, 1)[0]
    rows = list(csv.DictReader((ROOT / "docs" / "data_manifest_sources.csv").open(encoding="utf-8")))
    for r in rows:
        line = next(l for l in block.splitlines() if l.startswith(f"| {r['label']} |"))
        if r["doi"]:
            assert f"https://doi.org/{r['doi']}" in line
        assert (r["download_date_utc"] or "not recorded") in line
    assert readme.index(wa.END) < readme.index(wa.ANCHOR)
