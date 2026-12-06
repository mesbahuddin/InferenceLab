All 16 tests pass. Summary of changes:

**`cfg.py`** — rewrote `parse(text)`:
1. **Line joining first** (requirement 3): physical lines ending in `\` are merged, backslash removed and the next line appended with leading whitespace stripped. Each logical line remembers its original first line number.
2. **Whole-line comments**: lines starting with `;` or `#` (after strip) skipped, plus blank lines.
3. **Inline comments** (requirement 1): for unquoted values, a `;`/`#` that is at value start or follows whitespace starts a comment; other occurrences are kept in the value.
4. **Quoted values** (requirement 2): a value starting with a quote is parsed until the matching closing quote — `\"` and `\\` escapes are decoded inside double quotes, comment characters inside are kept, and anything after the closing quote must be blank or a comment. Unterminated quotes raise `ValueError`.
5. **Errors** (requirement 4): anything not blank/comment/`[section]`/`key = value` raises `ValueError` containing `line N` (original physical line number).
6. Keys and unquoted values are whitespace-stripped; repeated keys keep the last value.

**`tests/test_cfg.py`** — expanded from 1 to 16 tests covering inline comments (both markers, mid-value `;` preserved), double-quoted values with escapes and trailing comments, single and multi-line continuations (including inside quotes), line-numbered errors, repeated keys, and stripping.

**`tests/__init__.py`** — added (empty), because unittest discovery failed to import the `tests` directory otherwise.