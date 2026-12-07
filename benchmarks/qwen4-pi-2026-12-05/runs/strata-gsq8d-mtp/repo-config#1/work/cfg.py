"""Tiny INI-style parser for test fixtures."""


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1  # 1-based line number in the original text
        raw = lines[i]
        i += 1
        # Join continuation lines: a line ending in '\' continues on the
        # next line; the backslash is removed and the next line is appended
        # with its leading whitespace stripped.
        while raw.endswith("\\") and i < len(lines):
            raw = raw[:-1] + lines[i].lstrip()
            i += 1
        line = raw.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("invalid line %d: %r" % (lineno, line))
        key, value_raw = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("invalid line %d: %r" % (lineno, line))
        data[section][key] = _parse_value(value_raw, lineno)
    return data


def _parse_value(value_raw, lineno):
    value_raw = value_raw.lstrip()
    if value_raw.startswith('"'):
        out = []
        j = 1
        closed = False
        while j < len(value_raw):
            c = value_raw[j]
            if c == "\\" and j + 1 < len(value_raw) and value_raw[j + 1] in ('"', "\\"):
                out.append(value_raw[j + 1])
                j += 2
            elif c == '"':
                closed = True
                j += 1
                break
            else:
                out.append(c)
                j += 1
        if not closed:
            raise ValueError("unterminated quoted value on line %d" % lineno)
        rest = value_raw[j:].lstrip()
        if rest and not rest.startswith((";", "#")):
            raise ValueError("trailing content after quoted value on line %d" % lineno)
        return "".join(out)
    # Unquoted value: a ';' or '#' that starts at the beginning or follows
    # whitespace begins a comment.
    end = len(value_raw)
    for k in range(len(value_raw)):
        c = value_raw[k]
        if c in ";#" and (k == 0 or value_raw[k - 1].isspace()):
            end = k
            break
    return value_raw[:end].strip()