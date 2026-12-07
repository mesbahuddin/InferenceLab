from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        if k <= 0:
            return 1
        # Bitmask per row over values 1..100
        masks = []
        for row in properties:
            mask = 0
            for v in row:
                mask |= 1 << v
            masks.append(mask)

        # Union-Find
        parent = list(range(n))

        def find(x: int) -> int:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a: int, b: int) -> None:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[rb] = ra

        for i in range(n):
            mi = masks[i]
            for j in range(i + 1, n):
                if bin(mi & masks[j]).count("1") >= k:
                    union(i, j)

        return len({find(i) for i in range(n)})