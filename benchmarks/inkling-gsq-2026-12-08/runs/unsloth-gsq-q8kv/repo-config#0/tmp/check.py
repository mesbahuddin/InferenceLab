from cfg import parse
print(repr(parse("a = 1\\n2\n")[""]["a"]))          # continuation -> "12"
print(repr(parse("name = \"a\\nb\"\n")[""]["name"]))   # continuation inside quotes -> "ab"
print(repr(parse("x = 1 ; c\n")[""]["x"]))             # comment -> "1"
print(repr(parse("x = 1 ; c # d\n")[""]["x"]))         # comment -> "1"
