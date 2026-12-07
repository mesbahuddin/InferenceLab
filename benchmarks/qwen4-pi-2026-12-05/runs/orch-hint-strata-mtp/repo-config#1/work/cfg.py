"""Tiny INI-style parser for test fixtures."""


def _parse_quoted(v, lineno):
    """Parse a double-quoted value. v starts with '"'. Returns (value, rest)."""
    out = []
    i = 1
    while i < len(v):
        ch = v[i]
        if ch == "\\" and i + 1 < len(v) and v[i + 1] in ('"', "\\"):
            out.append(v[i + 1])
            i += 2
        elif ch == '"':
            return "".join(out), v[i + 1:]
        else:
            out.append(ch)
            i += 1
    raise ValueError("line %d: unterminated quoted value" % lineno)


def _strip_inline_comment(raw, lineno):
    """Remove an inline comment from an unquoted raw value.

    A ';' or '#' preceded by whitespace starts a comment; otherwise it is
    part of the value.
    """
    for j, ch in enumerate(raw):
        if ch in "#;" and j > 0 and raw[j - 1] in " \t":
            return raw[:j].strip()
    return raw.strip()


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        start_line = i + 1  # 1-based number of the line where this starts
        raw = lines[i]
        i += 1
        stripped = raw.strip()
        if not stripped or stripped[0] in "#;":
            continue  # blank or whole-line comment
        # Join continuation lines (a line ending in a backslash).
        buf = raw
        while i < n and buf.rstrip().endswith("\\"):
            buf = buf.rstrip()[:-1] + lines[i].lstrip()
            i += 1
        if buf.rstrip().endswith("\\"):
            # Trailing backslash with no line to continue onto: drop it.
            buf = buf.rstrip()[:-1]
        line = buf.strip()

        if line.startswith("["):
            close = line.find("]")
            if close == -1:
                raise ValueError(
                    "line %d: malformed section header: %s" % (start_line, line)
                )
            section = line[1:close].strip()
            rest = line[close + 1:].strip()
            if rest and rest[0] not in "#;":
                raise ValueError(
                    "line %d: unexpected text after section header: %s"
                    % (start_line, line)
                )
            data.setdefault(section, {})
            continue

        if "=" not in line:
            raise ValueError(
                "line %d: expected 'key = value': %s" % (start_line, line)
            )
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("line %d: empty key: %s" % (start_line, line))

        v = raw_value.lstrip()
        if v.startswith('"'):
            value, rest = _parse_quoted(v, start_line)
            rest = rest.lstrip()
            if rest and rest[0] not in "#;":
                raise ValueError(
                    "line %d: unexpected text after quoted value: %s"
                    % (start_line, line)
                )
        else:
            value = _strip_inline_comment(raw_value, start_line)

        data[section][key] = value
    return data