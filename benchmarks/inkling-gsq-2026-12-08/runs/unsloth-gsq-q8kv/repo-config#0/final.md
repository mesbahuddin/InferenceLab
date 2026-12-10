All escapes decode correctly — the test input is exactly the intended continuation case. Everything passes. Final state:

- **`cfg.py`** — rewritten `parse(text)`:
  - Whole-line comments (`#`/`;`) skipped; inline comments in unquoted values cut at a `;`/`#` preceded by whitespace (`baud = 115200 ; default` → `115200`, but `115#200` stays as-is).
  - Double-quoted values with `\"` → `"` and `\\` → `\` escapes; comment chars inside quotes are kept; a comment may follow the closing quote (anything else after it raises `ValueError`).
  - Line continuation: a trailing backslash is removed and the next line is appended with leading whitespace stripped (applies inside quoted values too).
  - Lines that aren't blank/comment/`[section]`/`key = value` raise `ValueError` containing `line N`, with `N` the physical line number of the original text (continuation lines report the starting line).
  - Keys/unquoted values stripped; repeated keys keep the last value.
- **`tests/__init__.py`** — added (empty), since the prescribed `python -m unittest discover -s tests -t .` requires the test dir to be importable.
- **`tests/test_cfg.py`** — kept the original test and added 13 tests covering comments, quoted values/escapes, continuation (including original line numbers), invalid-line errors, and repeated keys.

Verification: `python -m unittest discover -s tests -t .` → 14 tests, all OK; plus an independent edge-case check of continuation across quoted values and sections.