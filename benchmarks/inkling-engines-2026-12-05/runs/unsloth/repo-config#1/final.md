Done. Summary of changes:

**`cfg.py`** — rewritten parser:
- `_logical_lines()`: joins lines ending in a backslash (in the raw physical text, before parsing), removing the backslash and stripping leading whitespace of the next line; reports the starting physical line number (1-based).
- `_strip_comment()`: quote-aware removal of comments — a `;`/`#` at line start or following whitespace starts a comment; chars inside quotes are kept.
- `_find_eq()`: locates the first `=` outside quotes (so `=` inside quoted values is preserved).
- Quoted values: quotes removed, `\"` → `"`, `\\` → `\`, other backslash sequences kept literally; a comment may follow the closing quote; content after the closing quote raises `ValueError`.
- Invalid lines (not blank/comment/`[section]`/`key = value`, unterminated quotes, empty keys) raise `ValueError` with `line N` where N is the line in the original text.
- Keys/unquoted values are stripped; repeated keys keep the last value (dict assignment).

**`tests/`** — added `tests/__init__.py` (needed for `unittest discover` to import the tests) and extended `tests/test_cfg.py` with 13 new tests covering comments, quoted values/escapes, line continuation, error line numbers, stripping, and repeated keys.

All 15 tests pass.