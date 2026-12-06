"""Tiny INI-style parser for test fixtures."""


def parse(text):
    data = {"": {}}
    section = ""

    # Join lines that end in a backslash: the backslash is removed and the
    # next physical line is appended with its leading whitespace stripped.
    raw_lines = text.splitlines()
    logical = []  # (line number of first physical line, joined text)
    i = 0
    while i < len(raw_lines):
        lineno = i + 1
        parts = []
        cont = True
        buf = raw_lines[i]
        while cont:
            stripped = buf.rstrip()
            if stripped.endswith("\\"):
                parts.append(stripped[:-1])
                i += 1
                if i < len(raw_lines):
                    buf = raw_lines[i].lstrip()
                else:
                    cont = False
            else:
                parts.append(stripped)
                cont = False
        logical.append((lineno, "".join(parts)))
        i += 1

    for lineno, line in logical:
        line = line.strip()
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
        value = value.lstrip()
        if value.startswith(('"', "'")):
            quote = value[0]
            out = []
            closed = False
            j = 1
            while j < len(value):
                ch = value[j]
                if ch == "\\" and quote == '"' and j + 1 < len(value):
                    nxt = value[j + 1]
                    out.append('"' if nxt == '"' else "\\")
                    j += 2
                    continue
                if ch == quote:
                    closed = True
                    j += 1
                    break
                out.append(ch)
                j += 1
            if not closed:
                raise ValueError(
                    "unterminated quoted value on line %d: %r" % (lineno, line)
                )
            rest = value[j:].strip()
            if rest and not rest.startswith(("#", ";")):
                raise ValueError("invalid syntax on line %d: %r" % (lineno, line))
            value = "".join(out)
        else:
            # An unquoted ';' or '#' preceded by whitespace starts a comment.
            for idx, ch in enumerate(value):
                if ch in ";#":
                    if idx == 0 or value[idx - 1].isspace():
                        value = value[:idx]
                        break
            value = value.strip()
        data[section][key] = value
    return data