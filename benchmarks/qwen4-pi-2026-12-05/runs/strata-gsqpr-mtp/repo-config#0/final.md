All 18 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Inline comments**: for unquoted values, a `;` or `#` preceded by whitespace truncates the value (a `;`/`#` with no preceding whitespace is kept as part of the value); whole lines starting with `;`/`#` are skipped.
2. **Double-quoted values**: `_parse_value` handles `name = "a ; b # c"` — quotes removed, comment chars inside kept, `\"` → `"` and `\\` → `\`, a comment may follow the closing quote, and unterminated quotes raise `ValueError`.
3. **Line continuation**: `_continues` detects a trailing backslash (ignoring backslashes inside quoted strings); the backslash is removed and the next line is appended with leading whitespace stripped.
4. **Error reporting**: lines that aren't blank/comment/`[section]`/`key = value` raise `ValueError` containing `line N` (1-based, counted in the original text).

Keys/values are stripped; repeated keys keep the last value.

**`tests/test_cfg.py`** — added 17 tests covering each requirement (inline comments, quoted values and escapes, continuations, error line numbers, stripping, repeated keys). Also added `tests/__init__.py` since discovery failed without it on this setup.