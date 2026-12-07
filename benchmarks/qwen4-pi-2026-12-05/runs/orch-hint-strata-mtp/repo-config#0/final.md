I rewrote `parse` in `cfg.py`, and it now does all four things in TASK.md:
- **Comments:** inline comments (a `;` or `#` after whitespace) and whole-line comments are dropped.
- **Quotes:** double-quoted values are supported, with `\"` and `\\` escapes and an optional comment after the closing quote.
- **Continuation lines:** a line ending in a backslash is joined with the next one.
- **Errors:** a line that isn't valid raises `ValueError` with "line N", counted in the original text.

The local agent added 32 tests to `tests/test_cfg.py`, plus an empty `tests/__init__.py` it said discovery needed. It reports they all pass with `python -m unittest discover -s tests -t .`. I read the new `cfg.py` and it matches the spec, but I can't run commands, so that pass result is the agent's report, not mine.