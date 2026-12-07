All done. Summary of changes:

**`cfg.py`** — rewrote `parse()`:
1. **Inline comments**: `_strip_comment` cuts the value at a `;` or `#` that is at the start or preceded by whitespace; whole-line comments are skipped.
2. **Double-quoted values**: `_parse_value` scans from the opening quote with `\"` → `"` and `\\` → `\` escapes, keeps comment chars inside quotes, allows a trailing comment after the closing quote, and raises on unterminated quotes / junk after the quote.
3. **Line continuation**: lines ending in `\` have the backslash removed and the next line appended with leading whitespace stripped (loops for multi-line continuations).
4. **Errors**: any line that isn't blank, a comment, a `[section]`, or `key = value` raises `ValueError` containing `line N` where N is the 1-based line number of the *first physical line* of the logical line in the original text.

Keys and unquoted values are stripped; repeated keys keep the last value.

**`tests/test_cfg.py`** — added 11 tests covering all four requirements plus edge cases (hash not preceded by space isn't a comment, escape handling, repeated keys). Also added `tests/__init__.py` so discovery works on this Python version.

Test run:
```
$ python -m unittest discover -s tests -t .
Ran 12 tests — OK
```