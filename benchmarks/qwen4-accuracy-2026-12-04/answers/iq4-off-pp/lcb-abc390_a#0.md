Looking at this problem, I need to check if swapping exactly one pair of adjacent elements can sort the array into ascending order.

**Approach:** Try every possible adjacent swap (positions 0-1, 1-2, 2-3, 3-4), and check if any result produces a sorted array.

```python
A = list(map(int, input().split()))
sorted_A = [1, 2, 3, 4, 5]
found = False
for i in range(4):
    B = A[:]
    B[i], B[i+1] = B[i+1], B[i]
    if B == sorted_A:
        found = True
        break
print("Yes" if found else "No")
```

**Explanation:**
- I read the 5 integers into list `A`.
- For each of the 4 possible adjacent swaps, I create a copy, perform the swap, and check if it equals `[1,2,3,4,5]`.
- If any swap produces the sorted array, print "Yes"; otherwise print "No".
- This correctly handles all cases including Sample 3 where the array is already sorted (no single adjacent swap can keep it sorted while still being a valid operation).