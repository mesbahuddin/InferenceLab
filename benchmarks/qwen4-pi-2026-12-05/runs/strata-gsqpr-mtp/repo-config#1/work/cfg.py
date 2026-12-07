"""Tiny INI-style parser for test fixtures."""


def _logical_lines(text):
    """Join backslash-continued lines, yielding (original_line_number, text)."""
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        lineno = i + 1
        buf = lines[i]
        while buf.endswith("\\") and i + 1 < len(lines):
            buf = buf[:-1] + lines[i + 1].lstrip()
            i += 1
        out.append((lineno, buf))
        i += 1
    return out


def _strip_inline_comment(value):
    """Cut an unquoted value at the first ';' or '#' that follows whitespace."""
    for i, ch in enumerate(value):
        if ch in ";#" and (i == 0 or value[i - 1] in " \t"):
            return value[:i]
    return value


def _unquote(value, lineno):
    """Parse a double-quoted value; comment may follow the closing quote."""
    res = []
    i = 1  # skip opening quote
    closed = False
    while i < len(value):
        c = value[i]
        if c == "\\":
            if i + 1 >= len(value):
                raise ValueError(
                    "line %d: unterminated escape in value: %r" % (lineno, value)
                )
            res.append(value[i + 1])  # \" -> quote, \\ -> backslash
            i += 2
        elif c == '"':
            closed = True
            i += 1
            break
        else:
            res.append(c)
            i += 1
    if not closed:
        raise ValueError("line %d: unterminated quoted value: %r" % (lineno, value))
    rest = value[i:]
    if rest.strip() and rest.lstrip()[0] not in ";#":
        raise ValueError(
            "line %d: unexpected text after closing quote: %r" % (lineno, rest)
        )
    return "".join(res)


def parse(text):
    data = {"": {}}
    section = ""
    for lineno, line in _logical_lines(text):
        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("line %d: invalid line: %r" % (lineno, line))
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if value.startswith('"'):
            value = _unquote(value, lineno)
        else:
            value = _strip_inline_comment(value).strip()
        data[section][key] = value
    return data