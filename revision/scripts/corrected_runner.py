#!/usr/bin/env python3
"""Run the frozen pipeline with path-independent file-classification rules (V2 sensitivity).

The file ``src/chemistry_ready_mof_analysis_pipeline_v2_2_claim_ready_sciml_visual_final.py`` is
not edited. It is loaded as a module, and four of its live functions are replaced in memory
before ``main()`` runs:

``resource_of``, ``resource_subtype_of``, ``role_of``
    evaluated on the path inside ``--data-root`` (both variants);
``row_flags``
    the ionic-context line is replaced by the historical substring rule on the path inside the
    data root (``--variant root_relative``) or by the token-aware rule without ``ncr``
    (``--variant corrected``). The rest of ``row_flags`` is the frozen code.

All other arguments are passed to the pipeline unchanged. A ``rule_variant.json`` file in the
output folder records the variant and the replaced functions.

Usage (from the repository root)::

    python revision/scripts/corrected_runner.py --variant corrected -- \
        --data-root ~/crmof_data --out-dir ~/crmof_runs/v2_corrected --skip-ml --no-zip \
        --save-mode balanced --ram-mode light --comprehensive-level thorough --n-jobs 1 --random-seed 42 --force
"""
from __future__ import annotations

import argparse
import importlib.util
import inspect
import json
import sys
import textwrap
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "revision"))
from claimready_fixes.ionic_context import DEFAULT_KEYWORDS, historical_is_ionic_context, is_ionic_context  # noqa: E402
from claimready_fixes.path_rules import inside_root  # noqa: E402

SRC = ROOT / "src" / "chemistry_ready_mof_analysis_pipeline_v2_2_claim_ready_sciml_visual_final.py"
IONIC_LINE = "ionic=any(k in str(p).lower() for k in ['ion','charged','salt','ncr'])"


def load_pipeline():
    name = "corrected_pipeline"  # separate module, so the unpatched frozen module is never altered
    spec = importlib.util.spec_from_file_location(name, SRC)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def patch(mod, data_root: Path, variant: str) -> dict:
    root = str(data_root.expanduser().resolve())

    def rel(p):
        return PurePosixPath(inside_root(p, root))

    for fname in ("resource_of", "resource_subtype_of", "role_of"):
        orig = getattr(mod, fname)

        def wrapped(p, _orig=orig):
            return _orig(rel(p))
        wrapped.__name__ = fname
        setattr(mod, fname, wrapped)

    if variant == "root_relative":
        mod._dp_ionic = lambda p: historical_is_ionic_context(inside_root(p, root))
    else:
        mod._dp_ionic = lambda p: is_ionic_context(inside_root(p, root), DEFAULT_KEYWORDS)
    src = textwrap.dedent(inspect.getsource(mod.row_flags))
    if src.count(IONIC_LINE) != 1:
        raise RuntimeError("the ionic line in row_flags was not found exactly once; the frozen source has changed")
    exec(compile(src.replace(IONIC_LINE, "ionic=_dp_ionic(p)"), str(SRC), "exec"), mod.__dict__)
    return {"variant": variant, "data_root": root,
            "replaced": ["resource_of", "resource_subtype_of", "role_of", "row_flags (ionic line only)"],
            "ionic_keywords": sorted(DEFAULT_KEYWORDS) if variant == "corrected" else ["ion", "charged", "salt", "ncr"],
            "ionic_test": "whole-token match inside the data root" if variant == "corrected" else "substring inside the data root"}


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--" not in argv:
        sys.exit("usage: corrected_runner.py --variant {root_relative,corrected} -- <pipeline arguments>")
    k = argv.index("--")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--variant", choices=["root_relative", "corrected"], required=True)
    a = ap.parse_args(argv[:k])
    pipe_args = argv[k + 1:]
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--data-root", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    known, _ = p.parse_known_args(pipe_args)
    mod = load_pipeline()
    record = patch(mod, known.data_root, a.variant)
    out = known.out_dir.expanduser()
    out.mkdir(parents=True, exist_ok=True)
    (out / "rule_variant.json").write_text(json.dumps(record, indent=2))
    print(f"Rule variant: {a.variant}; replaced {', '.join(record['replaced'])}", flush=True)
    return mod.main(pipe_args)


if __name__ == "__main__":
    raise SystemExit(main())
