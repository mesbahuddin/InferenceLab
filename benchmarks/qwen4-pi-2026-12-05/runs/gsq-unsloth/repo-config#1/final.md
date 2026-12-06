All 14 tests pass. Done.

**Changes:**

- **`cfg.py`** — rewrote `parse(text)`:
  - **Inline comments** (`_strip_comment`): a `;` or `#` preceded by whitespace starts a comment; the rest of the line is dropped. Whole-line `;`/`#` comments were already skipped.
  - **Quoted values** (`_parse_value`): a value starting with `"` is scanned until the closing quote, keeping `;`/`#` inside the quotes; `\"` → `"` and `\\` → `\`. Anything after the closing quote (comment) is ignored. Unterminated quotes raise `ValueError`.
  - **Line continuation**: physical lines ending in `\` are joined — the backslash removed, next line's leading whitespace stripped — before the line is classified.
  - **Errors**: a non-blank, non-comment, non-`[section]` line without `=` (or with an empty key) raises `ValueError` whose message contains `line N`, where N is the line's original 1-based position.
  - Keys/values are stripped; repeated keys keep the last value (sections that first appear via a key are created via `setdefault`).

- **`tests/test_cfg.py`** — added tests covering inline comments, hash-without-whitespace, whole-line comments, quoted values with embedded comment chars, trailing comments after quotes, `\"`/`\\` escapes, multi-line continuations, `line N` error messages, repeated keys, and whitespace stripping. Also added `tests/__init__.py` so `unittest discover -s tests -t .` runs on Python 3.14.