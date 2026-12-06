All done. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Inline comments**: for unquoted values, a `;` or `#` that follows whitespace (or starts the value) now cuts the value; whole-line comments (`;`/`#`) are skipped.
2. **Double-quoted values**: values starting with `"` are parsed with escapes (`\"` → quote, `\\` → backslash), comments inside quotes are kept, and a comment may follow the closing quote; an unterminated quote raises `ValueError`.
3. **Line continuations**: a physical line ending in `\` joins with the next line (backslash removed, next line's leading whitespace stripped); can chain across multiple lines.
4. **Malformed lines**: lines that aren't blank/comment/`[section]`/`key = value` (including bad section headers and unterminated quotes) raise `ValueError` containing `line N`, where N is the 1-based line number of the logical line's first physical line in the original text.

**`tests/test_cfg.py`** — added 14 tests covering inline comments, quoted values with escapes/trailing comments, continuations, error line numbers, repeated keys, and whitespace stripping.

**`tests/__init__.py`** — added (empty) so `python -m unittest discover -s tests -t .` works in this folder.

Result: `python -m unittest discover -s tests -t .` → **Ran 15 tests, OK**.