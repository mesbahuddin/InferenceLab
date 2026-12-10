All spec behaviors check out. Done — summary of changes:

**`cfg.py`** (rewritten):
- `_join_continuations`: lines ending in `\` are merged with the next line (backslash removed, leading whitespace of the next line stripped), tracking the original 1-based line number of the logical line for error messages.
- `_strip_comment`: removes a trailing `;`/`#` that follows whitespace, while respecting `"`-quoted regions so comment characters inside quoted values are kept.
- `_parse_quoted`: strips double quotes, unescapes `\"` → `"` and `\\` → `\`, and rejects content other than a comment after the closing quote.
- `parse`: comments/blank lines skipped; `[section]` lines (with optional trailing comment) create sections; malformed lines raise `ValueError` containing `line N`; keys and unquoted values are stripped; repeated keys keep the last value.

**`tests/__init__.py`**: added (empty) so `python -m unittest discover -s tests -t .` works.

**`tests/test_cfg.py`**: added 12 tests covering inline comments (`;`/`#`), whitespace-dependent comment detection, whole-line comments, quoted values with kept comment chars, trailing comment after closing quote, quote/backslash escapes, line continuation (both forms), `ValueError` with `line N` (including continuation-spanning logical lines), and last-value-wins for repeated keys.

Test run: `python -m unittest discover -s tests -t .` → **13 tests, OK**.