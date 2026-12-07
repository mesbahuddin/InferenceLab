I rewrote `parse()` in `cfg.py` so it handles all four items in TASK.md: inline and full-line comments, double-quoted values with `\"` and `\\` escapes, backslash line continuation, and `ValueError` messages that include `line N`. I read the new code and the tests myself, and the local agent reports that all 20 tests pass with `python -m unittest discover -s tests -t .` (I didn't run them myself; 19 of the tests are new, in `tests/test_cfg.py`, and the agent also added `tests/__init__.py`).

Some cases the task didn't spell out, which I chose:
- **Error line numbers:** when a bad line is made of several continued lines, `line N` is the first of those lines in the original text.
- **Comments and continuation:** a comment line that ends in a backslash swallows the next line.
- **Extra errors:** an unterminated quote, text after a closing quote, and an empty key all raise `ValueError` with `line N`.