Done. All 17 tests pass.

**Changes:**

- **`cfg.py`** — rewrote `parse(text)`:
  - **Continuations**: a line ending in `\` has the backslash removed and the next line appended with leading whitespace stripped (before comment/error processing; line numbers still refer to original text).
  - **Comments**: whole-line `#`/`;` comments skipped; in unquoted values, a `;` or `#` at the start of the value or preceded by whitespace starts a comment and is cut (so `baud = 115200 ; default` → `'115200'`, while `url = http://x/#frag` keeps the fragment).
  - **Quoted values**: `"..."` is parsed with `\"` → `"` and `\\` → `\`, comment chars inside are kept, a `;`/`#` comment may follow the closing quote; unterminated quotes raise `ValueError`.
  - **Errors**: a line that isn't blank/comment/`[section]`/`key = value` (including missing `=` or empty key) raises `ValueError` containing `'line N'` with 1-based numbering in the original text.
  - Keys/values are stripped; repeated keys keep the last value; keys before any `[section]` go into `""`.

- **`tests/test_cfg.py`** — expanded from 1 to 17 tests covering all spec points (inline comments, quoted values + escapes + trailing comments, continuations, error line numbers, repeated keys, stripping).

- **`tests/__init__.py`** — added (empty) so `python -m unittest discover -s tests -t .` can import the tests directory.