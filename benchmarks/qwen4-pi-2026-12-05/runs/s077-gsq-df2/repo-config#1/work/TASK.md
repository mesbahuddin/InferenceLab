# Task

cfg.py parses the INI-style config files our test fixtures use. Fix and extend parse(text), which returns {section: {key: value}} with keys before any [section] in section "":
1. Bug: inline comments are kept in the value. A ';' or '#' that follows whitespace starts a comment (`baud = 115200 ; default` gives '115200'); a whole line starting with ';' or '#' is a comment.
2. Double-quoted values: `name = "a ; b # c"` gives 'a ; b # c' (quotes removed, comment characters inside kept, and a comment may follow the closing quote). Inside quotes \" is a quote and \\ is a backslash.
3. A line ending in a backslash continues on the next line: the backslash is removed and the next line is appended with its leading whitespace stripped.
4. A line that is not blank, a comment, a [section] or key = value raises ValueError whose message contains 'line N' (N counted from 1 in the original text).
Keys and unquoted values are stripped of surrounding whitespace; a repeated key keeps the last value.

The tests are in `tests/` (run them with `python -m unittest discover -s tests -t .`). Change the code in place; you may add tests.
