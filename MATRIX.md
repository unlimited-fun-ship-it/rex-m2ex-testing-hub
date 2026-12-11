# Test matrix

Status values: `passed`, `failed`, `needs-test`, `planned`, `blocked`.

Last updated: 2026-12-11.

## Builds

| Build | Engine(s) | Date | Notes |
|---|---|---|---|
| `fe8291f3f` | REX + M2EX | 2026-12-11 | merged upstream `2022` + PR 434; compiled Retail |
| `143b967f` | REX + M2EX | 2026-12-10 | pre-merge scripting port; native prompt black text |
| `97da5ac` | REX + M2EX | 2026-12-10 | native `message_prompt` and UI cards |

## Packs

| Pack | Engine | Status | What to test | Evidence |
|---|---|---|---|---|
| `rex-prompt-basics` | REX | passed (maintainer) | native prompt appears; Accept/Decline writes counters and fires `ScriptPromptCallback` | private maintainer run, 2026-12-10 (`prompt_yes` logged) |
| `rex-add-religion` | REX | passed (maintainer) | `add_religion` changes the region belief breakdown | private maintainer run, 2026-12-10 |
| `rex-ui-cards` | REX | planned | `enable_ui_card`, `disable_ui_card`, all-variants | — |
| `rex-merge-2022-smoke` | REX | needs-test | merged build loads; senate UI/missions still work; RR senate commands work | — |
| `m2ex-smoke` | M2EX | needs-test | M2EX campaign loads and scripting runs after the merge | — |

## What counts as tested

A feature is **passed** only when the evidence includes:

- the exact engine build hash
- the test pack ID
- the expected pass condition
- a readable `system.log.txt` or equivalent
- at least one screenshot where visual behaviour matters

Compile-only checks belong in the build notes, not in this matrix.
