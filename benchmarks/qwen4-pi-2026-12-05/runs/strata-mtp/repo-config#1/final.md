Done. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Inline comments**: for unquoted values, a `;` or `#` preceded by whitespace starts a comment (`re.split(r"\s[;#]", ...)`); a value starting with `;`/`#` becomes empty. Whole-line comments (starting with `;` or `#`) are skipped.
2. **Double-quoted values**: `_parse_quoted()` strips the quotes, keeps comment characters inside, honors `\"` → `"` and `\\` → `\`, and allows a comment after the closing quote; an unterminated quote raises `ValueError` with the line number.
3. **Line continuation**: `_join_continuations()` merges lines ending in a backslash (backslash removed, next line's leading whitespace stripped) while tracking the original 1-based line number of each logical line.
4. **Errors**: blank/comment/`[section]`/`key = value` are handled; anything else raises `ValueError` containing `line N`. Malformed section headers also error. Keys and unquoted values are stripped; repeated keys keep the last value.

**`tests/test_cfg.py`** — added tests for inline comments, whole-line comments, quoted values, quote/backslash escapes, continuation lines, error line numbers, and repeated keys. Also added `tests/__init__.py` so discovery works with `-t .`.

All 8 tests pass.