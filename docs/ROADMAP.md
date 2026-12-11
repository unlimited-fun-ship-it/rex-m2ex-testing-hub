# Roadmap

## Phase 1 — this repository
- matrix.json / MATRIX.md as the source of truth
- pack.json + README per test pack
- Python checker: detects build hash from the exe watermark, recommends packs
- overlay installer with backups
- GitHub Issue forms for evidence

## Phase 2 — easier for non-developers
- GitHub Actions builds a signed (or at least reproducible) `rex-testcheck.exe` and `install-pack.exe`, attached to Releases
- `rex-testcheck.exe` opens a small GUI:
  - choose game folder
  - detect REX/M2EX and build
  - list applicable packs
  - one-click install overlay into a selected mod
  - one-click "bundle evidence" (system.log.txt + screenshots) and open a pre-filled issue
- A GitHub Pages or static dashboard generated from matrix.json

## Phase 3 — test coverage expansion
- one pack per feature group, not per command
- dedicated packs for:
  - PR 434 senate missions/custom offices
  - UI cards
  - battle-only commands/conditions (requires a battle scenario)
  - M2EX equivalent smoke packs
- automate a "known good save" per pack if legal and small

## What this repository will not do
- host commercial game assets or a full playable mod
- execute untrusted attachments
- claim a feature is runtime-safe from a compile-only test
