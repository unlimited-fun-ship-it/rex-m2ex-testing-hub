# rex_data_lint

Reference and consistency checker for RTW/REX data files.

```text
python3 rex_data_lint.py --mod "<modfolder>" --base "<game or data folder>" [--json]
```

Checks include:

- missing required campaign sections, including an empty `unlockable` block
- campaign header factions versus `descr_sm_factions.txt`
- faction/settlement/character references in `descr_strat.txt`
- region names against `descr_regions.txt`
- duplicate settlement ownership
- duplicate unit/model entries
- unit ownership factions/cultures
- faction entries in `descr_character.txt`, `descr_banners.txt`, `descr_lbc_db.txt`, `descr_names.txt`
- senate superfactions
- `descr_ex max_factions`
- `settlement_order_level` EDB category names
- clone factions: settlement, starting leader, family-tree relative line
- non-slave faction blocks placed after slave
- standard_index collisions
- referenced model textures/loading logos when `--base` is supplied

It is a structural reference checker, not a replacement for loading the files in REX. Exit code 1 means at least one error.
