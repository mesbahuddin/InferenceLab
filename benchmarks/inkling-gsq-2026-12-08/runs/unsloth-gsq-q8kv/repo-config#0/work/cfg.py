"""Tiny INI-style parser for test fixtures."""


def parse(text):
    data = {"": {}}
    section = ""

    # Join lines ending in a backslash (continuation). Line numbers refer to
    # the first physical line of the joined logical line.
    lines = text.splitlines()
    logical = []
    i = 0
    n = len(lines)
    while i < n:
        start = i + 1
        raw = lines[i]
        while raw.rstrip().endswith("\\") and i + 1 < n:
            raw = raw.rstrip()[:-1] + lines[i + 1].lstrip()
            i += 1
        logical.append((start, raw))
        i += 1

    for line_no, raw in logical:
        line = raw.strip()
        if not line:
            continue
        if line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        if "=" not in line:
            raise ValueError(f"line {line_no}: expected key = value")
        key, raw_value = line.split("=", 1)
        key = key.strip()
        raw_value = raw_value.strip()

        if raw_value.startswith('"'):
            # Double-quoted value; comment chars inside quotes are kept.
            out = []
            j = 1
            closed = False
            while j < len(raw_value):
                c = raw_value[j]
                if c == "\\" and j + 1 < len(raw_value):
                    nxt = raw_value[j + 1]
                    if nxt == '"' or nxt == "\\":
                        out.append(nxt)
                    else:
                        out.append(c)
                        out.append(nxt)
                    j += 2
                    continue
                if c == '"':
                    closed = True
                    j += 1
                    break
                out.append(c)
                j += 1
            if not closed:
                raise ValueError(f"line {line_no}: unterminated quoted value")
            rest = raw_value[j:].strip()
            if rest and not rest.startswith(("#", ";")):
                raise ValueError(f"line {line_no}: unexpected trailing content")
            data[section][key] = "".join(out)
        else:
            # Unquoted value; a ';' or '#' preceded by whitespace starts a comment.
            cut = len(raw_value)
            for k in range(1, len(raw_value)):
                c = raw_value[k]
                if (c == ";" or c == "#") and raw_value[k - 1].isspace():
                    cut = k
                    break
            data[section][key] = raw_value[:cut].strip()

    return data
