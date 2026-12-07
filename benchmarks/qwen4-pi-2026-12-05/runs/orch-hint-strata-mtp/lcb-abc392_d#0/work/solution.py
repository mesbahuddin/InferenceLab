import sys
import numpy as np

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    dice = []
    for _ in range(n):
        k = int(data[pos]); pos += 1
        arr = np.array(data[pos:pos + k], dtype=np.int64)
        pos += k
        uniq, counts = np.unique(arr, return_counts=True)
        dice.append((uniq, counts, k))

    best = 0.0
    for i in range(n):
        ui, ci, ki = dice[i]
        for j in range(i + 1, n):
            uj, cj, kj = dice[j]
            # intersect over unique values (both sorted -> assume_unique)
            common, idx_i, idx_j = np.intersect1d(ui, uj,
                                                  return_indices=True,
                                                  assume_unique=True)
            if common.size == 0:
                continue
            s = int(np.dot(ci[idx_i], cj[idx_j]))
            p = s / (ki * kj)
            if p > best:
                best = p

    sys.stdout.write("%.15f\n" % best)

if __name__ == "__main__":
    main()