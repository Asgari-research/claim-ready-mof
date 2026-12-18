"""R3.4: the input-layout document matches the rules, and the rules behave as it says."""
import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "revision"))
sys.path.insert(0, str(ROOT / "revision" / "scripts"))
from claimready_fixes.path_rules import classify  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "revision" / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


DOC = _load("input_layout_doc")
HIST = sys.modules["v2_file_audit"].load_historical()


def test_document_is_up_to_date():
    assert DOC.main(["--check"]) == 0


def test_unknown_names_get_default_labels():
    for p in ["data_raw/new_source/table.csv", "notes/readme.txt"]:
        for variant in ("root_relative", "corrected"):
            c = classify(HIST, "/data/" + p, "/data", variant)
            assert c["resource"] == "Other/unknown" and c["role"] == "general_metadata" and not c["ionic_context"]


def test_neutral_extra_folder_level_changes_no_label():
    rel = pd.read_csv(DOC.S1, low_memory=False)["relative_path"].astype(str).str.replace("\\", "/", regex=False)
    for r in rel:
        parts = r.split("/")
        if len(parts) < 3 or parts[0] != "data_raw":
            continue
        moved = "/".join(parts[:2] + ["v7"] + parts[2:])
        assert classify(HIST, "/data/" + r, "/data", "corrected") == classify(HIST, "/data/" + moved, "/data", "corrected"), r


def test_misleading_folder_name_changes_role_as_documented():
    plain = classify(HIST, "/data/data_raw/arc_mof/clean_data/clean_data.csv", "/data", "corrected")
    noted = classify(HIST, "/data/data_raw/arc_mof/adsorption_notes/clean_data.csv", "/data", "corrected")
    assert plain["role"] == "general_metadata" and noted["role"] == "adsorption_targets"
