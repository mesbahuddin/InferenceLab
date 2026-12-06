"""Tiny INI-style parser for test fixtures."""


def parse(text):
    """Parse an INI-style config text into {section: {key: value}}.

    Keys appearing before any [section] go into section "".
    Raises ValueError with a 'line N' message for malformed lines.
    """
    data = {"": {}}
    section = ""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        start = i + 1  # 1-based number of the logical line's first physical line
        parts = []
        # Join continuation lines (a line ending in a backslash); the next
        # line is appended with its leading whitespace stripped.
        while True:
            raw = lines[i] if not parts else lines[i].lstrip()
            i += 1
            if raw.endswith("\\"):
                parts.append(raw[:-1])
                if i >= len(lines):
                    break
            else:
                parts.append(raw)
                break
        line = "".join(parts)

        stripped = line.strip()
        if not stripped or stripped.startswith((";", "#")):
            continue

        if stripped.startswith("["):
            if not stripped.endswith("]"):
                raise ValueError("invalid section header on line %d" % start)
            section = stripped[1:-1].strip()
            data.setdefault(section, {})
            continue

        if "=" not in stripped:
            raise ValueError("expected key = value on line %d" % start)
        key, value = stripped.split("=", 1)
        key = key.strip()
        value = value.strip()

        if value.startswith('"'):
            # Double-quoted value: \" is a quote, \\ is a backslash;
            # a comment may follow the closing quote.
            out = []
            j = 1
            closed = False
            while j < len(value):
                c = value[j]
                if c == "\\" and j + 1 < len(value):
                    nxt = value[j + 1]
                    if nxt == '"':
                        out.append('"')
                    elif nxt == "\\":
                        out.append("\\")
                    else:
                        out.append("\\")
                        out.append(nxt)
                    j += 2
                elif c == '"':
                    closed = True
                    j += 1
                    break
                else:
                    out.append(c)
                    j += 1
            if not closed:
                raise ValueError("unterminated quoted value on line %d" % start)
            rest = value[j:].strip()
            if rest and not rest.startswith((";", "#")):
                raise ValueError(
                    "unexpected text after quoted value on line %d" % start)
            data[section][key] = "".join(out)
        else:
            # Unquoted value: a ';' or '#' following whitespace starts a comment.
            cut = len(value)
            for idx, c in enumerate(value):
                if c in ";#" and idx > 0 and value[idx - 1].isspace():
                    cut = idx
                    break
            data[section][key] = value[:cut].strip()

    return data