from typing import List

# Cap for counting: any count above CAP is treated as CAP.
# Since k <= 10^15, a capped count >= CAP > k is safely "large enough".
CAP = 2 * 10**15

# Capped factorials: f[i] = min(i!, CAP)
_FACT = [1] * 60
for _i in range(1, 60):
    _FACT[_i] = min(_FACT[_i - 1] * _i, CAP)


def _ways(a: int, b: int, need_odd: bool) -> int:
    """Number of alternating-parity arrangements of a odd and b even items,
    where the next position must hold an item of parity `need_odd`.
    Capped at CAP."""
    if need_odd:
        if a != b and a != b + 1:
            return 0
    else:
        if b != a and b != a + 1:
            return 0
    return min(_FACT[a] * _FACT[b], CAP)


class Solution:
    def permute(self, n: int, k: int) -> List[int]:
        n_odd = (n + 1) // 2
        n_even = n // 2
        total = min(_ways(n_odd, n_even, True)
                    + _ways(n_odd, n_even, False), CAP)
        if k > total:
            return []

        res = []
        used = [False] * (n + 1)
        a, b = n_odd, n_even  # remaining odd / even counts
        need_odd = None       # None until the first element fixes the parity
        for _ in range(n):
            placed = False
            for v in range(1, n + 1):
                if used[v] or (need_odd and not (v & 1)) or (need_odd is False and (v & 1)):
                    continue
                # Count completions if we place v here (v is odd if v & 1).
                v_odd = bool(v & 1)
                ra = a - 1 if v_odd else a
                rb = b if v_odd else b - 1
                rest = _ways(ra, rb, not v_odd)
                if k > rest:
                    k -= rest
                    continue
                used[v] = True
                res.append(v)
                if v_odd:
                    a -= 1
                else:
                    b -= 1
                need_odd = not v_odd
                placed = True
                break
            if not placed:
                return []  # only reachable if the total count was invalid
        return res