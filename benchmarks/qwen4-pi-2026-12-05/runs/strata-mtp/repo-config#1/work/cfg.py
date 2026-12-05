"""Tiny INI-style parser for test fixtures."""

import re


def _join_continuations(lines):
    """Join lines ending in a backslash with the next line.

    Returns a list of (original_line_number, joined_line) with line numbers
    counted from 1 in the original text.
    """
    result = []
    i = 0
    n = len(lines)
    while i < n:
        start = i + 1
        raw = lines[i].rstrip()
        i += 1
        parts = [raw]
        while parts[-1].endswith("\\") and i < n:
            parts[-1] = parts[-1][:-1]
            parts.append(lines[i].lstrip().rstrip())
            i += 1
        result.append((start, "".join(parts)))
    return result


def _parse_quoted(value, start):
    """Parse a double-quoted value; value starts with '"'.

    Returns the unquoted string and whatever follows the closing quote.
    Inside quotes \\" is a quote and \\\\ is a backslash.
    """
    out = []
    i = 1
    n = len(value)
    while i < n:
        c = value[i]
        if c == "\\" and i + 1 < n:
            nxt = value[i + 1]
            if nxt == '"':
                out.append('"')
                i += 2
                continue
            if nxt == "\\":
                out.append("\\")
                i += 2
                continue
        if c == '"':
            return "".join(out), value[i + 1:]
        out.append(c)
        i += 1
    raise ValueError("line %d: unterminated quoted value: %s" % (start, value))


def parse(text):
    data = {"": {}}
    section = ""
    for start, line in _join_continuations(text.splitlines()):
        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("["):
            if not line.endswith("]"):
                raise ValueError("line %d: invalid section header: %s" % (start, line))
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("line %d: expected key = value: %s" % (start, line))
        key, value = line.split("=", 1)
        value = value.strip()
        if value.startswith('"'):
            # anything after the closing quote (comment or blank) is ignored
            value, _rest = _parse_quoted(value, start)
        else:
            if value.startswith((";", "#")):
                value = ""
            else:
                value = re.split(r"\s[;#]", value, maxsplit=1)[0].rstrip()
        data[section][key.strip()] = value
    return data