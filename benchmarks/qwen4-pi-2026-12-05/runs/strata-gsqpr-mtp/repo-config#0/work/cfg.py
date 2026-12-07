"""Tiny INI-style parser for test fixtures."""


def _continues(line):
    """True if the physical line ends with a backslash outside a quoted string."""
    in_quotes = False
    i = 0
    n = len(line)
    while i < n:
        c = line[i]
        if in_quotes:
            if c == "\\":
                i += 2  # \" and \\ are escapes inside quotes
                continue
            if c == '"':
                in_quotes = False
        elif c == '"':
            in_quotes = True
        i += 1
    return not in_quotes and line.endswith("\\")


def _parse_value(value, lineno):
    """Return the value of a key, resolving quotes and inline comments."""
    if value.startswith('"'):
        out = []
        i = 1
        n = len(value)
        while i < n:
            c = value[i]
            if c == "\\":
                if i + 1 >= n:
                    raise ValueError("unterminated quoted value on line %d" % lineno)
                nxt = value[i + 1]
                if nxt in ('"', "\\"):
                    out.append(nxt)
                else:
                    out.append(c)
                    out.append(nxt)
                i += 2
                continue
            if c == '"':
                rest = value[i + 1:].strip()
                if rest and rest[0] not in (";", "#"):
                    raise ValueError(
                        "trailing garbage after quoted value on line %d" % lineno
                    )
                return "".join(out)
            out.append(c)
            i += 1
        raise ValueError("unterminated quoted value on line %d" % lineno)
    # Unquoted: a ';' or '#' following whitespace starts an inline comment.
    for i, c in enumerate(value):
        if c in (";", "#") and i > 0 and value[i - 1].isspace():
            return value[:i].strip()
    return value.strip()


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1  # 1-based number in the original text
        raw = lines[i]
        i += 1
        while _continues(raw):
            if i >= len(lines):
                break
            raw = raw[:-1] + lines[i].lstrip()
            i += 1
        line = raw.strip()
        if not line or line[0] in (";", "#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("invalid line %d: %r" % (lineno, line))
        key, value = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("invalid line %d: %r" % (lineno, line))
        data[section][key] = _parse_value(value.strip(), lineno)
    return data