Looking at this problem, I need to find the optimal split point of an array to maximize the sum of distinct element counts in both halves.

**Approach:**
1. Compute distinct counts for the right half (suffix) for each possible split position
2. Sweep through the array computing left half distinct counts incrementally
3. Track the maximum sum

For the right side, I use a `seen` set and `last_occurrence` array: a value is distinct in the suffix starting at position `i` if its last occurrence is at index ≥ `i`.

For the left side, I add elements one by one and track distinct count with a set.

Let me verify with Sample 1: `A = [3, 1, 4, 1, 5]`
- Right distinct counts from i=1..4: [4, 3, 3, 1]
- Left distinct counts for i=1..4: [1, 2, 3, 3]
- Sums: [5, 5, 6, 4] → wait, let me recheck...
- i=1: left=1, right=3 → 4
- i=2: left=2, right=3 → 5
- i=3: left=3, right=2 → 5  
- i=4: left=3, right=1 → 4
- Max = 5 ✓

```python
import sys
input = sys.stdin.readline

N = int(input())
A = list(map(int, input().split()))

# right[i] = number of distinct elements in A[i..N-1] (0-indexed)
right = [0] * (N - 1)  # right[i] for split after index i (0-indexed), i.e., left=A[0..i], right=A[i+1..N-1]

# Count distinct in suffix A[i..N-1]
seen = [False] * (N + 1)
last = [-1] * (N + 1)
for i in range(N - 1, -1, -1):
    last[A[i]] = i

# right_count[i] = distinct in A[i+1..N-1], for i = 0..N-2
right_count = [0] * (N - 1)
seen = [False] * (N + 1)
for i in range(N - 1, -1, -1):
    if i + 1 <= N - 2:  # we need right_count for split positions 0..N-2
        pass
    # Let's just count distinct in A[i..N-1]
# Actually let me redo this more carefully

# distinct_right[i] = distinct in A[i..N-1]
distinct_right = [0] * N
seen = set()
for i in range(N - 1, -1, -1):
    seen.add(A[i])
    distinct_right[i] = len(seen)

# Now sweep left
left_set = set()
ans = 0
for i in range(N - 1):
    left_set.add(A[i])
    total = len(left_set) + distinct_right[i + 1]
    if total > ans:
        ans = total

print(ans)
```

This runs in O(N) time which handles N up to 3×10⁵ easily.

Let me trace Sample 2: `A = [2, 5, 6, 5, 2, 1, 7, 9, 7, 2]`
- distinct_right[1] = distinct in {5,6,5,2,1,7,9,7,2} = {1,2,5,6,7,9} = 6
- left at i=0: {2} → 1, total = 1+6 = 7
- distinct_right[2] = {1,2,5,6,7,9} = 6, left={2,5} → 2, total=8 ✓
- distinct_right[3] = {1,2,5,6,7,9} = 6, left={2,5,6} → 3, total=9... hmm

Let me recheck: A[3..9] = {5,2,1,7,9,7,2} = {1,2,5,7,9} = 5. Left={2,5,6}=3. Total=8. ✓

The code is correct.

```python
import sys
input = sys.stdin.readline

N = int(input())
A = list(map(int, input().split()))

distinct_right = [0] * N
seen = set()
for i in range(N - 1, -1, -1):
    seen.add(A[i])
    distinct_right[i] = len(seen)

left_set = set()
ans = 0
for i in range(N - 1):
    left_set.add(A[i])
    total = len(left_set) + distinct_right[i + 1]
    if total > ans:
        ans = total

print(ans)
```