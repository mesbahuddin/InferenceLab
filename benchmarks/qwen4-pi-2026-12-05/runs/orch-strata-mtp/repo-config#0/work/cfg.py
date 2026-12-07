"""Tiny INI-style parser for test fixtures."""


def _join_continuations(lines):
    """Join physical lines ending in a backslash.

    Returns a list of (physical_line_number_of_first_line, joined_text).
    Joins are done before comment handling and are not applied to
    whole-line comments.
    """
    result = []
    i = 0
    n = len(lines)
    while i < n:
        start_num = i + 1
        stripped = lines[i].rstrip()
        if stripped.lstrip().startswith((";", "#")):
            # whole-line comments never continue
            result.append((start_num, stripped))
            i += 1
            continue
        buf = stripped
        while buf.endswith("\\"):
            buf = buf[:-1]
            i += 1
            if i >= n:
                # trailing backslash on the final line is just removed
                break
            buf += lines[i].lstrip()
            if lines[i].lstrip().startswith((";", "#")):
                # don't apply continuations to whole-line comments
                break
        result.append((start_num, buf))
        i += 1
    return result


def _strip_inline_comment(s):
    """Remove an unquoted inline comment.

    A ';' or '#' preceded by whitespace (or at the start) begins the
    comment; otherwise the character is kept.
    """
    for i, c in enumerate(s):
        if c in ";#":
            if i == 0 or s[i - 1].isspace():
                return s[:i]
    return s


def _parse_quoted(s, i, line_num):
    """Parse a double-quoted value starting at s[i] == '"'.

    Returns (value, index_after_closing_quote).
    """
    out = []
    i += 1
    while True:
        if i >= len(s):
            raise ValueError("unterminated quote on line %d" % line_num)
        c = s[i]
        if c == "\\":
            if i + 1 >= len(s):
                raise ValueError("unterminated quote on line %d" % line_num)
            nxt = s[i + 1]
            if nxt == '"':
                out.append('"')
            elif nxt == "\\":
                out.append("\\")
            else:
                out.append("\\")
                out.append(nxt)
            i += 2
        elif c == '"':
            return "".join(out), i + 1
        else:
            out.append(c)
            i += 1


def parse(text):
    data = {"": {}}
    section = ""
    for line_num, line in _join_continuations(text.splitlines()):
        line = line.strip()
        if not line:
            continue
        if line.lstrip().startswith((";", "#")):
            # whole-line comment
            continue
        if line.startswith("["):
            content = _strip_inline_comment(line).strip()
            if not (content.startswith("[") and content.endswith("]")
                    and len(content) >= 2):
                raise ValueError("bad section header on line %d" % line_num)
            section = content[1:-1].strip()
            data.setdefault(section, {})
            continue
        eq = line.find("=")
        if eq <= 0:
            raise ValueError("bad line on line %d" % line_num)
        key = line[:eq].strip()
        if not key:
            raise ValueError("empty key on line %d" % line_num)
        rest = line[eq + 1:].lstrip()
        if rest.startswith('"'):
            value, after = _parse_quoted(rest, 0, line_num)
            tail = rest[after:].strip()
            if tail and not tail.startswith((";", "#")):
                raise ValueError("trailing garbage on line %d" % line_num)
        else:
            value = _strip_inline_comment(rest).strip()
        data[section][key] = value
    return data