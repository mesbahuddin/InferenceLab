"""Tiny INI-style parser for test fixtures."""


def _strip_inline_comment(value):
    """Remove a `;`/`#` comment that is preceded by whitespace."""
    for i, ch in enumerate(value):
        if i > 0 and ch in ";#" and value[i - 1].isspace():
            return value[:i].rstrip()
    return value


def _parse_quoted(value, lineno):
    """Parse a double-quoted value. Returns the unquoted string or raises."""
    out = []
    i = 1  # skip opening quote
    closed = False
    while i < len(value):
        c = value[i]
        if c == "\\" and i + 1 < len(value) and value[i + 1] in ('"', "\\"):
            out.append(value[i + 1])
            i += 2
        elif c == '"':
            closed = True
            break
        else:
            out.append(c)
            i += 1
    if not closed:
        raise ValueError("malformed line %d: unterminated quote: %r" % (lineno, value))
    rest = value[i + 1:].strip()
    if rest and not rest.startswith((";", "#")):
        raise ValueError("malformed line %d: junk after closing quote: %r" % (lineno, value))
    return "".join(out)


def parse(text):
    data = {"": {}}
    section = ""
    physical = text.splitlines()
    i = 0
    n = len(physical)
    while i < n:
        # Join continuation lines (trailing backslash) first.
        start = i + 1  # 1-based physical line number of the first line
        parts = []
        continuing = False
        while True:
            line = physical[i]
            i += 1
            if continuing:
                line = line.lstrip()
            if line.endswith("\\"):
                parts.append(line[:-1])
                if i < n:
                    continuing = True
                    continue
                break
            parts.append(line)
            break
        line = "".join(parts)
        stripped = line.strip()
        if not stripped or stripped.startswith((";", "#")):
            continue
        if stripped.startswith("["):
            end = stripped.find("]")
            if end == -1:
                raise ValueError("malformed line %d: %r" % (start, stripped))
            section = stripped[1:end].strip()
            rest = stripped[end + 1:].strip()
            if rest and not rest.startswith((";", "#")):
                raise ValueError("malformed line %d: junk after section: %r" % (start, stripped))
            data.setdefault(section, {})
            continue
        if "=" not in stripped:
            raise ValueError("malformed line %d: %r" % (start, stripped))
        key, value = stripped.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("malformed line %d: empty key: %r" % (start, stripped))
        raw = value  # value right after '=', retains whitespace after '='
        value = value.strip()
        if value.startswith('"'):
            data[section][key] = _parse_quoted(value, start)
        elif value and value[0] in ";#":
            # A leading `;`/`#` is a comment only if whitespace preceded it
            # in the original line (i.e. between '=' and the marker).
            if raw[: len(raw) - len(raw.lstrip())]:
                # Whitespace between '=' and the marker: the marker starts
                # a comment, so there is no value.
                data[section][key] = ""
            else:
                # Marker is part of the value; strip any later inline comment.
                data[section][key] = _strip_inline_comment(value)
        else:
            data[section][key] = _strip_inline_comment(value).strip()
    return data