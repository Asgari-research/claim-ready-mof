"""Tests for revision/scripts/corrected_runner.py (no pipeline run)."""
from __future__ import annotations


def test_corrected_runner_patches_without_editing_src(tmp_path):
    import importlib.util
    import hashlib
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    src = root / "src" / "chemistry_ready_mof_analysis_pipeline_v2_2_claim_ready_sciml_visual_final.py"
    before = hashlib.sha256(src.read_bytes()).hexdigest()
    spec = importlib.util.spec_from_file_location("corrected_runner", root / "revision" / "scripts" / "corrected_runner.py")
    cr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cr)
    mod = cr.load_pipeline()
    data_root = tmp_path / "Professional" / "data"
    rec = cr.patch(mod, data_root, "corrected")
    p = data_root / "data_raw" / "qmof" / "qmof.csv"
    assert mod.role_of(p) == "quantum_properties"
    assert mod._dp_ionic(p) is False
    assert mod._dp_ionic(data_root / "data_raw" / "core_mof_2024" / "NCR_data.csv") is False
    import pandas as pd
    cfg = mod.parse(["--data-root", str(data_root), "--out-dir", str(tmp_path / "out")])
    df = pd.DataFrame({"refcode": ["AAA", "BBB"], "net_charge": [1.0, 0.0]})
    flags = mod.row_flags(df, p, cfg)
    assert list(flags["likely_ionic_context_from_file"]) == [False, False]
    assert list(flags["charge_balance_status"]) == ["nonzero_charge_uncertain", "neutral_or_balanced"]
    assert list(flags["role"]) == ["quantum_properties"] * 2
    assert rec["variant"] == "corrected"
    assert hashlib.sha256(src.read_bytes()).hexdigest() == before
