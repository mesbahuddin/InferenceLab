Done. All 14 tests pass.

**Changes:**

- **`cfg.py`** — rewrote `parse(text)`:
  1. **Inline comments**: unquoted values are truncated at a `;` or `#` that follows whitespace (helper `_inline_comment`); whole-line comments (`;`/`#` after stripping) are skipped.
  2. **Double-quoted values** (helper `_parse_quoted`): quotes removed, `\"` → `"` and `\\` → `\`, comment characters inside kept, and only whitespace or a comment may follow the closing quote.
  3. **Line continuations**: a line ending in `\` has the backslash removed and the next line appended with leading whitespace stripped.
  4. **Errors**: lines that aren't blank, a comment, a `[section]`, or `key = value` (including a malformed `[section`) raise `ValueError` with a message containing `line N`, where N is the 1-based line number in the original text (continuation lines are attributed to their starting line).
  - Keys and unquoted values are stripped; repeated keys keep the last value.

- **`tests/test_cfg.py`** — added tests covering all four requirements plus the existing behavior (14 tests total).

- **`tests/__init__.py`** — added (empty) so `python -m unittest discover -s tests -t .` works on this setup.