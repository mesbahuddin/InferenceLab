"""Tiny INI-style parser for test fixtures."""
import re


def _parse_value(raw, lineno):
    """Return the value string for `key = raw` on original line `lineno`."""
    value = raw.strip()
    if value.startswith('"'):
        out = []
        idx = 1
        closed = False
        while idx < len(value):
            c = value[idx]
            if c == '\\':
                if idx + 1 >= len(value):
                    break
                out.append(value[idx + 1])
                idx += 2
            elif c == '"':
                closed = True
                idx += 1
                break
            else:
                out.append(c)
                idx += 1
        if not closed:
            raise ValueError("unterminated quoted value on line %d" % lineno)
        rest = value[idx:].strip()
        if rest and not rest.startswith(("#", ";")):
            raise ValueError("trailing content after quoted value on line %d"
                             % lineno)
        return "".join(out)
    # Unquoted: a ';' or '#' following whitespace starts an inline comment.
    m = re.search(r"\s[;#]", value)
    if m:
        value = value[:m.start()]
    return value.strip()


def parse(text):
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        lineno = i + 1  # 1-based number of the line the logical line starts on
        parts = []
        while True:
            raw = lines[i]
            i += 1
            if raw.endswith("\\"):
                parts.append(raw[:-1])  # backslash removed, continue
                if i >= len(lines):
                    break
                continue
            parts.append(raw)
            break
        logical = parts[0]
        for p in parts[1:]:
            logical += p.lstrip()  # next line appended, leading whitespace stripped
        line = logical.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError("invalid syntax on line %d: %r" % (lineno, line))
        key, value = line.split("=", 1)
        key = key.strip()
        if not key:
            raise ValueError("empty key on line %d" % lineno)
        data[section][key] = _parse_value(value, lineno)
    return data