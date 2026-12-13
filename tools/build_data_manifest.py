#!/usr/bin/env python3
"""Write the input reconstruction manifest from a finished ``fetch_historical_inputs.py`` run.

Reads the fetch working folder (``downloads/``, ``manual/`` and ``input_verification_report.csv``),
looks up each source record (version, DOI, publication date, licence) from Zenodo, Figshare and
GitHub, and writes three files:

- ``data_manifest_sources.csv``  one row per source: where it came from, version, licence, download
  date, the archives downloaded (size, MD5, SHA-256), where they were extracted, and assumptions;
- ``data_manifest_files.csv``    one row per historical input file (509): status, expected and found
  size, SHA-256, the source and archive member it came from;
- ``DATA_MANIFEST.md``           a readable summary with unresolved issues.

No third-party data is copied; only names, sizes, checksums and record metadata.

Usage (from the repository root)::

    python tools/build_data_manifest.py --work ~/mof_fetch --out docs
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import importlib.util
import json
import urllib.request
from collections import Counter
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("fetch_historical_inputs", ROOT / "tools" / "fetch_historical_inputs.py")
fetch = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fetch)

GITHUB_API = "https://api.github.com/repos/"

# Sources fetched by hand from the CCDC (free login) and files that are not public.
EXTRA_SOURCES = [
    {"id": "csd_mof_collection", "folder": "csd_mof_collection", "kind": "manual",
     "label": "CSD MOF Collection 6.01 (4 CSV sheets)",
     "source": "CCDC CSD MOF Collection, CSD release 6.01 (copy of the historical download from the authors)",
     "licence": "CC BY-NC-SA 4.0 (stated in the collection README; not redistributed here)",
     "match": "csd_mof_collection_601",
     "assumption": "The current CCDC download is a newer CSD release whose four sheets differ in size and rows. "
                   "The historical 6.01 copy was obtained from the authors; its sizes, row counts and column "
                   "statistics equal SI Tables S1-S3. CIF files in the collection are not read by the pipeline."},
    {"id": "core_csd_modified", "folder": "csd_mof_collection", "kind": "manual",
     "label": "CoRE MOF CSD-modified files (20250227)",
     "source": "https://www.ccdc.cam.ac.uk/support-and-resources/downloads/",
     "licence": "CCDC terms (check before redistribution)",
     "match": "CSD_modified_20250227",
     "assumption": "CR_data_CSD_modified_20250227.csv and NCR_data_CSD_modified_20250227.xlsx, identified by "
                   "name and size."},
    {"id": "private_inventory", "folder": "(root)", "kind": "not_public",
     "label": "Archive inventory file (PROJECT_DATA_ARCHIVE_STRUCTURE_AND_CONTENTS.txt)",
     "source": "original author's archive", "licence": "not applicable",
     "match": "PROJECT_DATA_ARCHIVE_STRUCTURE",
     "assumption": "Private listing of the original archive. Needed only for SI Tables S0, S0b and S0c and one "
                   "S1 row."},
]

ASSUMPTIONS = {
    "arc_mof": "Version identified by matching file names, sizes and timestamps; v7 is the release with "
               "ARC-MOF_Dim.csv. Structure tarballs are not read by the pipeline and are not downloaded.",
    "core_mof_2024": "v1.1 (record 15055758), not v1.0: file sizes match v1.1.",
    "core_mof_2025": "v1.0, the two metadata JSON files only.",
    "mosaec_db": "Tables only. The CIF structures need a CSD licence and are not used by the pipeline.",
    "mofsimplify": "SciData.zip; all 55 historical files come from it.",
    "qmof": "qmof_database and qmof_thermo_database archives of Figshare version 18; archives nested inside "
            "them are not extracted.",
    "clean_data": "ARC-MOF-derived benchmark table from Asgari-research/mof-chemical-holdouts, pinned to the "
                  "commit in the URL; also deposited as Zenodo 22080792.",
}


def http_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": fetch.USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def source_id(src) -> str:
    return "clean_data" if src["kind"] == "url" else src["folder"]


def record_metadata(src, offline: bool) -> dict:
    """Version, DOI, date and licence from the hosting record (blank fields if offline)."""
    out = {"source": "", "doi": "", "version": src.get("label", ""), "published": "", "licence": ""}
    try:
        if src["kind"] == "zenodo":
            out["source"] = f"https://zenodo.org/records/{src['id']}"
            out["doi"] = f"10.5281/zenodo.{src['id']}"
            if not offline:
                m = http_json(fetch.ZENODO_API + src["id"])
                md = m.get("metadata", {})
                out.update(doi=m.get("doi") or out["doi"], version=md.get("version") or out["version"],
                           published=md.get("publication_date", ""),
                           licence=(md.get("license") or {}).get("id", ""))
        elif src["kind"] == "figshare":
            out["source"] = f"https://figshare.com/articles/dataset/{src['id']}"
            out["doi"] = f"10.6084/m9.figshare.{src['id']}.v{src['version']}"
            if not offline:
                m = http_json(f"{fetch.FIGSHARE_API}{src['id']}/versions/{src['version']}")
                out.update(doi=m.get("doi") or out["doi"], version=f"v{m.get('version', src['version'])}",
                           published=(m.get("published_date") or "")[:10],
                           licence=(m.get("license") or {}).get("name", ""))
        elif src["kind"] == "url":
            out["source"] = src["url"]
            repo = src["url"].split("github.com/")[1].split("/raw/")[0]
            out["version"] = "commit " + src["url"].split("/raw/")[1].split("/")[0]
            if not offline:
                lic = http_json(GITHUB_API + repo + "/license")
                out["licence"] = (lic.get("license") or {}).get("spdx_id", "")
    except Exception as e:  # keep going; the manifest records what could not be looked up
        out["licence"] = out["licence"] or f"not retrieved ({type(e).__name__})"
    return out


def hashes(path: Path) -> tuple[str, str]:
    md5, sha = hashlib.md5(), hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            md5.update(chunk)
            sha.update(chunk)
    return md5.hexdigest(), sha.hexdigest()


def utc_date(path: Path) -> str:
    return dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc).date().isoformat()


def downloaded_files(src, work: Path) -> list[Path]:
    if src["kind"] in ("manual", "not_public"):
        base = work / "manual" / src["folder"]
        return sorted(p for p in base.rglob("*") if p.is_file() and src["match"].lower() in str(p).lower()) if base.exists() else []
    base = work / "downloads" / src["folder"]
    if not base.exists():
        return []
    files = [p for p in base.iterdir() if p.is_file() and not p.name.endswith(".part")]
    if src["kind"] == "url":
        return [p for p in files if p.name == src["name"]]
    if src["kind"] == "figshare":
        return sorted(p for p in files if any(k in p.name.lower() for k in src["match"]))
    wanted = set(src["files"]) | set(src.get("optional_files", []))
    return sorted(p for p in files if p.name in wanted)


def file_source(rel: str) -> str:
    parts = PurePosixPath(rel).parts
    if len(parts) < 3:
        return "private_inventory"
    folder = parts[1]
    if folder == "arc_mof" and "clean_data" in rel:
        return "clean_data"
    if folder == "csd_mof_collection":
        return "csd_mof_collection" if "CSD_MOF_Collection" in rel else "core_csd_modified"
    return folder


def verify_data_root(manifest, data_root: Path, report: dict) -> dict:
    """Re-check every historical file in an existing data root (status, size, SHA-256)."""
    out = {}
    for m in manifest:
        p = data_root / m["rel"]
        prev = report.get(m["rel"], {})
        if p.exists():
            size = p.stat().st_size
            status = "OK" if size == m["size"] else "SIZE_MISMATCH"
            out[m["rel"]] = {"status": status, "found_bytes": size, "sha256": fetch.file_sha256(p),
                             "source_file": prev.get("source_file", "")}
        else:
            out[m["rel"]] = {"status": "NOT_PUBLIC" if m["rel"].startswith("PROJECT_DATA_ARCHIVE") else "MISSING",
                             "found_bytes": "", "sha256": "", "source_file": ""}
    return out


def build(work: Path, out: Path, offline: bool = False, hash_downloads: bool = True,
          data_root: Path | None = None) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    report_path = work / "input_verification_report.csv"
    with report_path.open(newline="", encoding="utf-8") as fh:
        report = {r["relative_path"]: r for r in csv.DictReader(fh)}
    manifest = fetch.load_manifest(fetch.DEFAULT_MANIFEST)
    if data_root is not None:
        report = verify_data_root(manifest, data_root, report)

    file_rows = []
    for m in manifest:
        r = report.get(m["rel"], {})
        file_rows.append({
            "relative_path": m["rel"], "source_id": file_source(m["rel"]),
            "status": (r.get("status") or "NOT_IN_REPORT").replace("_AMBIGUOUS", ""),
            "ambiguous_match": str(r.get("status", "")).endswith("_AMBIGUOUS"),
            "expected_bytes": m["size"], "found_bytes": r.get("found_bytes", ""),
            "sha256": r.get("sha256", ""), "extracted_from": r.get("source_file", ""),
        })
    counts = {}
    for row in file_rows:
        counts.setdefault(row["source_id"], Counter())[row["status"]] += 1

    sources = [dict(s, sid=source_id(s)) for s in fetch.SOURCES] + [dict(s, sid=s["id"]) for s in EXTRA_SOURCES]
    src_rows = []
    for s in sources:
        meta = record_metadata(s, offline) if s["kind"] in ("zenodo", "figshare", "url") else {
            "source": s["source"], "doi": "", "version": s["label"], "published": "", "licence": s["licence"]}
        files = downloaded_files(s, work)
        listed = []
        for p in files:
            md5, sha = hashes(p) if hash_downloads else ("", "")
            listed.append(f"{p.name} ({p.stat().st_size} B, md5 {md5}, sha256 {sha})")
        c = counts.get(s["sid"], Counter())
        src_rows.append({
            "source_id": s["sid"], "label": s["label"], "data_raw_folder": s["folder"],
            "source": meta["source"], "doi": meta["doi"], "version": meta["version"],
            "published": meta["published"], "licence": meta["licence"],
            "download_date_utc": min((utc_date(p) for p in files), default=""),
            "downloaded_files": "; ".join(listed),
            "extraction_path": "" if s["kind"] == "not_public" else f"data_raw/{s['folder']}/",
            "historical_files": sum(c.values()), "files_ok": c.get("OK", 0),
            "files_size_mismatch": c.get("SIZE_MISMATCH", 0), "files_missing": c.get("MISSING", 0),
            "files_not_public": c.get("NOT_PUBLIC", 0),
            "assumptions": s.get("assumption") or ASSUMPTIONS.get(s["sid"], ""),
        })

    def write_csv(path: Path, rows):
        with path.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    write_csv(out / "data_manifest_sources.csv", src_rows)
    write_csv(out / "data_manifest_files.csv", file_rows)

    total = Counter(r["status"] for r in file_rows)
    unresolved = [r for r in file_rows if r["status"] != "OK"]
    md = [
        "# Input data manifest",
        "",
        "The historical run read 509 table-like files from a local `<DATA_ROOT>/data_raw/` folder that is not",
        "distributed with this repository. `tools/fetch_historical_inputs.py` rebuilds that folder from the",
        "sources below, and `tools/build_data_manifest.py` wrote this manifest from that rebuild"
        + (" after re-checking every file in the data root." if data_root is not None else "."),
        "No third-party data is stored in the repository: only names, sizes, checksums and record metadata.",
        "",
        f"Result: **{total.get('OK', 0)} of {len(file_rows)} files** match the historical byte size; "
        f"{total.get('SIZE_MISMATCH', 0)} differ in size, {total.get('MISSING', 0)} are missing and "
        f"{total.get('NOT_PUBLIC', 0)} is not public.",
        "",
        "## Directory convention",
        "",
        "Pass the folder that **contains** `data_raw/` to the pipeline as `--data-root`. Keep the fetch working",
        "folder (downloads, extraction) outside it, because the pipeline profiles every table under its data root.",
        "The data root path must not contain words the historical path rules search for, such as `ion`, `ncr`,",
        "`salt`, `charged`, `check` or `valid` (see `revision/reproducibility/README.md`).",
        "",
        "```",
        "<DATA_ROOT>/data_raw/{arc_mof,core_mof_2024,core_mof_2025,csd_mof_collection,mofsimplify,mosaec_db,qmof}/",
        "```",
        "",
        "## Sources",
        "",
        "| Source | Folder | Version | DOI / location | Licence | Downloaded | Files OK / expected |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in src_rows:
        where = r["doi"] or r["source"]
        md.append(f"| {r['label']} | `{r['data_raw_folder']}` | {r['version']} | {where} | {r['licence']} | "
                  f"{r['download_date_utc']} | {r['files_ok']} / {r['historical_files']} |")
    md += ["", "Assumptions per source are in `data_manifest_sources.csv` (column `assumptions`); archive sizes,",
           "MD5 and SHA-256 in `downloaded_files`. Per-file sizes, SHA-256 and archive members are in",
           "`data_manifest_files.csv`. The historical run recorded sizes only, so files are matched by size.",
           "", "## Unresolved", ""]
    if unresolved:
        md += ["| File | Status | Expected bytes | Found bytes |", "|---|---|---:|---:|"]
        md += [f"| `{r['relative_path']}` | {r['status']} | {r['expected_bytes']} | {r['found_bytes']} |" for r in unresolved]
    else:
        md.append("None.")
    md += ["", "## Regenerate", "", "```bash",
           "python tools/fetch_historical_inputs.py --work ~/mof_fetch --data-root ~/crmof_data",
           "python tools/build_data_manifest.py --work ~/mof_fetch --data-root ~/crmof_data --out docs", "```", ""]
    (out / "DATA_MANIFEST.md").write_text("\n".join(md), encoding="utf-8")
    return {"files": dict(total), "sources": len(src_rows)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, help="the --work folder used by fetch_historical_inputs.py")
    ap.add_argument("--out", default=str(ROOT / "docs"), help="folder for the manifest files (default: docs)")
    ap.add_argument("--data-root", help="re-check sizes and SHA-256 of the files in this data root instead of "
                                        "taking them from input_verification_report.csv")
    ap.add_argument("--offline", action="store_true", help="do not look up record metadata online")
    ap.add_argument("--no-hash-downloads", action="store_true", help="skip MD5/SHA-256 of downloaded archives")
    a = ap.parse_args(argv)
    res = build(Path(a.work).expanduser().resolve(), Path(a.out).expanduser().resolve(),
                offline=a.offline, hash_downloads=not a.no_hash_downloads,
                data_root=Path(a.data_root).expanduser().resolve() if a.data_root else None)
    print(f"Wrote manifest for {res['sources']} sources; file status: {res['files']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
