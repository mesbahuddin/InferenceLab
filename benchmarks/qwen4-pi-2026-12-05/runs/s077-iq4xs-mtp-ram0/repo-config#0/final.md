All 17 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
- `_logical_lines()`: joins continuation lines (a physical line ending in `\` has the backslash removed and the next line appended with leading whitespace stripped), yielding `(original_line_number, logical_line)` pairs so error messages use line numbers from the original text.
- `_strip_comment()`: strips an inline comment — a `;` or `#` that follows whitespace — and surrounding whitespace from unquoted values.
- `_read_quoted()`: parses `"..."` values with `\"` → `"` and `\\` → `\` escapes, keeping comment characters inside the quotes and allowing a trailing comment after the closing quote (anything else after the quote raises `ValueError`).
- Lines that aren't blank, comments, `[section]`, or `key = value` raise `ValueError` containing `line N` (also for malformed section headers).
- Keys/unquoted values are whitespace-stripped; repeated keys keep the last value.

**`tests/test_cfg.py`** — extended from 1 to 17 tests covering inline `;`/`#` comments, `#` without preceding space kept in values, full-line comments, quoted values (escapes, empty, trailing comments), multi-line continuations, continuation line numbering, error messages containing `line N`, whitespace handling, repeated keys, and `=` inside values. Also added `tests/__init__.py` so `unittest discover` works.