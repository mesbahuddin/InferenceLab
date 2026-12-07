from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        sets = [set(p) for p in properties]

        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        # value -> list of indices whose array contains that value
        val_to_idx = {}
        for i, s in enumerate(sets):
            for v in s:
                val_to_idx.setdefault(v, []).append(i)

        # count shared distinct values for each pair using value posting lists
        shared = {}
        for idxs in val_to_idx.values():
            if len(idxs) > 1:
                for a in range(len(idxs)):
                    ia = idxs[a]
                    for b in range(a + 1, len(idxs)):
                        ib = idxs[b]
                        key = (ia, ib) if ia < ib else (ib, ia)
                        shared[key] = shared.get(key, 0) + 1

        for (i, j), c in shared.items():
            if c >= k:
                union(i, j)

        return sum(1 for i in range(n) if find(i) == i)