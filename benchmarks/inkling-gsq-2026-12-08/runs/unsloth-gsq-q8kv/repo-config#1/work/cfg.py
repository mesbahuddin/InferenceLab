"""Tiny INI-style parser for test fixtures."""


def _join_continuations(text):
    """Join lines ending with a backslash.

    Returns a list of (line_text, start_lineno) where start_lineno is the
    1-based line number in the original text.
    """
    raw = text.splitlines()
    logical = []
    i = 0
    while i < len(raw):
        start = i + 1
        cur = raw[i]
        while i + 1 < len(raw) and cur.rstrip().endswith("\\"):
            cur = cur.rstrip()[:-1] + raw[i + 1].lstrip()
            i += 1
        logical.append((cur, start))
        i += 1
    return logical


def _strip_comment(line):
    """Remove a trailing comment. A ';' or '#' following whitespace starts
    a comment, but comment characters inside a double-quoted value are kept.
    """
    in_quote = False
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if in_quote:
            if ch == "\\":
                escaped = True
            elif ch == '"':
                in_quote = False
            continue
        if ch == '"':
            in_quote = True
            continue
        if ch in ";#" and idx > 0 and line[idx - 1].isspace():
            return line[:idx]
    return line


def _parse_quoted(value_str, lineno):
    """Parse a double-quoted value starting at index 0 of value_str.
    Returns (value, rest) where rest is the text after the closing quote.
    """
    buf = []
    j = 1
    while j < len(value_str):
        ch = value_str[j]
        if ch == "\\":
            if j + 1 < len(value_str):
                nxt = value_str[j + 1]
                if nxt == '"':
                    buf.append('"')
                elif nxt == "\\":
                    buf.append("\\")
                else:
                    buf.append("\\")
                    buf.append(nxt)
                j += 2
                continue
            j += 1
            continue
        if ch == '"':
            return "".join(buf), value_str[j + 1:]
        buf.append(ch)
        j += 1
    raise ValueError(f"line {lineno}: unterminated quoted value")


def parse(text):
    data = {"": {}}
    section = ""
    for raw_line, lineno in _join_continuations(text):
        line = raw_line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        content = _strip_comment(line).strip()
        if not content:
            continue
        if content.startswith("[") and content.endswith("]"):
            section = content[1:-1].strip()
            data.setdefault(section, {})
            continue
        eq = content.find("=")
        if eq < 0:
            raise ValueError(f"line {lineno}: expected 'key = value'")
        key = content[:eq].strip()
        if not key:
            raise ValueError(f"line {lineno}: empty key")
        value_str = content[eq + 1:].strip()
        if value_str.startswith('"'):
            value, rest = _parse_quoted(value_str, lineno)
            if rest.strip():
                raise ValueError(f"line {lineno}: unexpected content after quoted value")
            data[section][key] = value
        else:
            data[section][key] = value_str
    return data
