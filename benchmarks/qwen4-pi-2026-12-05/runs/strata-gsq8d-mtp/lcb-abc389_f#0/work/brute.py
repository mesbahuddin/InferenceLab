import sys
data = sys.stdin.buffer.read().split()
n = int(data[0])
contests = [(int(data[1+2*i]), int(data[2+2*i])) for i in range(n)]
q = int(data[1+2*n])
out = []
for j in range(q):
    x = int(data[2+2*n+j])
    for L, R in contests:
        if L <= x <= R:
            x += 1
    out.append(x)
print('\n'.join(map(str, out)))
