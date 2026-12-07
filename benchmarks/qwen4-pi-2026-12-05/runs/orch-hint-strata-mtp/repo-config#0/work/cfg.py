"""Tiny INI-style parser for test fixtures."""


class _CfgError(ValueError):
    pass


def _scan_quoted(s, lineno):
    """Parse a double-quoted value from s (which starts at the opening quote).

    Returns (value, index_after_closing_quote)."""
    out = []
    i = 1
    closed = False
    while i < len(s):
        c = s[i]
        if c == "\\":
            if i + 1 < len(s) and s[i + 1] == '"':
                out.append('"')
                i += 2
                continue
            if i + 1 < len(s) and s[i + 1] == "\\":
                out.append("\\")
                i += 2
                continue
            out.append("\\")
            i += 1
            continue
        if c == '"':
            closed = True
            i += 1
            break
        out.append(c)
        i += 1
    if not closed:
        raise _CfgError("unterminated quoted value on line %d" % lineno)
    return "".join(out), i


def _strip_inline_comment(val):
    """Drop a ';' or '#' comment that is preceded by whitespace."""
    for k in range(len(val)):
        if val[k] in ";#" and (k == 0 or val[k - 1].isspace()):
            return val[:k].rstrip()
    return val


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1  # 1-based number of the line the logical line starts on
        buf = lines[i]
        # Join continuation lines (a line ending in a backslash).
        j = i
        while buf.endswith("\\") and j + 1 < len(lines):
            buf = buf[:-1]
            j += 1
            buf += lines[j].lstrip()
        i = j + 1

        line = buf.strip()
        if not line:
            continue
        if line[0] in ";#":
            continue

        if line.startswith("["):
            end = line.find("]")
            if end == -1:
                raise _CfgError("malformed section header on line %d" % lineno)
            section = line[1:end].strip()
            data.setdefault(section, {})
            rest = line[end + 1:].strip()
            if rest and rest[0] not in ";#":
                raise _CfgError(
                    "unexpected text after section header on line %d" % lineno
                )
            continue

        idx = line.find("=")
        if idx == -1:
            raise _CfgError("expected key = value on line %d" % lineno)
        key = line[:idx].strip()
        if not key:
            raise _CfgError("empty key on line %d" % lineno)
        value = line[idx + 1:].lstrip()
        if value.startswith('"'):
            value, after = _scan_quoted(value, lineno)
            remainder = line[idx + 1:].lstrip()[after:].strip()
            if remainder and remainder[0] not in ";#":
                raise _CfgError(
                    "unexpected text after quoted value on line %d" % lineno
                )
        else:
            value = _strip_inline_comment(value.strip())
        data[section][key] = value
    return data