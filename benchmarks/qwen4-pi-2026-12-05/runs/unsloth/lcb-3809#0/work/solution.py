from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        # bitset per node: set of distinct values
        masks = []
        for arr in properties:
            mask = 0
            for v in arr:
                mask |= 1 << v
            masks.append(mask)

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

        for i in range(n):
            for j in range(i + 1, n):
                common = bin(masks[i] & masks[j]).count("1")
                if common >= k:
                    union(i, j)

        return len({find(i) for i in range(n)})