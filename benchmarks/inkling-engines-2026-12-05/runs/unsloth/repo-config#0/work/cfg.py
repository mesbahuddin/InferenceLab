"""Tiny INI-style parser for test fixtures."""


def _logical_lines(text):
    """Split into logical lines, handling backslash continuation.

    Returns a list of (start_line_no, content) with 1-based line numbers
    referring to the original text.
    """
    lines = text.splitlines()
    n = len(lines)
    logical = []
    i = 0
    while i < n:
        start = i + 1
        content = lines[i]
        while True:
            stripped = content.rstrip()
            if stripped.endswith('\\'):
                content = stripped[:-1]
                if i + 1 >= n:
                    break
                i += 1
                content += lines[i].lstrip()
            else:
                break
        logical.append((start, content))
        i += 1
    return logical


def _parse_value(value_raw, lineno):
    v = value_raw.strip()
    if v.startswith('"'):
        i = 1
        out = []
        while i < len(v):
            c = v[i]
            if c == '\\' and i + 1 < len(v) and v[i + 1] in ('"', '\\'):
                out.append(v[i + 1])
                i += 2
                continue
            if c == '"':
                break
            out.append(c)
            i += 1
        else:
            raise ValueError(f'line {lineno}: unterminated quoted value')
        tail = v[i + 1:].strip()
        if tail and not tail.startswith((';', '#')):
            raise ValueError(f'line {lineno}: unexpected content after closing quote')
        return ''.join(out)
    # Unquoted value: cut at the first ';' or '#' following whitespace.
    cut = None
    for j in range(1, len(v)):
        if v[j] in ';#' and v[j - 1].isspace():
            cut = j
            break
    if cut is not None:
        v = v[:cut]
    return v.strip()


def parse(text):
    data = {"": {}}
    section = ""
    for start, raw in _logical_lines(text):
        line = raw.strip()
        if not line:
            continue
        if line.startswith((';', '#')):
            continue
        if line.startswith('[') and line.endswith(']') and len(line) >= 2:
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if '=' not in line:
            raise ValueError(f'line {start}: expected key = value')
        key_s, value_s = line.split('=', 1)
        key = key_s.strip()
        if not key:
            raise ValueError(f'line {start}: empty key')
        data[section][key] = _parse_value(value_s, start)
    return data
