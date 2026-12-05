Looking at this problem, I need to find the shortest contiguous subarray that contains at least one repeated value.

**Key Insight:** The minimum length of a subarray containing a duplicate is determined by finding pairs of equal elements and computing the distance between consecutive occurrences. For any two equal values, the shortest subarray containing both is simply the span from the first occurrence to the second (inclusive), with length = `j - i + 1`.

To find the minimum across all possible duplicates, I only need to check **consecutive** occurrences of each value (since checking non-consecutive pairs would always give a longer or equal result).

**Algorithm:**
1. Track the last seen index for each value
2. When a value is encountered again, compute the subarray length between the previous and current occurrence
3. Return the minimum such length, or -1 if no duplicates exist

```python
N = int(input())
A = list(map(int, input().split()))

last_seen = {}
min_len = float('inf')

for i in range(N):
    if A[i] in last_seen:
        min_len = min(min_len, i - last_seen[A[i]] + 1)
    last_seen[A[i]] = i

print(min_len if min_len != float('inf') else -1)
```

**Verification with samples:**

- **Sample 1:** `3 9 5 3 1` — value 3 appears at indices 0 and 3, giving length `3-0+1=4`. Output: `4` ✓
- **Sample 2:** `2 5 3 1` — no duplicates. Output: `-1` ✓  
- **Sample 3:** `1 1 2 3 5 8 13 21 34 55` — value 1 at indices 0 and 1, length `1-0+1=2`. Output: `2` ✓

**Complexity:** O(N) time and O(min(N, max_value)) space.