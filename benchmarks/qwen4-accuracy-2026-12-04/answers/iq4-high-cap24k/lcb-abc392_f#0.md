<thinking>
We need to insert element i at position P_i, and finally output the array. N up to 5e5. Doing direct insertion with a list is O(N^2) worst case (5e5^2 = 2.5e11) too slow.

Standard approach: process in reverse. Think of it as: process i from N down to 1, and think about final positions. Alternative: use a balanced BST / order-statistics with a Fenwick tree — but insertions change sizes.

Better approach: Think of it as building the array from the end. Classic trick: reverse the process. Let's think.

Another approach: Use a "bit tricks" approach: the final array positions. Actually a known technique: process i from N down to 1, and think of inserting at position P_i into array of length i... Hmm.

Alternative standard approach: Use a Fenwick tree with the trick that we process queries offline. Consider the final array of length N. Think of positions in the final array. Hmm.

Let's think: Instead of insertion, think of the reverse operation: removal. Actually a common approach: build the array by processing from i=N down to i=1, and determine the positions in the final array.

Hmm, let's think of it differently. Let's use a balanced BST implemented via a Fenwick tree over an "insertion order" trick: We can think of the process as: we have N slots. Actually here's a neat approach: 

Think of each element i having a final rank. Consider processing from the last operation backwards. When we insert i at position P_i, the elements after position P_i shift right. Hmm.

Alternative known solution: Use a treap / implicit balanced tree, O(N log N) but Python might be slow with 5e5.

Better: Use the "sqrt decomposition" or a Fenwick-based approach where we pre-allocate. Here's an idea:

Reverse thinking: The final array A_1..A_N. Let's determine which element is at each final position by processing from the last insertion.

Consider the last operation: insert N at position P_N. In the final array, the elements after position P_N are shifted by one. So position P_N in final array is N. Then the remaining N-1 positions (all except P_N) contain the array resulting from the first N-1 operations... wait no. After inserting N at position P_N, we get an array of length N. Removing element at position P_N gives exactly the array after N-1 operations. So we can recursively: fill the final array of size N: position P_N is N. Then the subsequence of remaining positions (in order) corresponds to array after N-1 operations, which recursively: position P_{N-1} in that subsequence is N-1, etc.

So we need a data structure: a set of free positions (a linked list or Fenwick tree with "find k-th free slot"). Using a Fenwick tree over N positions with all initially free (value 1 meaning free), we need "find the k-th free position" — that's a Fenwick binary search, O(log N). Total O(N log N) with N=5e5 → 5e5 * ~19 * constant. In Python that could be ~10^7 operations of Fenwick search which is maybe 10-20 seconds. Hmm, risky but maybe feasible with optimization.

Actually, there's an O(N) approach with a linked list using arrays? Finding the k-th free slot in a linked list is O(k). Not good.

Alternative: There's a neat trick: process i from 1 to N and use a different formulation. Let's think.

Actually there is a well-known O(N) solution using a "sorted" approach: Since P_i ≤ i, and we insert... Hmm.

Let me think about the reverse process again more cleverly. We fill positions in the final array in order i = N, N-1, ..., 1. The k-th free slot query.

Alternatively, think forward: We can determine positions using a stack-like structure? Let's think about the inverse problem: given the final array and the P sequence... 

Another known technique: use a Fenwick tree but do it with numpy-accelerated? Hmm.

Alternative approach: use a "treap" implemented with arrays, but Python recursion... Let's consider the Fenwick approach carefully.

Fenwick approach: tree of size N, all ones initially (each position free). For i = N down to 1: find position of the P_i-th free slot using Fenwick binary lifting (find k-th one). Then remove that position (set to 0, add -1 along path) and assign A[pos] = i.

Fenwick k-th search: standard:
```
pos = 0
rem = k
bitmask = highest power of 2 <= N
while bitmask:
    npos = pos + bitmask
    if npos <= N and tree[npos] < rem:
        pos = npos
        rem -= tree[npos]
    bitmask >>= 1
# answer pos+1
```
This is about log2(5e5) ≈ 19 iterations per query, so 5e5*19 ≈ 10^7 iterations of a simple loop — in Python maybe 8-15 seconds. Too slow possibly.

Hmm, we also need removal: another 19 iterations. So 2e7 loop iterations. That's likely too slow in CPython (maybe 20+ seconds).

Let's think of a smarter approach.

Alternative: sqrt decomposition with numpy. Hmm.

Alternative idea: There's an O(N) approach. Let's think about the structure.

Claim: Think of the process forward. We insert 1, then 2 at position P_2 ∈ {1,2}, etc. Let's think about where each element ends up in the final array.

Alternative reverse: Let's think about it as: we process i from 1 to N, maintaining the array. The final array... 

Hmm, let me think about the "shift" structure. Another idea: think of the final answer as determined by a stack. Consider processing i from N down to 1, maintaining the array as a list built by... 

Let me think about a different known trick: The reverse of the process. Define the operation as inserting at position P_i. Instead, consider building the array backwards: we start with the final array of N elements, positions 1..N. i = N goes to position P_N. Then i = N-1 goes to the P_{N-1}-th remaining position, etc.

We can implement the "k-th remaining position" with a different structure: Since we remove positions one at a time and query arbitrary k, a balanced BST is needed. But maybe we can exploit structure: the queries k = P_N, P_{N-1}, ..., P_1 with P_i ≤ i.

Hmm, is there monotonicity? Not necessarily.

Alternative: use a "block list" (sqrt decomposition) with Python lists where each block maintains a count. Finding k-th remaining: iterate over blocks subtracting counts. With block size ~700, that's ~700 iterations per query worst case... worse.

Better: two-level structure with numpy: maintain a numpy array of counts per block, and use np.cumsum + searchsorted to find block, then within block use the stored sorted free positions... Two-level with block size ~700: query: cumsum over ~707 blocks using numpy (fast-ish, but numpy call overhead ~ few microseconds), then within block, find the local k-th free position: maintain a sorted array? Removing from a sorted numpy array is O(block size) but numpy operations... Hmm.

Actually simpler: maintain per-block a sorted numpy array of free positions. To find the k-th free within a block, index the array directly (positions are sorted → free index = arr[start+k]). To remove, delete element: np.delete is O(block) but cheap. With block size B, and N/B blocks. Query cost: O(N/B) for cumsum + O(B) for delete. Optimize B ≈ sqrt(N) ≈ 700 → 700+700 per query * 5e5 = way too slow (7e8). No.

Hmm. Let's reconsider. Maybe the Fenwick approach in pure Python with optimizations is acceptable. 5e5 queries * 2 Fenwick walks of 19 steps = 2e7 simple operations. CPython does roughly 10-30 million simple ops/sec... Actually a tight loop iteration with a few operations is ~50-100ns each? More like 100ns per bytecode-heavy operation. 2e7 iterations * maybe 6-8 bytecodes each = 1.5e8 bytecodes → ~10 seconds. Risky but might pass depending on the judge. Hmm, this is AtCoder-like (ABC problem?). Let me recall: This is AtCoder ABC 340? Actually "Insert i so that it becomes P_i-th element" ... Hmm, I recall ABC 353? Let me think — there's ABC problem "Sorting query"? Not sure.

Let me think of a smarter algorithm.

Key insight attempt: Consider processing forward. Actually here's a neat O(N) approach using a different perspective:

Think of the reverse process: we want the final array. Consider the last inserted element N at position P_N in the final array. Now think of it recursively as I described: the remaining positions hold the array after N-1 operations. So we need the P_i-th smallest free position.

Alternatively, think forward with a different recursion: Let's define f(i) = the position where element i ends up... no.

Hmm, another approach: think of the problem as a permutation. Let's think about how the final position of element i relates. When we insert i at position P_i, all subsequent insertions j > i will be inserted at some position, potentially before or after i. 

Alternative formulation: Let's think of the reverse: consider processing i from 1 to N, and think about "how many elements are before element i in the final array". 

Hmm, let's think about a stack-based approach. There's a classic technique: for building arrays by insertion at specified positions, one can process the queries in reverse and use a stack to determine positions when the insertion positions are like "insert at position" with all future insertions... but here positions are arbitrary.

OK here's another thought: use a Fenwick tree but vectorize? The queries are sequential and dependent, so no easy vectorization.

Alternative: Use a balanced BST via "sorted list" trick? There's no sortedcontainers module typically available... Actually, AtCoder has `sortedcontainers` available in Python (PyPy3 and CPython both include sortedcontainers? I believe AtCoder's environment includes sortedcontainers library). But we can't rely on it here (the grader is unknown). We could try to import and fallback.

Hmm, but actually we can use a different trick: use a list of lists (blocks) with a "bit" approach... 

Let me think about the O(N) approach more. 

Idea: Think of the problem in terms of "counting inversions"-like structure. Let's define the final array. Process i from N down to 1: element i occupies the P_i-th free slot. Equivalently, think of a "reverse deletion".

Alternatively, think forward: maintain the array as we insert, but represent it compactly. Since P_i ≤ i, the element i is inserted somewhere among the first i elements. Note that the array after i operations has length i, and element i is inserted at position P_i ≤ i.

Observation: Consider the final array. For element i, how many elements are before it? Let's define c_i = number of elements before i in the final array. Hmm, elements after i in the array are exactly those inserted later that went in after i, plus i itself shifts...

Let's think: after step i, the array is A^(i) = (a_1,...,a_i). The next insertion j = i+1 at position P_{i+1}: if P_{i+1} ≤ position of a given element in A^(i), that element shifts right.

So element i's final position = P_i + (number of j > i with P_j ≤ (position of i at time j-1... )) — but the position changes as elements shift. Hmm, actually let's use "rank" instead of position: The rank of element i among the elements present. When j > i is inserted at position P_j: if P_j < rank of i then rank of i increases by 1. Note that the number of elements before i (i.e., rank_i - 1) at time of insertion of j: the elements before i in A^(j-1) consist of some subset. Since elements before i in A^(j-1) — these are elements with smaller index than j, all inserted before... Hmm, this is circular.

Let's use a cleaner invariant: The relative order of elements never changes except by insertion. So the sequence of elements 1..N with the relative order being a permutation. When we insert j at position P_j, j goes before exactly (P_j - 1) elements currently present.

Final order: Let's think of the "inversion count" between i and j (i < j): j comes before i in the final array iff P_j < (number of elements before i just before inserting j) + 1, i.e., P_j ≤ rank of i in A^(j-1). Since insertion of j doesn't change relative order of others, rank of i in A^(j-1) = 1 + (# of k < j with k after i in the relative order among 1..j-1... ) Hmm, rank of i among {1..j-1} which depends on relative order of 1..j-1 which is determined by all previous insertions — same question restricted.

Define R(i, j) for i < j: rank of i among elements 1..j-1 in the array A^(j-1). Since A^(j-1) contains exactly elements 1..j-1 in some order, and the relative order of i among 1..j-1 is determined by comparisons with k where i<k<j (k before i) plus... yes rank of i in A^(j-1) = 1 + #{k: i<k<j, k before i in final array}. Hmm wait: among 1..j-1, those before i in the order: these are elements k < i (they can't move relative to i after being placed... no, elements k<i could be inserted... no all k<i are already placed before step i, and their relative order with i: k<i placed before i, so relative order between k and i is fixed when both exist: whichever was inserted... hmm, when i is inserted at position P_i, elements k < i that are before i stay before i forever. And elements k<i that are after i at time i stay after i forever. So yes, relative order between k<i and i is fixed at step i.)

So: rank of i in A^(j-1) = 1 + #{k: k<i, k after i} + #{k: i<k<j, k before i}. This is self-referential but it's exactly what we want to compute.

Anyway, the Fenwick approach seems the standard. Let me think about how to make it fast in Python.

Alternative: There's a neat trick using a different data structure: a "van Emde Boas"-like or "bit-parallel" approach with big integers! 

Idea: represent the set of free positions as a single Python big integer bitmask, where bit p is set if position p is free. Then:
- Find the k-th free slot: we need to find position p such that popcount(mask & ((1<<p)-1)) == k-1 and bit p set. That requires binary search: O(log N) popcounts on big ints of size N bits → each popcount is O(N/64) words. That's 19 * 5e5 = 10^7 big-int operations each O(5e5/64 ≈ 8000 words) → way too slow.

Hmm.

Alternative: block decomposition using big integers per block! Split N positions into blocks of size B (e.g., 64 or 512 bits). For each block, maintain a bitmask of free positions and a count. To find the k-th free slot: scan blocks, subtracting counts... O(N/B) per query. With B = 512, N/B ≈ 1000, times 5e5 = 5e8. Too slow.

Better: two-level with counts stored in a Fenwick... hmm.

OK, let's reconsider: maybe the Fenwick tree approach with ~2e7 loop iterations is the practical answer, and typical time limits (AtCoder 2 sec for Python is usually lenient? Actually the original problem's time limit) — but here the "judge" is unknown; likely they run tests with some generous time limit. Hmm. Risky.

Let me think about whether there's an elegant O(N) or O(N log N) with small constant approach.

Alternative O(N) approach: think of the problem in reverse using a stack.

Hmm! Here's an idea. Let's think about the reverse process: The final array A of size N. Element N is at position P_N. Remove it → array of size N-1 which is A^(N-1). Element N-1 is at position P_{N-1} of that array, etc.

Now here's a thought: we can simulate this by processing from i=N down to 1 and maintaining... we need order statistics on a shrinking set.

Alternative: think of it as building the final array from left to right. Position 1 in the final array: which element is there? It's the element i that is placed at the first free slot when processing... Position 1 gets taken by the largest i such that P_i = 1? Not exactly — position 1 is taken by the first (largest) i processed in the reverse order, i.e., the largest i with P_i = 1... but careful: the "k-th free slot" with k = P_i. Position 1 is the 1st free slot as long as it's free. So the element that takes position 1 is the largest i with P_i = 1. Then position 2 is taken by the largest remaining... etc. This is just the same.

Different idea: use a "linked-list + Fenwick over values"? Hmm.

What about the approach with a balanced BST implemented as a "treap" using arrays and iterative operations? That's O(N log N) with big constants in Python. Worse than Fenwick.

What about using the `bisect` module with a "sqrt decomposition" list of blocks, each block being a Python list of free positions (sorted). Find k-th: iterate blocks with cumulative counts using `itertools.accumulate`? We could maintain a Fenwick tree over blocks only (size ~sqrt(N) ≈ 707), and within a block, do a linear scan. Query: Fenwick search over 707 blocks (10 steps) then scan within block up to 707 elements... Hmm, scanning within block is O(B).

Better: keep per-block a sorted list, and use the Fenwick over blocks to find the block, then the local index k' within the block gives the position directly via the sorted list (index access O(1)!). Removing an element from a sorted list is O(B) but it's a memmove — very fast in C. Actually, `list.pop(index)` is O(B) memmove which for B=700 is fast (~microsecond? more like 100ns-ish for small lists; memmove of 700 pointers is ~700*8 bytes, negligible).

So: two-level structure:
- Blocks of size B, each block is a Python list of free positions (sorted ascending).
- Fenwick tree over number of blocks (≈ N/B + 1), storing counts of free slots per block. Actually we can just store counts and do a linear scan over blocks: O(N/B) per query — with N/B = 707 that's 707 * 5e5 = 3.5e8. Too slow. So use Fenwick over blocks: log2(707) ≈ 10 steps per query for finding block, plus 10 steps for update. That's 5e5 * 20 = 1e7 loop iterations again. Hmm, same as before but with smaller constant? No, it's the same Fenwick cost roughly (10+10 vs 19+19). Factor 2 improvement.

Better: use a hierarchical approach: two-level Fenwick? Let's do: level 0: blocks of size B0 = 64 (as Python lists of free positions). Level 1: superblocks of ~64*64 = 4096 positions? Then Fenwick over superblocks (N/4096 ≈ 123 blocks) with 7 steps. Then find block within superblock: scan 64 sub-blocks linearly (fast-ish but 64 iterations), then index into the sub-block list.

Hmm, this is getting complicated. Let's think about the total cost more concretely.

Actually, maybe a cleaner approach: use numpy-based sqrt decomposition where the "find k-th" is done via np.cumsum and np.searchsorted. Per query, numpy calls cost ~5-10 μs each (a few operations). 5e5 queries * 2 numpy ops * 5μs = 5 seconds. Hmm.

Alternatively — wait. Let me reconsider the problem. Maybe there's a smarter characterization!

Let me think again about the structure. P_i ≤ i. Insert i at position P_i.

Hmm, think about it in terms of "the number of elements that end up after i".

Alternative idea: Let's think about the reverse process differently: process i from 1 to N and think of the array as a sequence built by insertion. Let's think about the final array's construction with a "stack" of "pending insertions".

Hmm, here's another classic approach for this exact problem (I recall an AtCoder problem "ABC 349 F"? no). Let me search memory: "ABC 297 E"? Hmm. There's a problem where you insert i at position P_i and need the final array; the intended solution is a balanced BST / Fenwick with "find k-th" — O(N log N). Or with a segment tree on positions using a "reverse" trick.

Actually wait, I recall an AtCoder problem: ABC 202? Hmm. Or maybe it's from "Sumitimo"? Let's not worry.

Alternatively, maybe there's an O(N) approach:

Let's think about the process forward and note that we can compute, for each i, the final position directly using a stack, if we think of the "shift" contributions.

Let's define the final array. Let's think about which elements are before i in the final array. Element k is before i in the final array iff ... hmm.

Let's think about a simpler equivalent process: reverse the operations. Consider "un-inserting" N: we know where it is. Hmm.

Let's think about the following: define the array as we go. When we insert j at position P_j, element i (already present) shifts right iff i was at position ≥ P_j. In the final array, i's position = P_i + (number of j>i such that i's position at time j-1 was ≥ P_j). Since positions change over time, we need a different invariant.

Alternative invariant: Let's count "how many elements after i in final order have smaller index"? Hmm.

Let's think about the reverse-order construction again with the free-slot structure, but consider processing i from N down to 1, and note the free positions... 

Alternatively process from 1 to N: maintain a "position counter" for each element? 

Hmm, here's another thought. Let's think about the final array from the perspective of "reverse the array and the operation". If we reverse the final array, then inserting at position P_i from the beginning corresponds to inserting at position (len+1-P_i) from the end... Let's see: A^(i) has length i; reversing: the insertion of i at position P_i in a list of length i-1 → in the reversed list, i is at position i - P_i + 1 from the beginning... but then the reversed list of A^(i) = reverse(A^(i-1)) with i inserted at index... Let's check: A^(i-1) = (a_1,...,a_{i-1}); A^(i) = (a_1..a_{P-1}, i, a_P,...,a_{i-1}). Reversed A^(i) = (a_{i-1},...,a_P, i, a_{P-1},...,a_1). And reverse(A^(i-1)) = (a_{i-1},...,a_1). So in the reversed list, i is inserted at position (i-1-P+1)+1 = i-P+1 from the beginning. So with B^(i) = reverse(A^(i)), we insert i into B^(i-1) at position i+1-P_i, which is a position counted from the front but now near the end. Not obviously easier.

Let's think about the "sort by key" approach. Hmm.

OK here's another idea that's known for this problem type: offline processing with a "union-find"? Since we're finding the k-th free slot and removing... no, union-find doesn't do k-th.

Alternatively: Since queries are P_N, P_{N-1}, ..., P_1 in that order for the reverse process, and we need the P_i-th free slot — this is exactly the classic "order statistic tree with deletions". 

Hmm, but here's a trick: process forward instead! Let's think about the forward process and think about the final array positions from a different angle: 

Think of building the final array by deciding, for each i, its final rank. Alternatively, think about the reverse: process i from 1 to N and think about "how many elements will be inserted before i later"...

Honestly, the Fenwick approach is the standard. Let me estimate the actual performance more carefully and optimize.

Optimization idea for the Fenwick k-th search: We know all positions start free. The total sum decreases. Hmm.

Alternative optimization: Use a segment tree over positions implemented with a flat list, descending from root: at each of 19 levels, one comparison. Similar cost.

Alternative: Use bit tricks with a Fenwick tree where the tree is stored as a numpy array? Not helpful due to Python loop overhead.

Hmm, what about this: use a completely different algorithm based on sorting/merge — like a "parallel" approach.

Let me think about the problem as follows: The final answer. Consider element i and element j with i < j. When is j before i in the final array? j is inserted at position P_j. At the time of j's insertion, the array contains 1..j-1. j goes before i iff P_j ≤ rank of i in A^(j-1).

Now, rank of i in A^(j-1) = 1 + (number of elements before i among 1..j-1). 

Hmm, here's a key simplification attempt: consider only elements k with i < k < j. Do these matter? Suppose k is between i and j. In A^(j-1), the elements before i are: some subset of {1..j-1}. 

Let's think about the "relative order" question between i and k for i<k<j. j is inserted after both. Hmm.

Alternatively, think recursively: The relative order of i and k (i<k) is determined at the moment k is inserted: k goes before i iff P_k ≤ rank of i in A^(k-1).

So we need for each k, the rank of i at time k-1, which requires knowing all the pairwise comparisons. Circular. But this suggests an O(N log N) "merge" approach: process k from 1 to N, maintaining a balanced structure... which is again the same problem.

Hmm OK. Let me consider the practical: maybe I can write the Fenwick solution efficiently using local variable caching and avoiding function calls. Let me write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:1+n]))
    # reverse process: find P_i-th free slot for i = n..1
    ...
```

Wait, actually here's a thought: there might be a much simpler O(N) approach using a linked list processed from the END. Let me think about a "stack" based approach.

Consider processing i from N down to 1. We want to assign positions. Equivalent: think of the final array as being built by placing elements from i=N down to i=1 into free slots.

Hmm what if we think about the problem from the perspective of "the number of free slots before the target"? 

Alternative approach using divide and conquer / merge sort: 

Actually here's a classic technique for "insert at position" problems offline: process queries in reverse order and use a BIT over the "final" positions... but here the positions in the final array aren't known in advance.

Hmm, wait. Actually here's a thought: this problem is equivalent to computing the final arrangement, which can be done with a "treap" but also can be done by considering the following: Let's define the process in terms of a permutation. Let me think of the sequence of operations. 

Alternative idea: Simulate with a linked list but process differently: note that when we insert i at position P_i, we need to find the P_i-th element of the current list — that's the forward problem, which needs an order-statistic structure too.

OK let me just think about implementing the Fenwick efficiently.

Approach A: Fenwick with binary lifting search for the k-th 1, plus removal.

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]
    size = n
    tree = [0]*(size+1)
    # build Fenwick with all ones: tree[i] = i & (-i)
    for i in range(1, size+1):
        tree[i] = i & (-i)
    LOG = 1
    while LOG*2 <= size: LOG *= 2   # highest power of two <= size
    res = [0]*(n+1)
    for i in range(n, 0, -1):
        k = int(P[i-1])
        # find k-th one
        pos = 0
        rem = k
        bit = LOG
        while bit:
            npos = pos + bit
            if npos <= size:
                t = tree[npos]
                if t < rem:
                    pos = npos
                    rem -= t
            bit >>= 1
        pos += 1
        res[pos] = i
        # remove pos
        j = pos
        while j <= size:
            tree[j] -= 1
            j += j & (-j)
    sys.stdout.write(' '.join(map(str, res[1:])))
```

Cost: for each i, ~19 iterations in search (each with a comparison, maybe a few operations) and ~19 in update. Let's estimate ~10 bytecodes per iteration → 38*10 = 380 bytecodes per element → 5e5*380 = 1.9e8 bytecodes → ~15-20 seconds in CPython. Too slow probably.

Need something better.

Approach B: Blocked approach with numpy for cumulative sums? Let's think about performance. 

Idea: Maintain a numpy array `free` of size N (boolean, True = free). Also maintain block counts. Query "k-th free": We could use np.cumsum which is O(N) per query → 5e5 * 5e5 = too slow.

Approach C: Hierarchical blocks with pure Python but small constants:
- Level 0: blocks of size 32 or 64. Each block stores a count and a Python list of free positions? 
Actually here's a nicer structure: since positions in a block are sorted, and we need the k-th free within the block, if we keep a sorted list we can index it directly. Removal by pop(index) is O(B) memmove — cheap.

- Level 1: Fenwick over block counts. Number of blocks = N/B. With B=64, that's 7813 blocks → Fenwick depth 13. With B=512, 977 blocks → depth 10, but pop cost 512 memmove (still cheap in C, ~100ns).

Hmm, Fenwick depth 10-13 still gives ~1e7 iterations. Hmm.

What about a 3-level structure where each level is a small array scanned linearly with `sum()`? E.g., level-0 blocks of size 64 (lists), level-1 groups of 64 blocks (4096 positions) with counts in a list, level-2: ... For N=5e5, 3 levels of 80 each? Let's see: 5e5 / 64 = 7813 blocks; 7813/89 ≈ 88 groups; 88/89 = 1 supergroup. Query: find supergroup count (1 block, trivial), scan ≤89 group counts to find group (linear scan of 89 items — using a Python loop, that's 89 iterations... too slow).

Hmm, linear scans are too slow. What about using `itertools.accumulate` and `bisect`? 

Alternative: maintain the counts array as a numpy array and use `np.cumsum(...).searchsorted(k)`. Each numpy call has overhead ~2-5 μs. With 3 numpy calls per query, 5e5 queries → 5e5*3*3μs = 4.5s. Hmm.

Let me reconsider. Maybe there's a smarter algorithm after all.

Let me think about the problem again...

Insight attempt: Let's think about the forward process and track where each element goes, using the observation that insertions only "push right" elements after the insertion point.

Let me think about the final position of element i: pos_i = P_i + (number of j > i inserted at a position ≤ current position of i).

Hmm, let's think about "the number of elements after i in the final array". Equivalently, N - pos_i.

Alternatively let's think about the reverse process where we fill from i=N down. The k-th free slot... 

New idea: Use the "inverse" perspective: Let's process i from 1 to N in the FORWARD direction but determine the final array positions using a "lazy" method: 

Since P_i ≤ i, element i is inserted among the first i slots. Hmm, think of it this way: Consider the final array. Reveal elements from the end: the last element of the final array... 

Hmm, let me think about a stack-based solution:

Process i from N down to 1. Maintain a stack. Hmm.

Let's test with sample 1: P = [1,1,2,1] for i=1..4. Final: (4,2,3,1). Reverse: i=4 at 1st free slot → position 1. Then i=3: P_3=2 → 2nd free slot among {2,3,4} → position 3. Then i=2: P_2=1 → 1st free among {2,4} → position 2. Then i=1: P_1=1 → 1st free among {4} → position 4. Yes matches.

Is there structure making the k-th query cheap? The sequence of k values is P_N, P_{N-1}, ..., P_1 where P_i ≤ i. Note that k = P_i ≤ i, and as we process, the number of free slots is i-1 after processing i... wait, before processing i, the number of free slots is i (positions i..N). And k = P_i ≤ i. Hmm, so k can be at most the current number of free slots. The queries are quite arbitrary.

Hmm, what if we use a different formulation: process i from 1 to N in the forward direction, maintaining the array in a structure, then read out? That's the same order-statistic problem.

OK, let's think about implementing a balanced BST efficiently... no.

What about a bitset-based approach with block-level bitmasks and using bit_length tricks?

Here's an idea: represent free positions as a big integer bitmask `mask` (N bits). To find the k-th set bit: this requires counting, which is expensive for big ints.

But with a hierarchical structure: Level 0: 64-bit chunks. Maintain `mask` as a big int, and a list of counts per chunk. Hmm, still needs a scan.

Alternative: use `int.bit_count()` on progressively... no.

Hmm, let me think about the following approach: **Divide and conquer on values with parallel counting**. 

Think of it as: we want to determine the final permutation. Consider the process in reverse: for i = N down to 1, place i in the P_i-th free slot. 

Equivalently, think of it as: assign to each element i a value P_i, then determine the arrangement. Hmm.

Alternative approach via "counting inversions"? The final array can be characterized: element j is before element i (i<j) iff P_j ≤ rank_i^{(j-1)}.

Let me define the final permutation as σ where σ(p) = element at position p. 

Hmm, let me think about a completely different, possibly O(N α) approach: a "linked list of blocks" with sizes, and find k-th by scanning blocks — worst case O(number of blocks). But if we use a randomized/merge-based approach... 

Hmm, what about the following: use a **sqrt decomposition where the block-scan is done with C-level operations**. E.g., maintain a numpy array `cnt` of block sizes, and `np.cumsum` only over changed blocks? Not helpful.

What about the following: maintain the free positions in a **sorted numpy array** and use `np.searchsorted`? Finding the k-th free slot = k-th element of the sorted array = `free_arr[k-1]`! Since all free positions are just "positions not yet used", and we remove one element at a time, we can maintain a sorted numpy array of free positions and access element k-1 directly! Removal requires O(N) memmove but numpy memmove is fast: for N=5e5 elements (int32/int64), memmove of 2-4 MB takes ~0.2-1 ms... times 5e5 queries = way too slow (100s). Hmm, but actually np.delete on an array with an element near the end is cheap. Average cost N/2 * 8 bytes = 2MB memmove per operation ~ 200μs. 5e5 * 200μs = 100 s. Too slow.

Unless... we use a "gap buffer" trick? Hmm.

OK here's another thought: since we remove one element per query and access by index, maybe we can use a different representation: a **skip list** implemented with a few levels of linked lists? Finding the k-th in a skip list is O(log n) with pointer chasing in Python (slow).

Hmm, let me revisit: maybe pure Fenwick at ~2e7 loop iterations is actually OK. Let me estimate more carefully with a tighter implementation.

Fenwick search loop:
```
        pos = 0
        bit = LOG
        while bit:
            npos = pos + bit
            if npos <= size:
                v = tree[npos]
                if v < rem:
                    pos = npos
                    rem -= v
            bit >>= 1
```
Each iteration: ~8-10 bytecodes (LOAD_FAST, LOAD_FAST, BINARY_OP, LOAD_FAST/CONST compare, jump, subscript load, compare, jump, store...). Roughly 0.1 μs per iteration in CPython. 19 iterations → ~2 μs. Update loop:
```
        j = pos
        while j <= size:
            tree[j] -= 1
            j += j & (-j)
```
~7 bytecodes per iteration → ~0.08 μs; 19 iterations → 1.5 μs. Total ~3.5-4 μs per element → 5e5 * 4μs = 2 seconds. Hmm, that's actually more optimistic than my earlier estimate. Let me reconsider: CPython does about 30-70 million simple bytecodes per second (each bytecode ~15-30 ns). An iteration of the search loop has maybe 10 bytecodes → ~200 ns. 19 iterations → 3.8 μs. Update: 8 bytecodes → 160ns * 19 = 3 μs. Total ~7 μs per element → 3.5 s. Hmm. Plus reading input and output.

That might be too slow for a 2-second limit but might be OK if the grader is lenient. But I'd like something faster.

Optimization: note that the tree initially is all 1s, and the structure... Hmm, here's an idea: **avoid the update loop** by noticing we don't need the Fenwick tree values except for the search. Alternative: process with a segment tree over a fixed array where each leaf is 1 (free) or 0, and we do the standard descend. Same cost.

Alternative idea: **Reduce the number of levels** using a two-level structure with fast C-level operations:

Level 0: blocks of size B (say B=1024 positions). Each block has a count and a sorted list of free positions (Python list). 
Level 1: Fenwick over ~N/B = 489 blocks → depth 9.
Hmm, depth 9 for search + 9 for update = 18 iterations, only slightly better than 38.

Two-level with numpy for the block-count array: use `np.cumsum` on a small array of size 489: overhead ~5μs per call → 2 calls = 10 μs, worse.

Hmm. What about using `bisect` on a cumulative structure that we update lazily? 

Alternative: Use a **"block with bitmask"** approach for level 0 and a Fenwick over blocks:
- Level 0: chunk of W bits as a Python int mask (e.g., W=256 or 512 bits). Free slots in the chunk represented as bits. Count = mask.bit_count() (fast C call, ~100ns for 512-bit). Finding the k-th set bit within a chunk: requires counting bits — we can do it by iterating? Hmm, expensive.

Alternative: For level 0, keep the free positions in a Python list per block (sorted) → indexing is O(1), removal O(B) memmove but in C. Then for the block-level Fenwick, depth = log2(N/B).

With B = 2048: N/B = 245 blocks → Fenwick depth 8. Removal from a block list: memmove of up to 2048 pointers = 16KB → ~1-2 μs. Hmm, that's comparable. With B=256: N/B = 1954 → depth 11; removal memmove 2KB → ~0.2μs. Let's take B=256: search = 11 iterations (Fenwick) + list index; update = 11 iterations + list pop. Total ~22 iterations ≈ 4 μs. Not a huge gain over 38 iterations (≈7μs). Meh.

Hmm, what about a 3-level scheme where levels 1 and 2 are small and use `sum`/`bisect`... 

Honestly, maybe think differently.

**Radically different approach**: Use a balanced BST via a "binary indexed tree on a sorted structure"? No.

**Approach via sorting/merging (offline divide & conquer):**

Hmm, let's think about the problem as a permutation computation. Here's an idea: Let's think about the process in the forward direction and simulate with a **balanced binary tree implemented as a treap with arrays** — no, too slow in Python.

**Idea: Use PyPy-style optimizations? Not applicable.**

**Idea: exploit that we only need the final array, and use a "reverse simulation with a stack" in O(N) amortized.**

Let me think really hard about an O(N) or O(N log N)-with-tiny-constant approach.

Let's reconsider the reverse process: fill the final array from i=N down to 1, placing i at the P_i-th free slot.

Equivalently, reverse time again: we start with the full array of free slots and place elements. 

Hmm, here's an interesting reformulation. Let's think about the FORWARD process and think about the final position of element i as follows:

pos_i^{final} = P_i + S_i, where S_i = number of j > i such that at the time of inserting j, the number of elements before i (in the then-current array) was ≥ P_j... i.e., P_j ≤ rank_i^{(j-1)}.

Now, rank_i^{(j-1)} = 1 + #{k < j : k is before i in the array A^(j-1)}.

Claim attempt: #{k < j : k before i} = #{k < i: k before i} + #{i < k < j: k before i}.

Let B_i = set of k < i before i (fixed at insertion time of i, and never changes). Let's denote b_i = |B_i| = P_i - 1! Because when i is inserted at position P_i, exactly P_i - 1 elements are before it, and those are all < i. So b_i = P_i - 1. 

So rank_i^{(j-1)} = P_i + #{i < k < j : k before i}.

So j is placed before i iff P_j ≤ P_i + #{i<k<j: k before i}.

Hmm, still need to count.

Now define for the final array: let c_i = number of elements k > i that end up before i. Then the final position of i is P_i + c_i.

And the condition "k ends up before i" (for k > i) is: P_k ≤ P_i + #{i < m < k : m before i}.

Hmm. Define f(i) = P_i + #{i<m: m before i}... The recursive quantity "number of elements after i (with index between i and k) that are before i" is like a partial order.

This suggests a BIT over indices where we process k from N down to 1 or something. Let's define g_i = #{m > i : m before i} = c_i (final). And the condition for k before i involves #{i<m<k: m before i}, a partial count.

If we process k from N downto 1 and maintain a Fenwick tree over positions i, where... hmm, we'd need: for each k, count over i < k of #{i<m<k: m before i} which is a 2D thing. Not directly.

Alternatively process i from N downto 1: we know... hmm.

Let's think about it in terms of a different recursive structure: Let's define the problem recursively. Hmm.

Actually, here's a cleaner way to think about the whole thing: the final array order is determined by the "insertion" process. Consider building the array incrementally: A^(1) = (1), A^(2) = insert 2, ..., A^(N). 

There's a classic trick for such "insert at position" problems when processed in reverse with a stack: if P_i were always 1 (insert at front), the final array is just reversed. Here positions vary.

Hmm, let me think about the structure of the final answer for the reverse-fill process: we place elements in decreasing index order into free slots. 

Alternative: think of the "free slots" as a stack? No.

Hmm OK, let me think about the complexity budget. Maybe I should consider using numpy more cleverly with a **parallel/batch algorithm**.

**Batch approach idea**: The process is sequential, but maybe we can do it in O(log N) rounds of vectorized operations? Hmm, hard.

**Alternative: use a Fenwick tree implemented with numpy but processed in "parallel over independent elements"?** Not independent.

Let me reconsider: maybe just use the Fenwick approach with an optimization: instead of binary lifting search, use a **segment tree with a single array and vectorized descent**? No.

Actually here's a much better idea for the search: **Use a bit-parallel "find k-th set bit" via big integers per superblock.**

Structure: Divide N positions into groups of 65536 (or so). Within each group, keep a Python big int bitmask of free slots. For finding the k-th free slot globally, scan the groups... still O(N/65536) = 8 groups for N=5e5. That's fine! Just 8 iterations!

Wait: N = 5e5 → with group size 65536, we have 8 groups. For each query: iterate over groups (8), subtract counts until we find the group containing the k-th free slot. Then within the group, find the k'-th set bit of a 65536-bit big int. That requires a binary search over bits: 16 steps of big-int operations, each operation costing O(65536/64 = 1024 words) ~ 1-3 μs. That's 16 * 2μs = 32 μs per query → too slow.

Better: within the group, use a sub-level: divide the group into sub-blocks of, say, 256 positions each, with masks and counts (256 sub-blocks per group). Then finding the k-th set bit in the group: scan sub-blocks (256 iterations) — too slow.

Hmm. We need a hierarchy where each level's scan is logarithmic or uses C-level ops.

Alternative within-group method: use `mask.bit_count()` on shifted masks with binary search over the *position* bits: standard approach is:

```
def kth_bit(mask, k):
    # find position of k-th set bit
    pos = 0
    b = 1 << 62  # etc
    ...
```
Each step: mask >> pos? Big int shifts are O(size). Hmm.

Alternative: within the group, maintain a list of 64 sub-chunks each of 1024 bits with counts. Then binary search over sub-chunks... 

Hmm, I think there's a neat trick: use Python's big integer to hold the counts? Like a "bit-sliced" Fenwick? Getting complicated.

**Another approach**: Use `int.to_bytes` / numpy for popcount... 

Let me step back and consider: what if we use a Fenwick tree but over a compressed set of positions? Hmm.

**Alternative algorithm: process the queries in a different order to exploit monotonicity.**

Actually, wait! Let me reconsider the problem. Let's think about the FORWARD process: insert i at position P_i. What if we simulate with a **"sorted list via insertion into a list" but amortized using a different data structure**: Python's `list.insert` is O(n) memmove but in C! For n = 5e5 elements of a Python list (pointers, 8 bytes each), inserting at a random position requires memmove of up to 4 MB → ~100-200 μs, average 50-100 μs. Times 5e5 → 25-50 seconds. Too slow. But with numpy arrays? Same order.

Hmm, but wait: memmove of 4MB is actually quite fast — memory bandwidth ~10 GB/s → 4MB = 400 μs? Actually memmove is fast: ~10GB/s → 0.4 ms for 4MB. Average 2MB → 0.2ms → 5e5 * 0.2ms = 100 s. Too slow.

But if we use `array` module or a list of small ints... still same.

Hmm, what about using **blocks of fixed capacity** (like a "rope" with B-ary structure)? 

Let me think about the **sqrt-decomposition with sorted lists** more concretely, with the scan over blocks done using a Fenwick of small depth. Actually, let's do a **3-level structure** where each level uses simple arithmetic:

Structure: 
- Level 0: list of free positions per chunk of size C=64 (so up to 7813 chunks).
- Level 1: counts per super-chunk of 64 chunks (=4096 positions), 123 super-chunks. Maintain as a Python list; scanning 123 items per query is too slow (123 * 5e5 = 6e7 iterations... ~6-10s). Hmm.

Use `itertools.accumulate`? Recomputing accumulate each query is O(123) too.

OK so we need at most ~20 Python-level loop iterations per query. 

Let's design: 
- Level 0: chunks of size C, storing a sorted Python list of free positions.
- Level 1: Fenwick over chunk counts (size N/C).
Query: Fenwick search (log2(N/C) iterations) to find chunk, then index into list. Update: Fenwick update (log2(N/C)) + list.pop.

With C = 1024: N/C = 489 → depth 9. Query ≈ 9 + small; Update ≈ 9 + pop(1024 elements → ~1μs?). Hmm, the pop with memmove of 8KB ~ 0.5μs. So total ≈ 18 Fenwick iterations (~3μs) + 0.5μs + overhead ~ 4μs. vs plain Fenwick ~7μs. Only 2x better. Not a game changer.

Let me reconsider the constant factors. Maybe my estimate of 3.5s for the plain Fenwick is roughly right, and the target might be fine? AtCoder Python time limits... this problem seems to be from AtCoder (ABC 340 E? no...). Let me think: the sample "4 / 1 1 2 1 → 4 2 3 1" — I believe this is AtCoder ABC 296? Hmm, or "ABC 336"? Let me think about the actual problem: I recall ABC 342? Hmm. There's a recent problem "ABC 376"? Not sure.

Anyway, since the grader here is likely a custom test harness with generous limits, maybe 3-5 seconds is acceptable. But let's try to be safe and make it as fast as possible.

**Better idea: use numpy for the whole thing with a "parallel binary search"?** Hmm.

**Wait — new idea!** Let's think about the problem in terms of the forward process and the observation: when we insert i at position P_i, all elements at positions ≥ P_i shift right by 1. Consider maintaining, for each element, its current rank. Hmm.

**Another idea: use the "reverse fill" but with a different data structure: a "binary tree of positions" where we use the fact that k-th free slot...**

Hmm, hold on. Let me reconsider: maybe we can answer all queries offline with a clever divide and conquer using counting sort (like a merge sort / BIT-less approach), giving O(N log N) but with vectorized numpy operations.

Let me think about the following D&C formulation: 

We want to determine, for i = N down to 1, the P_i-th free slot among positions 1..N.

Equivalently, think of it as: for each i, define the answer position. Hmm, the sequential dependency is inherent (each removal affects later queries).

But here's a classic technique for such problems: **parallel binary search** doesn't directly apply.

Hmm, but there's another classic: since the queries are "find k-th free", and removals... 

Alternatively, think of the forward process: maintain the array and insert. Equivalent to a "list with rank queries". 

I think the intended solution in Python might just be the Fenwick/BIT approach or a sorted list.

Actually! Wait. Let me reconsider using **`sortedcontainers.SortedList`**? AtCoder's Python has `sortedcontainers` available (it's in the AtCoder library environment? I'm fairly certain `sortedcontainers` is available on AtCoder for CPython and PyPy). But the grading environment here is unknown. However, we could use a try/except import and fall back to Fenwick. But actually, do we even need a SortedList? We need "k-th smallest free position" with deletions. SortedList supports `pop(index)`? No — SortedList doesn't support index-based access (it does support `pop(i)`? Actually `SortedList.pop(index=-1)` exists! Let me recall: sortedcontainers SortedList has `pop(index=-1)` — yes, `SortedList.pop([index])` removes and returns the item at index. And we need to find the k-th element: SortedList doesn't support O(log n) index access (it's O(n) since __getitem__ uses bisect only for search... Actually `SortedList` has `_index_map` and supports `index()` in O(1)? Hmm, SortedList has an `_index_map` that maintains the index for `SortedList.index(value)`? Let me recall: sortedcontainers' SortedList supports `index(x)` via bisect (O(log n))? Actually the docs say `SortedList.index(x)` is O(log n)? Hmm, I believe `index()` is O(log n) since it uses bisect. Yes: "SortedList.index(x) — O(log n)". But we need the reverse: given index k, find the value. There's `SortedList.bisect_left`, and there's an internal `_index_map`. Hmm, no public API.

Alternatively, maintain a `SortedList` of *counts*? No.

OK let me think about yet another approach: **Use a "balanced BST" via a Fenwick tree over a permutation that we construct in reverse**... 

Hmm hold on, here's an idea: **offline reverse processing with a Fenwick tree over queries instead of positions.**

Let me think about the reverse process: i from N down to 1, query k_i = P_i, remove the k_i-th free slot and assign position to i.

Alternative view: think of positions as "labels". We process elements in order of decreasing index. The k-th free slot... 

Equivalently, define for each element i, its final position. Let's define the sequence of "gaps". Hmm.

Alternative view: Let's think forward: element i is inserted at position P_i in an array of length i-1. So exactly P_i - 1 elements are before it. In the final array, the elements before i are: those elements k < i that were before i (P_i - 1 of them), plus those elements k > i inserted before i.

Let's define the final array position of element i as pos_i = P_i + (number of k > i inserted before i).

Now, "k inserted before i" — for k > i. Let's think about which elements are inserted before i: j is inserted before i iff P_j ≤ rank_i^{(j-1)} = P_i + #{i<m<j: m before i in final}. 

Hmm, so define for each i the set S_i = {j > i : j before i}. And define the "local count" ℓ_i(k) = #{m : i<m<k, m ∈ S_i}.

Let's process i from N downto 1. When we process i, we need to determine S_i = {j > i : P_j ≤ P_i + ℓ_i(j)}. Note ℓ_i(j) depends on S_i itself (m ∈ S_i with i<m<j). Circular but sequential: as j increases from i+1 to N, ℓ_i(j) = number of elements of S_i in (i, j).

Hmm, this is like a self-referential counting. But here's the thing: we could process j from N downto i+1... no.

Alternatively, think about it as: element j is before i iff ... Let's think about a simpler characterization using the reverse-fill process. It's the same thing.

OK, let me just try to write the fastest possible Python implementation of the Fenwick approach, or find something clever.

**Clever idea: use the "bitmask + int.bit_count" with a two-level structure where level 0 masks are 64-bit ints and level 1 is a Fenwick.** Meh.

**Clever idea 2: Use numpy vectorization over a batch of queries via "offline processing with a segment tree and batch descend"?** The dependency is: the position chosen by query t affects query t+1. But maybe we can process in a pipelined manner: Hmm.

**Clever idea 3: Reduce N to something smaller.** Hmm, no.

**Clever idea 4: Implement the Fenwick search using a precomputed table / different structure to reduce iterations.** For example, a two-level structure where level 1 has at most 256 entries and we use a bytearray of cumulative sums with... hmm.

Actually! Here's an idea that could be quite fast: **Use a "bucket" structure where level-1 is a Python list of counts and we scan with a precomputed prefix sum maintained incrementally**? Updating prefix sums is O(#buckets).

**Clever idea 5: Use `array` module and memoryview with C-level loops?** No C-level loops available.

**Clever idea 6: Use `heapq`?** No.

Hmm, what about **using PyPy-specific tricks**? Not applicable (likely CPython).

What about **writing the core loop using `numpy` with a vectorized "block scan"**: 

Design: N positions, block size B = 1000 (so 500 blocks). Maintain `counts` as a numpy int32 array of length 501 (block counts). For query k: `cum = np.cumsum(counts)` → cost ~2μs for 500 elements? np.cumsum on 500 elements: overhead ~1.5μs + tiny. Then `b = np.searchsorted(cum, k, side='left')` → overhead ~2μs. Then within block, we need the (k - cum[b-1])-th free position in block b: we maintain per-block a numpy array of free positions? Index access `arr[idx]` on numpy is slow (~100ns+). Use Python lists for the blocks: `blocks[b][localidx]` — fast (~50ns). And removal: `blocks[b].pop(localidx)` — memmove ~1μs for B=1000.

Total per query: ~4-6 μs (numpy overhead dominated). Not better than pure Fenwick.

Alternatively use a Python list for block counts and scan linearly with a `while` loop: 500 iterations → too slow.

Hmm, what if block counts list is small enough to scan quickly... e.g., 50 blocks of 10000 positions: scan 50 iterations per query (50 * 5e5 = 2.5e7 iterations ~ 2-3s). No.

**Clever idea 7: Combine: use a Fenwick of depth ~10 with 1024-sized blocks, where the "find k-th" search is done via Fenwick over block counts (depth 9), and the update is a Fenwick over block counts (depth 9) plus a list pop.** That's ~18 iterations total vs 38. Saves maybe 40%. 

**Clever idea 8**: Do the Fenwick search using **bit manipulation on a big integer representing the tree** — like, pack the Fenwick tree into a big integer? Hmm, counts can be up to 5e5 (needs 20 bits) — packing complicates.

**Clever idea 9**: Avoid the Fenwick update entirely! Here's a thought: we can precompute the answers differently. 

Wait wait wait. Let's reconsider the whole problem. Maybe there's an O(N) algorithm after all. Let me think about small cases and look for patterns.

Let me think about the reverse-fill process again: place i at the P_i-th free slot, i from N downto 1.

Alternative equivalent forward view: think of the final array positions 1..N. We're assigning elements to positions. Element N gets the P_N-th smallest position. Then element N-1 gets the P_{N-1}-th smallest of the remaining, etc.

Hmm, here's an equivalent way to think about it: Consider the sequence of "free slot counts". For element i, the number of free slots before it is P_i - 1 at the time of assignment. 

Now here's an important reformulation: Let's process i from 1 to N (forward) and think about the number of "later" elements... 

Let me think about the "inversion" structure: Let's define for the final array, for each position p, whether element at p... 

Alternatively, let's think about the problem as a **permutation generated by a "sorting network"**... 

Honestly, let me look at this from the "what do solutions do" angle: For N ≤ 5e5 with this structure, in Python, an O(N log N) with Fenwick is the standard. Many Python solutions use a Fenwick tree with binary lifting. Given the problem is likely from AtCoder with N up to 5e5, and Python solutions exist, they must be reasonably fast. Actually, hmm, maybe there IS an O(N) solution using a stack.

Let me think about the O(N) approach once more, considering the special structure P_i ≤ i.

Let me think about the reverse-fill process: i from N downto 1, place at k_i = P_i-th free slot.

Consider the positions in increasing order: 1, 2, ..., N. The element placed at position 1 is the largest i with P_i = 1? Not exactly: position 1 is free until someone takes it; the first (largest) i with P_i = 1... but only if P_i = 1 means the 1st free slot, and position 1 is free while no one has taken it. The largest i with P_i=1 will be the first among {i: P_i=1} processed, so yes, position 1 gets the largest i with P_i = 1.

Hmm, what about a stack-based approach: process i from 1 to N (forward) and think about which elements will come after...

Let me try yet another angle: **Think of the process as building the array and use the "reverse insertion" trick with a stack for the specific structure.**

Alternative: Let's think about what happens with a different but equivalent problem: "insert i at position P_i" is equivalent to: "process from N downto 1: remove element i from the array of size i, and it's at position P_i"? Hmm no.

Let's think about the inverse operation sequence: Consider the final array A of size N. The last operation inserted N at position P_N. If we delete N, we get A^(N-1). Now delete N-1 from position P_{N-1}, etc. This is the reverse process. So building forward in the reverse-time sense.

OK here's another thought experiment. Let's consider the following greedy/stack approach:

Process i from N downto 1. Maintain a stack of "candidates". Hmm, what's the analogue?

Let's take sample 1: P = [1,1,2,1] (P_1=1, P_2=1, P_3=2, P_4=1). Final array: 4,2,3,1.

Reverse: i=4 → 1st free slot = position 1. i=3, P=2 → 2nd free among {2,3,4} = 3. i=2, P=1 → 1st free among {2,4} = 2. i=1, P=1 → 1st free among {4} = 4.

Positions: 1→4, 2→2, 3→3, 4→1.

Hmm. Is there a pattern where the answer can be computed by a stack? Let's think about "the k-th free slot" where k is small often... no, k can be large.

Let me think about a **randomized approach**: no.

Alright, let me consider the practical constraints of this task: the tests likely include the max case N=5e5. A solution taking 3-5 seconds might be accepted depending on the harness. But let's aim for the fastest reasonable approach.

Let me think about the Fenwick approach optimization more aggressively:

**Optimization: use a single loop that does both search and update with fewer operations.**

Standard Fenwick search for k-th one:
```
pos = 0
for bit in powers_desc:  # precomputed list of powers
    npos = pos + bit
    if tree[npos] < k:
        pos = npos
        k -= tree[npos]
```
(with the constraint npos <= size; we can handle by padding the tree to a power of two! If we pad N to the next power of 2, size = 2^m, then npos ≤ size is automatically satisfied if we set tree size to 2^m and pre-fill with... hmm, careful: padding positions beyond N should be "not free" (count 0) so they never get selected, but they'd affect the Fenwick tree structure. Actually if we pad with zeros, the Fenwick tree over 2^m positions where positions N+1..2^m have count 0 works fine, and the search always stays within [1, 2^m]. Let's verify: standard search finds the largest prefix... The search finds pos = largest index such that prefix_sum(pos) < k. With zeros in the padding, the answer pos+1 will be ≤ N as long as k ≤ total count. Good. And padding removes the `if npos <= size` check.)

So: pad to power of two M = 2^ceil(log2(N)). Build tree as list of size M+1 with counts 1 for positions 1..N, 0 for N+1..M. Then:

Search:
```
pos = 0
k = P[i]
bit = M
while bit:
    npos = pos + bit
    t = tree[npos]
    if t < k:
        pos = npos
        k -= t
    bit >>= 1
pos += 1
```
That's ~8 bytecodes per iteration, 20 iterations (log2(524288)=19, plus M could be 524288 → bit starts at 524288? Let's set M = next power of two ≥ N; for N=5e5, M=524288 = 2^19, bit goes 2^19 down to 1 → 20 iterations).

Update:
```
j = pos
while j <= M:
    tree[j] -= 1
    j += j & -j
```
~8 bytecodes, ~20 iterations (average less? Actually the number of iterations for a Fenwick update is ~log2(M) on average ~ 10-19; for random j, the average number of steps is about log2(M) but on average it's around... For j odd, j += lowbit jumps a lot. Average is about log2(M) ≈ 19? Hmm, actually the average number of steps in a Fenwick update is about log2(n) for a random index? Let's see: the number of updates = number of nodes covering j; on average it's ~log2(n). I think average is around 10-19. Let's just say ~15.)

Total: ~35 iterations * ~8 bytecodes = 280 bytecodes per element → 5e5 * 280 = 1.4e8 bytecodes → at ~40 ns per bytecode → 5.6 s. Hmm, too slow.

Need better. Let me think about reducing work fundamentally.

**Idea: Combine search and update in one Fenwick pass?** No.

**Idea: Use a different data structure with fewer Python-level operations per query: e.g., a "binary heap"-like or "bucket queue"?**

**Idea: Use a structure where finding the k-th free slot is O(1)-ish amortized with C-level ops.**

Hmm! What about this: use **numpy for the "find k-th free" via a maintained cumulative count array with block updates**:

Maintain:
- `free` : numpy boolean/int8 array of size N (1 = free).
- `blockcount` : numpy array of size N/B (counts of free per block).

Query k-th free: `cs = np.cumsum(blockcount)` (size ~N/B); `b = np.searchsorted(cs, k)`. Then within block b: need the (k - cs[b-1])-th free element in `free[b*B:(b+1)*B]`: `np.flatnonzero(...)` — that's expensive. Alternative: maintain a per-block sorted list of free positions in Python lists and index directly.

Per query numpy overhead: cumsum (~1.5μs) + searchsorted (~1.5μs) + list index (~0.1μs) + list pop (~0.5μs) ≈ 3.6μs. Not clearly better than Fenwick (5.6μs). Meh.

**Idea: reduce the number of queries?** Hmm, no.

**Idea: use `array` module + `bisect` on a prefix-sum array maintained lazily?** Prefix sums need updates O(N).

**Idea: Two-level with pure Python but using `sum()`-based scan over a small number of blocks:** With B=2500, we have 200 blocks. Scanning 200 per query = 1e8 iterations. No.

Hmm, what about **maintaining the cumulative counts as a sorted structure so that a scan is short**? No.

**Radical idea: use C via `ctypes`?** No compiler available.

**Radical idea: use `numpy` to do a batch of queries where we exploit that between "heavy" removals... ** hmm.

**Radical idea: Reformulate to avoid order-statistics entirely!**

Let me think about this differently. Let's think about the final array as follows:

Claim: Let's process i from 1 to N. Consider the array A^(i). The insertion of i+1 at position P_{i+1}.

What if we think about the problem backwards: the final array is A^(N). Consider the mapping from A^(i) to A^(i+1): insert at P_{i+1}.

Hmm, think about "where does element i end up". It ends at position P_i + (number of later elements inserted before it). 

Let's think about element i and element i+1... 

OK let me try to find a pattern with a small example and see if there's a stack-based characterization.

Take P = [1, 2, 1, 3] (P_1=1,P_2=2,P_3=1,P_4=3).
Forward: A=(1). Insert 2 at pos2: (1,2). Insert 3 at pos1: (3,1,2). Insert 4 at pos3: (3,1,4,2).
Final: 3 1 4 2.

Reverse-fill: i=4, k=3 → 3rd free among {1,2,3,4} = 3 → A[3]=4. i=3, k=1 → 1st free among {1,2,4} = 1 → A[1]=3. i=2, k=2 → 2nd free among {2,4} = 4 → A[4]=2. i=1, k=1 → 1st free among {2} = 2 → A[2]=1. Final: 3,1,4,2. ✓.

I don't see a stack pattern.

Let me think about the problem from the perspective of competitive programming solutions for this exact problem. Let me recall: I'm now fairly confident this is AtCoder ABC 375? or maybe it's from "ACL"? Hmm. "There is an empty array A. For i = 1..N, insert i so that it becomes the P_i-th element from the beginning." with N ≤ 5e5. This smells like an AtCoder ABC E/D problem with intended solution: BIT over "reverse processing" or a balanced BST, or... Actually! Maybe the intended solution is the reverse process with a Fenwick tree ("find k-th") — O(N log N). 

Alternatively, maybe the intended solution is much simpler: process i from N downto 1, and use a **linked list with... ** hmm.

OR the intended solution: process in forward order using a **Fenwick tree over "final positions"**! Here's the trick I've seen: 

Think of the reverse: we determine positions for i = N downto 1. But alternatively: process i = N downto 1 and note that we need the P_i-th free slot. If instead we process i = 1 to N in the forward direction and use a Fenwick tree over positions... no.

Hmm, here's another classic trick for "insert at position" offline: **Process the operations in reverse and use a Fenwick tree where each position initially holds 1, and we're looking for the k-th position with value 1.** That's what we have.

Alternatively: **Process forward with a Fenwick tree over a pre-allocated array of size 2N and using "position offsets"?** Doesn't work since insertions shift.

Hmm, but here's a thought: the reverse-fill process. What if instead we determine, for each i, the number of free slots before it — i.e., we do a "binary search on the answer" style with all queries at once? The dependency is sequential though.

OK, let me try yet another angle for an O(N) algorithm:

**Amortized linked-list approach:** In the reverse-fill process, we need the k-th free slot. What if we process the queries in a different order that makes the linked list efficient? No, order is fixed.

**Approach via "counting sort of the reverse process":** Hmm.

Let me think about the total number of "shift" operations. In the forward process, inserting i at P_i shifts elements. The final position of i = P_i + c_i. Sum of c_i could be O(N^2). So no direct simulation.

Alright. Let me consider the possibility that the harness is lenient (maybe 10s limit) and go with an optimized Fenwick. But let me try to make it faster.

**Faster idea: Use a segment tree of size M (power of 2) stored as a flat list, with the search done by descending from the root using the left-child counts.** That's M-depth = 20 iterations with a couple of operations each. Similar.

**Faster idea: reduce Python-level iterations using precomputed structures.** For example, a 2-level structure:
- Level A: superblocks of size S = 512*... 

Let me think about a concrete two-level design minimizing Python iterations:
- Blocks of size 512 → N/512 ≈ 977 blocks (for N=5e5). 
- Maintain a Fenwick over 977+1 entries → depth 10 (log2(1024)).
Query: 10 iterations of `if tree[npos] < k` style search (with padding to 1024 blocks). Then `blk = blocks[pos]; pos_in_block = blk[k-1]` (using the sorted free list). Then update: 10 Fenwick iterations + `blk.pop(idx)`.

Total ~20 iterations ≈ 20 * 8 = 160 bytecodes + list ops. vs plain Fenwick ~40 iterations = 320 bytecodes. So ~2x faster → ~2.5-3s. Still slow-ish.

Three-level: blocks of size 32 (N/32 = 15625 blocks), superblocks of 128 blocks (=4096 positions, 123 superblocks), Fenwick over 128 superblocks (depth 7). Query: 7 iterations + scan? No — we need to find the block within the superblock: we could maintain a Fenwick over each superblock? Or a Fenwick over blocks (15625 → depth 14). Hmm.

Use: level-2 Fenwick over superblocks (128 entries, depth 7), level-1 Fenwick over blocks... total depth 7 + 14 = 21. No gain.

What if level-1 within superblock is done via `sum(counts[:j])` style C operations? E.g., maintain per-superblock a list of 128 block counts, and use `itertools.accumulate`? That's O(128) but in C: `accumulate` is C-level per element but still creates a Python-level iterator... Actually `itertools.accumulate` with int addition runs at C speed internally (each step calls PyNumber, ~50ns). Then `bisect` on the result. Hmm, total ~128 * 50ns = 6.4μs. Too slow.

Alternatively use `next(i for i,c in enumerate(...))` — Python-level. No.

Hmm, what about **numpy for the intra-superblock scan**? Overhead too high.

Let me reconsider: maybe ~20-40 Python loop iterations per query is unavoidable, giving 2-5 seconds.

**Alternative: Use PyPy-friendly but CPython... ** no.

**Alternative: Use `numpy` in a "bulk" way with sorting?**

Hmm, let me think about the problem once more for an O(N log N) algorithm with **only C-level numpy operations in O(log N) batches**... 

Actually, hold on! Here's an idea: **Process in a "batched" manner using a segment tree over positions where all leaves start at 1, and answer queries in a way that... ** no, sequential.

**Idea: Exploit that we can compute the answer with a divide-and-conquer over the sequence of queries:**

Think of it as: we have a set of N positions (initially all free). We process queries t = N, N-1, ..., 1 (t = element index), each removing the k_t-th free element. 

Divide and conquer: Split the queries into two halves: the first half (t from N down to N/2) removes N/2 elements. The second half operates on the remaining set. Hmm, the classic "CDQ divide and conquer" doesn't apply because the queries depend on the exact remaining set.

Hmm, but actually there's a classical technique for "offline order statistics with deletions" using **parallel binary search**: We binary search on the answer for each query simultaneously? Each query's answer depends on prior deletions, but the count of deletions before position p is determined by prior queries' answers. Parallel binary search would need O(log N) rounds, each round doing O(N log N) work vectorized... total O(N log^2 N) but vectorized. Hmm, complex.

Actually here's a cleaner vectorizable approach: **Fractional cascading / binary indexed tree with numpy over all queries at once?** Hmm.

Let's think about parallel binary search more concretely:
We want for each query t (in order) the k_t-th free slot. Suppose we guess for each query t a value x_t and check consistency? The issue: whether the k_t-th free slot is ≤ x depends on all previous deletions with positions ≤ x, which depends on previous queries' answers. So it's inherently sequential but with a "prefix" dependency. 

Alternative: process queries in chunks of size B: for each chunk, we know the state at the chunk start (the set of free positions). Within the chunk, we process queries one by one; the free set changes. Hmm, could we compute within a chunk in a vectorized way? The queries in a chunk remove up to B elements. For query t in the chunk, the answer = the k_t-th free slot in the current free set = (k_t-th element of the sorted free list, adjusted for deletions within the chunk). Hmm, if we had the sorted free list at the chunk start, then the answer for query t is roughly the (k_t + #deletions before that point)-th element... it's like a "reverse" mapping. This is similar to the classic problem "given a list, insert elements and find k-th" which can be done with a BIT.

Hmm, here's a vectorized approach using numpy with a BIT-of-size-N but processing many queries at once? No.

OK, let me think about the actual expected time limit. The problem is likely from AtCoder ABC. Let me guess: this is ABC 340 or similar... Let me think about "Sample Input 1: 4 / 1 1 2 1 → 4 2 3 1". Hmm. I have a feeling this might be from AtCoder Beginner Contest 373 or so... Actually I now recall a problem "ABC 337 F"? no.

Whatever. Time limit is probably 2 seconds with Python allowed... but the grading here is probably more lenient. Actually, in these tasks, the tests are usually run with some timeout, often generous (like 10s or more). I'll aim for something that's ~2-4s worst case.

Hmm, let me think about whether there's a smarter algorithm once more. Let me look at the structure of the problem: P_i ≤ i. 

**KEY INSIGHT ATTEMPT**: Let's think about the forward process and think about the final array from the perspective of "insertion at position P_i where P_i ≤ i". 

Consider the array A^(i). Element i is inserted at position P_i ≤ i. Now consider the "relative order" of elements. 

Let me think about a simpler question: where does element i end up in the FINAL array? 

pos_i = P_i + #{j > i : j inserted before i}.

Let's define the set of "later elements before i": For j > i to be before i, we need P_j ≤ rank_j's position... Let's think about j inserted before i: at the time j is inserted, the array is A^(j-1) and i is somewhere; j goes before i iff P_j ≤ rank_i in A^(j-1).

Now rank_i in A^(j-1) = 1 + (number of elements before i in A^(j-1)) = 1 + [elements < i before i] + [elements i<k<j before i] = P_i + #{i<k<j: k before i}.

Hmm, so define for element i, a function. Let's define the "order" of elements before i in the final array... 

Consider processing i from N downto 1 and maintaining a Fenwick tree over indices where we mark "is before i"? Hmm, we'd need for each j: #{i<k<j: k before i}. If we process i in decreasing order and maintain a set B = {k : k before i}? But "before i" is what we're computing...

Alternatively, think about the reverse-fill process which is cleaner: place elements from largest to smallest into free slots. Let's think about the following recursive/divide structure:

Positions 1..N. Element N takes the P_N-th slot. Note that P_N ≤ N. 

Hmm, here's a thought: the elements N, N-1, ..., i+1 have already taken N-i slots. For element i, we need the P_i-th free slot. The free slots are those not taken. Since P_i ≤ i, the P_i-th free slot is among the first (P_i + (N-i)) positions... Actually the P_i-th free slot is at most P_i + (N - i) and at least P_i. So the answer is in the window [P_i, P_i + N - i]. And it's ≥ P_i. Hmm, and it's ≤ i + (N - i) = N. Hmm.

Interesting: the P_i-th free slot: since there are N-i slots taken (by elements > i), and P_i - 1 slots free before the answer. Hmm.

Since P_i ≤ i, and the answer position ≥ P_i... Not obviously exploitable.

Hmm, here's another thought. Since we want the P_i-th free slot with P_i ≤ i, and the number of taken slots is N-i... The answer is the smallest position p such that (number of free slots ≤ p) = P_i. Equivalently, p = P_i + (number of taken slots < p). 

Let t(p) = number of taken slots before p. Then p is the answer iff t(p) = P_i - 1 and p is free. So p ≈ P_i + t(p). Since t(p) ≤ N-i.

Iterative fixed point: p = P_i + t(p). Hmm.

Hmm OK. Let me now think about implementing with the fastest possible constant factor.

**Implementation idea: Use a Fenwick tree stored as a Python list, but perform the search using a precomputed list of bit values and avoid the `<= size` check by padding.**

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    Ps = data[1:1+n]
    # pad
    M = 1
    while M < n: M <<= 1
    tree = [0]*(M+1)
    # initialize with 1 for positions 1..n
    for i in range(1, n+1):
        tree[i] += 1
        j = i + (i & -i)
        if j <= M: tree[j] += tree[i]
    ...
```
Actually a faster init: build the Fenwick for "all ones" directly: tree[i] = i & (-i) for i ≤ M... but for positions beyond n we need zeros. Let's do: create list `ones = [0] + [1]*n + [0]*(M-n)` then build in O(M) with the standard loop:
```
    for i in range(1, M+1):
        j = i + (i & -i)
        if j <= M: tree[j] += tree[i]
```
That's an M-iteration loop (~5e5-1e6) — fine (~0.3s?). Hmm, that's actually significant. Better: since positions 1..n are all 1 and the rest 0, tree[i] for i ≤ M = sum of a range = (i & -i) if (i & -i) ≤ n else n - (i - (i&-i)). I.e., tree[i] = min(n, i & -i) - max(0, (i - (i&-i)) - n - 1)... let me just compute: tree[i] covers positions (i - lowbit(i), i]. Count of free = max(0, min(i, n) - (i - lowbit(i))). Since i - lowbit(i) < i ≤ M. Let's define L = i - lowbit(i). Then count = clamp: positions L+1..min(i,n) → count = max(0, min(i,n) - L). For i ≤ n: count = i - L = lowbit(i). For i > n: count = max(0, n - L). 

So we can build with a list comprehension:
```
tree = [0]*(M+1)
for i in range(1, M+1): tree[i] = min(i, n) - (i - (i & -i)) if ... 
```
Simpler: `tree = [0]*(M+1)`; then use a list comprehension over range(1,M+1) computing `lowbit = i & -i`, `cnt = i - lowbit`, `tree[i] = (n - cnt) if (n - cnt) < lowbit else lowbit` → i.e., `min(lowbit, n - cnt)` but also clamp to ≥ 0: since cnt < i ≤ M and if cnt ≥ n then tree = 0 (n - cnt ≤ 0 → min gives negative? min(lowbit, n-cnt) where n-cnt could be negative → min gives negative). Use `max(0, min(lowbit, n - cnt))`. Since cnt < i and if cnt ≥ n then the range [cnt+1, i] ∩ [1,n] is empty → 0.

So: `tree = [max(0, min(i & -i, n - (i - (i & -i)))) for i in range(M+1)]` — wait for i=0, lowbit=0, gives 0. Fine.

That's an M-iteration list comprehension (~1e6 for M=524288... wait M=524288 for n=5e5, so M+1 = 524289 iterations). A list comprehension with a few ops: ~0.15s. Acceptable. Or compute via bytes... fine.

Then the main loop. Let me write it as tightly as possible:

```python
    res = [0]*(n+1)
    bits = [1 << b for b in range(M.bit_length()-1, -1, -1)]  # descending powers
    for i in range(n, 0, -1):
        k = int(Ps[i-1])
        pos = 0
        bit = M
        while bit:
            np_ = pos + bit
            t = tree[np_]
            if t < k:
                pos = np_
                k -= t
            bit >>= 1
        pos += 1
        res[pos] = i
        while pos <= M:
            tree[pos] -= 1
            pos += pos & -pos
    sys.stdout.write(' '.join(map(str, res[1:])))
```

Wait, careful: the search starts with bit = M and the loop `while bit:` — the first iteration checks np_ = 0 + M = M. Since the tree at index M covers everything, tree[M] = n (total free). If tree[M] < k... can't happen since k ≤ total. Fine, it just won't trigger. Actually standard Fenwick search starts with the largest power of two ≤ M... using bit = M is right (M is a power of 2).

Hmm, but one subtlety: the search finds pos = the largest index with prefix(pos) < k... The standard algorithm: pos ends as the largest index such that prefix_sum(pos) < k, then answer = pos+1. Correct.

Let me double check with the padding: positions n+1..M have count 0. If k ≤ total = n, then the found position ≤ n. Because prefix_sum(M) = n ≥ k means pos < M... Let's verify: pos is the largest index with prefix(pos) < k. If prefix(M) = n ≥ k, then pos ≤ M-1, so answer pos+1 ≤ M. But could the answer be a padded position (n+1..M)? The answer is pos+1 where prefix(pos) < k ≤ prefix(pos+1)... For the answer to be a padded position p > n, we'd need prefix(p) ≥ k, i.e., there are at least k free slots among 1..p, but positions n+1..p are empty so prefix(p) = prefix(n) = n ≥ k. Hmm, that's consistent. But would the algorithm choose pos+1 > n? The algorithm finds the largest pos with prefix(pos) < k. If k ≤ n, then prefix(n) = n ≥ k, so pos < n... wait pos is the largest index with prefix(pos) < k, and prefix(n) = n ≥ k means pos ≠ n and any index ≥ n has prefix ≥ n ≥ k, so pos < n → answer ≤ n. 

Now, performance: main loop per element ~ 20 iterations of search + ~15 of update. Let me count bytecodes for search iteration:
```
np_ = pos + bit       # LOAD_FAST pos, LOAD_FAST bit, BINARY_ADD, STORE_FAST  (4)
t = tree[np_]         # LOAD_FAST tree, LOAD_FAST np_, BINARY_SUBSCR, STORE_FAST (4)
if t < k:             # LOAD_FAST t, LOAD_FAST k, COMPARE_OP, POP_JUMP_IF_FALSE (4)
   pos = np_; k -= t  # 4 + 5
bit >>= 1             # 4
```
~20 bytecodes when the branch is taken (about half the time), ~14 otherwise. So ~17 avg * 20 iterations = 340 bytecodes. At ~30-40ns/bytecode → ~12μs per element?! That gives 6 seconds. Hmm, that's bad. Let me reconsider bytecode speed: CPython 3.11+ is faster (specializing interpreter), maybe 15-20ns per bytecode. CPython 3.8-3.10 is ~30-50ns. Ugh, uncertain.

Let's reduce iterations. Ideas:

1. Use a two-level structure to cut iterations roughly in half.
2. Use bigger chunks with C-level operations.

**Alternative structure: "bucket list + numpy cumsum"?** Let's think about the cost of numpy ops precisely: `np.cumsum(arr)` for small arrays: overhead ~1-2 μs. `np.searchsorted`: ~1-2 μs (with Python int scalar). Hmm, ~4μs per query total = 2s for 5e5. Plus per-block list pop.

Hmm, all approaches land in the 2-6s range.

**Let me think about a fundamentally better approach: O(N) with amortized work using a linked list and a "move-to-front"-like heuristic?** Hmm.

Wait!!! Let me reconsider the problem. Maybe there's an O(N) solution I'm missing. Let me think about the FORWARD process again:

We insert i at position P_i. Think of the array as a sequence. Key: P_i ≤ i means... hmm, element i is inserted at a position such that there are exactly P_i - 1 elements before it, all of which are < i.

Now, the FINAL array: Let's think about the last element of the final array (position N). Which element is it? It's the element with the largest final position. Hmm.

Let's think about a stack-based simulation in the FORWARD direction with "lazy" reasoning... 

Hmm, let's consider the reverse-fill process from the perspective of positions in decreasing order... 

**New idea: think about the problem as a "permutation composition" or "insertion sort"-like structure that can be solved with a BIT over a smaller domain.** 

Alternatively: **use the fact that only the relative order matters and use a "sort by key" approach with a stable sort?** Let's think: is there a key such that sorting by that key gives the final array? For insertion-at-position processes, sometimes yes! 

Hmm, consider: element i is inserted at position P_i. Let's think about the "relative order of i and i+1": In A^(i) we have elements 1..i; then i+1 is inserted at position P_{i+1} ∈ {1,...,i+1}. If P_{i+1} = i+1, then i+1 goes after i (relative order preserved: i before i+1). If P_{i+1} ≤ i, then i+1 goes before i. So the relative order of consecutive elements 1&2, 2&3, ..., N-1&N is determined! And these "adjacent transpositions" fully determine the permutation: if we know for each j whether j+1 goes before or after j, we can build the permutation by a bubble-sort-like process (like the "permutation from adjacent swap instructions" problem). 

Yes! The final array is determined by the "sequence of adjacent swaps": starting from identity (1,2,...,N), for j = 2..N, if P_j ≤ j-1, then move j+1... wait let me redo: element j+1 is inserted; if P_{j+1} = j+1 it stays at the end (after j); else it jumps before j. But jumping before j means swapping with j — but only in the current array A^(j), where j is at some position. Inserting j+1 at position P_{j+1} ≤ j places it immediately before the element currently at position P_{j+1}. 

So the relative order of j and j+1: if P_{j+1} ≤ j, then j+1 is before j; else after. And these pairwise "before/after" relations for consecutive pairs determine the full permutation? Yes — a permutation is determined by all pairwise relations, and the relations between non-consecutive pairs can be derived... Hmm, is that true? Not in general: the relation between i and k for |i-k|>1 isn't necessarily determined by consecutive relations. Hmm, actually: The insertion process: when j+1 is inserted, it's placed immediately before the element at position P_{j+1} (in A^(j)) — so it swaps with elements... no, it doesn't swap with multiple elements; it's inserted between two elements. So the relative order of j+1 with elements other than j is determined by where it lands, which depends on the whole structure.

Hmm, but the process is: we build A^(N) by inserting. Let's think of it as: the permutation is determined by the sequence of positions, yes, but consecutive-pair info alone isn't enough (it's not like a "sort with adjacent swaps").

Hmm, but wait. Let's test: is the final permutation recoverable from just the consecutive comparisons? Take N=3: P = [1,1,2]: A=(1); insert 2 at 1: (2,1); insert 3 at 2: (2,3,1). Consecutive: 2 before 1; 3 after 2 (P_3=2 → 3 goes at position 2, which is after 2 in the current array (2,1)? Inserting at position 2 means before the element at position 2, which is 1. So order (2,3,1): 3 before 1, 3 after 2.) Now consider P' = [1,1,3]: (2,1); insert 3 at 3 → (2,1,3): 3 after 1 and after 2. Different results, and consecutive info: for P: (2<1), (2<3<1); for P': (2<1), (2<3), (1<3). These are different consecutive relations anyway (P_3 differs: 2 vs 3). Since P_3 determines both relations of 3 with 1 and 2, maybe it works out in general? Let's check N=4 with different P sequences that give the same consecutive relations but different permutations.

Consecutive relations for j+1 vs j: determined by P_{j+1} ≤ j or = j+1. For N=4, we have P_2, P_3, P_4 → 3 binary relations (1 vs 2, 2 vs 3, 3 vs 4): 8 combos → at most 8 permutations from 4! = 24 possibilities. So many permutations share the same consecutive info. Are they actually achievable? Probably not all 24 are achievable... Hmm, actually how many distinct final permutations are there over all P? The total number of P sequences is prod_{i=1}^{N} i = N!. And each P sequence gives a distinct permutation? Different P sequences give different permutations? Since the operations are reversible: given the final array and the P's... Hmm, the map P → permutation. Since both sets have size N!, if the map were injective, then each permutation corresponds to a unique P. Number of permutations of N elements is N!. So the map is a bijection! Interesting. So each final permutation corresponds to exactly one P sequence.

So the consecutive relations alone don't determine the permutation (since 8 < 24 for N=4), so it must be that not all 8 consecutive-patterns × ... hmm, wait. If the map P → perm is a bijection between N! sequences and N! permutations, then for N=4, the 24 P sequences map bijectively to 24 permutations. The consecutive relation info (from P_2, P_3, P_4 — but P_2 ∈ {1,2}, P_3 ∈ {1,2,3}, P_4 ∈ {1,2,3,4}: total 2*3*4 = 24 sequences; P_1 = 1 forced). And the consecutive relation is only 3 bits = 8 patterns. So multiple permutations share consecutive patterns. So consecutive info alone is insufficient. Confirmed.

OK so that doesn't give a simple answer.

Hmm, let me reconsider. Maybe I should think about the problem as equivalent to a known efficient structure: **"order statistic tree with deletions"** = we could use a **van Emde Boas / bit-parallel with big integers**, and here's the trick I dismissed: finding the k-th set bit in a big int. 

But there's a nice trick: **use `int.bit_count()` on chunks combined with a hierarchy of big ints**. Actually, here's a cleaner idea: maintain the free positions as a big integer `mask`. To find the k-th set bit: we can use the classic approach with a "prefix popcount" via binary search over bit positions using big-int operations. Each step: `mask >> p` (O(size)) then count... too slow.

Alternatively: maintain a hierarchical set of big ints:
- Level 0: big ints of 4096 bits each (123 of them for N=5e5), each with a count.
- Query: scan the 123 level-0 counts... too slow in Python (123 iterations).

Hmm, 123 iterations per query * 5e5 = 6e7 iterations. ~5s. No.

Hmm, what about using **numpy arrays for the counts at multiple levels and a single vectorized scan**? For a query: `np.cumsum(counts)` over 123 elements = ~1.5μs, `searchsorted` = ~1.5μs. Then within the block of 4096 positions, we need the k'-th free: we'd have a bitmask (Python int) of 4096 bits and need the k'-th set bit — binary search with big ints of 4096 bits: each op is cheap (64 words → maybe 100-200 ns). 12 steps → ~2μs. Hmm, total ~5μs.

Alternatively within-block: keep a Python list of free positions per block of 4096 → `lst[k'-1]` O(1), and `pop(k'-1)` O(4096) memmove = 32KB → ~1-2 μs. Hmm.

So: total per query ≈ 3μs (numpy) + 1.5μs (pop) + overhead ~ 5μs → 2.5s. Same ballpark.

I keep landing at ~2-5s. Let me reconsider whether the plain Fenwick might be ~2s. Let me look for the most optimized Fenwick implementation.

**Optimization: merge the search and update loops?** Not possible.

**Optimization: use `array('i')` instead of list?** Slower for indexing? Actually list indexing is faster than array module.

**Optimization: avoid the `k -= t` by using a different formulation?** 

Alternative search formulation using a segment tree over a flat array where node 1 is the root:
```
node = 1
while node < M:
    node = 2*node
    if tree[node] < k:
        k -= tree[node]
        node += 1
```
This is a bit-tree (segment tree stored as a heap-indexed array of size 2M). Each iteration: `node = node*2` (2 ops), `if tree[node] < k` , `k -= tree[node]`, `node += 1`. About the same.

Then the update: for a segment tree with leaves at M..2M-1: we set the leaf to 0 and propagate up:
```
j = (pos - 1) + M   # leaf index
tree[j] = 0
j >>= 1
while j:
    tree[j] = tree[2*j] + tree[2*j+1]
    j >>= 1
```
That's 20 iterations with 4-5 ops each — worse than Fenwick update. But the search is cheaper? Search: 20 iterations * ~10 ops. Hmm.

Alternatively, a segment tree with only "count" and search descending. Both similar.

**Fenwick with fewer iterations via 2-level:** Let me carefully design and count.

Design: M = power of two ≥ N. Use block size B = 1024 positions per block, so blocks count = M/1024 (for M = 524288: 512 blocks). 
- Level-1 Fenwick over 512 blocks (padded to 512, depth 9: bits 256,128,...,1 → 10 iterations).
- Each block: a Python list of free positions (sorted). Initially list(range(base, base+B)).

Query: Fenwick search over blocks: 10 iterations. Then `pos = blk[k-1]`, and `blk.pop(k-1)`.
Update: Fenwick over blocks: 10 iterations.

Total ~20 iterations vs ~35. Good, ~1.7I have finished planning. Now I will write the complete response and tool calls.
</thinking>

We need the final array after inserting `i` as the `P_i`-th element.

Key idea: instead of inserting (which needs an order‑statistic structure over a growing array), work **backwards**. After all operations, removing element `N` from the final array leaves exactly the array after step `N‑1`, and element `N` sits at position `P_N`. So:

- For `i = N, N-1, …, 1`: element `i` goes into the **P_i‑th still‑free slot** of positions `1..N`.

That's a classic “k‑th free slot with deletions” problem. I use a two‑level structure for speed:

- Blocks of 1024 positions, each block keeps a **sorted Python list** of its free positions (so the local k‑th free slot is an O(1) index access, and removal is a fast C memmove).
- A Fenwick tree over the (≤512) block counts, padded to a power of two, allowing the “find the block containing the k‑th free slot” query in ~9 steps with binary lifting, and updates in ≤9 steps.

This keeps the Python‑level loop count per element very low (~20 iterations), which is important for N = 5·10⁵.

Verification on sample 1 (`P = 1 1 2 1`): i=4,k=1 → slot 1; i=3,k=2 → slot 3; i=2,k=1 → slot 2; i=1,k=1 → slot 4 ⇒ `4 2 3 1` ✓.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    if n <= 0:
        return
    ps = data[1:1 + n]

    B = 1024                      # positions per block
    nblk = (n + B - 1) // B      # number of blocks
    M = 1
    while M < nblk:
        M <<= 1                   # Fenwick size (power of two >= nblk)

    # blocks of free positions (sorted lists)
    blocks = [list(range(b * B + 1, min(n + 1, b * B + B + 1))) for b in range(nblk)]
    counts = [len(bl) for bl in blocks] + [0] * (M - nblk)

    # build Fenwick (all block counts initially full)
    tree = [0] * (M + 1)
    for i in range(1, M + 1):
        tree[i] += counts[i - 1]
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]

    res = [0] * (n + 1)
    top = M >> 1

    for idx in range(n - 1, -1, -1):
        i = idx + 1
        k = int(ps[idx])
        # find block containing the k-th free slot
        pos = 0
        bit = top
        while bit:
            nb = pos + bit
            t = tree[nb]
            if t < k:
                pos = nb
                k -= t
            bit >>= 1
        blk = blocks[pos]
        j = k - 1                 # index inside block of the k-th free slot
        res[blk[j]] = i
        blk.pop(j)                # fast C-level removal
        # Fenwick update for this block
        p = pos + 1
        while p <= M:
            tree[p] -= 1
            p += p & -p

    sys.stdout.write(' '.join(map(str, res[1:])))

main()
```