"""Tiny INI-style parser for test fixtures."""


def _parse_value(raw):
    """Parse the value part (after the first '=').

    raw: the text following '=', left already considered as-is (we strip left).
    Returns the value string; raises ValueError for an unterminated quote.
    """
    s = raw.lstrip()
    if s.startswith('"'):
        out = []
        j = 1
        closed = False
        while j < len(s):
            ch = s[j]
            if ch == "\\" and j + 1 < len(s) and s[j + 1] in ('"', "\\"):
                out.append(s[j + 1])
                j += 2
                continue
            if ch == '"':
                closed = True
                j += 1
                break
            out.append(ch)
            j += 1
        if not closed:
            raise ValueError("unterminated quoted value")
        return "".join(out)
    # Unquoted value: strip an inline comment. A ';' or '#' that follows
    # whitespace starts a comment; otherwise it is part of the value.
    value = s
    for k, ch in enumerate(s):
        if ch in ";#" and k > 0 and s[k - 1].isspace():
            value = s[:k]
            break
    return value.strip()


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    n = len(lines)
    while i < n:
        start = i + 1  # 1-based line number in the original text
        stripped = lines[i].strip()
        # Blank or whole-line comment (no continuation handling for comments)
        if not stripped or stripped[0] in ";#":
            i += 1
            continue
        # Join continuation lines: a trailing backslash ends the line,
        # unconditionally (even if a quote is open). If the text ends with
        # a backslash, it is removed as well.
        parts = [stripped]
        while i + 1 < n:
            if not parts[-1].endswith("\\"):
                break
            parts[-1] = parts[-1][:-1]  # remove the backslash
            parts.append(lines[i + 1].lstrip())
            i += 1
        if parts[-1].endswith("\\"):
            parts[-1] = parts[-1][:-1]  # trailing backslash at end of text
        logical = "".join(parts).strip()
        if not logical:
            i += 1
            continue
        # Section header
        if logical.startswith("[") and logical.endswith("]"):
            section = logical[1:-1].strip()
            data.setdefault(section, {})
            i += 1
            continue
        # key = value: find the first '=' outside quotes
        eq = -1
        in_q = False
        esc = False
        for idx, ch in enumerate(logical):
            if esc:
                esc = False
                continue
            if in_q and ch == "\\":
                esc = True
                continue
            if ch == '"':
                in_q = not in_q
                continue
            if ch == "=" and not in_q:
                eq = idx
                break
        if eq == -1:
            raise ValueError("invalid syntax on line %d: %r" % (start, logical))
        key = logical[:eq].strip()
        if not key:
            raise ValueError("empty key on line %d: %r" % (start, logical))
        try:
            value = _parse_value(logical[eq + 1:])
        except ValueError:
            raise ValueError("invalid value on line %d: %r" % (start, logical))
        data[section][key] = value
        i += 1
    return data