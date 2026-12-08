All done. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Inline comments**: unquoted values are truncated at the first whitespace-then-`;`/`#` (so `baud = 115200 ; default` → `'115200'`), and lines starting with `;` or `#` are skipped.
2. **Double-quoted values**: new `_parse_quoted` helper strips the quotes, keeps `;`/`#` inside quotes, supports `\"` and `\\` escapes, and allows an optional comment after the closing quote (other trailing text raises `ValueError`).
3. **Line continuation**: lines ending in `\` have the backslash removed and the next line appended with leading whitespace stripped; the error line number refers to the logical line's start in the original text.
4. **Errors**: lines that aren't blank/comment/`[section]`/`key = value` raise `ValueError` containing `'line N'` (also for empty keys and unterminated quotes).

Keys/values are stripped, repeated keys keep the last value, pre-section keys go under `""`.

**`tests/test_cfg.py`** — added tests for inline comments (`;` and `#`), no-comment-without-whitespace, full-line comments, quoted values with comment chars, escapes, quoted value + trailing comment, line continuation, `line N` error messages, repeated keys, and stripping. Also added `tests/__init__.py` so discovery with `-t .` works.

All 12 tests pass: `python -m unittest discover -s tests -t .`