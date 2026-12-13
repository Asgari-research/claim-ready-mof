"""Path-independent versions of the historical file-classification rules (R1.2, R3.4).

The frozen pipeline (``src/``) decides four things about each input file from its path:
``resource_of``, ``resource_subtype_of``, ``role_of`` and, inside ``row_flags``, whether the file
is an ionic context. All four search the *absolute* path for substrings, so the result depends on
the folder the data is installed in (see ``revision/reproducibility/README.md``).

This module evaluates the same rules in three variants without editing ``src/``:

``historical``
    The frozen functions applied to the path as given (absolute path).
``root_relative``
    The frozen functions applied to the path *inside* the data root. Identical rules, so the
    only change is that the install folder can no longer affect the result. The ionic test is
    still the historical substring rule, including ``ncr``.
``corrected``
    ``root_relative`` for resource, subtype and role, and the token-aware ionic rule without
    ``ncr`` (``ionic_context.is_ionic_context``) for the ionic context.

The frozen module is passed in as ``hist`` so that this file never imports ``src/`` itself.
"""
from __future__ import annotations

from pathlib import Path, PurePosixPath
from typing import Dict, Union

from .ionic_context import DEFAULT_KEYWORDS, historical_is_ionic_context, is_ionic_context

VARIANTS = ("historical", "root_relative", "corrected")
PathLike = Union[str, Path]


def inside_root(path: PathLike, root: PathLike | None) -> str:
    """Path relative to ``root`` with ``/`` separators; the path unchanged if it is not inside ``root``."""
    p = str(path).replace("\\", "/")
    if root is None:
        return p
    r = str(root).replace("\\", "/").rstrip("/") + "/"
    return p[len(r):] if p.lower().startswith(r.lower()) else p


def classify(hist, path: PathLike, root: PathLike | None, variant: str) -> Dict[str, object]:
    """Resource, subtype, role and ionic context of one file under one variant."""
    if variant not in VARIANTS:
        raise ValueError(f"variant must be one of {VARIANTS}")
    full = str(path).replace("\\", "/")
    if variant == "historical":
        p = PurePosixPath(full)
        ionic = historical_is_ionic_context(full)
    else:
        rel = inside_root(full, root)
        p = PurePosixPath(rel)
        ionic = historical_is_ionic_context(rel) if variant == "root_relative" else is_ionic_context(rel, DEFAULT_KEYWORDS)
    return {"resource": hist.resource_of(p), "resource_subtype": hist.resource_subtype_of(p),
            "role": hist.role_of(p), "ionic_context": bool(ionic)}
