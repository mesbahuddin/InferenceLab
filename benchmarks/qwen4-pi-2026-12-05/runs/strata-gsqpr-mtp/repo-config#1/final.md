All 12 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
- **Logical lines** (`_logical_lines`): a line ending in `\` is joined with the next line — backslash removed, next line's leading whitespace stripped. Each logical line keeps its original line number (counted from 1 in the raw text) for error messages.
- **Whole-line comments**: lines starting with `;` or `#` are skipped (blank lines too).
- **Inline comments** (`_strip_inline_comment`): for unquoted values, a `;` or `#` that follows whitespace (or starts the value) truncates the value; a `;` glued to the value is kept (e.g. `115200;default`).
- **Double-quoted values** (`_unquote`): quotes removed, `\"` → `"` and `\\` → `\`, comment characters inside kept, and text after the closing quote must be whitespace or a `;`/`#` comment. Unterminated quotes / trailing garbage raise `ValueError` with `line N`.
- **Invalid lines** (no `=`): raise `ValueError` whose message contains `line N`.
- Keys/values are stripped; repeated keys naturally keep the last value.

**`tests/test_cfg.py`** — expanded from 1 test to 12 covering inline comments, glued comment chars, whole-line comments, quoted values with escapes and trailing comments, line continuation, `line N` errors, repeated keys, stripping, and empty values.

**`tests/__init__.py`** — added (empty) so `python -m unittest discover -s tests -t .` can import the test package on Windows.

Result:
```
Ran 12 tests in 0.000s
OK
```