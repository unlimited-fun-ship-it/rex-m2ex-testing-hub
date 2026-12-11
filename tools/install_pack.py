#!/usr/bin/env python3
"""Install an overlay test pack into an existing mod folder.

Overlay packs only replace files under `overlay/`. Existing files are backed up
next to themselves with a timestamp suffix unless --force is used.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

DEFAULT_MATRIX = "matrix.json"


def load_matrix(path: Path) -> dict:
    if not path.is_file():
        raise SystemExit(f"matrix not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def safe_target(base: Path, relative: Path) -> Path:
    target = (base / relative).resolve()
    root = base.resolve()
    if target != root and root not in target.parents:
        raise SystemExit(f"refusing path outside mod folder: {target}")
    return target


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Install an overlay test pack into a mod folder.")
    ap.add_argument("--pack", required=True, help="Pack id from matrix.json")
    ap.add_argument("--mod-dir", required=True, help="Mod folder, e.g. .../mods/R2")
    ap.add_argument("--matrix", default=None, help="Path to matrix.json")
    ap.add_argument("--force", action="store_true", help="Overwrite without creating .bak files")
    ap.add_argument("--dry-run", action="store_true", help="Print planned copies only")
    args = ap.parse_args(argv)

    root = Path(__file__).resolve().parent.parent
    matrix_path = Path(args.matrix).resolve() if args.matrix else root / DEFAULT_MATRIX
    matrix = load_matrix(matrix_path)
    pack = next((p for p in matrix.get("packs", []) if p.get("id") == args.pack), None)
    if not pack:
        raise SystemExit(f"unknown pack: {args.pack}")
    if pack.get("install") != "overlay":
        raise SystemExit(f"pack {args.pack} is not an overlay pack")
    if not pack.get("path"):
        raise SystemExit(f"pack {args.pack} has no path (status: {pack.get('status')})")
    pack_dir = root / pack["path"]
    overlay = pack_dir / "overlay"
    if not overlay.is_dir():
        raise SystemExit(f"overlay folder missing: {overlay}")
    mod_dir = Path(args.mod_dir).resolve()
    if not mod_dir.is_dir():
        raise SystemExit(f"mod dir not found: {mod_dir}")

    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    copies: list[tuple[Path, Path]] = []
    for src in sorted(overlay.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(overlay)
        dst = safe_target(mod_dir, rel)
        copies.append((src, dst))

    if args.dry_run:
        for src, dst in copies:
            print(f"would copy {src.relative_to(root)} -> {dst}")
        return 0

    for src, dst in copies:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() and not args.force:
            backup = dst.with_name(dst.name + f".{stamp}.bak")
            shutil.copy2(dst, backup)
            print(f"backup {backup}")
        shutil.copy2(src, dst)
        print(f"copied {dst}")

    print(f"\nInstalled {args.pack} into {mod_dir}")
    print("Launch the mod normally, then follow the pack README.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
