"""Tiny INI-style parser for test fixtures."""


def _strip_inline_comment(value):
    """Remove an inline comment from an unquoted value.

    A ';' or '#' that follows whitespace starts a comment.
    """
    for k in range(1, len(value)):
        if value[k] in ";#" and value[k - 1] in " \t":
            return value[:k].rstrip()
    return value


def _parse_value(raw, lineno):
    value = raw.strip()
    if value.startswith('"'):
        out = []
        j = 1
        closed = False
        while j < len(value):
            c = value[j]
            if c == "\\" and j + 1 < len(value) and value[j + 1] in ('"', "\\"):
                out.append(value[j + 1])
                j += 2
            elif c == '"':
                closed = True
                j += 1
                break
            else:
                out.append(c)
                j += 1
        if not closed:
            raise ValueError("line %d: unterminated quoted value" % lineno)
        rest = value[j:].strip()
        if rest and not rest.startswith((";", "#")):
            raise ValueError("line %d: unexpected text after quoted value" % lineno)
        return "".join(out)
    return _strip_inline_comment(value)


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    n = len(lines)
    i = 0
    while i < n:
        lineno = i + 1  # 1-based line number in the original text
        raw = lines[i].rstrip()
        # Line continuation: a line ending in a backslash continues on the
        # next line; the backslash is removed and the next line is appended
        # with its leading whitespace stripped.
        while raw.endswith("\\") and i + 1 < n:
            raw = raw[:-1] + lines[i + 1].lstrip()
            i += 1
            raw = raw.rstrip()
        i += 1
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("line %d: expected 'key = value', got %r" % (lineno, line))
        key, value = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("line %d: empty key" % lineno)
        data[section][key] = _parse_value(value, lineno)
    return data