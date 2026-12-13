"""Tests for revision/claimready_fixes/path_rules.py."""
from __future__ import annotations

import pytest

from claimready_fixes.path_rules import classify, inside_root

REL = "data_raw/qmof/qmof_database/qmof.csv"


def test_inside_root_handles_both_separators():
    assert inside_root(r"C:\Users\x\proj\data_raw\a.csv", r"C:\Users\x\proj") == "data_raw/a.csv"
    assert inside_root("/home/u/data/data_raw/a.csv", "/home/u/data/") == "data_raw/a.csv"
    assert inside_root("/elsewhere/a.csv", "/home/u/data") == "/elsewhere/a.csv"


@pytest.mark.parametrize("root", ["/home/u/Documents/Professional/MOFML/Data", "/home/u/crmof_data", r"C:\Users\s\Desktop"])
def test_root_relative_and_corrected_do_not_depend_on_install_folder(historical, root):
    path = f"{root}/{REL}"
    for variant in ("root_relative", "corrected"):
        assert classify(historical, path, root, variant) == classify(historical, f"/x/{REL}", "/x", variant)


def test_historical_variant_reproduces_the_install_folder_effect(historical):
    root = "/home/u/Documents/Professional/MOFML/Data"
    out = classify(historical, f"{root}/{REL}", root, "historical")
    assert out["ionic_context"] is True
    assert out["role"] == "curation_or_validation"
    neutral = classify(historical, f"/home/u/crmof_data/{REL}", "/home/u/crmof_data", "historical")
    assert neutral["ionic_context"] is False and neutral["role"] == "quantum_properties"


def test_corrected_drops_ncr_but_keeps_ion_tokens(historical):
    ncr = "data_raw/core_mof_2024/NCR_data_2024.csv"
    ion = "data_raw/core_mof_2024/ion/structures.csv"
    assert classify(historical, ncr, None, "root_relative")["ionic_context"] is True
    assert classify(historical, ncr, None, "corrected")["ionic_context"] is False
    assert classify(historical, ion, None, "corrected")["ionic_context"] is True


def test_unknown_variant_is_rejected(historical):
    with pytest.raises(ValueError):
        classify(historical, REL, None, "other")
