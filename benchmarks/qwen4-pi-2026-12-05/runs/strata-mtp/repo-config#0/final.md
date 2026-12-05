All done. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Inline comments**: unquoted values are truncated at a `;` or `#` that follows whitespace (via `re.search(r"\s[;#]", value)`), so `baud = 115200 ; default` → `'115200'`; whole-line comments (after strip) are skipped.
2. **Quoted values**: values starting with `"` are parsed char-by-char with `\"` → `"` and `\\` → `\` escapes; comment characters inside quotes are kept (`"a ; b # c"` → `a ; b # c`); content after the closing quote must be empty or a comment; unterminated quotes raise `ValueError`.
3. **Continuations**: a raw line ending in `\` has the backslash removed and the next line is appended with leading whitespace stripped (multi-line continuations supported); the error line number refers to where the logical line started.
4. **Bad lines**: anything that isn't blank, a comment, `[section]`, or `key = value` raises `ValueError` containing `line N` (1-based, from the original text).

Also: `tests/__init__.py` added so `python -m unittest discover -s tests -t .` works (previously failed with "Start directory is not importable"), and `tests/test_cfg.py` extended with 13 new tests covering all four behaviors plus stripping and repeated keys.

Result: `Ran 14 tests ... OK`.