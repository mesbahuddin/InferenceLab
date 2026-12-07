from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        if n == 0 or k > 100:
            return n
        # Convert each row to a 101-bit mask of present values
        masks = []
        for row in properties:
            mask = 0
            for v in row:
                mask |= 1 << v
            masks.append(mask)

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
                if bin(masks[i] & masks[j]).count("1") >= k:
                    union(i, j)

        return sum(1 for i in range(n) if find(i) == i)