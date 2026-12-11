# Test pack format

A pack lives at `mods/<engine>/<pack-id>/` and has a `pack.json`.

```json
{
  "schema": 1,
  "id": "rex-prompt-basics",
  "engine": "rex",
  "status": "passed",
  "install": "overlay",
  "target_hint": "R2",
  "requires_build_features": ["message_prompt", "script_prompt_callback"],
  "tests": [
    {
      "name": "prompt appears",
      "expected": "A native yes/no prompt with a visible title and body"
    }
  ]
}
```

Install modes:

- `overlay` — copy `overlay/data/...` into a chosen mod folder. Use this for script-only tests that need an existing campaign mod.
- `modfolder` — `modfolder/` is a complete standalone mod folder. It must not contain commercial game assets.

A pack is only advertised by the checker when the installed build's feature set contains every entry in `requires_build_features`.
