# rex_testhub (C++)

Single-file C++17 tool for Windows and Linux.

```text
rex_testhub check --game-dir "<game folder>" [--matrix matrix.json]
rex_testhub list [--matrix matrix.json]
rex_testhub install --pack <id> --game-dir "<game folder>" [--matrix matrix.json] [--force]
rex_testhub batch --game-dir "<game folder>" [--matrix matrix.json] [--force]
rex_testhub --more-works
```

`check` reads the build watermark embedded in `REX.exe` / `M2EX.exe`, matches it against `matrix.json`, and lists applicable packs.

`--more-works` prints the offline list of sibling REX/M2EX projects and the all-projects URL; it needs no matrix or network access. `python tools/rex_check.py --more-works` prints the same list.

The C++ installer handles `modfolder` packs and writes a `<pack-id>.bat` launcher in the game directory. The Python installer still handles `overlay` packs.

## Build

```bash
g++ -std=c++17 -O2 -o rex_testhub tools/rex_testhub.cpp
x86_64-w64-mingw32-g++ -std=c++17 -O2 -static -o rex_testhub.exe tools/rex_testhub.cpp
```

Prebuilt binaries live in `tools/bin/`. Keep `matrix.json` next to the executable or pass `--matrix`.
