#!/usr/bin/env python3
"""Detect an installed REX/M2EX build and recommend matching test packs.

No third-party dependencies. Reads the build watermark embedded in the exe
(the same string used by the crash reporter) and falls back to system.log.txt.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

DEFAULT_MATRIX = "matrix.json"
DEFAULT_MATRIX_URL = (
    "https://raw.githubusercontent.com/unlimited-fun-ship-it/"
    "rex-m2ex-testing-hub/main/matrix.json"
)
BUILD_RE = re.compile(rb"development\s+x(?:64|86)\s+([0-9a-fA-F]{7,40})")
GIT_RE = re.compile(rb"git:\s*([0-9a-fA-F]{7,40})")
DATE_RE = re.compile(rb"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}\s+\d{4})")

# Offline "More works" list: sibling REX/M2EX projects from the same account.
# Hardcoded on purpose — printing it makes no network calls. Edit this tuple to update.
MORE_WORKS: tuple[tuple[str, str, str], ...] = (
    ("m2tw-build-tool", "https://github.com/unlimited-fun-ship-it/m2tw-build-tool",
     "Build pipeline, launcher and PyQt5 Build Manager for REX/M2EX."),
    ("rex-m2ex-menu-campaign-battle-ui-editor",
     "https://github.com/unlimited-fun-ship-it/rex-m2ex-menu-campaign-battle-ui-editor",
     "Menu, campaign and battle UI editor for REX/M2EX."),
    ("rex-m2ex-save-editor", "https://github.com/unlimited-fun-ship-it/rex-m2ex-save-editor",
     "Standalone campaign save editor for REX and M2EX."),
    ("totalwar-script-converter", "https://github.com/unlimited-fun-ship-it/totalwar-script-converter",
     "Converts classic Total War / REX campaign scripts to Squirrel."),
    ("rex-squirrel-guide", "https://github.com/unlimited-fun-ship-it/rex-squirrel-guide",
     "Squirrel/Quirrel scripting guide for the REX community patch."),
    ("squirrel-api-documentation", "https://github.com/unlimited-fun-ship-it/squirrel-api-documentation",
     "Squirrel/Quirrel API documentation parser."),
)
ALL_PROJECTS_URL = "https://github.com/unlimited-fun-ship-it?tab=repositories"


def format_more_works() -> str:
    lines = ["More works (REX/M2EX projects by unlimited-fun-ship-it):"]
    for name, url, description in MORE_WORKS:
        lines.append(f"  {name} - {description}")
        lines.append(f"    {url}")
    lines.append(f"All my public projects: {ALL_PROJECTS_URL}")
    return "\n".join(lines)


def load_matrix(path: str | None, offline: bool) -> tuple[dict, str]:
    if path:
        p = Path(path)
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8")), str(p.resolve())
        raise SystemExit(f"matrix not found: {p}")
    here = Path(__file__).resolve().parent.parent / DEFAULT_MATRIX
    if here.exists():
        return json.loads(here.read_text(encoding="utf-8")), str(here)
    if offline:
        raise SystemExit("matrix.json not found and --offline was requested")
    try:
        with urllib.request.urlopen(DEFAULT_MATRIX_URL, timeout=15) as r:
            return json.loads(r.read().decode("utf-8")), DEFAULT_MATRIX_URL
    except Exception as exc:
        raise SystemExit(f"could not load matrix locally or remotely: {exc}") from exc


def find_engine_files(game_dir: Path) -> list[tuple[str, Path]]:
    found: list[tuple[str, Path]] = []
    rex = game_dir / "REX.exe"
    if rex.is_file():
        found.append(("rex", rex))
    m2ex = game_dir / "M2EX.exe"
    medieval = game_dir / "medieval2.exe"
    if m2ex.is_file():
        found.append(("m2ex", m2ex))
    elif medieval.is_file():
        # Some distributions name the M2 engine after the original exe.
        found.append(("m2ex", medieval))
    return found


def extract_build_from_binary(path: Path) -> tuple[str | None, str | None]:
    """Return (git hash, build date) from the engine's embedded watermark."""
    build = None
    date = None
    try:
        with path.open("rb") as f:
            tail = b""
            while True:
                chunk = f.read(4 * 1024 * 1024)
                if not chunk:
                    break
                data = tail + chunk
                if build is None:
                    m = BUILD_RE.search(data)
                    if m:
                        build = m.group(1).decode("ascii").lower()
                    else:
                        m = GIT_RE.search(data)
                        if m:
                            build = m.group(1).decode("ascii").lower()
                if date is None:
                    m = DATE_RE.search(data)
                    if m:
                        date = m.group(1).decode("ascii")
                tail = data[-256:]
    except OSError as exc:
        print(f"warning: could not read {path}: {exc}", file=sys.stderr)
    return build, date


def extract_build_from_log(game_dir: Path) -> tuple[str | None, str | None]:
    log = game_dir / "system.log.txt"
    if not log.is_file():
        return None, None
    build = date = None
    try:
        text = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None, None
    m = re.search(r"Build:\s*development\s+x(?:64|86)\s+([0-9a-fA-F]{7,40})", text)
    if m:
        build = m.group(1).lower()
    m = re.search(r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{1,2}\s+\d{4})", text)
    if m:
        date = m.group(1)
    return build, date


def match_build(matrix: dict, engine: str, commit: str | None) -> dict | None:
    if not commit:
        return None
    for build in matrix.get("builds", []):
        b = str(build.get("commit", "")).lower()
        if not b:
            continue
        if b.startswith(commit) or commit.startswith(b):
            if engine in build.get("engines", []):
                return build
    return None


def pack_path(root: Path, pack: dict) -> Path | None:
    rel = pack.get("path")
    return root / rel if rel else None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Recommend REX/M2EX test packs for an installed build.")
    ap.add_argument("--game-dir", help="Game folder containing REX.exe or M2EX.exe")
    ap.add_argument("--exe", help="Explicit REX.exe/M2EX.exe path")
    ap.add_argument("--engine", choices=["auto", "rex", "m2ex"], default="auto")
    ap.add_argument("--matrix", help="Path to matrix.json (defaults to local repo copy)")
    ap.add_argument("--offline", action="store_true", help="Never fetch the matrix from GitHub")
    ap.add_argument("--json", action="store_true", help="Machine-readable output")
    ap.add_argument("--more-works", action="store_true", help="list related REX/M2EX projects and exit")
    args = ap.parse_args(argv)

    if args.more_works:
        print(format_more_works())
        return 0

    matrix_path = Path(args.matrix).resolve() if args.matrix else Path(__file__).resolve().parent.parent / DEFAULT_MATRIX
    root = matrix_path.parent
    matrix, matrix_source = load_matrix(args.matrix, args.offline)

    engines: list[tuple[str, Path]] = []
    if args.exe:
        p = Path(args.exe).resolve()
        if not p.is_file():
            raise SystemExit(f"exe not found: {p}")
        engine = args.engine if args.engine != "auto" else ("m2ex" if "m2" in p.name.lower() else "rex")
        engines.append((engine, p))
    elif args.game_dir:
        game_dir = Path(args.game_dir).resolve()
        if not game_dir.is_dir():
            raise SystemExit(f"game dir not found: {game_dir}")
        engines = find_engine_files(game_dir)
        if args.engine != "auto":
            engines = [(e, p) for e, p in engines if e == args.engine]
        if not engines:
            raise SystemExit(f"no REX.exe/M2EX.exe found in {game_dir}")
    else:
        ap.error("provide --game-dir or --exe")

    result = {"matrix": matrix_source, "installs": [], "recommended": []}
    for engine, exe in engines:
        commit, date = extract_build_from_binary(exe)
        if not commit:
            fallback, fb_date = extract_build_from_log(exe.parent)
            commit = fallback
            date = date or fb_date
        build = match_build(matrix, engine, commit)
        result["installs"].append({
            "engine": engine,
            "exe": str(exe),
            "build": commit,
            "date": date,
            "matched": build,
        })
        for pack in matrix.get("packs", []):
            if pack.get("engine") != engine:
                continue
            status = pack.get("status", "unknown")
            required = pack.get("requires_build_features", [])
            supported = None
            if build is not None:
                supported = all(f in build.get("features", []) for f in required)
            elif required:
                supported = None  # unknown build: recommend with warning
            else:
                supported = True
            pp = pack_path(root, pack)
            result["recommended"].append({
                "pack": pack.get("id"),
                "engine": engine,
                "status": status,
                "path": str(pp) if pp else None,
                "requires": required,
                "supported": supported,
            })

    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print(f"Matrix: {result['matrix']}")
    for inst in result["installs"]:
        print(f"\nEngine: {inst['engine'].upper()}  exe: {inst['exe']}")
        if inst["build"]:
            print(f"Build:   {inst['build']}" + (f" ({inst['date']})" if inst["date"] else ""))
        else:
            print("Build:   unknown (no watermark or system.log.txt build line found)")
        if inst["matched"]:
            print(f"Matrix:  {inst['matched']['label']} ({inst['matched']['date']})")
        else:
            print("Matrix:  build not listed - recommendations are best-effort")

    print("\nTest packs:")
    if not result["recommended"]:
        print("  (none for the selected engine)")
    for rec in result["recommended"]:
        if rec["supported"] is True:
            mark = "APPLIES"
        elif rec["supported"] is False:
            mark = "NOT-SUPPORTED"
        else:
            mark = "UNKNOWN-BUILD"
        print(f"  [{mark}] {rec['pack']}  status={rec['status']}  requires={', '.join(rec['requires']) or 'none'}")
        if rec["path"] and Path(rec["path"]).is_dir():
            print(f"           {rec['path']}")
    print("\nPublic hub: no test packs are published here. Private packs are shared with testers separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
