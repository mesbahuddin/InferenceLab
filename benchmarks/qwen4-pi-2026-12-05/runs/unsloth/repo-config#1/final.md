All 14 tests pass with the exact command from the task. Here's a summary of what I did.

## Changes

**`cfg.py`** — rewrote `parse()` (and added a `_parse_value()` helper) to implement all four requirements:

1. **Inline comments** — a `;` or `#` that *follows whitespace* now starts a comment and is dropped from the value (`baud = 115200 ; default` → `115200`). A `;`/`#` *not* preceded by whitespace stays part of the value. Whole lines starting with `;`/`#` (after stripping) are skipped.
2. **Double-quoted values** — when the value's first non-space char is `"`, quotes are removed, `\"` → `"` and `\\` → `\`, comment characters inside are kept, and anything after the closing quote (a comment) is discarded.
3. **Line continuation** — a line ending in `\` has the backslash removed and the next line appended with its leading whitespace stripped (supports multi-line chains).
4. **Errors** — a line that isn't blank, a comment, a `[section]`, or `key = value` raises `ValueError` whose message contains `line N` (1-indexed against the original text).

Keys and unquoted values are stripped; a repeated key keeps the last value.

**`tests/__init__.py`** (new) — the command `python -m unittest discover -s tests -t .` fails without it: the unittest loader (loader.py:281) requires `tests/__init__.py` whenever the start dir differs from the top-level dir. Adding it makes the specified command work (and `discover -s tests` still works too).

**`tests/test_cfg.py`** — extended from 1 to 14 tests covering inline comments (both `;` and `#`), the no-whitespace case, whole-line comments, quoted values (comment chars kept, comment after quote, escapes), single- and multi-line continuation, the `ValueError` with correct line numbers, repeated keys, and whitespace stripping.

One note: the `""` section is always present in the result (even when empty), matching the original behavior and the spec's "keys before any `[section]` in section `""`".