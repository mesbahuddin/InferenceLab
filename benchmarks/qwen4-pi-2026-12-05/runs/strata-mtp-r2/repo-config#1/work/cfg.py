"""Tiny INI-style parser for test fixtures."""

import re


def _join_continuations(lines):
    """Join physical lines into logical lines.

    Yields (start_line_no, text) where start_line_no is the 1-based number of
    the first physical line of the logical line. A physical line ending in a
    backslash is continued on the next line: the backslash is removed and the
    next line is appended with its leading whitespace stripped.
    """
    buf = None
    start = 0
    for i, phys in enumerate(lines):
        if buf is None:
            buf = phys
            start = i + 1
            if phys.rstrip("\n").endswith("\\"):
                buf = phys.rstrip("\n")[:-1]
                continue
            yield start, buf
            buf = None
        else:
            cont = phys.rstrip("\n").endswith("\\")
            buf += phys.rstrip("\n").lstrip()[:-1] if cont else phys.rstrip("\n").lstrip()
            if cont:
                continue
            yield start, buf
            buf = None
    if buf is not None:
        yield start, buf


def _strip_inline_comment(value):
    """Remove a trailing comment (';' or '#' preceded by whitespace)."""
    m = re.search(r"\s[;#]", value)
    if m:
        return value[:m.start()]
    return value


def _parse_quoted(value, line_no):
    """Parse a double-quoted value starting at value[0] == '"'.

    Returns (content, rest) where rest is everything after the closing quote.
    Inside quotes \" is a quote and \\ is a backslash.
    """
    out = []
    i = 1
    while i < len(value):
        c = value[i]
        if c == "\\" and i + 1 < len(value):
            nxt = value[i + 1]
            if nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(c)
                out.append(nxt)
            i += 2
            continue
        if c == '"':
            return "".join(out), value[i + 1:]
        out.append(c)
        i += 1
    raise ValueError("unterminated quoted value on line %d" % line_no)


def parse(text):
    data = {"": {}}
    section = ""
    for line_no, line in _join_continuations(text.splitlines(True)):
        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("invalid line %d: %r" % (line_no, line))
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith('"'):
            value, rest = _parse_quoted(value, line_no)
            rest = rest.strip()
            if rest and not rest.startswith(("#", ";")):
                raise ValueError("unexpected text after quoted value on line %d" % line_no)
        else:
            value = _strip_inline_comment(value).strip()
        data[section][key] = value
    return data