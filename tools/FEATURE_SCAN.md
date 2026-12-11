# Feature scanner

`rex_feature_scan` reports which catalogued RR/REX features a mod uses.

```text
rex_feature_scan --mod-dir "<mod folder>" [--catalog tools/features.tsv] [--json]
```

It scans text scripts (`*.txt`, `*.xml`, `*.lua`, `*.nut`, `*.sq`) and reports:

- feature id and category
- whether it is used
- up to three file:line hits

The catalog is `tools/features.tsv`; add a row to track a new feature.

Not a proof of correctness: it detects textual use, not whether the feature runs successfully.
