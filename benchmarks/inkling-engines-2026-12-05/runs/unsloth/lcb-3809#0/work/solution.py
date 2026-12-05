from typing import List


class Solution:
    def numberOfComponents(self, properties: List[List[int]], k: int) -> int:
        n = len(properties)
        sets = [set(p) for p in properties]
        adj = [[] for _ in range(n)]
        for i in range(n):
            si = sets[i]
            for j in range(i + 1, n):
                if len(si & sets[j]) >= k:
                    adj[i].append(j)
                    adj[j].append(i)
        visited = [False] * n
        components = 0
        for i in range(n):
            if visited[i]:
                continue
            components += 1
            visited[i] = True
            stack = [i]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if not visited[v]:
                        visited[v] = True
                        stack.append(v)
        return components
