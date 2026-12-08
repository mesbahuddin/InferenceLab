All 13 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Inline comments**: `_strip_inline_comment()` cuts the value at a `;` or `#` that follows whitespace (a bare `;` mid-token like `http://x;a` stays in the value). Full-line `;`/`#` comments were already skipped.
2. **Quoted values**: `_parse_quoted()` parses from a leading `"`, honoring `\"` and `\\` escapes, keeps `;`/`#` inside quotes, strips the closing quote, and allows a comment (or nothing) after it; unterminated quotes raise `ValueError`.
3. **Line continuation**: `_join_continuations()` removes a trailing backslash and appends the next line with leading whitespace stripped; errors report the 1-based line number of the logical line's first line in the original text.
4. **Invalid lines**: a non-blank, non-comment, non-`[section]` line without `=` raises `ValueError` containing `line N`.

**`tests/test_cfg.py`** — added tests covering all four requirements plus stripping and last-value-wins. Also added `tests/__init__.py` so `unittest discover` works.