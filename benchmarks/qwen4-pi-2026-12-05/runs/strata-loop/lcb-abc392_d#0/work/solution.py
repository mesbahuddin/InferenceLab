import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    idx = 1
    vecs = []
    for _ in range(n):
        k = int(data[idx]); idx += 1
        d = {}
        for j in range(idx, idx + k):
            v = data[j]
            d[v] = d.get(v, 0) + 1
        idx += k
        inv = 1.0 / k
        vecs.append({v: c * inv for v, c in d.items()})

    best = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            a, b = vecs[i], vecs[j]
            if len(a) > len(b):
                a, b = b, a
            s = 0.0
            get = b.get
            for v, c in a.items():
                o = get(v)
                if o is not None:
                    s += c * o
            if s > best:
                best = s
    print(f"{best:.15f}")

main()