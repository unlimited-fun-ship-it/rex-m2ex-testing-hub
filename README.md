# Unofficial REX / M2EX Feature Testing Hub

> **Unofficial personal project.** This hub is maintained by the GitHub account `unlimited-fun-ship-it` as a community testing experiment. It is **not** affiliated with, endorsed by, or an official part of the REX/M2EX projects, the `Pannoniae/m2tw` upstream project, Feral Interactive, or Creative Assembly. See [DISCLAIMER.md](DISCLAIMER.md).

Personal, mod-foldered test packs and a build compatibility matrix for REX (Rome) and M2EX (Medieval II).

- **Test packs:** small mod folders / overlays that exercise one feature at a time.
- **Matrix:** what has been tested, on which engine build, and what is still missing.
- **Evidence:** GitHub Issues using the test-report form, with screenshots and logs.
- **Checker:** reads your installed `REX.exe` / `M2EX.exe`, extracts its build hash and tells you which test packs apply.

This is a personal testing surface. It does not publish official engine releases or speak for the REX/M2EX projects.

## Quick start

This public repo holds the framework only. Test packs are kept in a private repository and are shared with individual testers, not published here.

1. Use the prebuilt `tools/bin/rex_testhub.exe` (or Python 3.10+).
2. Run:

```text
rex_testhub.exe check --game-dir "C:/Program Files (x86)/Steam/steamapps/common/Rome Total War Gold"
```

Python fallback:

```bash
python tools/rex_check.py --game-dir "<game folder>"
```

The checker prints:

- detected engine and build hash
- matching matrix build

Test packs and their installers are maintained privately. When you have a private pack, follow its README, run the game, and open a **Test report** issue with:

- pack ID and engine build hash
- pass/fail per test
- `system.log.txt`
- screenshots
- sanitised notes

## Status

This public repo contains the build matrix and test framework only. The pack catalogue and current per-pack results are kept in the private repository.

## What is here

- `rex_testhub` — C++ build detector / modfolder installer / `.bat` launcher generator
- `rex_feature_scan` — C++ scanner for catalogued mod features
- build matrix for the current merged and specialized builds
- evidence issue forms and privacy rules

See [docs/FEATURE_SCOPE.md](docs/FEATURE_SCOPE.md), [docs/FERAL_DOCS.md](docs/FERAL_DOCS.md), and the [Feral feature/documentation index](docs/feral/feral_master_index.md).

Feral’s documentation is public; the generated indexes below are convenience snapshots and link back to upstream.

Known feature areas covered by private test packs include native prompts, religion changes, the merged 2022 senate paths and UI cards. Publicly reported results will still be summarised in [MATRIX.md](MATRIX.md).

## Safety and privacy

Do **not** upload full commercial game data, copyrighted assets, account details, or unredacted personal paths. Read [docs/PRIVACY.md](docs/PRIVACY.md) before posting logs or crash reports.

## Repository layout

- `matrix.json` — machine-readable build/pack matrix
- `MATRIX.md` — human-readable status
- `mods/` — reserved; actual test packs live in the private repository
- `tools/rex_check.py` — local build detector and pack recommender
- `tools/install_pack.py` — copies an overlay pack into a selected mod folder
- `.github/ISSUE_TEMPLATE/test-report.yml` — evidence submission form
- `docs/` — design and privacy notes

## License

The hub's own framework, tools and documentation are licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International license (CC BY-NC-SA 4.0) plus a source-availability requirement: derivatives keep the same license, software that includes it stays open source, and nothing may be sold or charged for. See [LICENSE](LICENSE) for the full terms. This license does not cover game data, engine content or third-party documentation, which remain under their own terms.
