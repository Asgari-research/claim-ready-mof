"""Tests for chem_sampling_frame.py and arc_holdout_metadata.py on synthetic inputs."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "revision" / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


fr = _load("chem_sampling_frame")
ho = _load("arc_holdout_metadata")


def test_sampling_frame_counts_and_allocation(tmp_path):
    rng = np.random.default_rng(0)
    n = 400
    t = pd.DataFrame({
        "resource": rng.choice(["A", "B", "C"], n, p=[0.7, 0.2, 0.1]),
        "trust_regime_row": rng.choice(["validated", "uncertain_unobservable"], n),
        "charge_balance_status": rng.choice(["not_observable", "neutral_or_balanced"], n),
        "metal_family_primary": rng.choice(["Zn", "Cu", "La", "not_observable", "Xx"], n),
        "n_metals_detected": rng.choice([0, 1, 2, 4], n),
        "primary_id": [f"ID{i % 300}" for i in range(n)],
        "formula_observable": True, "metal_observable": rng.choice([True, False], n),
        "oxidation_state_observable": False, "charge_observable": False, "curation_observable": True,
    })
    p = tmp_path / "trust_flags.csv"
    t.to_csv(p, index=False)
    out = tmp_path / "out"
    res = fr.run(p, out)
    s = pd.read_csv(out / "frame_by_stratum.csv")
    assert s["rows"].sum() == n and res["rows"] == n
    assert set(s["metal_class"]) <= {"transition_3d", "lanthanide", "not_observable", "other"}
    al = pd.read_csv(out / "allocation_examples.csv")
    for total, g in al.groupby("total"):
        assert g["capped_equal_n"].sum() == min(total, n)
        assert (g["capped_equal_n"] <= g["frame_rows"]).all()
    text = (out / "SAMPLING_FRAME.md").read_text() + "".join(f.read_text() for f in out.glob("*.csv"))
    assert "ID12" not in text


def test_holdout_metadata_coverage_and_metal(tmp_path):
    root = tmp_path / "data"
    arc = root / "data_raw" / "arc_mof"
    names = [f"DB0-m{i}_pcu" for i in range(30)]
    (arc / "adsorption").mkdir(parents=True)
    pd.DataFrame({"filename": [n + "_repeat" for n in names] * 2, "p/bar": [0.15] * 30 + [0.015] * 30}).to_csv(arc / "adsorption" / "post_comb_vsa_co2.csv", index=False)
    (arc / "descriptors").mkdir(parents=True)
    z = [30] * 20 + [29] * 9 + [0]
    mcz = [v * v for v in z]
    mcz[5] = 30 * 30 + 0.5
    pd.DataFrame({"filename": names, "mc-Z-0-all": mcz}).to_csv(arc / "descriptors" / "racs.csv", index=False)
    (arc / "topology").mkdir(parents=True)
    topo = ["pcu"] * 20 + ["pts"] * 5
    pd.DataFrame({"Name": [n + ".cif" for n in names[:25]], "filename": topo, "Crystalnet": topo[:-1] + ["dia"],
                  "likely topology": topo}).to_csv(arc / "topology" / "all_topology_lists.csv", index=False)
    (arc / "clusters").mkdir(parents=True)
    pd.DataFrame({"filename": [n + ".cif" for n in names], "cluster_id": [1] * 10 + [2] * 10 + list(range(-10, 0)),
                  "Database": "ARC-MOF"}).to_csv(arc / "clusters" / "mc_clusters.csv", index=False)
    out = tmp_path / "out"
    ho.run(root, out)
    cov = pd.read_csv(out / "coverage.csv").set_index("file")
    assert cov.loc["topology", "covers_adsorption (post_comb_vsa_co2)"] == 25
    assert cov.loc["mc_clusters", "covers_descriptors (racs)"] == 30
    assert cov.loc["geo_clusters", "status"] == "missing"
    g = pd.read_csv(out / "group_sizes.csv")
    mc = g[g.file == "mc_clusters"].iloc[0]
    assert mc["negative_ids"] == 10 and mc["groups"] == 2
    agree = g[g.label == "Crystalnet == likely topology"].iloc[0]
    assert agree["agree"] == 24 and agree["disagree"] == 1
    m = pd.read_csv(out / "candidate_metals.csv").set_index("candidate_metal")["structures"]
    assert m["Zn"] == 19 and m["Cu"] == 9
    text = (out / "HOLDOUT_METADATA.md").read_text()
    assert "DB0-m1" not in text
