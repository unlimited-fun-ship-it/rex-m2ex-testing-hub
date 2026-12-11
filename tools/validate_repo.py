#!/usr/bin/env python3
"""Validate matrix.json, pack manifests and repository layout."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOWED_STATUS = {"passed", "failed", "needs-test", "planned", "blocked"}
ALLOWED_ENGINE = {"rex", "m2ex"}
MAX_FILE_MB = 5


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    mpath = ROOT / "matrix.json"
    if not mpath.is_file():
        fail("matrix.json missing")
    matrix = json.loads(mpath.read_text(encoding="utf-8"))
    if matrix.get("schema") != 1:
        fail("matrix.json schema must be 1")
    packs = matrix.get("packs", [])
    if not isinstance(packs, list) or not packs:
        fail("matrix.json has no packs")
    ids = set()
    for pack in packs:
        pid = pack.get("id")
        if not pid or pid in ids:
            fail(f"missing/duplicate pack id: {pid!r}")
        ids.add(pid)
        if pack.get("engine") not in ALLOWED_ENGINE:
            fail(f"{pid}: bad engine")
        if pack.get("status") not in ALLOWED_STATUS:
            fail(f"{pid}: bad status")
        if pack.get("path"):
            pdir = ROOT / pack["path"]
            if not pdir.is_dir():
                fail(f"{pid}: path does not exist: {pdir}")
            manifest = pdir / "pack.json"
            if not manifest.is_file():
                fail(f"{pid}: pack.json missing")
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if data.get("id") != pid:
                fail(f"{pid}: pack.json id mismatch")
            if data.get("install") == "overlay":
                overlay = pdir / "overlay"
                if not overlay.is_dir():
                    fail(f"{pid}: overlay folder missing")
                if not any(overlay.rglob("*")):
                    fail(f"{pid}: overlay is empty")
    for path in ROOT.rglob("*"):
        if ".git" in path.parts or not path.is_file():
            continue
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > MAX_FILE_MB:
            fail(f"file over {MAX_FILE_MB} MB in git: {path} ({size_mb:.1f} MB)")
    print(f"OK: {len(packs)} packs, matrix schema 1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
