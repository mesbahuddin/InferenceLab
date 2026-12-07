All 12 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse()`:
- **Continuation lines** (`_join_continuations`): joins physical lines ending in `\` into logical lines, removing the backslash and stripping leading whitespace from the appended line, while tracking the original 1-based line number.
- **Inline comments**: unquoted values are truncated at a `;` or `#` that follows whitespace (`_strip_inline_comment`), so `baud = 115200 ; default` → `'115200'`, while `http://x?a=1;b` is kept intact. Full-line comments are skipped as before.
- **Quoted values** (`_parse_quoted`): values starting with `"` are parsed with `\"` → `"` and `\\` → `\`; comment characters inside quotes are preserved; anything after the closing quote must be blank or a comment.
- **Errors**: a non-blank, non-comment, non-`[section]`, non-`key = value` line raises `ValueError` with the original line number in the message (`line N`).

**`tests/test_cfg.py`** — added tests for inline comments, comment-needs-whitespace, full-line comments, quoted values (incl. escapes and trailing comment), continuation lines, bad-line errors, and repeated keys. Also added `tests/__init__.py` since discovery failed without it.