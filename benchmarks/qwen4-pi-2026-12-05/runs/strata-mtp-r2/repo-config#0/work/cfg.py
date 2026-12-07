"""Tiny INI-style parser for test fixtures."""

import re


def _inline_comment(value):
    """Return value with an inline comment removed.

    A ';' or '#' that follows whitespace starts a comment.
    """
    m = re.search(r"\s[;#]", value)
    if m:
        return value[:m.start()]
    return value


def _parse_quoted(value, lineno):
    """Parse a double-quoted value; returns (content, rest_after_quote)."""
    out = []
    j = 1
    while j < len(value):
        c = value[j]
        if c == "\\" and j + 1 < len(value):
            nxt = value[j + 1]
            if nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append(c)
                out.append(nxt)
            j += 2
            continue
        if c == '"':
            return "".join(out), value[j + 1:]
        out.append(c)
        j += 1
    raise ValueError("unterminated quoted value on line %d" % lineno)


def parse(text):
    data = {"": {}}
    section = ""
    raw = text.splitlines()
    i = 0
    while i < len(raw):
        lineno = i + 1  # line number in the original text (1-based)
        line = raw[i]
        # Line continuation: a trailing backslash joins the next line.
        while line.endswith("\\") and i + 1 < len(raw):
            line = line[:-1] + raw[i + 1].lstrip()
            i += 1
        i += 1

        s = line.strip()
        if not s or s.startswith((";", "#")):
            continue
        if s.startswith("["):
            if not s.endswith("]"):
                raise ValueError("invalid line %d: %s" % (lineno, s))
            section = s[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in s:
            raise ValueError("invalid line %d: %s" % (lineno, s))
        key, value = s.split("=", 1)
        key = key.strip()
        value = value.strip()

        if value.startswith('"'):
            content, rest = _parse_quoted(value, lineno)
            rest = rest.strip()
            if rest and not rest.startswith((";", "#")):
                raise ValueError("invalid line %d: %s" % (lineno, s))
            data[section][key] = content
        else:
            data[section][key] = _inline_comment(value).strip()
    return data