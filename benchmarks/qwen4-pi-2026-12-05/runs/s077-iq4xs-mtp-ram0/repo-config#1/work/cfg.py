"""Tiny INI-style parser for test fixtures."""


def _join_continuations(text):
    """Yield (lineno, joined_line) tuples, joining backslash continuations.

    A line ending in a backslash continues on the next line: the backslash is
    removed and the next line is appended with its leading whitespace stripped.
    lineno is the 1-based number of the first line of the logical line.
    """
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        lineno = i + 1
        parts = [lines[i].rstrip()]
        while parts[-1].endswith("\\") and i + 1 < n:
            parts[-1] = parts[-1][:-1]  # remove the backslash
            i += 1
            parts.append(lines[i].lstrip())
        yield lineno, "".join(parts)
        i += 1


def _strip_inline_comment(value):
    """Remove a comment that starts with ';' or '#' following whitespace."""
    for i, ch in enumerate(value):
        if ch in ";#" and i > 0 and value[i - 1].isspace():
            return value[:i]
    return value


def _parse_quoted(value):
    """Parse a double-quoted value starting at value[0] == '\"'.

    Returns (content, rest) where rest is the text after the closing quote.
    Inside quotes \" is a quote and \\ is a backslash.
    Raises ValueError on an unterminated quote.
    """
    out = []
    i = 1
    while i < len(value):
        ch = value[i]
        if ch == "\\" and i + 1 < len(value):
            nxt = value[i + 1]
            if nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(ch)
                out.append(nxt)
            i += 2
            continue
        if ch == '"':
            return "".join(out), value[i + 1:]
        out.append(ch)
        i += 1
    raise ValueError("unterminated quoted value")


def parse(text):
    data = {"": {}}
    section = ""
    for lineno, line in _join_continuations(text):
        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("invalid line %d: %r" % (lineno, line))
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith('"'):
            value, rest = _parse_quoted(value)
            rest = rest.strip()
            if rest and not rest.startswith(("#", ";")):
                raise ValueError("invalid line %d: %r" % (lineno, line))
        else:
            value = _strip_inline_comment(value).strip()
        data[section][key] = value
    return data