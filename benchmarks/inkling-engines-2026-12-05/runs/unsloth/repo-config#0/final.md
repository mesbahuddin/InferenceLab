Done. Summary of changes:

**`cfg.py`** — rewrote `parse()` with the required semantics:
- **Inline comments**: a `;` or `#` immediately following whitespace truncates an unquoted value; whole lines starting with `;`/`#` are skipped.
- **Quoted values**: `"..."` values keep `;`/`#` inside, `\"`→`"` and `\\`→`\` inside quotes, and a comment may follow the closing quote. Unterminated quotes and junk after the closing quote raise `ValueError`.
- **Continuation**: a line ending in `\` is joined with the next line (backslash removed, next line's leading whitespace stripped).
- **Errors**: lines that aren't blank/comment/`[section]`/`key = value` (including empty keys, unterminated quoted values, and post-quote junk) raise `ValueError` containing `line N` (1-based in the original text).
- Keys/unquoted values are stripped; repeated keys keep the last value; sections before any key go to the `""` section.

**`tests/test_cfg.py`** — added 14 tests covering comments, quoting/escapes, continuation (including quoted and with a trailing comment), error line numbers, and last-wins repeated keys. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works.

All 16 tests pass.