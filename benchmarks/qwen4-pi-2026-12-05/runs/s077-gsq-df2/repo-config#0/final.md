All requirements are implemented and all 23 tests pass. Here's a summary of what I did:

## Changes to `cfg.py`

**1. Fixed inline-comment bug** (`_strip_inline_comment`): A `;` or `#` that follows whitespace now starts a comment and is stripped from the value (e.g. `baud = 115200 ; default` → `115200`). A comment char *not* preceded by whitespace is kept as part of the value. Whole-line comments (lines starting with `;`/`#`) are skipped.

**2. Added double-quoted value support** (`_parse_quoted`): When a value starts with `"`, the quotes are removed, comment characters inside are preserved, `\"` becomes a quote and `\\` becomes a backslash. A comment may follow the closing quote. An unterminated quote raises `ValueError`.

**3. Added line continuation**: A line ending in `\` has the backslash removed and the next line appended with its leading whitespace stripped (loops to handle multiple continuations).

**4. Added error handling**: Any line that isn't blank, a comment, a `[section]`, or `key = value` raises `ValueError` whose message contains `line N` (1-based, counted in the original text). Empty keys also raise.

Keys and unquoted values are stripped of surrounding whitespace, and a repeated key keeps the last value.

## Test changes (`tests/test_cfg.py`)

Expanded from 1 test to 23 tests covering every requirement: inline comments (`;`/`#`, with/without leading space, whole-line, comment-only values), quoted values (comment chars kept, escapes, trailing comment, unterminated), line continuation (single/multiple lines, whitespace stripping, continuation + comment), invalid-line errors with correct line numbers, whitespace stripping, and repeated keys. I also added `tests/__init__.py` so `unittest discover -s tests -t .` works.

Final result: **23 tests, all passing.**