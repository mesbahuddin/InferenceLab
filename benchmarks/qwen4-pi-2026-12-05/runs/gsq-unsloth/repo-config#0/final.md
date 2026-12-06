All 14 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
- **Inline comments**: `;` or `#` preceded by whitespace cuts the value (`baud = 115200 ; default` → `'115200'`); a `#` not preceded by whitespace stays in the value (e.g. `tag = #fff`). Whole-line comments (after stripping) are skipped.
- **Quoted values**: value starting with `"` is parsed char-by-char; `\"` → `"` and `\\` → `\`; comment/whitespace may follow the closing quote; unterminated quotes raise `ValueError` with `line N`.
- **Continuation**: a line ending in `\` (after rstrip) has the backslash removed and the next line appended with leading whitespace stripped; chains across multiple lines, using the original text's 1-based line number.
- **Invalid lines** (not blank/comment/`[section]`/`key = value`, or empty key) raise `ValueError` containing `line N`.
- Repeated keys keep the last value; keys/unquoted values are stripped.

**`tests/test_cfg.py`** — extended from 1 to 14 tests covering all four requirements; added `tests/__init__.py` so `unittest discover -s tests -t .` works (was missing, causing an ImportError).