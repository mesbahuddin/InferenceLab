"""Tiny INI-style parser for test fixtures."""


def _strip_comment(value):
    """Strip trailing whitespace and a comment from an unquoted value.

    A ';' or '#' that follows whitespace starts a comment.
    """
    for i, c in enumerate(value):
        if c in ";#" and i > 0 and value[i - 1] in " \t":
            return value[:i].strip(" \t")
    return value.strip(" \t")


def _read_quoted(value):
    """Parse a double-quoted value at the start of `value`.

    Returns (content, rest) or None if value does not start with '"'.
    Inside quotes, \\" is a quote and \\\\ is a backslash.
    """
    if not value.startswith('"'):
        return None
    out = []
    i = 1
    while i < len(value):
        c = value[i]
        if c == "\\":
            if i + 1 < len(value):
                out.append(value[i + 1])
            i += 2
            continue
        if c == '"':
            return "".join(out), value[i + 1:]
        out.append(c)
        i += 1
    raise ValueError("unterminated quoted value")


def _logical_lines(text):
    """Yield (original_line_number, logical_line) pairs.

    A physical line ending in a backslash continues on the next line: the
    backslash is removed and the next line is appended with its leading
    whitespace stripped.
    """
    number = 1
    pending = None
    start = 0
    for raw in text.splitlines():
        if pending is None:
            start = number
            current = raw
        else:
            current = pending + raw.lstrip(" \t")
        if current.endswith("\\"):
            pending = current[:-1]
            number += 1
            continue
        yield start, current
        pending = None
        number += 1
    if pending is not None:
        yield start, pending


def parse(text):
    data = {"": {}}
    section = ""
    for num, line in _logical_lines(text):
        s = line.strip()
        if not s or s.startswith(("#", ";")):
            continue
        if s.startswith("["):
            if not s.endswith("]"):
                raise ValueError("line %d: invalid section header" % num)
            section = s[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in s:
            raise ValueError("line %d: expected [section] or key = value" % num)
        key, raw_value = s.split("=", 1)
        key = key.strip()
        value = raw_value.lstrip(" \t")
        quoted = _read_quoted(value)
        if quoted is not None:
            content, rest = quoted
            rest = rest.strip()
            if rest and not rest.startswith(("#", ";")):
                raise ValueError(
                    "line %d: unexpected text after quoted value" % num
                )
            data[section][key] = content
        else:
            data[section][key] = _strip_comment(raw_value)
    return data