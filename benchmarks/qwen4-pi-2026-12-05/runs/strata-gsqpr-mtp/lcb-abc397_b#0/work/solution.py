S = input().strip()
target = "io"
inserts = 0
for idx, c in enumerate(S):
    if c != target[idx % 2]:
        inserts += 1
if (len(S) + inserts) % 2 == 1:
    inserts += 1
print(inserts)