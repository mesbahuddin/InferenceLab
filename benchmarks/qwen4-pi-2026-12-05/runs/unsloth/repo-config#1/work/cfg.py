"""Tiny INI-style parser for test fixtures."""


def _parse_value(value):
    """Return the parsed value for the text that follows the ``=`` sign.

    A value whose first non-space character is a double quote is a quoted
    string: the surrounding quotes are removed, ``\\"`` becomes a literal
    quote and ``\\\\`` a literal backslash, and a comment may follow the
    closing quote (it is discarded).  Any other value is unquoted: a ``;``
    or ``#`` that follows whitespace starts an inline comment, and the
    remaining text is stripped of surrounding whitespace.
    """
    n = len(value)
    i = 0
    while i < n and value[i].isspace():
        i += 1
    if i < n and value[i] == '"':
        i += 1  # skip the opening quote
        out = []
        while i < n:
            c = value[i]
            if c == "\\" and i + 1 < n:
                nxt = value[i + 1]
                if nxt == '"' or nxt == "\\":
                    out.append(nxt)
                    i += 2
                else:
                    out.append("\\")
                    i += 1
            elif c == '"':
                break  # closing quote: ignore anything after it (comment)
            else:
                out.append(c)
                i += 1
        return "".join(out)
    # Unquoted value: drop an inline comment introduced by ; or # after space.
    for j in range(n):
        c = value[j]
        if (c == ";" or c == "#") and j > 0 and value[j - 1].isspace():
            return value[:j].strip()
    return value.strip()


def parse(text):
    data = {"": {}}
    section = ""
    raw_lines = text.splitlines()
    total = len(raw_lines)
    i = 0
    while i < total:
        line_no = i + 1  # 1-indexed line number, for error messages
        line = raw_lines[i].strip()
        i += 1
        # A trailing backslash continues the line onto the next one: drop the
        # backslash and append the next line with its leading whitespace gone.
        while line.endswith("\\") and i < total:
            line = line[:-1] + raw_lines[i].strip()
            i += 1
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError(
                "invalid syntax on line %d: %r" % (line_no, line)
            )
        key, value = line.split("=", 1)
        data[section][key.strip()] = _parse_value(value)
    return data