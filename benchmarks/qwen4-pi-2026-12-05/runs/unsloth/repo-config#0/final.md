All 15 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Comments**: `_comment_start()` finds `;`/`#` preceded by whitespace and truncates the value there; whole-line comments (starting with `;` or `#`) are skipped. `a;b` stays intact since the comment char isn't after whitespace.
2. **Quoted values**: `_parse_value()` handles a leading `"` — scans with `\"` → `"` and `\\` → `\` unescaping, keeps comment characters inside quotes, allows a comment after the closing quote, and raises `ValueError` on an unterminated quote or trailing garbage.
3. **Continuation**: a logical line whose raw form ends in `\` has the backslash removed and the next line appended with leading whitespace stripped (loops for multi-line continuations).
4. **Errors**: lines that aren't blank/comment/`[section]`/`key = value` raise `ValueError` containing `line N`, where N is the 1-based number of the logical line's first line in the original text. Keys and unquoted values are stripped; repeated keys keep the last value. Sections also tolerate trailing comments (`[uart] ; port`).

**`tests/test_cfg.py`** — extended with 14 tests covering inline/full-line comments, quoted values with escapes and trailing comments, continuations (single and multi), repeated keys, and error messages with correct line numbers.

**`tests/__init__.py`** — added (empty), required for `python -m unittest discover -s tests -t .` to import the directory.