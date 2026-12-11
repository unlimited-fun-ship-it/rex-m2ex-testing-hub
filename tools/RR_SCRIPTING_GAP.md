# rr_scripting_gap

Compares a REX/M2EX checkout against Feral's Rome Remastered scripting documentation.

```text
python3 rr_scripting_gap.py --branch "<checkout>" --docs "<documentation/feature_guides/scripts>" --out "<report-dir>" [--engine rtw|m2|both]
```

The docs are the source of truth. The tool extracts:

- documented commands, conditions and events from `docudemon_*.txt`
- the 2.0.4 / 2.0.0-2.0.3 “New” section tags from the Markdown guides
- RomeShell/dev-console commands from `docudemon_romeshell.txt` and `console_commands.txt`
- branch registrations from `DEFINE_*_DOCUMENTATION_DEMON`, `TOKEN`/`s_token`, `DEVCON_COMMAND`, and EDB condition keywords

Outputs:

- `rr_scripting_gap.md` — summary and reviewable missing lists with documentation links
- `rr_scripting_gap.json` — full machine-readable result

Limitations: this is static extraction, not a runtime proof. A missing identifier may be an intentional alias or a differently-named implementation; inspect the JSON/source-only list before treating a row as an absolute gap. The EDB keyword list is reported as a separate surface, not compared against a complete EDB documentation dictionary.
