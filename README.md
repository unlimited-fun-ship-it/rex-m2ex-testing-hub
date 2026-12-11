# REX / M2EX Feature Testing Hub

Public, mod-foldered test packs and a build compatibility matrix for REX (Rome) and M2EX (Medieval II).

- **Test packs:** small mod folders / overlays that exercise one feature at a time.
- **Matrix:** what has been tested, on which engine build, and what is still missing.
- **Evidence:** GitHub Issues using the test-report form, with screenshots and logs.
- **Checker:** reads your installed `REX.exe` / `M2EX.exe`, extracts its build hash and tells you which test packs apply.

Engine development happens in the private/working repository; this repo is only the public testing surface.

## Quick start

1. Install Python 3.10+ (a packaged checker binary will be attached to releases later).
2. Download a test pack from this repo or its Releases.
3. Run:

```bash
python tools/rex_check.py --game-dir "C:/Program Files (x86)/Steam/steamapps/common/Rome Total War Gold"
```

The checker prints:

- detected engine and build hash
- matching matrix build
- recommended test packs
- features those packs cover

Then follow the pack README, run the game, and open a **Test report** issue with:

- pack ID and engine build hash
- pass/fail per test
- `system.log.txt`
- screenshots
- sanitised notes

## Status

The live status is in [MATRIX.md](MATRIX.md) and [matrix.json](matrix.json).

| Pack | Engine | Status | Covers |
|---|---|---|---|
| `rex-prompt-basics` | REX | **passed** (maintainer, 2026-12-10) | `message_prompt`, `ScriptPromptCallback` |
| `rex-add-religion` | REX | **passed** (maintainer, 2026-12-10) | `add_religion` |
| `rex-ui-cards` | REX | planned | UI card enable/disable |
| `rex-merge-2022-smoke` | REX | needs test | merged 2022 + PR 434 senate paths |
| `m2ex-smoke` | M2EX | needs test | M2EX basic campaign load |

## Safety and privacy

Do **not** upload full commercial game data, copyrighted assets, account details, or unredacted personal paths. Read [docs/PRIVACY.md](docs/PRIVACY.md) before posting logs or crash reports.

## Repository layout

- `matrix.json` — machine-readable build/pack matrix
- `MATRIX.md` — human-readable status
- `mods/` — test packs
- `tools/rex_check.py` — local build detector and pack recommender
- `tools/install_pack.py` — copies an overlay pack into a selected mod folder
- `.github/ISSUE_TEMPLATE/test-report.yml` — evidence submission form
- `docs/` — design and privacy notes
