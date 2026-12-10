"""Tiny INI-style parser for test fixtures."""


def parse(text):
    data = {"": {}}
    section = ""
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("#", ";")):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1].strip()
            data.setdefault(section, {})
            continue
        key, value = line.split("=", 1)
        data[section][key.strip()] = value.strip()
    return data
