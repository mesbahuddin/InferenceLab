"""Tiny INI-style parser for test fixtures."""

import re

_INLINE_COMMENT = re.compile(r"\s[;#]")


def _parse_quoted(value, lineno):
    """Parse a double-quoted value. Returns (string, rest) where rest is
    everything after the closing quote."""
    out = []
    i = 1
    n = len(value)
    while i < n:
        c = value[i]
        if c == "\\" and i + 1 < n and value[i + 1] in ('"', "\\"):
            out.append(value[i + 1])
            i += 2
        elif c == '"':
            return "".join(out), value[i + 1:]
        else:
            out.append(c)
            i += 1
    raise ValueError("line %d: unterminated quoted value" % lineno)


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1
        line = lines[i]
        # Line continuation: a line ending in backslash joins the next line
        # (its leading whitespace stripped), the backslash removed.
        while line.endswith("\\") and i + 1 < len(lines):
            line = line[:-1] + lines[i + 1].lstrip()
            i += 1
        i += 1

        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ";")):
            continue
        if stripped.startswith("[") and stripped.endswith("]"):
            section = stripped[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in stripped:
            raise ValueError("line %d: expected 'key = value', got %r" % (lineno, stripped))
        key, value = stripped.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("line %d: empty key" % lineno)
        value = value.strip()

        if value.startswith('"'):
            value, rest = _parse_quoted(value, lineno)
            rest = rest.strip()
            if rest and not rest.startswith(("#", ";")):
                raise ValueError("line %d: unexpected text after closing quote: %r" % (lineno, rest))
        else:
            m = _INLINE_COMMENT.search(value)
            if m:
                value = value[:m.start()]
            value = value.strip()

        data[section][key] = value
    return data