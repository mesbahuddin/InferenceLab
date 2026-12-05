"""Tiny INI-style parser for test fixtures."""

import re


def _comment_start(s):
    """Return index where a comment starts (';' or '#' after whitespace)."""
    for i, ch in enumerate(s):
        if ch in ";#" and i > 0 and s[i - 1].isspace():
            return i
    return len(s)


def _parse_value(s, lineno):
    """Parse the text after '=' for a key on line `lineno`."""
    s = s.lstrip()
    if s.startswith('"'):
        out = []
        i = 1
        closed = False
        while i < len(s):
            c = s[i]
            if c == "\\" and i + 1 < len(s) and s[i + 1] in ('"', "\\"):
                out.append(s[i + 1])
                i += 2
            elif c == '"':
                closed = True
                break
            else:
                out.append(c)
                i += 1
        if not closed:
            raise ValueError("unterminated quoted value on line %d" % lineno)
        rest = _strip_comment(s[i + 1:])
        if rest.strip():
            raise ValueError("trailing text after quoted value on line %d" % lineno)
        return "".join(out)
    return s[:_comment_start(s)].strip()


def _strip_comment(s):
    return s[:_comment_start(s)]


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        start_line = i + 1  # 1-based line number in the original text
        line = lines[i]
        # Line continuation: a trailing backslash joins the next line
        # (its leading whitespace is stripped).
        while line.rstrip().endswith("\\") and i + 1 < len(lines):
            line = line.rstrip()[:-1] + lines[i + 1].lstrip()
            i += 1
        i += 1

        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue

        if line.startswith("["):
            m = re.match(r"\[([^\]]*)\]", line)
            if m and not _strip_comment(line[m.end():]).strip():
                section = m.group(1).strip()
                data.setdefault(section, {})
                continue
            raise ValueError("invalid section header on line %d" % start_line)

        if "=" not in line:
            raise ValueError("invalid line on line %d" % start_line)
        key, value = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("missing key on line %d" % start_line)
        data[section][key] = _parse_value(value, start_line)
    return data