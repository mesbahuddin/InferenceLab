"""Tiny INI-style parser for test fixtures."""


def _strip_inline_comment(value):
    """Remove an inline comment from an unquoted value.

    A ';' or '#' that follows whitespace begins a comment; everything from
    that point onward is discarded. Surrounding whitespace is stripped.
    """
    for k in range(1, len(value)):
        if value[k] in ("#", ";") and value[k - 1] in (" ", "\t"):
            return value[: k - 1].strip()
    return value.strip()


def _parse_quoted(value, line_num):
    """Parse a double-quoted value.

    ``value`` is the stripped text beginning with a double quote. The quotes
    are removed; comment characters inside the quotes are kept. Inside the
    quotes, \\" is a quote and \\\\ is a backslash. A comment may follow the
    closing quote.
    """
    out = []
    j = 1  # skip the opening quote
    closed = False
    while j < len(value):
        ch = value[j]
        if ch == "\\" and j + 1 < len(value):
            nxt = value[j + 1]
            if nxt == '"':
                out.append('"')
                j += 2
                continue
            if nxt == "\\":
                out.append("\\")
                j += 2
                continue
        if ch == '"':
            closed = True
            j += 1
            break
        out.append(ch)
        j += 1
    if not closed:
        raise ValueError(f"line {line_num}: unterminated quoted value")
    # Anything after the closing quote must be whitespace or a comment.
    rest = value[j:].lstrip()
    if rest and rest[0] not in ("#", ";"):
        raise ValueError(f"line {line_num}: trailing content after quoted value")
    return "".join(out)


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    n = len(lines)
    i = 0
    while i < n:
        line_num = i + 1  # 1-based, counted in the original text
        line = lines[i].strip()
        i += 1

        # Blank lines and whole-line comments are skipped.
        if not line or line.startswith(("#", ";")):
            continue

        # Line continuation: a trailing backslash is removed and the next
        # line is appended with its leading whitespace stripped.
        while line.endswith("\\") and i < n:
            line = line[:-1] + lines[i].lstrip()
            i += 1

        # Section header.
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue

        # key = value pair.
        if "=" not in line:
            raise ValueError(f"Invalid syntax at line {line_num}: {line!r}")
        key, value_raw = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError(f"Invalid syntax at line {line_num}: {line!r}")

        value_stripped = value_raw.strip()
        if value_stripped.startswith('"'):
            value = _parse_quoted(value_stripped, line_num)
        else:
            value = _strip_inline_comment(value_raw)

        # A repeated key keeps the last value.
        data[section][key] = value

    return data