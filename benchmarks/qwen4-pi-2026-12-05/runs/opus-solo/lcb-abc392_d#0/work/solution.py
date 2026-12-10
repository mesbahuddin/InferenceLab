import sys
import numpy as np


def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    pos = 1
    rows = []
    vals = []
    weights = []
    for i in range(n):
        k = int(data[pos]); pos += 1
        a = np.array(data[pos:pos + k], dtype=np.int64); pos += k
        rows.append(np.full(k, i, dtype=np.int64))
        vals.append(a)
        weights.append(np.full(k, 1.0 / k))
    rows = np.concatenate(rows)
    vals = np.concatenate(vals)
    weights = np.concatenate(weights)
    uniq, idx = np.unique(vals, return_inverse=True)
    m = np.zeros((n, len(uniq)), dtype=np.float64)
    np.add.at(m, (rows, idx), weights)
    p = m @ m.T
    np.fill_diagonal(p, -1.0)
    print("%.15f" % p.max())


main()
