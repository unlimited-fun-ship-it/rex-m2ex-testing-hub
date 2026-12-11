# Test packs

Layout: `mods/<engine>/<pack-id>/`

- `pack.json` — machine-readable pack definition
- `README.md` — what the tester must do and observe
- `overlay/` — files copied into an existing mod folder (script-only tests)
- `modfolder/` — reserved for complete standalone mod folders; must not contain commercial game assets

Add a pack entry to `matrix.json` and a row to `MATRIX.md`.
