from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        sets = [set(row) for row in properties]
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x, y):
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry

        for i in range(n):
            for j in range(i + 1, n):
                # iterate over smaller set for speed
                if len(sets[i]) <= len(sets[j]):
                    common = len(sets[i] & sets[j])
                else:
                    common = len(sets[j] & sets[i])
                if common >= k:
                    union(i, j)

        return len({find(i) for i in range(n)})