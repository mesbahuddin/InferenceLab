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

        for i in range(n):
            si = sets[i]
            for j in range(i + 1, n):
                # early exit: intersection cannot exceed smaller set
                if len(si & sets[j]) >= k:
                    union(i, j)

        roots = {find(i) for i in range(n)}
        return len(roots)
