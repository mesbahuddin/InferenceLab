"""Tiny INI-style parser for test fixtures."""


def _strip_comment(value):
    """Remove an inline comment: ';' or '#' preceded by whitespace starts one."""
    for i, ch in enumerate(value):
        if ch in ";#":
            if i == 0 or value[i - 1].isspace():
                return value[:i].rstrip()
    return value.strip()


def _parse_value(value, lineno):
    """Parse the right-hand side of a key = value line."""
    value = value.strip()
    if value.startswith('"'):
        out = []
        i = 1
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
            raise ValueError("unterminated quoted value on line %d" % lineno)
        tail = value[i + 1:].strip()
        if tail and not tail.startswith((";", "#")):
            raise ValueError("junk after closing quote on line %d" % lineno)
        return "".join(out)
    return _strip_comment(value)


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        start = i + 1  # 1-based line number in the original text
        parts = []
        while True:
            stripped = lines[i].strip()
            if stripped.endswith("\\"):
                parts.append(stripped[:-1])
                i += 1
                if i >= len(lines):
                    break
                stripped = lines[i].strip()
                continue
            parts.append(stripped)
            i += 1
            break
        line = "".join(parts).strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        key, sep, value = line.partition("=")
        if not sep:
            raise ValueError("invalid line %d: %s" % (start, lines[start - 1]))
        data[section][key.strip()] = _parse_value(value, start)
    return data