from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        # Bitmask representation of each row's distinct values
        masks = [0] * n
        for i, row in enumerate(properties):
            mask = 0
            for v in row:
                mask |= 1 << v
            masks[i] = mask

        popcount = getattr(int, "bit_count", None)

        def pop(x: int) -> int:
            if popcount is not None:
                return x.bit_count()
            return bin(x).count("1")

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
            for j in range(i + 1, n):
                if pop(masks[i] & masks[j]) >= k:
                    union(i, j)

        return sum(1 for i in range(n) if find(i) == i)