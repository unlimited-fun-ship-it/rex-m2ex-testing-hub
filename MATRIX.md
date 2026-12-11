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

Test packs are maintained in the private companion repository and are shared with individual testers. They are intentionally not published here.

Feature areas with private packs:

- native `message_prompt` + `ScriptPromptCallback`
- real `add_religion`
- merged 2022 + PR 434 senate smoke paths

## What counts as tested

A feature is **passed** only when the evidence includes:

- the exact engine build hash
- the test pack ID
- the expected pass condition
- a readable `system.log.txt` or equivalent
- at least one screenshot where visual behaviour matters

Compile-only checks belong in the build notes, not in this matrix.
- The public hub publishes no test packs.
- Build feature tags include merged 2022/PR 434 senate support, HD visuals, autoreplenishment and the RR scripting surface.
