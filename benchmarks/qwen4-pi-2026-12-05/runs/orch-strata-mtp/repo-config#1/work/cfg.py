"""Tiny INI-style parser for test fixtures."""


def _join_continuations(text):
    """Join physical lines ending in a backslash.

    Returns a list of (start_line_number, joined_text) logical lines,
    where start_line_number is the 1-based number of the first physical
    line of the logical line in the original text.
    """
    physical = text.splitlines()
    logical = []
    i = 0
    while i < len(physical):
        start = i + 1
        buf = physical[i].rstrip("\r\n")
        i += 1
        while buf.endswith("\\"):
            buf = buf[:-1]
            if i < len(physical):
                buf += physical[i].lstrip()
                i += 1
            else:
                break
        logical.append((start, buf))
    return logical


def _strip_unquoted_comment(value):
    """Remove an inline comment (';' or '#' preceded by whitespace)."""
    for idx, ch in enumerate(value):
        if ch in ";#" and idx > 0 and value[idx - 1].isspace():
            return value[:idx].strip()
    return value.strip()


def _parse_quoted(value, lineno):
    """Parse a double-quoted value; return the unquoted string.

    value starts with '"'. Handles \\ -> " and \\\\ -> \\ (other
    backslashes are kept as-is). Only whitespace and optionally a comment
    may follow the closing quote.
    """
    out = []
    i = 1  # skip the opening quote
    closed = False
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
            closed = True
            break
        out.append(ch)
        i += 1
    if not closed:
        raise ValueError("line %d: unterminated quoted value" % lineno)
    rest = value[i + 1:].strip()
    if rest and rest[0] not in ";#":
        raise ValueError("line %d: unexpected text after quoted value" % lineno)
    return "".join(out)


def parse(text):
    data = {"": {}}
    section = ""
    for lineno, line in _join_continuations(text):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped[0] in ";#":
            continue
        if stripped[0] == "[":
            end = stripped.find("]")
            if end == -1:
                raise ValueError("line %d: malformed section header" % lineno)
            section = stripped[1:end].strip()
            rest = stripped[end + 1:].strip()
            if rest and rest[0] not in ";#":
                raise ValueError("line %d: unexpected text after section header" % lineno)
            data.setdefault(section, {})
            continue
        if "=" not in stripped:
            raise ValueError("line %d: expected key = value" % lineno)
        key, value = stripped.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("line %d: empty key" % lineno)
        if value.lstrip().startswith('"'):
            value = _parse_quoted(value.lstrip(), lineno)
        else:
            value = _strip_unquoted_comment(value)
        data[section][key] = value
    return data