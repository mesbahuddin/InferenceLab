"""Tiny INI-style parser for test fixtures."""

import re


def _strip_comment(s):
    """Remove a trailing comment, respecting double-quoted sections."""
    in_quote = False
    i = 0
    while i < len(s):
        c = s[i]
        if in_quote:
            if c == '\\':
                i += 2
                continue
            if c == '"':
                in_quote = False
        else:
            if c == '"':
                in_quote = True
            elif c in ';#' and (i == 0 or s[i - 1].isspace()):
                return s[:i]
        i += 1
    return s


def _find_eq(s):
    """Index of the first '=' outside quotes, or None."""
    in_quote = False
    i = 0
    while i < len(s):
        c = s[i]
        if in_quote:
            if c == '\\':
                i += 2
                continue
            if c == '"':
                in_quote = False
        else:
            if c == '"':
                in_quote = True
            elif c == '=':
                return i
        i += 1
    return None


def _parse_quoted(s, lineno):
    """Parse a double-quoted value. s starts with '"'.
    Returns (value, rest) where rest is the text after the closing quote."""
    chars = []
    i = 1
    while i < len(s):
        c = s[i]
        if c == '\\':
            if i + 1 >= len(s):
                raise ValueError(f"line {lineno}: trailing backslash in quoted value")
            nxt = s[i + 1]
            if nxt == '"':
                chars.append('"')
            elif nxt == '\\':
                chars.append('\\')
            else:
                chars.append('\\')
                chars.append(nxt)
            i += 2
        elif c == '"':
            return ''.join(chars), s[i + 1:]
        else:
            chars.append(c)
            i += 1
    raise ValueError(f"line {lineno}: unterminated quoted value")


def _logical_lines(text):
    """Split text into (line_number, joined_text) pairs, handling backslash
    line continuation. Line numbers refer to the original text."""
    physical = text.splitlines()
    n = len(physical)
    i = 0
    while i < n:
        lineno = i + 1
        buf = physical[i]
        while buf.rstrip().endswith('\\'):
            buf = buf.rstrip()[:-1]
            if i + 1 >= n:
                break
            buf += physical[i + 1].lstrip()
            i += 1
        yield lineno, buf
        i += 1


def parse(text):
    data = {"": {}}
    section = ""
    for lineno, raw in _logical_lines(text):
        s = _strip_comment(raw).strip()
        if not s:
            continue
        m = re.match(r'^\[(.*)\]$', s)
        if m:
            section = m.group(1).strip()
            data.setdefault(section, {})
            continue
        eq = _find_eq(s)
        if eq is None:
            raise ValueError(f"line {lineno}: expected 'key = value'")
        key = s[:eq].strip()
        if not key:
            raise ValueError(f"line {lineno}: empty key")
        value = s[eq + 1:].strip()
        if value.startswith('"'):
            value, rest = _parse_quoted(value, lineno)
            if rest.strip():
                raise ValueError(f"line {lineno}: unexpected content after closing quote")
        data[section][key] = value
    return data
