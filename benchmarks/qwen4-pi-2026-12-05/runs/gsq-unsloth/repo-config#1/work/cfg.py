"""Tiny INI-style parser for test fixtures."""


def _strip_comment(value):
    """Strip an inline comment from an unquoted value.

    A ';' or '#' that follows whitespace starts a comment.
    """
    for i, ch in enumerate(value):
        if ch in ";#" and (i == 0 or value[i - 1] in " \t"):
            return value[:i].strip()
    return value.strip()


def _parse_value(raw):
    """Parse the right-hand side of 'key = value'.

    Double-quoted values keep comment characters inside the quotes;
    \" is a quote and \\ is a backslash inside quotes. A comment may
    follow the closing quote.
    """
    stripped = raw.lstrip()
    if stripped.startswith('"'):
        out = []
        j = 1
        while j < len(stripped):
            ch = stripped[j]
            if ch == "\\" and j + 1 < len(stripped):
                nxt = stripped[j + 1]
                if nxt in ('"', "\\"):
                    out.append(nxt)
                    j += 2
                    continue
            if ch == '"':
                # everything after the closing quote is a comment / ignored
                return "".join(out)
            out.append(ch)
            j += 1
        raise ValueError("unterminated quoted value")
    return _strip_comment(raw)


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1  # counted from 1 in the original text
        parts = [lines[i]]
        # A line ending in a backslash continues on the next line:
        # the backslash is removed, the next line's leading whitespace is stripped.
        while parts[-1].rstrip().endswith("\\") and i + 1 < len(lines):
            parts[-1] = parts[-1].rstrip()[:-1]
            parts.append(lines[i + 1].lstrip())
            i += 1
        i += 1
        line = "".join(parts).strip()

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
        if not key:
            raise ValueError("invalid line %d: %r" % (lineno, line))
        data.setdefault(section, {})[key] = _parse_value(value)
    return data