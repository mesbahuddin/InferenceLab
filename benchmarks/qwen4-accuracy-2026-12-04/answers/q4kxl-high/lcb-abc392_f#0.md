<thinking>
We need to process insertions in reverse: process i from N down to 1. The final array positions: think of it as, inserting at position P_i in order 1..N. Reverse: the last inserted element i=N goes to position P_N in the final array. Then remove it and consider the array of N-1 elements (the rest) which was built by operations 1..N-1. So recursively, the answer: place N at index P_N in an array of size N, then solve subproblem of size N-1 into remaining slots.

So use an ordered structure. Classic approach: process i from N down to 1, find the P_i-th free slot among positions 1..i. Use a Fenwick/BIT with binary lifting to find k-th free slot. Size N up to 5e5, fine in Python with efficient implementation.

Implementation: BIT of size N where each position initially has 1 (free). For i from N down to 1: find the P_i-th position with value 1, set it to 0 (update BIT), assign ans[pos] = i.

Find k-th: standard binary lifting on BIT tree, O(log n) per query. With N=5e5, that's 5e5 * ~20 = 1e7 operations in Python — might be slow but perhaps acceptable (~5-10 sec?). Hmm. Let's think of a faster approach.

Alternative approach: There's a neat trick — think of a linked list. Actually consider building forward: hmm.

Alternative known solution: process in reverse and use a "next free slot" structure via a balanced approach. Let me think about the reverse approach more carefully but with an efficient data structure.

Alternative: process i from 1 to N forward. Inserting i at position P_i. Hmm, that's harder.

Another approach: Think of it as: final array. Actually there's a known trick: process i from N down to 1 with a "next available" pointer using a doubly linked list of free positions, and jumping: we need the P_i-th free slot. Using a linked list requires O(P) traversal, worst case O(N^2).

Use sqrt decomposition with blocks: maintain block counts and per-block sorted free positions? Finding k-th free slot: scan blocks accumulating counts (O(sqrt N)) then within block find position. That's also O(N sqrt N) = 5e5 * 700 = too slow.

Fenwick with binary lifting: per query ~ log2(5e5) ≈ 19 steps of array accesses. 5e5*19 = 9.5e6 iterations of simple loop — in CPython maybe 5-8 seconds. Hmm, risky but maybe fine. Let's optimize.

Actually, maybe there's a smarter approach. Let's think.

Observation: The reverse process: assign i to the P_i-th free slot among positions 1..i (from the left), where slots are positions 1..N and we process from largest i.

Hmm, alternative: think forward. When we insert i at position P_i, all previously inserted elements at positions >= P_i shift right by 1. Final position of element j: number of increments... Each later insertion i > j with P_i <= (position of j at time of insertion) increments j's position by 1.

Hmm, this is a classic "inversion counting" style. Let's think about relative order. Actually final array: element order. Let's think of the final arrangement: We need to determine the sequence.

Alternative formulation: Let's define the final array A. Consider processing in reverse: at step i (from N down to 1), A[i-th step]: the array of elements {1..i} arranged; the element i occupies position P_i in this array. So if we know the final arrangement of {1..i} relative order... wait, actually the array formed by operations 1..i is a prefix of the final array? No! Positions in final array aren't the same, since later insertions shift things. But the relative order of elements 1..i after operations 1..i is exactly the same as their relative order in the final array (since later insertions don't remove or reorder elements). Yes! The relative order of elements is preserved.

So: the array B_i = arrangement of {1,...,i} after operations 1..i (relative order). B_i is obtained from B_{i-1} by inserting i at position P_i. And B_N is the answer.

So we need to compute B_i from B_{i-1}: insert i at position P_i in the sequence of length i-1.

Hmm, computing that directly is the problem. But the reverse approach using free slots works: In the final array (positions 1..N), the elements 1..i occupy a subsequence, and element i is at position P_i among the free slots... wait let me re-derive. In the reverse approach: The final array of length N contains N at position P_N among all N elements. Remove it: the remaining N-1 elements in order form B_{N-1}. So N is at the P_N-th position among free slots. Then N-1 is at position P_{N-1} among free slots of the remaining, etc. Yes, that's the algorithm I described.

Efficient implementation: we can avoid Fenwick by thinking about "counting free slots". Alternative: use a different parametrization. Let's think about the forward direction with a Fenwick: element j's final position = j + (number of i > j such that P_i <= position_i of j at the time)... circular.

Alternative idea: use the fact that we only need the k-th free position where the positions we mark are processed in decreasing i order. Hmm.

Another thought: maybe there's an approach using a "linked list built by inserting from the end" that's O(N) amortized? Let's think: We build the final array by placing elements from N down to 1 into free slots. When we place element i into the P_i-th free slot, the free slot list... Hmm, positions 1..i are relevant: after placing i, positions > i are... no wait. Let's think again: initially all positions 1..N free. Place N at the P_N-th free slot (which is the P_N-th free among all). Then place N-1 at the P_{N-1}-th free among remaining... but note P_{N-1} <= N-1, and the free slots count is N-1 total. Hmm.

Idea: maintain a linked list where we insert new free slot... no, we're removing slots.

Alternative: think forward instead. Insert elements 1..N in order, using a doubly-linked list: insert i before the P_i-th element from the beginning. That's easy with a linked list if we can find the P_i-th node. Hmm, but finding the k-th node in a linked list is O(k).

But wait — here's a trick: insert i at position P_i means it goes immediately before the current P_i-th element. Consider processing forward, and maintaining for each element a "rank" that changes... Alternatively, process forward and think in terms of: the new element is inserted right before the element that is currently at position P_i. If we track the "predecessor chain"...

Hmm, think of it as building the final linked list incrementally with the property that we need order statistics.

Let me think about a known trick for this problem (it's an AtCoder problem, ABC... "Insert <i> at P_i"). I recall the intended solution: BIT + binary search, O(N log N). Let's just implement that efficiently in Python.

Optimization ideas for Python:
1. Use arrays (list of ints) for the BIT.
2. The find-kth operation via binary lifting.

Let me write it:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]  # bytes; convert to int
    # BIT with initial all ones: tree[i] = i & (-i) (sum of ones in range)
    tree = [0] + [i & (-i) for i in range(1, n+1)]
    LOG = n.bit_length()
    ans = [0]*(n+1)
    for i in range(n, 0, -1):
        k = int(P[i-1])
        # find smallest pos such that prefix_sum(pos) >= k
        pos = 0
        rem = k
        bit = 1 << LOG
        while bit:
            npos = pos + bit
            if npos <= n and tree[npos] < rem:
                pos = npos
                rem -= tree[npos]
            bit >>= 1
        pos += 1  # 1-indexed answer
        ans[pos] = i
        # update: subtract 1 at pos
        j = pos
        while j <= n:
            tree[j] -= 1
            j += j & (-j)
    sys.stdout.write(' '.join(map(str, ans[1:])))
```

This is O(N log N) with about 19+19 = 38 loop iterations per i, total ~1.9e7 iterations. In CPython that's maybe 15-20 seconds. Too slow likely.

Need faster approach. Let's think.

Idea: Avoid BIT by exploiting structure. Hmm.

Alternative idea: Use the "sorted list" via a different method: Since we go from i=N down to 1 and P_i <= i, the positions we choose... Let's think about which slots get chosen.

Hmm, think about it as: we need the k-th free slot, k <= (number of free slots remaining) but also constrained: after processing i, positions... Hmm.

Another approach: think about the forward direction and compute the answer via a different formulation. Let's think about "relative order" as a permutation problem.

Let me think about a merge-based / divide and conquer approach.

Alternative: We can compute the final position of each element using counting. Position of j in final array = number of elements after j plus 1. Hmm.

Let's think about the reverse process differently: instead of finding the k-th free slot from the left, note we can equivalently think forward with a BIT counting how many elements are before.

Actually here's a thought: process forward i=1..N. When inserting i at position P_i, the elements that were at positions >= P_i shift right. In the final array, the final position of j = (its position after step j) + (number of subsequent insertions that landed at or before its position at that time). Complex.

Alternative: Let's think about "final position of j" = 1 + #{k : k ends up after j}. Element k ends up after j iff ... at the time of insertion of max(j,k)... hmm. Let's define: consider the pair (j, k) with j < k. When k is inserted at position P_k, the relative order of j and k: j is before k iff P_k > (position of j just before inserting k). Hmm.

Let's think about a cleverer O(N) or O(N log N) with small constant approach.

Key insight possibility: Use a "van Emde Boas"-like or "block with bitmask" approach for k-th free slot: Use bitsets! Represent free slots as a big integer bitmask? Operations: find the k-th set bit, and clear a bit. With Python big integers, clearing a bit is O(n/64) word operations but done in C — fast. Finding the k-th set bit is harder.

Hmm, but there's a neat approach: use a "counts per block" with Python integers... Let's think.

Alternative approach using sorting/batching: The problem "k-th free slot, process in given order" — offline? We know all queries in advance (P_i known). But answers depend on previous answers.

Hmm, but here's a thought: maybe we can process differently. Let's think about the reverse process where we determine positions. Alternative: think of it as we build the array forward, and think of the final answer as: element i is placed such that... 

Let me think about the structure: Actually here's an equivalent formulation. Process i from N down to 1 and maintain a sequence. Instead of "find the P_i-th free slot", let's think about it in reverse: we can build the final answer array from left to right?

Think of the array as being determined by the following: element at final position p... 

Alternative known technique: use a Fenwick tree but with a smarter search, or use a "binary indexed tree with array-based find" but vectorized.

Alternatively: Since N up to 5e5, maybe use numpy-based approach? Hmm, hard to vectorize sequential dependency.

Let's think about another angle: bit tricks with Python ints.

Idea: maintain free slots as a sorted structure using a "list of chunks". Use sqrt decomposition where each chunk is a Python integer bitmask of free slots, plus a count. To find the k-th free slot: iterate over chunks (N/B chunks), subtract counts until the chunk containing the k-th free slot; then within that chunk (B bits), find the k-th set bit using bit tricks on a B-bit integer: e.g., repeatedly count trailing... To find k-th set bit in an integer x: loop k times doing lowest set bit removal — O(k). That's bad if k is large. Instead use popcount via binary search: count bits in lower half via mask & ((1<<(B//2))-1).bit_count(). Each step is O(B/64) for the masking. With B=... hmm, that's log B steps of O(B/64) work each: total O(B log B /64) which in C speed is fast. And chunk iteration is O(N/B) Python-level steps. With B = 512 and N = 5e5: N/B ≈ 1000 Python steps per query → 5e8 total. Too slow.

Hmm. Need better.

Alternative approach: Let's think about the problem more cleverly. 

Observation: In the reverse process, when we're at step i, we choose the P_i-th free slot among positions 1..i... wait, is it among all N positions or among 1..i? All free slots are in 1..N; but note that at step i, the slots that will be filled by elements 1..i-1 are unknown. Hmm, but the free slots number exactly i (since we removed N-i elements... no wait, we removed elements N, N-1, ..., i+1, that's N-i removals, so i free slots remain among N positions). So we choose the P_i-th free slot among i free slots.

Hmm, think about it as: we build the array from the right? No.

Let me think about a totally different formulation: 

Claim: Consider processing i from N down to 1, and think of the free slots. Hmm.

Let me think about the problem as follows. Let's define the final array. Consider position 1 of the final array: which element is there? It's the element i (over all i) such that... The elements at position 1: The last inserted element among those that ended up... Hmm, actually the element at final position 1 is the one with the largest "insertion order at front"? Not exactly, since later insertions before it push it.

Actually let's think: the element at final position 1 — consider each i; it's at position P_i in B_i and then shifts right by the number of later insertions with P_j <= its position at that time. Element i is at final position 1 iff all later insertions had P_j > its current position, i.e., never inserted at or before... Since position of i can only increase over time, and P_j >= 1 always. If i is at position p at some time, then any j with P_j <= p shifts it. So element i is at final position 1 iff i = N and P_N = 1, or ... hmm, it must be that at every step j > i, P_j > current position of i. Initially position of i is P_i. Then as long as positions... Hmm, this doesn't immediately simplify.

Let me think about the intended solution complexity: N ≤ 5e5, so O(N log N) intended, in C++. For Python we need a fast approach. Perhaps use a different algorithm that's vectorizable or has a small constant.

Idea: Use the "insert into a linked list" approach forward but smartly: 

Forward: we insert i at position P_i of the current array of length i. Equivalently, i is inserted immediately before the current P_i-th element (or at the end if P_i = i). 

Hmm, here's a classic trick for such "insert at k-th position" problems: process in reverse and use a "next pointer" array with path compression? Let's think.

Reverse view: In the final array, we know element N is at position P_N. Remove it, and the array of N-1 elements remains. Now, in this reduced array, element N-1 is at position P_{N-1}. Hmm.

Alternative reverse view: think of positions as slots and use the "order of insertion" as a permutation... 

Another idea: think of the problem as a "cartesian tree" / treap-like structure? Hmm.

Let me think about the reverse process from a different direction: instead of choosing free slots left to right, note that P_i ≤ i means we're choosing among i free slots the P_i-th. 

Hmm, think about it in terms of a stack/queue structure: 

Let's consider the positions 1..N as slots and think about which element goes where. Let's process i = N down to 1. Equivalent to: we have i free slots, choose the P_i-th.

Alternatively, process i = 1 up to N in the reverse-of-reverse... no.

New idea: Let's think of the final array and determine, for each i, its position by a counting argument that can be vectorized.

Position of element i in the final array: 
pos(i) = P_i + #{j > i : j inserted at a position ≤ pos_at_that_time(i)}.

Hmm.

Let's think about the "number of elements before i in final array". Consider element i. Elements j < i: j is before i in final array iff j is before i in B_i (positions after step i) ... and B_i relative order equals final relative order for elements 1..i. So the number of elements before i among {1..i} = P_i - 1. And elements k > i that end up before i: these are those inserted before i... they end up before i iff at their insertion, they were inserted at position ≤ position of i at that time... 

So the number of elements after i in the final array = (N - i) - #{k > i : k before i in final}.

Alternatively, #{k > i: k after i in final} = #{k > i : at time of inserting k, i was at position p and P_k > p}. Hmm, and p evolves.

Consider the sequence of "current position of i" as k goes from i to N: p_i = P_i initially; then for k = i+1: if P_k ≤ p then p += 1 (i shifts right), and also i stays before k; else i goes after k and p stays. So p only increases when P_k ≤ p. So p_k increases by 1 exactly for those k with P_k ≤ p_k. So the final position of i = P_i + #{k > i : P_k ≤ p_k}, and P_k ≤ p_k where p_k = P_i + #{i < j < k : P_j ≤ p_j}.

This is inherently sequential. Hmm.

OK let me think about implementing the Fenwick approach efficiently in Python. Maybe we can vectorize with a clever trick: process elements in reverse but note that... 

Alternative: use a different data structure with faster Python operations: a "sortedcontainers"-like structure. Actually, we could use a list of free slots and use bisect to find position and pop — O(N) per operation due to list insertion/deletion memmove, but memmove is fast in C: 5e5 elements, average shift... Hmm, deletion from a list of length up to 5e5 with average 2.5e5 shift of 8-byte pointers = 2MB memmove per op → 5e5 * 2MB = way too much (1 TB of memmove). No.

Hmm, but wait: we could use the opposite: maintain free slots as a list and use numpy? Inserting into a numpy array is also O(N) but with fast memmove: 5e5 * 5e5 * 1 byte... using int32 → 2 bytes: 5e5 elements * 5e5/2 average * 2 bytes = 2.5e11 bytes. Too much.

Hmm. Let's reconsider.

Different idea: sqrt decomposition where per-query cost is O(sqrt N) but using numpy operations for the scanning? For finding the k-th free slot: maintain a numpy array `blockcnt` of size N/B. Find the block via cumulative sums: np.cumsum each query is O(N/B) numpy work — that's maybe 1000 elements, ~ few microseconds. 5e5 queries * ~10µs = 5 sec. Hmm borderline. Plus updating counts.

Better: Let's think about a smarter algorithmic insight to get O(N) or O(N log N) with vectorization.

Insight attempt: Let's process from i = N down to 1 and think about the free slot chosen. Note P_i ≤ i. Also, at step i, there are exactly i free slots. Hmm, what if we think of the free slots in terms of "prefix structure"?

Alternative insight: think of the process forward, and note that inserting i at position P_i: the elements 1..i-1 that are at positions ≥ P_i shift right. In terms of a linked list from the end? Let's define the array reversed: A reversed. Inserting i at position P_i from the beginning = inserting at position (i - P_i + 1) from the end. Hmm, that's a "rank" from the end.

What if we process insertions in order 1..N and maintain the array as a balanced BST keyed by position... no.

Hmm, think about a "binary lifting"/"doubling" approach? 

Let me think about whether there's a neat O(N) algorithm.

Consider processing i from 1 to N forward. We maintain a structure. Think of the final array as the "result". Hmm.

Alternative: Think recursively (divide and conquer). Hmm.

Let's think about the reverse process with a "priority" view: At step i we remove the P_i-th free slot. Equivalently, think of it as: we have i slots, and we're removing them in some order determined by P. Actually, this is like a "random" pattern.

Let me consider small examples to find structure. Sample 1: N=4, P = [1,1,2,1]. Reverse: i=4, k=1 → first free slot = position 1. ans[1]=4. Free: {2,3,4}. i=3, k=2 → 2nd free = 3. ans[3]=3. Free: {2,4}. i=2, k=1 → 2. ans[2]=2. Free {4}. i=1, k=1 → 4. ans[1]=4. Result: 4 2 3 1. ✓.

Hmm, is there a monotone structure? Let's consider the sequence of chosen slots: for sample 1: 1, 3, 2, 4. Not monotone.

Think about the "k-th free slot" differently: it's equivalent to: count how many free slots before. Hmm.

OK, maybe a smarter idea: use a Fenwick tree but with binary search done via numpy? No.

Alternative: implement the Fenwick "find k-th" using a different technique: since we know that at step i we search among i free slots with rank P_i ≤ i, and free slots are within 1..N...

Hmm, what about a completely different approach: simulate using a "gap method" / order-statistics via a treap implemented with arrays? That's also O(log n) with big constant in Python.

What about a "linked list with jump pointers"? We need the k-th node. Hmm.

Let me reconsider the problem. Maybe there's a neat reformulation: 

Let's think forward. When we insert i at position P_i, we push all elements from P_i onward to the right. Think of the array as a sequence and think of each element as having a "coordinate" that we can assign in advance!

Idea: Assign to each insertion i a real number x_i, and then sort by x_i. Is that possible? Insertion at position P_i in the current order... The relative order after insertion is determined by the sequence. If we could find values such that sorting gives the final order, we'd be done — but the operation is not "insert by key" in general. Hmm, actually let's check: Is the process equivalent to inserting by key? Suppose we want keys such that the resulting sorted order matches. Let's think: after operations 1..i, the relative order of elements. Hmm, when we insert i at position P_i, elements after position P_i shift right by one. This is like insertion sort with key comparisons... 

Let's test: Sample 1: P = 1,1,2,1 → result 4,2,3,1. If we insert by key: key_1 = something, key_2 < key_1, key_3 between key_2 and key_1, key_4 < key_2. So keys could be: k4 < k2 < k3 < k1. In sorted order: 4,2,3,1. Yes matches. But is that always the case? The insertion position P_i is a rank, not a comparison. Hmm, but consider: inserting by rank means i goes exactly at rank P_i. If we set key_i to be "just below the element currently at rank P_i"... The result is a valid total order in some cases, but the rank-based insertion is not always expressible as key-based insertion? Actually, any sequence of operations that produces a final sequence — the final sequence is some permutation, and yes it can be expressed as insertion by keys (any permutation is). The question is whether we can compute the keys easily.

Think about it as: final order is a permutation. Let's define the permutation π where π is the final array. Hmm.

Consider N=3, P=[1,2,1]: 
- A = (1)
- insert 2 at position 2: A = (1,2)
- insert 3 at position 1: A = (3,1,2). 
Final: 3,1,2. Key view: k3 < k1 < k2. Yes.

N=3, P=[1,1,3]: A=(1) → (2,1) → (2,1,3). Keys: k2<k1<k3. Yes.

Hmm, when could rank-insertion differ from key-insertion? Since rank insertion produces a specific sequence, and there always exists an assignment of keys producing that sequence, but we need to compute keys incrementally. The issue: the key of element i must be relative to elements inserted later, which is unknown. But maybe we can determine keys from P!

Let's think: Let's define the final permutation. Element i has final position f_i. Claim: maybe f_i relates to P in a simple way? Let's compute: for the reverse process, the element i occupies the P_i-th free slot. 

Hmm, think about "the number of elements after i". Element i ends up after element j (j≠i) iff ... Let's define for i<j: at time of inserting j, i is at some position p. j goes before i iff P_j ≤ p... wait, j is inserted at position P_j; if P_j ≤ p then j is at position P_j ≤ p and i shifts to p+1, so j is before i. If P_j > p, then j is after position p so i remains before j. So j is after i iff P_j > p where p = position of i just before inserting j.

And position of i just before inserting j = P_i + #{i ≤ k < j : P_k ≤ (position of i before inserting k)}.

Hmm, so the position only changes when P_k ≤ current position.

Alternatively, define q_{ij}... Let's think about the elements that come after i in the final array. 

Hmm, here's a cleaner way to think about the reverse process which might give an O(N α) or O(N) algorithm using a "linked list of free slots with union-find"? The issue is finding the k-th.

Wait. Let me reconsider: maybe we can reframe so that we always need the 1st free slot or something local. Let's think about the reverse process: at step i, we take the P_i-th free slot. Consider maintaining a doubly linked list of free slots. To find the P_i-th, we traverse. But maybe we can amortize: hmm.

Alternative reframing: process forward and think about the final answer as built by a sequence of "insert at front-ish" operations? 

Hmm, let me look at this from the perspective of: what does the final array look like in terms of runs? 

Let me consider the reverse process and think about the positions as: we're deleting the k-th free slot. Equivalently, we can think of it as an inverse: process i from 1 to N (increasing) and think "which i gets which slot"? 

Alternatively, think about the problem as building a permutation via "insert at position" and the answer being a permutation — there might be an O(N log N) approach with sorting: 

Let's think: element i's final position f_i. Note that the relative order of {1..i} in the final array is exactly B_i. And B_i is determined by B_{i-1} and P_i. In particular, the number of elements of {1..i} before i in the final array is P_i - 1. So: f_i - #{j < i : j before i} = P_i, i.e., f_i = P_i + #{j < i : j ends before i}. Also, #{j<i: j ends before i} = (i-1) - #{j<i: j ends after i}.

Also for j < i: j ends after i iff at time i inserted, j was at position ≥ P_i... 

Hmm OK. Let's think about a different decomposition: Let's compute, for each pair, but that's O(N^2).

Let me think about the structure of "position of i increases only when P_k ≤ p". So starting from p = P_i, we scan k = i+1, i+2, ..., N and increment when P_k ≤ p. Note p only increases. This is like a "fixed point" computation.

Hmm what if we think about the final array as follows: the element i is at final position f_i, and let's see if we can compute f_i for all i using a clever sweep.

Alternatively, note the reverse process is exactly: "we have i free slots; pick the P_i-th". Since P_i ≤ i, and slots are 1..N... 

New idea: use a Fenwick tree over "free slots" but do the k-th search using a precomputed structure with numpy batch processing? The dependency is sequential though.

Hmm, what about implementing the Fenwick in a way that uses fewer Python operations? The find-kth loop with binary lifting is ~19 iterations each with a few operations. Actually we can reduce: since we do update afterwards as well (~19 iterations). Total ~38 iterations * 5e5 = 1.9e7 loop iterations. Each iteration in Python is maybe 100-200ns if very simple... more like 150ns → 3 seconds. Hmm, that might be acceptable? Actually a simple while loop iteration with a couple of comparisons and list indexing in CPython is more like 200-300 ns. So 1.9e7 * 250ns = 4.75 s. Risky but maybe OK if the time limit is generous (AtCoder usually 2 sec, but these tasks in this dataset often have generous limits). Hmm.

Let's think about a fundamentally better approach.

Think about the problem: "k-th free slot" queries. Offline algorithm? The queries are known in advance: at step i (from N down to 1), query is P_i. The state (set of free slots) evolves. This is a classic "order statistic tree with deletions". 

Alternative: use a "bit vector + popcount" via numpy: maintain a numpy boolean array `free` of size N and counts. To find the k-th free: we need prefix counts — np.cumsum per query is O(N) → too slow.

Segment-tree-like with numpy: maintain a hierarchical structure... per query O(log N) numpy calls each with overhead ~1-5µs → 5e5 * 20 * 2µs = too slow.

OK so we need a pure-Python O(N log N) with tiny constant, or an O(N) or O(N log N / 64) approach.

Idea: Use big-integer bit tricks! Represent free slots as a Python int `mask` where bit p = 1 means free. Operations:
- Clear bit p: mask &= ~(1 << p) — O(N/64) C ops, very fast (5e5 bits = 7819 words; ~8k word ops per clear → 5e5 * 8k = 4e9 word ops. Too slow.)

Hmm, that's too slow too. 5e5 clears each costing O(62KB) memory traffic = 31 GB. Too slow.

Hmm. Unless we use per-block masks with chunk-level counts... back to sqrt decomposition.

Let's reconsider: sqrt decomposition with Python ints:
- B blocks each of size S, B*S = N. Maintain `mask[b]` (Python int with S bits) and `cnt[b]`.
- Query k-th free: iterate b from 0: if k > cnt[b]: k -= cnt[b] else: break. Then find k-th set bit in mask[b].
- Update: clear bit; cnt[b] -= 1.

Cost per query: O(B) Python loop steps for the scan + O(log S) or O(S) for bit finding. With B = 700 (S=714): 700 * 5e5 = 3.5e8 → too slow.

Hmm. Balance: scan cost B, bit-find cost ~log S with big-int ops of size S bits. With S = 4096, B = 123: scan 123 steps * 5e5 = 6e7 Python steps (~15-20 sec). Still slow.

Hmm. Let's think about a smarter approach.

Two-level Fenwick? Or maybe use the structure: we need the k-th free slot where k ≤ current number of free slots = i at step i. Hmm, that doesn't help.

Let me think about the problem completely differently.

Alternative approach: Build the answer array by thinking forward with a "list insertion" but using a clever amortized method.

Forward: insert i at position P_i. We can implement with a linked list if we can find the P_i-th node quickly. Hmm, but there's a trick: think of the array as a "deque of runs"? Let's examine: insert at position P_i (from the beginning) — this is not a push-front/push-back operation.

Hmm, what about the following: process insertions in order but maintain the array in a balanced way (like a rope / sqrt decomposition of the sequence into blocks)? Insert at rank P_i: find the block containing rank P_i via prefix sums... needs order statistics again.

Alternatively: maintain the sequence as a list of blocks; insertion within a block; split blocks when too large. Finding the block for rank P_i requires cumulative counts — but if we maintain a Fenwick over blocks (few blocks, like 1000), then per op cost O(log(#blocks)) = 10 steps, plus block insertion cost O(S). With S = 1000: 5e5 * 1000 = 5e8 element moves — but memmove-based (using list slicing / numpy) would be fast: total data movement = 5e5 * 1000 * 8 bytes = 4 GB of memmove... ~2-4 sec maybe. Hmm. Plus Python overhead of block management.

Hmm, actually we could use a smarter structure: a "sqrt decomposition with Fenwick over block sizes" but the block sizes change (when a block splits, two blocks). Complexity.

Let me reconsider: maybe there's a neat O(N) insight I'm missing. Let's explore the structure of the process more.

Reverse process: at step i we take the P_i-th free slot out of i free slots. Let's think about which slots are free. Initially all N free. After processing i = N, N-1, ..., the free slots are those for elements 1..i-1.

Hmm, let's think about the last few: element 1 takes the only remaining free slot.

Alternative forward framing: Let's think about the final array from the perspective of "the position of element i = P_i + (number of later elements that get inserted before i)". 

Hmm, let me consider a "potential function" approach: define for each i, the value p_i = final position. Claim: maybe there's a formula like p_i = P_i + (number of j > i with P_j ≤ p_j)... 

Let me think about the reverse process in terms of "counting inversions"? Hmm.

Let me think about the following equivalent problem: we have a permutation; the operation sequence... 

Let's think about it as a "sorting network" hmm.

New idea: Let's think about the reverse process as building the answer array by inserting from the right end? Hmm, the free slot chosen is the P_i-th free. What if instead we scan from the right? The P_i-th free slot from the left among i free slots is the (i - P_i + 1)-th free from the right. Hmm, and i - P_i + 1 ≥ 1. No simplification.

OK here's another thought. Since the answer for these dataset tasks usually just needs to pass tests within a generous time limit, maybe an O(N log N) Fenwick in Python with optimization is fine. But N = 5e5 and Python may TLE. Let's try to make it as fast as possible.

Optimization: combine the search and update, and use local variable caching. Also, we can reduce the BIT search cost.

Alternative faster structure: "sorted list of free slots" is O(sqrt) per op in Python with `bisect` + list insertion (C-level memmove). Actually! Let's reconsider: maintain a list `free` of free slot positions in increasing order. Query: pos = free[k-1] (O(1)!), then remove it: `del free[k-1]` — O(N) memmove but at C speed. Total data movement: sum over i of (i elements) * 8 bytes = N^2/2 * 8 = 5e5^2/2*8 = 1e12 bytes. Way too slow.

Hmm. Unless... we go the other way: Note that the free slots we use are exactly the answer positions. Hmm, we process i from N down to 1 and pick the P_i-th free. The free list starts as [1..N] and shrinks. 

Alternative: process forward: we know that element i occupies the... hmm.

Wait, here's a thought: think about the problem forward and use the "insert at rank" as building the array via "insert i before the current P_i-th element". If we maintain a doubly linked list and also maintain, for each element, a way to find the rank... 

What about this: maintain a "balanced BST" is O(log n) but Python overhead.

Alternatively use a different formulation with sorting: 

Insight attempt: Let's define b_i = P_i. The final array: hmm.

Let me try to think about what determines the final array combinatorially. Let's compute for the reverse process the "rank among remaining" — it's like a "random" process.

Let me think about a merge-sort-like divide and conquer:

Hmm, here's an idea using the structure of the reverse process: We want to assign to each i a slot. Equivalently, we want the final array. Consider the following: define the sequence of choices. 

Alternative: think about the "inverse" permutation: For each position p in the final array, which element? We process i = N, N-1, ..., 1, and each gets a slot. The slot chosen for i is the P_i-th among free. 

Hmm, think about the free slots as a set S_i (before processing i, |S_i| = i). S_N = {1..N}, S_i = S_{i+1} \ {slot chosen for i+1}.

We choose the P_{i}-th element of S_i (1-indexed).

Hmm, is there something like: the chosen slot for i is between the (P_i)-th and ... no.

Let me think about the total order differently. Think of "element i goes to the P_i-th free slot" — this is equivalent to: in the final array, count of elements after i that are... hmm.

Let's try small case to see patterns. Take N=3 and all P choices:
- P=(1,1,1): A=(1)→(2,1)→(3,2,1). Reverse: i=3,k=1→slot1; i=2,k=1→slot2; i=1→slot3. ✓
- P=(1,1,2): (1)→(2,1)→ insert 3 at pos 2 → (2,3,1). Reverse: i=3,k=2: free {1,2,3}, 2nd = 2 → ans[2]=3; i=2,k=1: free{1,3} → 1st = 1 → ans[1]=2; i=1: slot 3. Result (2,3,1) ✓.
- P=(1,2,1): (1)→(1,2)→(3,1,2). Reverse: i=3,k=1→slot 1; i=2,k=2: free{2,3} → 2nd=3 → ans[3]=2; i=1 → slot 2. Result: slot1=3, slot2=1, slot3=2 → (3,1,2) ✓.
- P=(1,2,2): (1)→(1,2)→(1,3,2). Reverse: i=3,k=2→slot2; i=2,k=2: free{1,3}→3 → ans[3]=2; i=1→1. → (1,3,2) ✓.
- P=(1,2,3): (1)→(1,2)→(1,2,3). Reverse: 3→slot3; 2→ free{1,2}, k=2 → slot2; 1→slot1. ✓
- P=(1,1,3): (2,1,3): reverse: 3→slot3; 2,k=1→slot1; 1→slot2 → (2,1,3) ✓.

No obvious pattern.

Let me now think about whether we can vectorize using a "batch" approach: Process the reverse in blocks? Hmm, hard.

Alternatively, maybe there's an approach with a Fenwick tree but implemented with numpy in a way that handles many queries at once? The dependency chain is inherent.

Hmm, but here's an idea: maybe we can use a different algorithm where each step is a simple array operation (O(1)) — like a linked-list based approach with amortized cost.

Let's think about maintaining the free slots as a doubly-linked list and finding the P_i-th free slot. The problem is traversal cost. But what if we maintain the linked list in a way that the P_i-th node is easy to find? Note P_i is arbitrary.

Alternatively, think about "insert i into the answer array at rank P_i" using an order-maintenance structure with O(1) amortized (like a "log-depth" structure)? Hmm, order-maintenance in general requires Ω(log n / log log n) comparisons, but here we get ranks directly.

Hmm what about this: since we know all P in advance, we can do a divide and conquer / merge based approach:

Think of the process as: we have the sequence B_N. We know for each i, element i is at rank P_i in B_i, and B_i is B_{i-1} with i inserted at rank P_i.

Divide and conquer: Let's split indices into two halves: L = {1..m}, R = {m+1..N}. Hmm, how do they interleave? 

Alternatively, think about "which elements are before element N"? Element N is at rank P_N in B_N = final array, so exactly P_N - 1 elements are before it, and they are exactly B_{N-1}'s first P_N - 1 elements. So the answer is: take the answer for the subproblem {1..N-1} of size N-1 (which is a different problem instance: same P_1..P_{N-1} but of length N-1!) — that's exactly the recursion I already described (just with slot indices). Yes.

Hmm OK so what about this: is there a way to compute it with a Fenwick over "the number of elements placed" using a different search that's faster?

Let me think about the actual cost of a Fenwick-based approach in Python more carefully, and consider optimizing by using a "binary search over a prefix-sum array with numpy" — no.

Alternative: Let's think about the "sqrt decomposition with numpy" more concretely:

Maintain `cnt` as a numpy int32 array of block counts (B blocks), and `free` as a boolean numpy array of size N? To find k-th free: 
1. Compute cumulative: we need the first block index where cumsum ≥ k. Using np.cumsum on B elements each query: cost ~ B * few ns + overhead ~ 2µs. With B = 1000: cumsum of 1000 elements takes maybe 5µs. 5e5 queries → 2.5 s. Plus finding the bit within the block: np.flatnonzero on S=500 elements → another ~5µs. Plus overheads. Total maybe 6-8s. Hmm.

Better: maintain the block counts in a Fenwick (numpy? no)...

Hmm, how about maintaining a hierarchical structure where each level is a Python list and we use precomputed... 

Let me think about the problem size again: N ≤ 5e5. Realistically, tests might be smaller, but we should aim for full speed.

Let me think about implementing the Fenwick "find k-th" more cleverly. 

Actually, here's a neat trick for the reverse process: instead of Fenwick over slots, note that the answer positions are determined by the "order in which we remove". Equivalent problem: given the sequence of "rank" queries, find the actual positions. 

Alternative approach with a different data structure: a "binary trie" of counts implemented with arrays where the search is done with a bit-parallel trick...

Hmm, let's think about using the fact that Python ints are arbitrary precision and we can do a "parallel binary search" over all queries? The queries are sequential though: query i depends on the removals of N..i+1.

Hmm, is there any way to parallelize? Consider processing in reverse-reverse: we want to know, for each i, its slot. 

Hmm, think about it as: element i's slot = the P_i-th smallest element not chosen by j > i. Equivalently: slot(i) = P_i + #{j > i : slot(j) < slot(i)}... let's verify: the number of free slots before slot(i) at the time = P_i - 1. Free slots at that time = slots not taken by j > i. So #{j > i : slot(j) < slot(i)} = P_i - 1. 

So: slot(i) = #{j > i : slot(j) < slot(i)} + P_i.

Interesting! Let's define for each i, c_i = slot(i) and let r_i = #{j > i : slot(j) < slot(i)}. Then slot(i) = r_i + P_i, and r_i ≤ N - i.

Also note that slot(i) is a bijection onto {1..N}.

Now, define the permutation: for i < j, is slot(i) < slot(j)? Let's think. We have slot(i) = P_i + #{j > i: slot(j) < slot(i)}.

Hmm, consider two indices i < j. Let's define x = #{k > i : slot(k) < slot(i)} and y = #{k > j : slot(k) < slot(j)}. Then slot(i) = x + P_i, slot(j) = y + P_j. Since i < j, elements k with i<k≤j contribute to x but not necessarily to y...

Let's split: x = #{i<k≤j : slot(k)<slot(i)} + #{k>j : slot(k)<slot(i)}.
y = #{k>j : slot(k)<slot(j)}.

So slot(j) - slot(i) = P_j - P_i + (y - x) = P_j - P_i - #{i<k≤j: slot(k)<slot(i)} - [#{k>j: slot(k)<slot(i)} - #{k>j: slot(k)<slot(j)}].

Hmm, still complex but maybe there's a pattern: For k > j, whether slot(k) < slot(i) vs slot(k) < slot(j)... 

Let's define: for the pair (i,j) with i<j, the relationship: i is before j in the final array iff... Let's think again about the forward process: at the time j is inserted (rank P_j among i elements), element i is at some position p, and j is before i iff P_j ≤ p.

Alternatively use the reverse: j is before i in the final array iff slot(j) < slot(i).

Hmm, let's think about the invariant: at the time of processing in reverse, when we're at step i, the free slots are those of elements < i. And slot(i) = P_i-th free. So element i is the P_i-th among the slots of {1,...,i-1} "plus one" ... i.e., in the final array, considering only the elements {1..i}, element i is at rank P_i! Yes of course, that's the definition. So the rank of i among {1..i} in the final array is P_i. That's it. 

So: the final array is the unique arrangement of 1..N such that for each i, the rank of i among elements {1,2,...,i} equals P_i. Interesting characterization!

Let's verify with sample 1: answer (4,2,3,1). Element 1 is at rank 1 among {1}: P_1 = 1 ✓. Element 2 at rank 1 among {1,2}: in the array (4,2,3,1), among {1,2}: 2 is at index... positions: 4 at 1, 2 at 2, 3 at 3, 1 at 4. Among {1,2}: 2 comes before 1, so rank of 2 among {1,2} is 1 ✓ (P_2=1). Element 3: rank among {1,2,3}: elements at positions 2,3,4 → 3 is at rank 2 ✓ (P_3=2). Element 4: rank among all 4 = 1 ✓.

Great, so the characterization holds: rank of i within {1..i} = P_i.

Now the question: given the sequence P_1..P_N, construct the arrangement. This is like the "insertion" but maybe there's a direct way.

Hmm, this is equivalent to the original. But maybe we can think of a "greedy from the front" approach: The element at final position 1 is the i with... The element at position 1: consider element i at position 1. Then rank of i among {1..i} is 1, so P_i = 1. But many elements may have P_i = 1; the one at position 1 is the smallest such? Let's see: if i has P_i = 1, then i is first among {1..i}. The element at the global first position must be the element i minimizing... Hmm: Let i* = min{ i : P_i = 1 }? No wait. Let's think: the element at position 1 is the element i such that i is before all j ≠ i. For any j > i, i before j; for any j < i, i before j. Hmm.

Consider: the element at final position 1 — call it m. For all j > m: rank of m among {1..m} is P_m. Hmm.

Let's think: For each j, rank of j within {1..j} = P_j. The element at final position 1 is the m such that for all j ≠ m, m precedes j. Consider j > m: m precedes j. Consider j < m: m precedes j. 

Take any j: consider the pair (min, max). Hmm, let's define: for each j ≥ 1, consider the constraint "rank of j in {1..j} = P_j". 

Claim: the element at position 1 is the smallest i such that P_i = 1? Let's test with sample 1: P = [1,1,2,1]. Smallest i with P_i=1 is i=1, but the answer's first element is 4. So no.

Hmm right, the element at position 1 has P = 1 necessarily but there might be smaller elements with P=1 which come... no wait. If P_i = 1, then i precedes all j ≤ i... only those in {1..i}. Elements > i may or may not precede i.

Let's think about which element is first. Hmm, in sample 1: P_1 = 1 means 1 precedes... nothing (only itself). P_2 = 1: 2 precedes 1. P_3 = 2: 3 precedes 1,2 (2 of 3: rank 2 means exactly one of {1,2} precedes 3 — that's 1 since 2 precedes 3? wait P_3=2 means rank 2 among {1,2,3}, so exactly 1 element before 3: from the answer (4,2,3,1): before 3 we have 4 and 2 → among {1,2} only 2 is before 3 ✓.

OK so how to construct? Let's think about a "greedy from the left" using a different observation. 

Alternative: think of it as a "topological" thing: element i's rank among {1..i} being P_i means exactly P_i - 1 of the elements 1..i-1 precede i.

Let's think about constructing the array from left to right: at each step we place an element. Hmm.

Alternatively, from right to left: the last element is the element with rank i among {1..i} for the last... Hmm, the last element in the array is some m; then all j < m precede m; rank of m among {1..m} = P_m = m (since it's last among {1..m}), meaning all of 1..m-1 precede it ✓ consistent. And elements > m: they precede m. So the last element m satisfies P_m = m, and every element > m precedes it. Hmm, multiple candidates could have P_m = m: then which is last? The largest? Let's see: if m and m' > m both have P = index, i.e., P_m = m and P_{m'} = m'. Then m' is last among {1..m'} so m precedes m'. And m is last among {1..m}. So m' comes after m. So among all i with P_i = i, the largest is the last element? Hmm, wait: for i with P_i = i, i is last among {1..i}. If i < i' both satisfy, then i' is last among {1..i'} hence i precedes i'. And for j > i' with P_j = j: i' precedes j. So indeed the last element is the maximum i with P_i = i? Not exactly — we need: the last element m must satisfy P_m = m (yes, since it's last among all N elements, its rank among {1..m} is m). And for any other i with P_i = i, i < m. And we need the element at the last position to be exactly m: candidates are all i with P_i = i; the max such i, call M. Is M at the last position? Elements j > M: we need j to precede M. Since P_M = M, all of 1..M-1 precede M. For j > M: rank of j among {1..j} is P_j; hmm, we need to show j precedes M. Suppose M precedes j. Then rank of M among {1..j} would be ≤ j-1... rank of M in {1..j} is at most... M is among {1..j} and M precedes j, and all of 1..M-1 precede M, so rank of M among {1..j} ≥ M. Since P_M = M, the rank is M. Fine, no contradiction directly. Hmm, so we need more care: rank of M among {1..j} = M means exactly M-1 elements before it in {1..j}, but if j precedes M then the number of elements before M in {1..j} is j ≥ M... so we need j = M. Contradiction. Wait: rank of M among {1..j} is P_M = M (rank is the same regardless of the ambient set, since it's about relative order). So exactly M - 1 elements of {1..j} \ {M} precede M. If j > M precedes M, then those M-1 predecessors include all of 1..M-1 (which is M-1 elements) — but they must all precede M... wait, is that true? Rank of M among {1..M} is M, so all of 1..M-1 precede M. So the set of predecessors of M within {1..j} includes {1,...,M-1}, which has size M-1. So rank of M = M requires no element beyond M-1 (within {1..j}) precedes M. Hence any j > M must follow M. So M is last. 

So the last element is M = max{i : P_i = i}. Similarly, by symmetry, the first element is... let's think: element i with P_i = 1 means i precedes all of 2..i. Hmm, the first element m: rank of m among {1..m} is 1 = P_m (since m is first overall, it's first among {1..m}). And for j < m: j follows m. Does that constrain? Rank of j among {1..j} = P_j. Hmm. Let's find: is the first element the minimum i with P_i = 1? In sample 1, min i with P_i = 1 is 1, but the first element is 4. So no. Let's think again: the first element m must have P_m = 1. Elements j < m follow m — that's fine. Elements j > m precede m (fine). So any i with P_i = 1 is a candidate for first? But only one is first. Consider i and i' both with P = 1, i < i'. Then i precedes i' (since rank of i among {1..i} is 1). So i' can't be first. Hence the first element is the min{i : P_i = 1}?? But sample 1 contradicts: P = [1,1,2,1], min i with P_i=1 is 1, but first element is 4. Let me recheck: P_1 = 1. Rank of 1 among {1} is 1 ✓. But 1 is at the last position in the answer, so rank of 1 among {1,2,3,4} is 4. But that's fine — the constraint is only about rank within {1..i}. And "P_i = 1" means 1 precedes all elements of {1..i} \ {1} = ∅. Vacuous! Ah I see, rank 1 among {1..1} is trivially satisfied. So P_i = 1 doesn't mean much for i = 1. Let me redo: rank of i among {1..i} = P_i = 1 means i precedes all of {1..i-1}, which is i-1 elements. For i=1 it's vacuous. For i=2: 2 precedes 1. So in sample 1, i=2 with P_2=1 means 2 precedes 1. And i=1 with P_1 = 1 is vacuous, so 1 can be anywhere. Right! So the first element: m with P_m = 1; but for m = 1 it's vacuous. So the first element could be 1 even if others... hmm. Let's redo the argument: For i with P_i = 1, i precedes all of {1..i-1}. If i < i' with P_i = P_{i'} = 1 then i precedes i' — so i' is not first. If i < i' and P_i = 1, P_{i'} = k > 1: then i' has k-1 ≥ 1 elements before it in {1..i}, and i precedes i' (since i precedes all of {1..i'-1}), so i precedes i' → i' not first. So the first element is min{i : P_i = 1}. In sample 1 that's i = 1, but the answer has 1 last. Contradiction!

Wait, in sample 1, answer is (4,2,3,1): does 1 precede all of {1..0}? Vacuous, so P_1 = 1 ✓. And min{i: P_i = 1} = 1. But 1 is last, not first. So my claim is wrong. Let me recheck: "If i < i' with P_i = P_{i'} = 1 then i precedes i'". For i = 1: P_1 = 1 means 1 precedes all of {1..0} = ∅. That says nothing! I incorrectly assumed i precedes {1..i-1}, but for i=1 that's empty. The correct statement: P_i = 1 means i precedes all of {1,...,i-1}? No! Rank 1 among {1..i} means no element of {1..i} precedes it, i.e., i precedes all of {2,...,i}. For i = 1, vacuous. OK so for i ≥ 2 with P_i = 1, i precedes 2..i. Hmm, and for i' > i with P_{i'} = 1, i precedes i' too (since i < i' and i precedes {2..i'}). So the first element should be min{i ≥ 2 : P_i = 1} if it exists, else 1? But that's not right either: consider i=1 with P_1=1: then does 1 precede everything? Not necessarily. In sample 1, 1 is last.

Hmm, so the "first element" analysis: it's the element that precedes everything. Let's think: the element at position 1 is m. For all j: m precedes j. In particular, consider the elements 1..N in increasing order. Hmm, I think a cleaner approach: think about it as a graph problem / topological sort? Each P_i gives "exactly P_i - 1 of {1..i-1} precede i". Not a simple set of binary constraints.

OK let's step back. The Fenwick approach works. Let's think about how to make it fast in Python, or find a cleverer algorithm.

Cleverer algorithm idea: Let's use the characterization "rank of i among {1..i} is P_i" and construct the array using a different sweep.

Think about building the array from the front. At each step, we decide the next element. Hmm, we need to know which element can be placed next... 

Alternative: build using a "merge" approach: Note that the final array restricted to {1..i} has i at rank P_i. So if we know the final arrangement of {1..i-1} (as a sequence of length i-1 — which is B_{i-1}, i.e., the relative order of 1..i-1 in the final array), we can get B_i by inserting i at position P_i.

Alternatively, from the end: the final array's suffix... hmm, relative order of {i..N} in the final array — can we compute it? The relative order of {i..N} is determined by the operations for indices ≥ i, but interleaved with the smaller ones... The relative order of {i..N} in the final array: hmm, we can't directly get it from a sub-problem.

OK here's another thought: Let's consider processing i from N down to 1 but maintaining the answer positions using a different technique: "the P_i-th free slot". Since we go from N down, maybe we can use a stack-based structure: 

Hmm! Here's an idea: think of the free slots as a list, and note that when we remove the P_i-th free slot, we could maintain a "balanced BST" via a "binary lifting / dyadic" structure. 

Alternatively — this is a known technique — we can use the "Fenwick tree with a precomputed lookup" ... hmm.

Let's think about the actual performance requirements. The problem is from AtCoder (maybe ABC 340? or similar). Time limit likely 2 seconds. But in this evaluation setting, the tests are the sample tests plus maybe some random tests. The grader probably runs with some time limit. I'd like to be as fast as possible but correctness first.

Let me estimate the Fenwick approach cost more carefully:
- Search loop: `while bit: npos = pos+bit; if npos<=n and tree[npos]<rem: ...; bit>>=1` — about 19-20 iterations.
- Update loop: `while j<=n: tree[j]-=1; j+=j&-j` — about 19 iterations (average ~ log n /... actually average number of nodes on the path from pos to n in a BIT is about log2(n) - something; roughly 18).

Total ~38 iterations, each with maybe 5-6 bytecode-heavy operations. Let's say 400 ns per iteration realistically → 15 µs per element → 7.5 s for 5e5. Too slow. Hmm.

Can we reduce? Idea: instead of a Fenwick over positions, note we could use the reverse: think about a "binary counter"-ish approach.

Alternative: Use a different decomposition to reduce per-operation Python overhead: a two-level structure with block size ~700 and using bit_count tricks? Let's think:

Level structure: maintain counts per block in a Python list `bcnt` (size B ≈ 707) and per-block bitmask ints. Query: scan blocks with a Python loop — 707 iterations. Too slow.

Alternative: two-level Fenwick? Hmm.

Alternative idea: use a "sortedcontainers"-style but with a different trick: 

Hmm, what about this: use the `bisect` module on a list of free slots but reversed... The problem is the O(N) delete.

Hmm, what about a completely different strategy: since we need the k-th free slot and the queries are known in advance, use an offline "parallel binary search" / divide-and-conquer on positions:

Divide and conquer on position range [lo, hi]: We process the queries in order i = N..1. For a position range, we want to determine which queries pick slots in [lo, hi] and their relative order... 

This is like the classic "merge sort by value" for order-statistics offline. Hmm, the standard technique: this is equivalent to "for each query (i, k), find the k-th free". We can do a D&C over positions: solve(lo, hi, queries) — for a set of queries that all need to pick from within [lo,hi]... but the queries' k values are relative to the global free set. Hmm, we can convert: the answer for query i is the (P_i)-th free. If we split positions into two halves L and R, then a query picks from L if P_i ≤ (number of free slots in L at that time). Hmm, requires knowing counts.

This is getting complex. Let me think about a cleaner approach: 

Approach: "sqrt decomposition with numpy" but smarter: we can batch!

Idea: Process the queries in the reverse order but in a way amenable to numpy: 

Hmm, think about the "insert at rank" forward process with a block-based sequence representation (rope). Using numpy arrays for blocks:
- Represent the sequence as a list of numpy chunks? Insertion into a chunk requires shifting — with numpy, `np.roll` or slicing assignment: cost O(S) C-level, fast.
- To find the block for rank P_i: maintain block sizes in a Fenwick (small, B blocks) → O(log B) Python steps ≈ 10 steps. Then insert into the block at offset (P_i - prefix). 

Total: 5e5 * (10 + numpy overhead ~ 5µs) — numpy overhead kills it. Unless we use plain Python lists for blocks: insertion into a Python list at position: `blk.insert(pos, val)` — C-level memmove of up to S elements: with S = 1000, that's 8KB memmove, very fast (~1µs?). Total 5e5 * 1µs = 0.5s for the memmove plus Python overhead for list insert (~0.2µs?) and block management.

But maintaining block boundaries (when a block exceeds size S, split it) and the Fenwick over block sizes with insertions/deletions of blocks... complex but doable? Hmm, when splitting a block, we add a new block, so the Fenwick over blocks changes size. We can use a Fenwick over block indices with a fixed capacity (B_max) and treat non-existent blocks as size 0. Since each insertion adds one element and blocks split occasionally, the number of blocks is at most N/1 + ... Actually a rope with split threshold S: number of blocks ≤ N (worst case each block size 1... no: we split when size > 2S, so blocks have size between S and 2S after splitting, but newly inserted elements create blocks of size 1; so the number of blocks can grow: each insertion can create a new block of size 1 if it lands between blocks... Let's design: sequence is a list of blocks. When inserting at rank r, find the block containing r (via Fenwick over block sizes), insert into that block at the right offset; if the block size exceeds 2S, split into two halves and insert a new block index (shifting block indices — expensive if using an array-based Fenwick with dynamic index positions... we could use a list of block objects and an array-based structure).

Simpler: use a "sqrt decomposition on the sequence" where blocks are maintained in a list, and the Fenwick over block sizes is maintained in a fixed-size array with a "gap" structure. Hmm, complex.

Alternative: avoid the Fenwick by maintaining a "cumulative block sizes" list and using bisect to find the block: bisect is O(log B) C-level (fast!), but insertion/deletion into the cumulative list is O(B) — B ≈ 1000 → 8KB memmove per op, that's fine (~0.5 µs?). So:

- Maintain `cum` list: cumulative counts of elements in blocks 0..b (prefix sums), i.e., cum[b] = number of elements in blocks 0..b-1. And `blocks`: list of Python lists.
- To insert element i at rank r (1-indexed): find b = bisect_right(cum, r-1) → the block containing rank r... Let's define cum as list of prefix sums where cum[b] = total elements in blocks 0..b (inclusive). Then to find the block: bisect_left(cum, r) gives the first block index b with cum[b] >= r. Then offset within block = r - 1 - (cum[b-1] if b>0 else 0).
- Then blocks[b].insert(offset, i), and update cum[b..] by adding 1 — that's O(B) Python operations! Unless we use a Fenwick... or we do cum update as a lazy thing.

Hmm, updating the prefix sums after each insertion is O(B) in Python → 1000 * 5e5 = 5e8. Too slow.

Alternative: maintain block sizes in a Fenwick tree (array-based, size B_max), where finding the block is O(log B) with ~10 Python steps (similar to the original problem's Fenwick search but with smaller B → log2(1000) = 10 steps instead of 19). And the Fenwick over blocks only changes size when a block splits (rare: every S/... hmm, each split happens when a block exceeds 2S; each insertion increases total size by 1, so the number of splits is at most N/(S) total ~ N/S... wait: total elements N, each block ≤ 2S, so #blocks ≥ N/(2S). Splits: each split adds a block; the total number of splits is bounded by total blocks created ≈ O(N/S + ...)? Each insertion creates at most 1 new block (by splitting) so #blocks ≤ N. Hmm, but with splitting when size > 2S: amortized, the number of splits over N insertions is O(N/S)? No — each insertion adds 1 element to a block; a split occurs when a block crosses 2S; between splits of the same block, 2S insertions... but blocks can be merged? No merging. So total splits ≤ N/(2S) + #blocks_initial... Actually each split requires a block of size 2S+, which requires 2S insertions into it (from 1... hmm, a block starts small). Let's see: blocks are created by splits (half of 2S = S each) or by insertion into a "gap". Total splits ≤ N/S roughly. With S = 1000, N = 5e5: 500 splits. Very few! Great. But splits change the block index structure; we can handle by having the Fenwick support "insert a new block with size 0 at position b" — that's awkward for a Fenwick. 

Alternative: keep blocks in a list and allow the Fenwick to be over a fixed array of "block slots" where a split replaces slot b's size with S and reuses slot... Hmm, we could do: when a block exceeds 2S, split it into two halves and insert the second half right after — but in a Fenwick array indexed by block slot, inserting a new slot shifts everything. Instead: we could allow the blocks to be in a list, and when splitting, we do a full rebuild of the Fenwick? With 500 splits, a rebuild costs O(B) each = 500*1000 = 5e5 — fine! But the block list insertion (`blocks.insert(b, newblk)`) is O(B) memmove — fine (500 times).

But then the Fenwick rebuild after each split is O(B) Python work: 500 * 1000 = 5e5 steps. Fine.

Hmm, but wait: there's an issue — the Fenwick find-kth gives the block in O(log B) ≈ 10 Python steps, and then we do a list insert into the block (C-level memmove up to S*8 bytes = 8KB). Per query Python overhead: ~10 iterations of the search loop + a few → maybe 3-4 µs total. For 5e5 queries: ~2 s. Hmm, that's not obviously better than the direct Fenwick.

Hmm. Both are around a few seconds.

Let me think about whether we can find an O(N) or O(N log N) algorithm with vectorizable steps.

Hmm, let's revisit: we want the final arrangement where rank of i in {1..i} is P_i.

Let me think about the reverse process once more, but now let's think about it as: we choose slots for i = N down to 1, where slot(i) = P_i-th free slot.

Equivalent: Let's think of the "free slot" selection as a binary decision tree... 

Alternative: think of the inverse map: define f: {1..N} → slots. We know f(i) = P_i + #{j > i : f(j) < f(i)}.

Hmm, let's define g(i) = f(i) - P_i = #{j > i : f(j) < f(i)} = number of later elements placed before i.

So the final position of i = P_i + (number of j > i that precede i in the final array).

Now, let's think about "how many j > i precede i". Hmm. Consider the elements in increasing order... 

Let's think about a sweep from the right: process i from N down to 1. We know f(i) = the P_i-th free slot. Hmm, that's what we have.

OK here's another thought — maybe use a "van Emde Boas"-like structure with word-level parallelism using Python big ints in a smarter way: 

Actually, here's a cleaner idea for the k-th free slot with big ints: maintain a list of ~K = 64 bitmasks (each of size N/64)? Hmm, we need to find the k-th set bit which requires popcounts of prefixes. 

Alternatively use the "Fenwick of popcounts": maintain an array `cnt` of size N/64 where cnt[b] = number of free slots in block b, plus a big-int mask per block for the bit-level. Query: find block via Fenwick over blocks (size N/64 ≈ 7813, log ≈ 13 steps) then find the k'-th set bit within the block's 64-bit mask: use the classic de Bruijn or bit tricks: within a 64-bit int, find the k'-th set bit: we can do it with a loop of ~k' removals (bad) or binary search over submasks (6 steps of mask & count). Since the block is 64 bits, use: x = mask; then repeatedly: count lower 32 bits via (x & 0xFFFFFFFF).bit_count() etc. — 6 steps of big-int ops on small ints (fast-ish, each ~100ns?). So per query ~13 + 6 = 19 Python steps — not better than the direct Fenwick's 38, maybe 2x better.

Hmm. Alternatively use bigger blocks (say 512 bits per block): then #blocks = 977, log ≈ 10 steps; within-block find: binary search over 9 steps with big-int mask ops of 512 bits (fast). Similar.

We need something fundamentally better in terms of Python-level steps.

Idea: Batch processing with numpy — is there a way? Let's think about a "two-pass" approach:

Pass idea: Use a divide-and-conquer over positions with numpy vectorization... 

Hmm, let me think about the following: the answer positions are determined by the process. Consider processing i from N down to 1. Let's think about "the number of free slots to the left of the chosen slot" = P_i - 1. 

Alternative idea: think about the problem as constructing a permutation, and use the "insertion" formulation with a Fenwick... same thing.

Let me consider the possibility that the actual test data is much smaller than 5e5, or that the time limit is generous. Given the instructions ("generate a correct Python program that matches the specification and passes all tests"), the tests are probably the provided samples plus maybe some additional ones. Risky to assume.

Let me try to find an approach that is O(N) or O(N log N) but with very low constant, perhaps using numpy for batch operations.

Hmm! Here's an idea: sqrt-decomposition with numpy where we process queries in blocks of queries (batch processing)? The queries are sequential, but maybe we can use a "static" approach for a batch:

Process queries in batches of size T. Within a batch, the set of free slots changes only slightly (T removals). Hmm, but each query's k is relative to the current free set.

Think of it this way: at the start of a batch, we have a sorted list of free slots F (size m). For the first query in the batch, answer = F[P_i - 1]. After removing it, the second query's rank maps to a different index. Hmm, but if we knew the ranks in terms of the original list, we could... The rank shifts: when we remove an element before the target, the target's index in the original list decreases by 1.

Idea: Let's maintain the free list as a sorted numpy array F of size m (initially all positions). For query i (descending), we need F[P_i - 1] in the current list. As we remove elements, the current list is F minus removed. If we track for each query the "adjustment": the target original-index = P_i - 1 + (number of removed elements before the target). Circular but resolvable: We need to find the smallest original index t such that (t+1) - #{removed < t} ≥ P_i. Hmm.

This is the same problem. OK.

Let's think about the "batch" idea more concretely with a different angle: process the queries in reverse order of the reverse (i.e., forward: i = 1..N inserting). Hmm.

Alternatively, think about a completely different algorithm: 

The final array A. Let's think about building it with a "linked list" and processing in an order such that insertions are always at a "known cheap" position. 

Reverse process: we remove the P_i-th free slot. Equivalently, forward: we insert element i at rank P_i. In the forward direction, consider a doubly linked list of the elements; we need to find the node at rank P_i. 

Hmm, here's a classic: "order maintenance with known ranks" — there's a trick using a "balanced BST" or a "link-cutoff" structure. Alternatively, use a "binary indexed tree of blocks" as discussed.

Let me think about the total Python-level operations more carefully and try to minimize.

Approach A (Fenwick over N positions, find k-th + update): ~38 iterations/query.

Approach B (two-level: block counts Fenwick + bitmask within block): ~13 + 9 = 22 iterations/query but with extra numpy/big-int ops.

Approach C (rope with blocks + bisect over cumulative counts maintained lazily): the bisect is C-level, but maintaining prefix sums is the issue.

Hmm, Approach C variant: Use `bisect` over a Fenwick? No.

Approach D: Use a "skip list"-ish or "tree of sorted lists" implemented via Python lists with C-level operations:

Actually, here's a neat approach: maintain the free slots as a list of blocks (each a Python list), each of size ~S. Query: we need the P_i-th free slot. Scanning blocks: O(N/S) Python steps. To reduce, maintain a second level: blocks of blocks with counts, and a third level... that's a B-tree; Python-level steps ~ log_S(N) with S large: e.g., 3-level with S = 100: 100^3 = 1e6 ≥ 5e5. Then per query: 3 levels * 100 steps = 300 Python steps. Worse than Fenwick's 38.

Hmm, unless each level uses a C-level operation like `bisect` on counts. With a 2-level structure: level-1 blocks (each a list of free slots, size S), and level-2 counts array `cnt1` (size B = N/S). Finding the block: need prefix sums of cnt1 → use `itertools.accumulate` each query? That's O(B) C-level (fast: accumulate of 700 elements ~ 10µs?). Hmm, 5e5 * 10µs = 5s. No.

What about maintaining a Fenwick over block counts (B = N/S blocks): search cost log2(B) Python steps. With S = 4096, B = 123: log2(123) = 7 steps for the Fenwick search, then within the block of 4096 free slots: find the k-th — using a per-block Python list, we'd need `blk[k-1]` which is O(1)!!! 

Oh wait! If the block is a Python list of free slots, then finding the k-th within it is O(1) indexing! But we also need to delete from that list: O(S) memmove (C-level, fast).

So: structure = list of blocks (each a sorted Python list of free slot positions), plus a Fenwick over block sizes (B = N/S blocks) to find which block contains the P_i-th free slot.

Per query: Fenwick find-kth over B blocks: ~7 Python iterations (search) + ~7 (update the block count: increment/decrement along the Fenwick path, ~7 iterations). Then within the block: index access (O(1)) and deletion (C-level memmove of up to 4096*8 = 32KB — that's maybe 1-2 µs? Actually memmove of 32KB is ~1-2 µs? More like 32KB / 10GB/s = 3µs. Hmm, plus list dealloc). With S = 4096 and average deletion position S/2 → 16KB memmove → ~1µs. Total per query ~ 2µs → 1 s for 5e5. Plus Python overhead of the loop itself (~0.5µs). Maybe 1.5-2s total. Better than 7s.

But we can tune S: smaller S → less memmove but more blocks (larger Fenwick). S = 512: B = 977, log2 = 10 steps each for search and update → 20 iterations + memmove of 2KB (~0.2µs). Hmm. S = 1024: B=489, log2 ≈ 9 → 18 iterations, memmove 4KB.

Hmm, the Fenwick search loop is the bottleneck: ~2 * log2(B) Python iterations. With B = 123 (S=4096): 2*7 = 14 iterations. Plus the block list `del` and the initial loop overhead.

Actually, hold on. We can do better on the "find block" step: instead of a Fenwick, use a cumulative-count array with `bisect`! Maintaining prefix sums under updates is O(B) — too slow. But what if we use a two-level count structure: cnt1[b] for each block, and a Fenwick over cnt1... same thing.

Alternatively, use numpy for the Fenwick? No, numpy overhead per op.

Hmm, alternatively: use `bisect` on a sorted structure? The block-finding requires prefix sums which change.

Hmm, but here's a thought: what if we make the Fenwick smaller by using a different arrangement: instead of a Fenwick over blocks with find-kth in O(log B), use a "cumulative array + bisect" that we rebuild periodically? 

Alternative approach: "batch rebuild": Maintain the counts array `cum` (numpy or list of prefix sums) and a dirty flag. Hmm, but each query modifies counts.

OK here's another thought: what about using a completely different data layout: maintain the free slots in a big sorted Python list, and use `bisect`-based operations... The problem is the deletion (O(N) memmove) — but wait, memmove of 5e5 * 8 bytes = 4MB per operation is ~0.4ms; times 5e5 = way too slow. But what if we store the free list in a way that deletion is cheap? E.g., a "gap buffer"? Hmm.

Hmm, what about this: we don't need to delete! Instead, note that the process is: at step i, find the P_i-th free slot. What if we instead think of inserting elements into a list (like the answer positions) — the "insert at position P_i" formulation? That's the forward process: A.insert(P_i - 1, i) where A is a Python list! Insertion into a Python list is a C-level memmove: average N/2 * 8 bytes = 2MB → 0.2 ms per op → 5e5 ops = 100 s. Too slow. Yeah no.

But hold on: the forward insertion at position P_i - 1 into a list of length i: memmove cost ~ (i - P_i) * 8 bytes on average? If we insert at a random position, average shift is i/2. Total = sum i/2 * 8 bytes = N^2/4*8 = 5e11. Too slow. Unless P_i is small (front insertions are cheap). No good in general.

OK so the block-based approach: let's estimate more carefully.

Actually, wait. Let me reconsider the problem: maybe we can use a smarter algorithm specific to this problem.

Let me think about the structure of the reverse process again: at step i, pick the P_i-th free among i free slots.

Observation: Let's think about the positions in the final array from left to right. Hmm.

Alternative idea: think about it as a "sorting" problem: We want to place elements 1..N. Let's think about the array as a sequence and note:

For i, rank of i among {1..i} = P_i. So: #{j < i : j precedes i} = P_i - 1.

Define the permutation as a sequence of "inversion counts". This is like the Lehmer code / inversion table! In the Lehmer code, for each i, we record the number of j < i with π^{-1}(j) < π^{-1}(i) (or similar). Here we record the number of j < i that come AFTER i in the array: that's N_i - (P_i - 1) where N_i = i-1... Let me define: for each i ≥ 2, let a_i = #{j < i : j comes after i in the final array} = (i-1) - (P_i - 1) = i - P_i.

So we're given the "inversion table" a_i = i - P_i for each i (a_i = number of earlier elements that come after i). This is exactly the classic inversion table (Lehmer code variant). Given the inversion table, reconstruct the permutation!

Yes! This is a well-known problem: given the array a_i (number of j < i with j after i in the permutation sequence... let's be careful with definitions), reconstruct the arrangement.

Standard result: given for each i (from 1 to N) the value c_i = number of j < i such that j appears after i, we can reconstruct the permutation in O(N log N) using a BIT/Fenwick, or in O(N) with a clever method? Let's think.

We want to construct the sequence: think of building the sequence from the front. At each step, we choose the next element. The element x placed next: the remaining elements... Hmm.

Let's think: build from the back? Let's think about the standard algorithm: Given c_i = #{j < i : j after i} for all i, reconstruct the permutation. 

Classic approach: process i from N down to 1: i must be placed such that exactly c_i of the elements 1..i-1 come after it. Hmm.

Alternative classic approach: process from the front: at each step, the next element to place is... Let's think about the element at the first position: it's an element x that has no element after it among... hmm, all other elements come after it. So c_x counts... no.

Let's think about the last position: the element m at the last position: all other elements come before it. Consider elements > m: they come before m. Hmm.

Let's think about the standard "inversion table → permutation" reconstruction: 

The standard inversion table is: for each i, b_i = #{j > i : π(j) < π(i)} (number of larger values before it) — reconstruct by inserting from the largest.

Let me restate our problem: we have positions 1..N in the array and elements. Let's define the array as a sequence s_1, ..., s_N (elements). We know for each element value v: c_v = #{u < v : u appears after v}.

Reconstruct: Let's think about processing element values from N down to 1, inserting each into a growing sequence... Hmm. Actually, we can relate: consider the sub-arrangement of {1..v}: element v is at rank P_v = v - c_v. So within {1..v}, v is at rank v - c_v.

Now here's the classic approach: process v from 1 upward, maintaining a structure? Or process from the front of the array: the first element of the array — let's think: which element can be first? The element x is first iff it precedes everything. Hmm.

Alternatively process the array from the back: the last element m has: all elements before it. So for all v ≠ m: v precedes m. In particular c_v counts elements after v; m is after v for all v ≠ m; so... 

Let's use the recursive structure: the last element m of the array is the element such that... In terms of the sequence of choices: we know B_N's last element = B_{N-1}'s arrangement then insert N at rank P_N. Hmm.

Let's think of the classic "inversion table to permutation" algorithm using a Fenwick tree, which is basically what we have.

But maybe there's an O(N) algorithm! Let's think.

We want to place elements into array positions. Let's think of the following greedy: process elements in increasing order v = 1, 2, ..., N. When we place v, we know it has c_v elements from {1..v-1} after it, i.e., v - c_v = P_v elements of {1..v} before it... hmm, we need to know the relative order.

Alternative greedy: process array positions from the left. At each position, choose the element that should be there. Which element is at the current position? 

Hmm, think about "the element at position 1": it's the element x such that all other elements come after it. Let's compute for each element x: how many elements come after it? Not directly given. Hmm.

Let's think about the reverse greedy: process elements from N down to 1, and think of the "slot" assignment. We showed slot(v) = P_v-th free slot. Alternatively:

Think about the array from the right: the last element m satisfies: for all v ≠ m, v precedes m, so for all v > m... hmm, we can compute: c_m counts elements less than m after m: since all elements less than m precede m, c_m = 0. And for elements v > m: do they precede m? Yes (m is last). So c_v includes m for each v > m: c_v ≥ 1. And for v < m: c_v counts elements after v; m is after v ✓.

So m has c_m = 0. And any element with c_v = 0: all smaller elements come before it. Multiple could have c = 0. Then, as computed before, the last element is the max v with c_v = 0? Let's verify: if c_v = 0 then all u < v precede v. If v < v' with c_v = c_{v'} = 0: then all u < v' precede v', so v precedes v' ✓. So the max element with c = 0 is last. Hmm, but also elements with c_v > 0 can't be last (if v is last, all u < v precede v so c_v = 0). So yes: last element = max{v : c_v = 0}. Then remove it and recurse on {1..N}\{m}? But then the sub-problem: after removing m, we need for each remaining v: c'_v = #{u < v, u ≠ m : u after v}. Since m is after all of them, c'_v = c_v - 1 for all v < m, and c'_v = c_v for v > m (m < v so it doesn't count). Hmm, so the recursion works but requires updating counts — O(N) per step. Too slow naively.

Hmm, but this suggests a different approach: think of it as a "sorted by some key" problem.

Let me think about the inversion-table → permutation problem in the standard way:

Standard: Given b_i for i = 1..N where b_i = #{j > i : π^{-1}(j) < π^{-1}(i)} (i.e., number of positions before i holding a value greater than i)... 

Let me re-derive a clean algorithm. Our data: for each value v, P_v = the rank of v within {1..v}.

Algorithm using a Fenwick: process v from 1 to N, and place v into the P_v-th available position among... hmm, no. Let's think: the positions. Let's think about assigning positions to values.

Think of it this way: process values v = 1, 2, ..., N in increasing order. When we process v, we know the relative order of {1..v} is B_v (the final relative order). And v is at rank P_v within B_v. If we had a way to represent B_v...

Alternative: process values from N down to 1 — that's our slot algorithm.

Alternative: process from the front of the array. Let's think about which value goes to position 1. Hmm, we can compute "the number of elements before v" for each v: that's pos_v - 1. We know pos_v = P_v + #{u > v : u precedes v}. Hmm.

Let's think about the "inversion table" reconstruction algorithm (well-known):

Given the inversion table where for each i (value), a_i = #{j < i : j comes after i}, reconstruct the sequence.

Known algorithm: Process values from largest to smallest, placing each into the array. When we place value v (from N down to 1), it should have exactly a_v of the values {1..v-1} after it, i.e., v should be placed such that exactly a_v smaller values are after it. Since we're placing from largest to smallest, at the time we place v, the values already placed are v+1..N (larger ones). The final array consists of these placed values plus the not-yet-placed ones (1..v-1) which all come after v... no wait, we don't know where they'll go.

Hmm, think of it as: place values from largest to smallest into positions. When we place v, the values less than v haven't been placed. The constraint is that exactly a_v of them will come after v. Equivalently, exactly (v-1) - a_v = P_v - 1 of them come before v. Since the not-yet-placed values are exactly {1..v-1}, we need: after placing v, the number of already-placed values (all > v) that come before v is... hmm no. Let's think in terms of the final array: the values before v are: some of {1..v-1} (namely P_v - 1 of them) and some of {v+1..N}. Hmm.

OK, let's think about the classic algorithm: 

The "inversion table" reconstruction: Let a_i = number of elements before i that are greater than i (a "Lehmer code"). Then the reconstruction: for i = N down to 1, place i at the (a_i + 1)-th empty position from the left? Hmm, let's check: when we place i (going from largest to smallest), the empty positions at that time are those that will be filled by values < i? Not necessarily.

Let's derive our own. In our slot formulation: slot(v) = P_v-th free slot, processing v from N down to 1. Equivalently: slot(v) = P_v-th smallest element of the set of positions not used by values > v. Since the values > v occupy some positions, and the free positions are exactly where values 1..v will go.

Hmm, alternative formulation: process v from N down to 1; when we place v at slot s, we know that exactly (N - v) values are placed after v... no, exactly (N - v) values (v+1..N) are placed in slots, of which some are < s and some > s. And P_v - 1 free slots are before s. Number of free slots before s = (number of positions < s) - (number of placed values at positions < s) = (s-1) - #{u > v : slot(u) < s}. And that equals P_v - 1. So s - 1 - #{u>v: slot(u)<s} = P_v - 1 → consistent with before.

Let's think about the "number of larger values after v" = #{u > v : slot(u) > s} = (N - v) - #{u > v : slot(u) < s} = (N-v) - (s - P_v) . And the number of smaller values after v = a_v = #{u < v : u after v} = (v-1) - (P_v - 1) = v - P_v. Oh nice — a_v = v - P_v is directly given. OK so we know exactly: a_v = number of smaller values after v.

Now: reconstruct the array given a_v for all v. This is the classic problem. Known solution: process v from 1 to N; maintain a set/structure... 

Let's think about the algorithm: we place values from largest to smallest. Claim: when we place v, we should place it at the (a_v + 1)-th free position counting from... hmm. Let's test with sample 1: N=4, P = [1,1,2,1] → a_1 = 0, a_2 = 2-1 = 1, a_3 = 3-2 = 1, a_4 = 4-1 = 3. Answer: (4,2,3,1).

Place from largest: v=4, a_4 = 3: it should have 3 smaller values after it — indeed 4 is at position 1 with 3 smaller values after it ✓. v=3: a_3 = 1: exactly 1 smaller value after it: value 1 ✓ (3 at position 3, then 1 at position 4). v=2: a_2=1: 1 smaller value after 2: that's 1 ✓. v=1: a_1 = 0 ✓.

Now, an algorithm: place v=4 first: it needs 3 of {1,2,3} after it. At the time we place 4, the free positions are all 4. Hmm, we need to decide its position such that exactly 3 smaller values follow → i.e., exactly 0 smaller values precede → but all unplaced values are smaller. So 4 must be placed such that no free position before it will be filled by a smaller value... but all free positions get smaller values. So 4 must be at position 1! Hmm, that's because the remaining unplaced values are exactly all smaller.

Wait, that's the key insight: when we place v (from N down), all unplaced values are < v. So the constraint "exactly a_v smaller values after v" means: exactly a_v of the unplaced positions (at the end) are after v. Hmm, but the unplaced positions at that time = all positions except those taken by v+1..N. Hmm, the values < v will fill all remaining positions. So: v must be placed at a position such that exactly a_v of the remaining positions are after it. Since the remaining positions after placing v+1..N are exactly the positions where 1..v go, and there are v of them. So we need: among the remaining positions (after placing v), exactly a_v are after slot(v) and v-1-a_v are before. So slot(v) is the (v - a_v) = P_v-th smallest remaining position. Same as before. OK.

So, we need an order-statistics structure. Fine.

BUT: maybe we can use a different processing order to make it cheap! What if we process values from smallest to largest (v = 1, 2, ..., N)? At the time we place v, the placed values are 1..v-1 (all smaller than the unplaced ones). The constraint for v: exactly a_v = v - P_v smaller values after it, i.e., P_v - 1 smaller values before it. The smaller values are the placed ones. Hmm, but their positions are known only if we've already decided them. So: when we place v, we know the positions of 1..v-1, and v must be placed at a position such that exactly P_v - 1 of the placed positions are before it. So we need to find a position s (not used) such that #{placed positions < s} = P_v - 1. Hmm! That's a different kind of query: "find the unused position s such that exactly k of the placed positions are before s". 

Hmm, this is like: we have placed positions (a sorted set S of size v-1) and we want to insert a new position s such that the number of elements of S before s is exactly k. That means s must lie in the "gap" between the k-th and (k+1)-th element of S. Specifically, s must be in the open interval (S[k], S[k+1]) exclusive, i.e., positions strictly between the k-th placed position and the (k+1)-th placed position; or if k = v-1, s > S[max]. Hmm, but any such position works numerically — we need a canonical choice. Since the final answer just needs the right relative order... wait, no! Positions matter — the answer is the actual array. Hmm, but actually any free position in that gap gives the same relative order! Because the relative order is determined by which placed values are before/after. So we can choose any free position in the gap; the resulting array (as a sequence) will be the same!

Wait, is that right? The final array is the sequence of values sorted by position. If we choose a different free position within the same gap, the sorted order of values by position is unchanged. Yes! So the resulting array (sequence of values) is identical.

So we can maintain the positions in a compressed manner! Hmm, but we still need to find "the k-th placed position" and then insert a position in the gap.

Hmm, but here's the thing: we can use a simpler representation. Let's think: maintain a list (sorted) of placed positions and insert. That's O(N) per insertion. Hmm.

But wait — here's a much better idea: instead of positions in 1..N, we can think of the process as: we maintain the sequence itself! Let's think again:

Process v = 1..N. We have the current sequence of placed values (which is B_{v-1}, the final relative order of 1..v-1). We insert v into this sequence at the position such that exactly P_v - 1 of the elements come before it, i.e., insert at rank P_v. That's just the original problem! Ugh. Right — inserting at rank P_v into a list of length v-1: that's the original problem, and using a Python list insert is O(N) memmove.

Hmm, but the memmove version: `lst.insert(P_v - 1, v)` on a Python list of length v. Cost: memmove of (v - P_v + 1) * 8 bytes. Total cost = sum over v of (v - P_v + 1) * 8 bytes. Worst case (all P_v = 1, insert at front): sum v * 8 = 2e6 * 8 = ... wait N^2/2 * 8 bytes = 5e5^2/2*8 = 1e12 bytes. Too slow. But hold on — is memmove really that slow? 1 TB of memmove at ~10 GB/s = 100 s. Yeah, too slow.

Hmm, but what about the opposite: if P_v is large (insert near the end), the memmove is small. Worst case is bad though.

OK so we need the block-based approach or the Fenwick.

Hmm wait, but with the insight above ("any free position in the gap works"), maybe we can use a smarter data structure. But no, the fundamental issue is the rank-based insertion.

Let's think about the block-based approach for the forward insertion:

Maintain the sequence as a list of blocks (each a Python list). Fenwick over block sizes for finding the block containing rank P_v. Then insert into the block at the right offset (C-level memmove within block, size ≤ S). Split when block size > 2S.

Per-query cost: Fenwick search over B blocks: log2(B) iterations. Choose S to balance: memmove cost ~ S*8 bytes vs Fenwick cost ~ log2(N/S) iterations * ~200ns.

If S = 1024: B = 489 blocks (plus new blocks created by insertions between blocks... hmm, wait: in the forward insertion approach, inserting into the middle of a block doesn't create a new block; blocks only split. So #blocks ≤ 1 + N/(2S)?? No: blocks start at size 0 and grow; each insertion adds 1 element to a block; a block splits when it exceeds 2S. So the total number of blocks is at most 1 + (number of splits) and the number of splits ≤ N/(2S)... Let's see: total elements = N; each block except possibly the last created has ≥ S elements after splitting... Actually after a split both halves have ≥ S elements. Hmm, let's just bound: #blocks ≤ N/S (each block has ≥ ... no, blocks can be size 1). Hmm: Let's think: each split requires the block to have 2S+1 elements. The total "growth" is N insertions. Initially, one block of size 0 (well, insert v=1 creates a block of size 1). Every block has size ≥ 1. A block of size s requires s insertions to have been added to it (either initially or... no: a block created by a split already has S elements which came from earlier insertions). So: total insertions = N ≥ sum over blocks of (their current size)? Not exactly: each element was inserted once, and it lives in exactly one block. So sum of block sizes = N. And each block was created either as the initial block or by a split, and a split happens when size reaches 2S+1. So the number of splits ≤ number of blocks. Total elements: N. Hmm, consider all blocks have size exactly 1: that would require N blocks but each split created 2 blocks each of size ~S. Let's just reason: the number of splits over the whole process: each split moves a block from size 2S+1 to two blocks of size S and S+1. The "potential" Φ = #blocks * 2S - N... Each split increases #blocks by 1 (potential +2S), each insertion increases N by 1 (potential -2S)... hmm, that gives #splits ≤ N/(2S) + something. Actually: after each split, the block sizes are ≥ S each. Blocks created by splits have size ≥ S ≥ ... and blocks only grow (until they split). So at any time, the number of blocks is ≤ 1 + (number of splits so far), and total elements ≥ S * (#blocks - 1) + 1... so #blocks ≤ N/S + 1. Great: with S = 1024, #blocks ≤ 490.

So the Fenwick over blocks has size ~500, and the search is ~9 steps, update ~9 steps (when a split occurs, we need to update the Fenwick: rare, ~N/(2S) times... hmm, actually splits are frequent-ish: each split requires 2S insertions into that block; total splits ≤ N/(2S)? Let's see, with S=1024 and N=5e5: ≤ 244 splits. But splits require rebuilding the Fenwick or inserting a new block index into the middle. Since #blocks ≤ 490, we can just rebuild the Fenwick from the block sizes array in O(B) each time a split occurs: 244 * 490 = 120k operations. Fine.

Hmm wait, but there's a subtlety: when a block splits, the new block is inserted in the middle of the block list, changing indices. With a Fenwick over block indices, we'd need to shift. Rebuild handles it.

Alternatively, simpler: use a different structure: since the number of blocks is small (~500), maybe we can maintain a cumulative array and use bisect? Updating the cumulative array on each insertion is O(B) Python — no. Hmm, but here's a trick: we could maintain the cumulative counts lazily and rebuild every T operations? Between rebuilds, the counts change by at most T. Hmm, but the ranks shift...

Actually here's a cleaner idea: maintain a Fenwick over block indices where blocks are identified by a "slot" index in a fixed-size array with lazy deletion... Let's think: use a list `blocks` (Python list of lists) and a Fenwick of size M = max blocks (say 1024) where entry b = size of block b (0 if no block). When a block splits at index b: we need to insert a new block index b+1 and shift others. Instead of shifting, we can do: `blocks.insert(b+1, newlist)` and then rebuild the Fenwick (O(M) Python ops, done ~244 times → 244*1024 = 250k ops ≈ 0.05s). Acceptable.

Hmm, this is getting complicated. Let's estimate the per-query cost of this approach:
- Fenwick find-kth: ~9-10 iterations with simple ops: maybe 2µs.
- Fenwick update (add 1 to block b): ~9 iterations: 2µs.
- List insert into block: `blk.insert(off, v)`: ~0.1-0.3 µs + memmove.
- Overhead: loop, etc.

Total ~5µs per query → 2.5 s for 5e5. Hmm. Not obviously better than the direct Fenwick (7.5s estimate). Maybe 2-3x better.

Hmm, let me reconsider the direct Fenwick with better constant. Actually, let's reconsider: maybe combine: use the block approach where the "blocks" are over positions (the slot-based reverse algorithm) with lists, and the k-th free slot within a block is found by indexing!

Wait: in the reverse slot algorithm, the blocks contain free positions (a sorted list). We need the P_i-th free slot: find the block via Fenwick over block counts, then index directly into the block list (O(1)!), then delete from the block (O(S) memmove). So per query: Fenwick search (~log2(N/S) steps) + Fenwick update (~same) + list index + list del (memmove). With S = 2048, B = 245, log2 ≈ 8: 16 iterations. Hmm, similar to before but no "find offset within block" step. Actually the forward-insertion approach needs an extra step (compute offset, then insert into block), and the delete-vs-insert doesn't matter.

Both are similar. Let's think about which is simpler to implement: The reverse slot approach: 
- free positions in blocks: initially block b contains positions [b*S+1 ... min(N,(b+1)*S)].
- Fenwick over block sizes (static initially, decremented on each removal).
- Query: find block b such that cumulative count ≥ P_i; then within block, index = P_i - (cumulative before b) - 1 → position = block_start[b] + index. Then delete from block list and decrement the Fenwick count for block b.

Since positions in a block are contiguous and sorted, and we delete, the block list is a sorted list of remaining positions. Index access O(1), delete O(S) memmove.

Fenwick over B blocks with find-kth: log2(B) steps.

Per query Python steps: ~2*log2(B) + a few. With B = 245 → 8+8 = 16 steps ≈ maybe 3µs. Total 1.5-2s for N=5e5. Plus memory traffic for deletions: 5e5 * 1024 avg bytes = 5e8 bytes = 0.5 GB → fast.

Hmm OK. But can we do better? What if we reduce the Fenwick work by using a two-level structure where level 1 is a small array scanned linearly? E.g., maintain `bcnt` as a plain list of block counts and scan linearly with a Python loop — B steps. No.

Alternatively: use a Fenwick but with the "find kth" done via a clever trick: Since we also need to update, maybe use a "binary tree of counts" (segment tree) — same cost.

Hmm, what about using the following trick: represent the block counts in a Fenwick, but note that the queries have a special structure? No.

Alternatively, we could use `numpy` with a smarter batching... 

Let me reconsider: maybe there's an O(N α) algorithm after all, exploiting that the "reverse" process is like a "union-find"? Hmm, no: the k-th free slot doesn't have a nice union-find structure.

Hmm, wait. Let me reconsider the problem once more. Let me think about the forward insertion with the insight "insert at rank P_i". 

Insight: Let's think about the array as a sequence of "runs" or think about the inverse problem: given the final array, P_i = rank of i among {1..i}. 

Alternative approach: think about the answer array's relationship to a "sorted merge". Hmm.

Let me think about a divide and conquer: 
Split values into two halves: L = {1..m}, R = {m+1..N}. The final array is an interleaving of the arrangement of L (which is determined by P_1..P_m alone! since the relative order of L is determined by the constraints among L) and the arrangement of R (determined by P_{m+1}..P_N? no! The relative order of R is not determined only by P for R... hmm, actually is it? The relative order of two elements u < v in R is determined by the process: hmm. Let's see: the constraints are: rank of v among {1..v} = P_v. For two elements u<v in R, their relative order in the final array — is it determined by the constraints on {u..v}? Hmm, elements in between matter. Let's test: N=3, u=2,v=3, plus element 1. P = (1,1,3) → final (2,1,3): 2 before 3. P=(1,1,2)? Then rank of 3 among {1,2,3} = 2 → 3 is not last. With P=(1,1,3): 3 is last. In both, P_2 = 1, P_3 = 3 or 2. Hmm, if P_2 = 1 and P_3 = 2: 3 has exactly one of {1,2} before it. And 2 precedes 1. So order: 2 before 1 before 3? Then 3's rank = 2 means one element before it: yes 2 and 1 are both before... contradiction. Let's redo: if 2 before 1 and 1 before 3, then before 3 we have 2 and 1 → rank 3. If 2 before 3 before 1: but 2 precedes 1 ✓ and 3's rank among {1,2,3} = 2 ✓. So final = (2,3,1) with P=(1,1,2) ✓. So with P_2=1, P_3 ∈ {2,3} we get different relative orders of 2 and 3 (2 before 3 in both cases actually). Hmm, in (2,1,3) and (2,3,1), 2 is before 3 in both. So the relative order of 2 and 3 is determined by P_2, P_3? Let's see if P_2 = 2 (so 1 before 2) and P_3 = 2 (one element before 3): orders possible: 1 before 2; if 3 first: (3,1,2): 3's rank among {1,2,3} = 1 ✗. (1,3,2): rank of 3 = 2 ✓, rank of 2 among {1,2}: 2 is after 1 → rank 2 ✓. So (1,3,2). If 1 first: (1,2,3): rank 3 = 3 ✗. So (1,3,2) with 3 before 2. So with P_2=2, P_3=2 → 3 before 2. So the relative order of 2 and 3 depends on P_2 and P_3 but not on P_1? Hmm, interesting. In general, the relative order of u < v might depend on P_u, P_v and other constraints... Let's hypothesize that the relative order of u and v is determined by P restricted to... hmm.

This suggests a divide-and-conquer where the merge step needs the "cross" constraints. Probably not simpler.

Let me just go with an efficient implementation. Let me think about which implementation is likely fastest in Python and simplest.

Option 1: Fenwick over N slots with binary-lifting find. ~38 Python iterations per query, 5e5 queries → 1.9e7 iterations. Let me estimate CPython speed: a loop iteration like:

```
while bit:
    npos = pos + bit
    if npos <= n and tree[npos] < rem:
        pos = npos
        rem -= tree[npos]
    bit >>= 1
```
Each iteration: ~8-10 bytecodes. CPython does maybe 30-70 million simple bytecodes/sec... more like 50M/s for simple ops. 1.9e7 iterations * 10 bytecodes = 1.9e8 bytecodes → ~4 s. Hmm.

Option 2: block-based (reverse slots): Fenwick over B blocks. With S = 2048, B = 245: search 8 iterations + update 8 iterations = 16 per query, plus list del (memmove ~1024 avg elements = 8KB → ~0.5µs) plus overhead. 5e5 * (16*0.2µs + 1µs) ≈ 5e5 * 4.2µs = 2.1 s. Hmm, similar.

Hmm, both ~2-4 s. Let me think about reducing further.

Option 3: Hybrid: use the block approach but make the block-level search cheap using... a Fenwick over blocks where B is small. What if S = 8192? Then B = 62, log2 = 6: 12 iterations; memmove avg 4096 elements = 32KB per delete → 5e5 * 32KB = 16 GB of memmove → 1.6+ s. Hmm, that's too much. The memmove bandwidth is the issue. 

Balance: memmove cost ≈ (S/2)*8 bytes / (10 GB/s) = S * 0.4 ns. For S=1024: 0.4µs. Fenwick: 2*log2(N/S) * 0.2µs = 2*9*0.2 = 3.6µs. Hmm, the Fenwick dominates. So we want fewer blocks: but then memmove grows. Optimal: minimize 2*log2(N/S)*0.2 + 0.4*S*1e-3 µs. d/dS: -2*0.2/(S ln2) + 0.4e-3 = 0 → 0.577/S = 4e-4 → S = 1442. Then cost = 2*8.4*0.2 + 0.58 = 3.4+0.6 = 4µs. So ~2 s for 5e5. Meh.

The fundamental issue: Python-level loop iterations are ~0.2µs each. To get well under 1s we need < ~2000 total µs per... i.e., ~4µs per query is 2s. We need something with like 1-2 µs per query.

Hmm, what about using `bisect` on a numpy-free structure? Let me think about a clever approach with C-level operations.

Idea: Use a "sorted list of free slots" implemented as multiple levels with `bisect`... 

Alternative idea: Use the `array` module or... 

Hmm, hold on. Let's revisit the forward insertion with a Python list: `lst.insert(P-1, i)`. The memmove cost is (len - P + 1) * 8 bytes... Actually, CPython's list.insert shifts elements after the insertion point. Worst case O(N) per op.

But hmm, what if we combine: maintain the array in blocks and use `list.insert` for blocks? 

Hmm, let me think about the "sqrt decomposition on the sequence" more concretely with the goal of minimizing Python-level work per query:

Per query: 
1. Find block: we need order statistics over block sizes. 
2. Insert into block: C-level.
3. Update block size counts: C-level if we use... hmm, updating a Fenwick is a Python loop.

Alternative for step 1: maintain a sorted list of cumulative block boundaries? Updating is O(B).

Hmm, what about this trick: maintain block sizes in a Fenwick but do the "find block by rank" using a coarse-to-fine scan over a small numpy array with `.searchsorted`? numpy overhead per call ~1-2 µs. No good.

OK, radical idea: what if we batch the Fenwick operations? Hmm.

Let me reconsider the problem constraints. N ≤ 5e5. Hmm. In these "generated" evaluation settings, the tests are often the samples from the problem plus maybe a few random ones. But we can't be sure. Let's aim for a solution that's correct and reasonably fast — maybe the block approach (~2s for max input) which is a good compromise. Or... let me think harder about a clever O(N) algorithm.

Hmm, let's think about the structure of the problem again: "rank of i among {1..i} = P_i". 

Let's think about the inverse: given the final array, define for each position p, the value v_p. We know P_{v_p} = rank of v_p among {1..v_p}.

Alternative view: think of the array as a permutation; the "inversion table" c_v = v - P_v = #{u < v : u after v}. Reconstruct the permutation from the inversion table. 

Known: reconstructing a permutation from its inversion table takes O(N log N) with a BIT, and there's an O(N) algorithm? Hmm, I recall that given the inversion table you can reconstruct in O(n log n). But actually, there's a neat O(n) approach using a specific order of insertion? Let's think.

The inversion table c_v (for v = 1..N) tells us: c_v = number of u < v placed after v. 

Reconstruction idea: place values in increasing order 1, 2, ..., N. When we place v, we know c_v = number of smaller values after v. The smaller values are already placed. Hmm, we need to place v after exactly c_v of the placed values. But which ones? We don't know yet — the remaining (unplaced) values are all larger than v, and they'll be placed later. The constraint says exactly c_v of the smaller values are after v. So v must be placed after exactly c_v of {1..v-1}'s positions. 

Equivalently: if we think of the final array as being built incrementally where later insertions shift things... ugh, this is the original problem again.

Hmm, alternative: think of "relative order" only. Let's define the sequence for {1..v}: B_v. We have B_{v} = B_{v-1} with v inserted at rank v - c_v. So we need rank insertion again.

OK so what's the fastest way to do "insert at rank" for 5e5 operations in Python? 

Hmm, here's a thought: what about using a "bit-parallel" approach where we maintain a big integer representing the arrangement's structure? Hmm.

Let's think about the reverse slot approach with a big-integer bitmask and a clever k-th-bit search using precomputed popcount tables... The issue was finding the k-th set bit in a big int.

But here's a thought: we could maintain a Fenwick tree over ~N/64 blocks... no.

Alternatively, use the "bitmask + `int.bit_count`" with a hierarchical structure of 3 levels:
- Level 0: bits (free slots).
- Level 1: blocks of 512 bits: count.
- Level 2: superblocks of 64 level-1 blocks: count.

Query k-th: scan level-2 counts (N/32768 ≈ 16 superblocks) — linear scan of 16 → then scan 64 level-1 counts → then find bit in 512-bit block. Total ~80 Python steps. Worse.

Use bisect for the level scans? The counts change per query (one decrement). Hmm.

OK, let me think about the practical reality: maybe I should just implement the Fenwick approach as cleanly as possible with micro-optimizations, and hope the tests aren't at max size. Or implement the block-based approach.

Actually, wait! Let me reconsider. There might be a much better approach using the following observation about the reverse process:

At step i (from N down to 1), we choose the P_i-th free slot among i free slots. 

Hmm, what if we maintain the free slots in a "linked list" and note that... hmm.

Alternatively, think about it as: we're building the answer by assigning slots. Let's think about the process where we insert elements one at a time into the answer positions... 

Alternatively, here's another thought: what about using `sortedcontainers`? Not available typically.

Hmm, let me think about the numpy-based approach for the whole problem with a "batch" strategy:

Strategy: Process the reverse in chunks. Suppose we process i from N down to 1. Maintain the set of free slots as a sorted numpy array. For a chunk of T consecutive queries (i from N down to N-T+1), we could:
1. At the start of the chunk, we have the sorted free array F.
2. For the T queries, we need to determine, for each, the index in F (adjusted for removals within the chunk).

The adjustments: query for i removes one element; subsequent queries' ranks shift. If we knew the removed positions (as indices in F), we can compute: for query i, the target index in the original F = P_i - 1 + (number of removed elements before it). This is self-referential but can be resolved by processing within the chunk in order... which is the same problem but on a smaller scale? Hmm, but here's the thing: within a chunk, the "universe" is F (size m), and we're doing the same operation. Recursion doesn't help directly.

BUT: here's an idea — we can compute the chunk's removals with a different method: think of the chunk as T queries on a static sorted array F of size m. Each query removes the (P_i-th)-th remaining. This is like the original problem but with a fixed universe. Hmm, if the universe is the integers 1..m and the queries are "remove the k-th remaining", then the answer positions can be computed by: the query with rank k_i removes... 

Hmm, actually here's a classic trick: consider the queries in order and think of the "remaining" set. If we could compute all T answers in a vectorized manner... 

Let me think about the structure: we have a sorted array F (size m) and T queries with ranks k_1..k_T (each ≤ m - t + 1 at time t). The t-th query removes the element at index k_t - 1 in the current set. 

Equivalently: assign to each query a "final index" in F. Think of it as: the removed elements, in the order of removal, ... Hmm, here's a way to think: Consider the T removed elements. The first query removes the k_1-th element of F. The second removes the k_2-th element of F minus the first removed. Etc.

This is exactly the same problem with m elements and T queries. So no savings unless T is small relative to m... but we can choose the chunk boundaries: e.g., process in chunks of T where after each chunk we... hmm, but the "universe" never shrinks below N - (number processed). So m stays ~N. No good.

Alternative: process in "rounds": Hmm.

OK, let me think about the Fenwick approach but with a twist to reduce the constant: 

Since we're doing find-kth followed by update, and the total work is 2 * log(N) per query... 

What if we use a Fenwick of size N but with the "find kth" done by a precomputed structure? Hmm.

Alternative idea: use a "binary trie" stored as a flat array where each node stores the count, and the search is over 19 levels: same as Fenwick.

Hmm, what about reducing the number of levels: use a 2-level structure with counts stored in Python lists and use `bisect` for the first level? The issue is maintaining prefix sums. But here's a trick: we can maintain the first-level counts in a Fenwick... circular.

Hmm hold on. What about this: maintain the free slots as a list of blocks (each a Python list of size ~S), and find the block by scanning with a *C-level* operation: e.g., maintain a list `bcnt` of block counts and use... `itertools.accumulate` is C-level: computing the cumulative sum of a list of size B takes about 20-50ns per element → B=1000 → 20-50 µs. Too slow. 

Alternatively, maintain cumulative counts in a Fenwick but implement the Fenwick over a SMALL number of blocks by using bigger blocks: B = 100 blocks (S = 5000): search log2(100) = 7 steps, memmove avg 2500 elements = 20KB → 2µs. Total per query: 14 Fenwick steps (2.8µs) + 2µs memmove + overhead 1µs = ~6µs. Hmm, worse.

The memmove vs loop tradeoff isn't great. Let's think about the memmove more carefully: Python list deletion `del lst[j]` — CPython's `list.pop`/`del` uses memmove for the tail. For a list of 1024 pointers, moving ~512*8 = 4KB: memmove of 4KB ≈ 4KB/30GB/s (L1/L2 cache) ≈ 0.13 µs. Plus the overhead of the list operation itself (~50-100ns) and refcount decrements for the moved pointers! Ah wait — memmove for pointer arrays in CPython lists: `del lst[j]` shifts pointers with memmove but does it decrement refcounts? For small ints (cached? no, ints 1..256 are cached; our positions can be large) — the elements are Python ints; shifting them via memmove doesn't touch refcounts (the list just moves the pointers, and the "deleted" one is decref'd once). Actually CPython's `list_ass_subscript`/`memorize`... Let me recall: `list.pop(i)` → `list_insert_helper` ... the implementation moves the pointers with `memmove` and then decrefs the last element? Something like: 

```c
for (i = index; i < lo->allocated; i++)
    lo->items[i] = lo->items[i+1];
...
Py_DECREF(v); // the removed item
```
So it's a memmove of pointers without refcount churn. Good, fast.

So the deletion cost is roughly proportional to the number of shifted pointers, at maybe 1-2 ns per pointer (memmove at 10-30 GB/s → 0.3-0.8 ns per 8-byte pointer, plus loop overhead). Let's say ~0.5ns/element. For S = 1024 with average shift 512: 0.26 µs. OK that's cheap!

So with S = 1024 and B = 489 blocks, per query: Fenwick search (9 steps) + Fenwick update (9 steps) = 18 iterations * ~0.2µs = 3.6µs. Hmm, the Fenwick still dominates.

Can we reduce the Fenwick cost? What if we use a smaller Fenwick by making the "blocks" themselves two-level? I.e., a two-level Fenwick: over superblocks (size ~22) and blocks... The total Python steps: log2(22) + log2(22) = 9 steps? Hmm: a 3-level structure with branching factor ~22: levels: find superblock (scan 22 or log2 22 = 4.5 steps), then block (4.5 steps), then within block index O(1). Total ~9-10 steps + updates ~9-10 steps. Hmm, similar to log2(489) = 9.

The theoretical minimum for a Fenwick is log2(B) steps. To get fewer steps we need a smaller B, which means bigger blocks and more memmove. With B = 32 (5 steps): S = N/32 = 15625 elements per block → memmove avg 7800 elements ≈ 4µs. Worse.

So the sweet spot is around 3-4 µs per query → 1.5-2 s for 5e5. Hmm.

OK, so any O(N log N) Python solution will be ~2-5 s for the max input. Let's think about whether there's an O(N) solution with only C-level operations... 

Thinking about it more: maybe there's a way using sorting! Let me think about the inversion-table → permutation problem again and look for a clever O(N log N) with sorting (C-level) and small constant.

Hmm! Here's an idea. Let's think about the reverse process: slot(v) = P_v-th free slot. Equivalently: the number of values v' > v with slot(v') < slot(v) is slot(v) - P_v... 

Let's think about the "final array" as a sequence and think about a merge-based construction.

Alternative idea: think about the problem as a "tournament"/"insertion sort" structure: 

Hmm, let's think about the following equivalent process: Build the array from left to right. At each step, we decide the next element. Which element is next? Hmm.

Let's think about the element at the final position 1: call it m. We showed: for the element m at position 1, all elements after it. Hmm, let's think about a greedy: process values v = 1..N in increasing order, maintaining "the current array of placed values" (relative order = B_v). We insert v at rank P_v. 

Alternatively, process values in decreasing order and insert at the front/back? no.

Hmm, let's think about the following: the relative order of i and j (i < j): which comes first? Let's define the "comparison" as: i comes before j iff ...? 

Let's think about the process: when j is inserted (at rank P_j among {1..j-1}), i is at some position p; j goes before i iff P_j ≤ p. And p = (position of i among {1..j-1}) = the number of elements of {1..j-1} that precede i, +1.

Hmm, here's a thought experiment: Let's think about the sequence of P values and see if there's a "monotone" property. 

Let's just consider: is the final array determined by a simple rule like "sort by key k_i"? Let's test with a potential counterexample... Let's brute force mentally? Hard. Let me think about whether the process is equivalent to "insert by key" where the key is derived from P.

In the process, inserting i at rank P_i in the current sequence: this is exactly what "insertion sort with a key" would do if the key comparison is "insert before the current P_i-th element". For this to be consistent with a fixed key ordering, we'd need the key of i to be less than the current P_i-th element's key and greater than the (P_i - 1)-th element's key at the time of insertion. If such keys exist consistently, then the final array = sort by key. And such keys exist iff the final array is consistent... which it always is (any final array can be produced by sorting by its own ranks). But the question is whether the keys can be computed from P without simulating.

Let's hypothesize: key_i = something like a_i = v - P_v (number of smaller values after v)? Let's test with sample 1: a_1 = 0, a_2 = 1, a_3 = 1, a_4 = 3. If the final array is sorted by key (with ties broken somehow): keys: 1→0, 2→1, 3→1, 4→3. Sorted: 1 (0), then 2 and 3 (tie, key 1), then 4 (3). That gives (1, {2,3}, 4) but the answer is (4,2,3,1). So no.

Maybe sort by key descending: (4, {3,2}, 1). With tie-break for 2,3: the answer is (4,2,3,1) so 2 before 3. Hmm, interesting! So the final array = sort by key a_v descending, with ties broken by... v ascending? Let's test with another example. 

Sample 2: N=5, P = 1,2,3,4,5 → a_i = i - P_i = 0,0,0,0,0. All keys 0. Sorted descending with ties by v ascending: (1,2,3,4,5) ✓ matches!

Hmm, that's suspicious: all a_i = 0 gives the identity, but with ties broken arbitrarily we got lucky. Let's find a counterexample. Let's take N=3, P = (1,2,3): a = 0,0,0. The answer is (1,2,3) ✓ (identity). Now take P = (1,1,3): a = 0, 1, 0. Sorted by a descending: 2 (a=1) first, then 1 and 3 (a=0) with ties by index ascending: (2,1,3) ✓ matches!

Take P = (1,2,2): a = 0, 0, 1 → sorted desc: 3 (a=1), then 1, 2 → (3,1,2). But the actual answer for P=(1,2,2) computed earlier is (1,3,2) ✗. So the hypothesis fails. Good, so no simple key.

OK. So let's think about implementation choices. Let me consider the possibility that the test data is small-ish. But to be safe, let's write an efficient solution.

Let me think about the block-based reverse-slot algorithm in detail, with careful implementation.

Actually, wait. Let me reconsider the problem from the "insert at rank" perspective with the block structure (forward). Which is better?

Reverse-slot: 
- Blocks of free positions (each a Python list). Initially block b has positions b*S..b*S+S-1 (contiguous).
- Fenwick over block counts.
- Query: find the block containing the k-th free position; then index into it; then delete; decrement Fenwick.
- The deletion causes memmove within the block.
- Note: the number of blocks is fixed (B = ceil(N/S)) — no splits needed! Great, simpler.

Forward-insert:
- Blocks grow; need splitting logic.

So the reverse-slot approach is simpler and has no splits. 

Implementation:
```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:1+n]))
    S = 512  # block size
    B = (n + S - 1) // S
    # blocks
    blocks = []
    for b in range(B):
        start = b*S
        end = min(n, start+S)
        blocks.append(list(range(start+1, end+1)))
    # Fenwick over counts (1-indexed: tree[1..B])
    cnt = [0]*(B+1)
    # build Fenwick from counts
    size = [len(bl) for bl in blocks]
    tree = [0]*(B+1)
    for i in range(1, B+1):
        tree[i] += size[i-1]
        j = i + (i & -i)
        if j <= B: tree[j] += tree[i]
    # find k-th free
    LOGB = 1
    while (1 << LOGB) <= B: LOGB += 1
    LOGB -= 1  # highest power of two <= B
    ans = [0]*(n+1)
    # cumulative prefix of block starts: block b contains positions b*S+1 .. min(n,(b+1)*S)
    for i in range(n, 0, -1):
        k = P[i-1]
        # find block
        pos = 0
        rem = k
        bit = 1 << LOGB
        while bit:
            np_ = pos + bit
            if np_ <= B and tree[np_] < rem:
                pos = np_
                rem -= tree[np_]
            bit >>= 1
        b = pos  # 0-indexed block index
        # offset within block
        off = rem - 1
        val = blocks[b][off]
        ans[val] = i
        del blocks[b][off]
        # update Fenwick: decrement count at block b (1-indexed b+1)
        j = b+1
        while j <= B:
            tree[j] -= 1
            j += j & -j
    sys.stdout.write(' '.join(map(str, ans[1:])))
main()
```

Wait, careful with the Fenwick find-kth semantics: standard: find the largest position `pos` such that prefix(pos) < k, then the answer index is pos+1. Let me redo: In the loop, we accumulate pos such that prefix_sum(pos) < rem always. At the end, pos is the largest index with prefix(pos) < k, so the k-th element is in block pos+1 (1-indexed) = index pos (0-indexed). And rem after subtracting prefix(pos) is the rank within that block. So `off = rem - 1` (0-indexed) ✓ and block index = pos (0-indexed) ✓. Yes, that matches my code (b = pos).

Note: block b (0-indexed) contains positions b*S+1 .. min(n, (b+1)*S), and the free positions within are a sorted list. The mapping from block index to positions is fixed, so we don't need `blocks[b][off]` to be a position lookup — it's just the position.

Hmm, but with the deletion, blocks[b] shrinks. The index `off` is within the current block list ✓.

One issue: memory: blocks total n ints initially — fine.

Per query cost: find-block loop (~9 iterations with S=512, B=977 → log2 ≈ 9.9), update loop (~10 iterations), list index + delete (memmove avg 256 elements ~0.15µs), plus loop overhead. Total maybe 4-5 µs. For 5e5: 2-2.5 s. Hmm.

Let's tune S: cost ≈ 2*log2(N/S)*c_loop + (S/2)*c_memmove. With c_loop = 0.2µs and c_memmove = 0.5ns/element:
- S=512: 2*9.9*0.2 = 3.96 + 0.13 = 4.1µs
- S=1024: 2*8.9*0.2 = 3.56 + 0.26 = 3.8µs
- S=2048: 2*7.9*0.2=3.16+0.5=3.7µs
- S=4096: 2*6.9*0.2=2.76+1=3.8µs
So ~3.7µs → 1.85 s. Meh.

Hmm. Can we cut the Fenwick update? Idea: instead of a Fenwick over exact counts, use a coarser structure that doesn't need updating as precisely... Hmm.

Alternative: Use the following trick: we know the total number of free slots decreases by exactly 1 per query. Hmm.

Alternative: Instead of deleting from a block and updating a Fenwick, what if we use a "bucket" approach where each block is a Python list and we use `bisect`-free scanning... no.

Hmm, what about this alternative: instead of a Fenwick over blocks, maintain a sorted list of "block free counts"? no.

What about a completely different approach: use a "binary indexed tree" but implemented with the "k-th" query done via numpy on a small array? no.

Hmm, let me think about the problem from the standpoint of: what's the minimum number of Python-level operations? 

Alternative approach: maybe we can use `sortedcontainers`-like functionality through the `bisect` module with a "SkipList"? no.

Hmm, let me reconsider: maybe there's a way to do this problem with O(N) Python operations (one pass, no inner loops)!

Think... The reverse process: choose the P_i-th free slot. 

Idea: think about the slots in terms of a "pointer jumping" structure? 

Alternatively, think about the forward process and the following insight: 

Consider processing i from 1 to N. Insert i at rank P_i. Think of the array as a linked list. Let's think about the "insert at rank" as: i goes right before the element currently at rank P_i. 

Hmm, here's a classic trick: if we process in reverse order and think about "the element at rank P_i at the time of insertion of i is the one that i pushes"... 

Let's think about it differently: Let's define the final array. For element i, consider the element that was at rank P_i just before i was inserted; call it f(i). Then i is immediately before f(i) in the final array? No — later insertions could come between them. Hmm, but if we track "immediately before" relations...

Hmm, here's an idea based on the reverse process: In the reverse process, when we place element i at the P_i-th free slot, the elements that come after it are the free slots to the right. Hmm.

Let me think about the "answer as a linked list built from the right". 

Alternatively, think about the problem as: we want a bijection slot: {1..N} → {1..N} such that #{u > v : slot(u) < slot(v)} = slot(v) - P_v. 

Hmm, let's define the permutation σ where σ(v) = slot(v). Consider the "inversions" of σ... 

Let's think about the number of inversions or something. Hmm.

OK here's another angle: maybe we can compute the answer with a divide-and-conquer over the values that is vectorizable with numpy. 

D&C: Let's define a recursive function: given a set of values V (contiguous range [lo, hi]) and a set of slots... hmm, the slots aren't contiguous.

Hmm, but here's the thing: the recursion "value v takes the P_v-th free slot" — consider the split at m: values [1..m] and [m+1..N]. The slots are interleaved. 

Alternatively split by slots: the first half of slots vs second half. Hmm, how do values map to slot halves? A value v takes the P_v-th free slot; if the P_v-th free slot is in the first half, then v goes there. Hmm, this depends on the state.

OK, I think O(N log N) it is. Let me think about how to make the Fenwick loop as fast as possible, and consider a hybrid: maybe use a smaller Fenwick over blocks with block size chosen ~1024-2048, and optimize the loops.

Actually, here's an idea to halve the work: combine the "find" and "update" into a single structure — no. Alternatively, avoid the Fenwick update by using a different query structure: 

Alternative: use a "counting" approach where the Fenwick stores counts and we do the update... we need both.

Alternative idea: use a "binary counter"-like structure for the block counts where the update is O(1) amortized? Hmm.

What about this: use a two-level structure where level-1 counts are stored in a plain list `bcnt` and level-2 is a Fenwick... no, same.

Hmm, what about using the "sqrt decomposition with numpy" but where we do the block scan using a precomputed cumulative sum that we update in O(sqrt)? Like the classic "square root decomposition with updates in O(sqrt) and queries in O(1)"? 

Alternative: Let's revisit: is there a way to use `list.count`-like C-level operations? Hmm.

Honest assessment: let's just write the block-based solution with S ≈ 1024, optimize the inner loops, and hope for the best. Actually, let me reconsider the pure-Fenwick version but think about whether we can reduce the constant:

For the pure Fenwick (size N), the find-kth loop runs exactly LOG = ceil(log2(n)) iterations. The update loop runs about log2(n) - something. 

Hmm, here's an important optimization: we can merge the find and update: after finding the position, the update path... no.

Alternatively, use a Fenwick where we search with the "bit" starting from the largest power of two ≤ n; that's ~19 iterations for n = 5e5. With blocks (B = 489 for S=1024), the search is ~9 iterations. So the block approach roughly halves it and adds a memmove. Good.

Let me now also think: can we avoid the Fenwick update loop? The update decrements count for block b. Alternative: maintain the block counts in a Fenwick but do the "find kth" on a Fenwick that includes... hmm, we need the update.

Alternatively, use a different structure for the block counts: since we only need "which block contains the k-th free", and the counts decrease by 1 each query, we could maintain the counts in a plain list and find the block by scanning... no.

Hmm, alternatively: a "Fenwick over blocks" with B ≈ 489 → the update loop is ~9 iterations (average number of nodes on the path from a random index to the end in a BIT of size 489 is about 9? Actually for a Fenwick of size B, the update from index j goes j → j + lowbit(j) → ... and the number of steps averages about log2(B) - 1 ≈ 8). OK.

Total ~18 Python loop iterations per query. At ~0.15-0.25 µs per iteration (each iteration has ~8-12 bytecodes)... Let's say 3.5µs + memmove 0.3µs + loop overhead 0.5µs = ~4.3µs → 2.1s for 5e5 queries. Hmm.

Alternatively... hmm, let me think about the following optimization: instead of a Python-level Fenwick, use a "bit-parallel" representation of the block counts! 

The block counts array has B ≈ 500 entries. We need: given k, find the smallest block index b such that the sum of counts[0..b] ≥ k. If we could do this with C-level operations... 

Idea: maintain the counts as a Fenwick tree but implement the tree operations using... hmm.

What about maintaining the block counts in a NumPy array and using `np.cumsum` only when needed... every query needs it. cumsum of 500 int32 elements: numpy overhead ~2-3µs. Too slow.

Hmm, what about a hierarchical structure with C-level `sum` operations? E.g., maintain counts in blocks of 32: level-2 array of 16 sums... to find the target superblock, we'd scan 16 sums (Python loop) — no better.

OK, alternative idea: reduce the number of queries that need the full structure! Hmm.

Hmm, wait. Let me reconsider the problem. Maybe there IS a linear-time approach based on a clever observation. Let me look at the structure once more.

We need: slot(v) = P_v-th free slot, processing v = N down to 1.

Equivalently (forward): insert v at rank P_v.

Let me think about the "insert at rank" with a different viewpoint: think of the array as a sequence and let's track the elements in the order they were inserted. Hmm.

Let me consider the reverse process (slots) and think about the LAST element placed (v=1): it takes the only remaining free slot. The second-to-last (v=2): takes the P_2-th free among 2 free slots. Hmm.

Alternatively, think about the process forward and the "displacement" structure: when we insert i at rank P_i, all elements at ranks ≥ P_i shift right by 1. The final position of element j = (position at insertion of j) + (number of later insertions with P ≤ current position of j).

Hmm, consider the "later insertions that shift j": those are insertions i > j with P_i ≤ pos_j(i). Since pos_j increases over time... 

Let's think about it as: element j is shifted by insertion i iff at the time of i, j is at rank ≥ P_i, i.e., the number of elements before j at that time ≥ P_i - 1.

Hmm.

Let me try yet another angle: maybe there's an approach using a "stack" if the P values have some structure — no, they're arbitrary.

I'll go with the block-based Fenwick. Let me write it carefully and optimize.

Actually, wait. Let me reconsider one more time: the problem might be solvable with a "linked list + path compression" style approach in near-linear time. Let me think about the reverse process once more...

Alternative idea: think about the process in reverse: we know that element N takes the P_N-th slot. Then N-1 takes the P_{N-1}-th free slot. Hmm, what if we process in the FORWARD order for the slots but assign in a different manner...

Let's think about the forward insertion with a doubly linked list and a "Fenwick over the list"? no.

Hmm, here's another thought: use the "insert at rank" with a Python list but with the block trick: `A` is a list of blocks; we need to find the block for rank P_i. If we maintain the block sizes in a Fenwick, we're back to the same. 

But here's a variant that avoids the Fenwick: maintain a single big Python list `A` and periodically rebuild into blocks? The insertion is O(N) memmove — too slow.

Hmm, alternatively: maintain the array as a list of blocks where the blocks have equal size, and use a "gap" structure? 

OK, let me also consider: maybe use `array` module + `bisect`? 

I'll go with blocks + Fenwick. Let me now write the optimized code.

Actually hold on. Let me reconsider the sizes. Let me reconsider using a Fenwick over N but with the block approach... no, blocks it is.

Hmm, actually, wait. Let me reconsider the problem size and think about whether an O(N sqrt N / 64) bitset approach might be competitive... no.

Let me think about one more idea: **process the queries in reverse order of the reverse** — i.e., forward insertion — and use the "gap" insight: we need to insert v at rank P_v. Alternatively, we can think about assigning to v a "key" = the number of elements before it = P_v - 1 at that time. Since later insertions shift, the final position isn't simply related.

OK, let me think about the actual implementation once more, and consider a subtle optimization for the Fenwick find: we can avoid the `if np_ <= B` check by padding the Fenwick array to a power of two! If B is padded to a power of 2 (size Bp = 2^L), then we can build the tree over Bp entries (with the extra entries having count 0 — careful: the standard Fenwick over a padded size where the tree indices go up to Bp; the tree[i] for i ≤ Bp; entries beyond B have count 0). Then the search: start with bit = Bp/2... Let's do the standard: 

tree = [0]*(Bp+1); find: pos=0; bit = Bp (or Bp//2?). Standard algorithm:
```
pos = 0
bit = Bp  # highest power of 2 <= Bp
while bit:
    if pos + bit <= Bp and tree[pos+bit] < rem:
        pos += bit
        rem -= tree[pos]
    bit >>= 1
```
With Bp a power of two and pos+bit ≤ Bp always? Not always: pos can be up to Bp - bit... Hmm, if pos + bit > Bp we skip. Actually in the standard algorithm with bit starting at the highest power of two ≤ B, the invariant is pos < bit... Let me think: standard: bit = highest power of 2 ≤ B. Initially pos = 0 < bit? Hmm, if B = Bp = 2^L, then bit = 2^L, and pos+bit = 2^L ≤ B ✓. After that, bit halves. The invariant: pos < bit (since pos is built from sums of larger bits...). Actually the standard invariant is pos ≤ bit - 1 hmm. Let me just say: with B = 2^L, pos + bit ≤ 2^L always holds because pos is a sum of distinct powers of 2 all less than the current bit... Let me verify: at step with current bit b, pos is a sum of some subset of {2^L, 2^{L-1}, ..., 2b} — hmm, could be up to 2^L + ... + 2b. E.g., L=2, B=4: bit=4: pos=0 (pos+4=4 ≤ 4 ok). Suppose tree[4] < rem: pos = 4, rem -= tree[4]. bit=2: pos+2 = 6 > 4 → must skip. So the check is needed. 

To avoid the check, pad the tree array to 2*Bp (or 2^{L+1}) with zeros beyond Bp... but then the tree semantics get weird. Alternative: pad with zeros: set tree array size to 2*Bp + 1, and treat indices > B as count 0. But the Fenwick structure requires tree[i] = sum of a range; for i > Bp, we can just define tree[i] = the sum of the corresponding range which might include valid elements. Hmm, it's simpler to just include the check, or pad the count array to a power of two Bp ≥ B and build a proper Fenwick of size Bp (with zero counts for indices B+1..Bp). Then the search over Bp: with bit = Bp: pos+bit ≤ Bp only if pos = 0. After that, we need the check as shown. Hmm.

Alternative trick: use the standard "pos = 0; bit = Bp>>1" no...

Honestly, the check `np_ <= B` is cheap-ish. Alternatively, we can restructure: build the Fenwick over a size that's a power of two AND set the tree array to have length 2*Bp, where for indices in (Bp, 2*Bp] we store the sums as if the array were longer — but those are never queried since pos+bit ≤ 2*Bp... hmm, pos can be at most... Let's think: if the tree is built for size Bp (power of 2) and we allocate the array of size 2*Bp+1 with tree[i] correctly defined for i ≤ Bp and arbitrary for i > Bp, then during the search, pos+bit could exceed Bp. If we set tree[i] = 0 for i > Bp, then the condition tree[pos+bit] < rem would be... we want it to be FALSE (not taken) for out-of-range. Since counts are ≥ 0 and rem ≥ 1, tree=0 < rem is TRUE → taken → wrong! So we should set tree[i] = a huge value for i > Bp? Then tree[pos+bit] < rem is false ✓. That works! So: allocate the tree array with size 2*Bp+1, set entries beyond Bp to INF (or just set them to a large number). Then the search loop becomes:

```
pos = 0
bit = Bp
while bit:
    np_ = pos + bit
    if tree[np_] < rem:
        pos = np_
        rem -= tree[np_]
    bit >>= 1
```
with tree[np_] ≥ rem guaranteed for out-of-range (since rem ≤ n always... set INF = 10**18). And pos + bit ≤ Bp + Bp/2 + ... hmm, could it exceed 2*Bp? Starting bit = Bp, pos starts 0. Worst case pos accumulates... pos ≤ (sum of taken bits) but each taken bit is ≤ Bp and there are L+1 bits → pos ≤ 2*Bp. So indices up to 2*Bp → array size 2*Bp+1 ✓.

Hmm, but this doesn't save much: we replace `if np_ <= B and tree[np_] < rem` with `if tree[np_] < rem` — saves one comparison per iteration (~30ns * 9 * 5e5 = 0.14s). Marginal but let's do it.

Actually, a cleaner approach: just make B itself a power of two by choosing the block count as a power of two and the block sizes accordingly (the last blocks might be empty — that's fine, empty blocks have count 0 and the search will skip them correctly... wait, will it? If block b is empty, then tree queries... the Fenwick handles zeros fine; the search finds the largest pos with prefix < k, and then block pos has count ≥ 1 ✓).

So: choose Bp = 2^L ≥ ceil(n/S), blocks 0..Bp-1, with the last ones possibly empty. Then in the search, pos + bit can be up to... still need the INF padding. Let's just allocate tree of size 2*Bp+1 with INF beyond Bp.

Hmm, wait. Actually, if B = Bp = 2^L exactly and we build a Fenwick of size Bp, the search: bit starts at Bp. pos=0. Check tree[Bp] < rem: tree[Bp] = total count. Since rem ≤ total, this is false ✓ (we need prefix < rem, and total ≥ rem means not taken). Good. Then bit = Bp/2: pos+bit ≤ Bp/2 + ... hmm, if tree[Bp] ≥ rem then pos stays 0. Then subsequent checks have pos + bit ≤ Bp... but if some were taken, pos grows. Let's bound: after processing bit = 2^j, pos is a sum of a subset of {Bp, Bp/2, ..., 2^{j+1}} which is at most... but actually there's an invariant: pos < 2*bit_current? Hmm, the classic invariant is that pos + bit_current ≤ B (for B a power of 2) — let me verify: the classic algorithm maintains the invariant that pos + bit ≤ B is not guaranteed... 

Let me think again. Classic Fenwick "find largest pos with prefix(pos) < k": 
```
pos = 0
for bit in powers descending:
    if pos + bit <= n and tree[pos+bit] < k:
        pos += bit; k -= tree[pos]
```
The standard proof shows pos < bit... hmm, let's just test: n = 4, tree for [1,1,1,1]: tree[1]=1, tree[2]=2, tree[3]=1, tree[4]=4. Find k=3: bit=4: pos+4=4 ≤ 4, tree[4]=4 < 3? No. bit=2: pos+2=2 ≤ 4, tree[2]=2 < 3? Yes → pos=2, k=1. bit=1: pos+1=3 ≤ 4, tree[3]=1 < 1? No. Result pos=2 → the 3rd element is at index 3 ✓. 

Another: n=8, k=8: tree[8]=8 < 8? no. tree[4]=4<8 → pos=4,k=4. tree[6]=2<4 → pos=6,k=2. tree[7]=1<2 → pos=7,k=1. tree[8]=1<1? no. pos=7 ✓ (8th element at index 8). Here pos+bit: at bit=1, pos=7, pos+1=8 ≤ 8 ✓. OK. In general the invariant holds that pos + bit ≤ n when n is a power of two? I believe the invariant is: pos + bit ≤ n always holds in this algorithm (since pos < bit at each step... let's see: pos is built from bits larger than the current bit, and the maximum sum of powers of 2 from 2^{j+1} to 2^L with the constraint... hmm. Let's just be safe and keep the bound check OR use the INF padding. I'll use INF padding: allocate tree of size 2*B+2, set tree[i] = INF for i > B. Wait, but during the build we do `j = i + (i&-i); if j <= B: tree[j] += tree[i]` — that's fine, entries beyond B stay INF.

Hmm, but careful: if pos+bit lands in (B, 2B], tree there = INF → condition false ✓. Good.

Now, let me also handle the update loop: `while j <= B: tree[j] -= 1; j += j & -j`. 

Let me write the final code with S chosen as, say, 1024 (or tuned: S = max(1, isqrt-ish)). Let's compute S adaptively: maybe S ≈ sqrt(n) * something. Let's just use S = 1024 fixed for n large; for small n, B = ceil(n/1024) which could be 1 → then the Fenwick search is trivial. Fine.

Hmm, wait. But there's another consideration: memory for the blocks: n ints in lists — fine.

But actually, hmm, wait: do we even need the block lists to hold positions? We could instead note that the free positions in block b are a subset of [b*S+1, min(n,(b+1)*S)], and we need the "off"-th one. We must materialize them as a list. Yes, we need the list.

Alternatively, we could represent each block's free positions as a bitmask + find the k-th set bit... no, list is better.

Let me now reconsider: is the deletion the only O(S) cost? Also creating the initial blocks: `list(range(start, end))` — fast.

Alternatively, here's a neat alternative to avoid deletions: since we delete one element from a block per query, and blocks are lists, the deletion is a memmove. Fine.

Let me write the code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]
    S = 1024
    B = (n + S - 1) // S
    # block starts
    blocks = [list(range(b*S + 1, min(n, (b+1)*S) + 1)) for b in range(B)]
    # Fenwick
    INF = float('inf')  # use a big int
    tree = [INF] * (2*B + 2)
    ...
```

Hmm, using float('inf') comparisons with ints is fine but maybe slower than a large int. Let's use a big int like 1 << 60.

Build the tree:
```python
    tree = [1 << 60] * (2*B + 2)
    for b in range(B):
        tree[b+1] = len(blocks[b])   # careful: standard build
    # then propagate
    for i in range(1, B+1):
        j = i + (i & -i)
        if j <= B:
            tree[j] += tree[i]
```
Wait, but entries beyond B were initialized to INF and the propagation only adds to j ≤ B, so they remain INF ✓. But careful: the standard build sets tree[i] = sum of range and then propagates. But if I initialize tree[b+1] = count and then propagate with `tree[j] += tree[i]`, that's correct as long as tree[i] is already the final value for i < j — which is true since we iterate i ascending ✓. But entries > B: they're INF and never used as sources? Actually the loop only goes to i ≤ B, so sources are only ≤ B ✓.

Hmm, one problem: `tree[j] += tree[i]` where tree[i] might have received INF? No, tree[i] for i ≤ B is a proper sum ✓.

Search:
```python
    LOG = B.bit_length()  # highest power of two <= B is 1 << (LOG-1)
    # start bit = 1 << (B.bit_length()-1)
```
Let's set `bit = 1 << (B.bit_length() - 1)`. Then pos + bit ≤ ? could exceed B; the INF padding covers indices up to 2B+1. Hmm, is pos + bit ≤ 2B guaranteed? pos ≤ B (since pos is always a valid prefix index ≤ B... hmm, actually pos could exceed B if we take out-of-range indices — but those are never taken since tree = INF ≥ rem). So pos ≤ B and bit ≤ B → pos + bit ≤ 2B ✓ (array size 2B+2 ✓).

Now the main loop:

```python
    ans = [0] * (n + 1)
    for idx in range(n-1, -1, -1):
        k = int(P[idx])
        pos = 0
        rem = k
        bit = START
        while bit:
            t = pos + bit
            if tree[t] < rem:
                pos = t
                rem -= tree[t]
            bit >>= 1
        blk = blocks[pos]
        v = blk.pop(rem-1)   # or del blk[rem-1]
        ans[v] = idx+1
        j = pos + 1
        while j <= B:
            tree[j] -= 1
            j += j & -j
    sys.stdout.write(' '.join(map(str, ans[1:])))
```

Wait: careful — `blk.pop(rem-1)` returns the value; `del blk[rem-1]` doesn't. Using pop is fine (pop with an index in the middle uses memmove).

Hmm, but the returned value `v` — for positions ≤ n, these are ints. Fine.

Note the block index mapping: block `pos` (0-indexed) contains positions pos*S+1 .. min(n,(pos+1)*S), and `blk[rem-1]` gives the rem-1-th remaining position in that block. ✓

Let me double check the find-block semantics: We want the k-th free slot overall. After the search, pos = largest index (in Fenwick 1-indexed terms... let me redo). Let me define the Fenwick over 1..B where tree index b+1 corresponds to block b. The standard search finds `pos` such that prefix_sum(pos) < k ≤ prefix_sum(pos+1), where prefix_sum(x) = sum of counts of blocks 0..x-1. So the k-th free is in block `pos` (0-indexed) with rank `rem = k - prefix_sum(pos)` ✓. And in my loop, `pos` is the Fenwick index where prefix < k, so the block (0-indexed) is `pos` ✓. Good, matches.

Let me verify with a small example: n=4, S=1024 → B=1, blocks[0] = [1,2,3,4]. tree: size 2*1+2 = 4: tree[1] = 4, tree[2] = INF, tree[3] = INF. Build: for i=1: j = 1 + 1 = 2 > B=1 → skip. So tree = [INF, 4, INF, INF]. Hmm, but wait: for B=1, bit = 1 << (1.bit_length()-1) = 1 << 0 = 1. Search for k=1: pos=0, rem=1, bit=1: t = 0+1 = 1, tree[1] = 4 < 1? No. bit=0 → stop. pos = 0 ✓, rem = 1 → blk[0] = 1 ✓. Then update: j = 1 ≤ 1: tree[1] -= 1 → 3; j = 2 > B → stop ✓.

Next: k=2 → search: bit=1: tree[1]=3 < 2? No. pos=0, rem=2 → blk[1] = 2 ✓ (after removing 1, blk = [2,3,4]) ✓.

Good.

Now let's double check the main algorithm logic with sample 1: n=4, P=[1,1,2,1]. Process idx from 3 down to 0:
- idx=3 (i=4), k=P[3]=1 → first free = 1 → ans[1] = 4 ✓
- idx=2 (i=3), k=P[2]=2 → 2nd free = 3 → ans[3] = 3 ✓
- idx=1 (i=2), k=1 → 1st free = 2 → ans[2] = 2 ✓
- idx=0 (i=1), k=1 → 1st free = 4 → ans[1... ans[4] = 1 ✓
Output: 4 2 3 1 ✓.

Now, performance tuning: the main loop has the while loops. Let me think about optimizing:

1. Convert P to a list of ints once: `P = list(map(int, data[1:1+n]))`.
2. Iterate `for i in range(n, 0, -1): k = P[i-1]` or better: `for k in reversed(P)`.
3. Local variable references for tree, blocks.

Also, we can special-case B == 1 (no Fenwick) — probably unnecessary.

An important optimization: the `while bit:` loop with `bit >>= 1` — we could precompute the list of bits? `for bit in bits:` where bits is a precomputed tuple reversed — iterating over a list is faster than shifting. Let's do: `bits = [1 << j for j in range(LOG-1, -1, -1)]` and then `for bit in bits:`. But then `t = pos + bit`. Iterating a precomputed list avoids the shift operation. Probably slightly faster.

Even better: unroll? Hmm.

Alternatively, since B is fixed, the loop count is fixed (LOG iterations). We could write the search as an explicit unrolled sequence for common cases... too messy.

Let me estimate again: per query: LOG iterations (each: list index, compare, maybe subtract, plus loop overhead ~6-8 bytecodes) ≈ 0.15µs each → for LOG=9: 1.35µs. Update loop: ~9 iterations of `tree[j] -= 1; j += j & -j` ≈ 0.12µs each → 1.1µs. Plus pop (0.2µs), plus loop overhead and indexing (~0.5µs). Total ~3.2µs → 1.6s for 5e5. Acceptable-ish.

Could we reduce the update loop? Idea: use a Fenwick where the update is at a "fixed" position... Hmm. Alternative: use a different structure for block counts: a "two-level array" where the update is O(1) and the query is O(sqrt)? Update O(1): maintain `bcnt[b]` (plain counts) and the query needs the prefix sums → O(B) scan. No.

Hmm, alternatively: use a Fenwick but note that the update path for a decrement... it's inherently log(B).

What if B is much smaller, like 64 (LOG=6) with S = 7813? Then: search 6 * 0.15 = 0.9µs, update 6*0.12 = 0.72µs, pop memmove avg 3900 elements ≈ 2µs (memmove at ~2-4 GB/s for 31KB... actually memmove of 31KB from L2 cache: ~1µs). Total ~3.6µs. Similar. 

Hmm what about S = 4096, B = 123, LOG = 7: search 7*0.15=1.05, update 7*0.12=0.84, pop avg 2048 elements = 16KB memmove ~0.5µs. Total ~2.4µs + overhead 0.5 = 2.9µs → 1.45s. 

Let's pick S = 4096? Hmm, but the memmove for large S: CPython list deletion of 16KB — the memmove is very fast (cache-resident) ~ 1-2 GB/ms... Let's estimate memmove throughput ~ 10 GB/s → 16KB / 10GB/s = 1.6µs. Hmm, that's more than I thought. Let's be careful: memmove throughput for L1/L2-resident data is more like 30-60 GB/s. 16KB → ~0.3-0.5µs. OK.

Let me pick S = 2048 as a compromise: B = 245 for n=5e5, LOG = 8. Search: 8*0.15 = 1.2, update: 8*0.12 = 1.0, pop: 8KB avg 4KB → 0.15µs. Total ~2.4 + overhead. ~3µs → 1.5s.

Honestly, the differences are small. Let's use S = 2048, or make it adaptive: S = max(64, int(sqrt(n) * 2))? Let's just use S ≈ 2048 for n ≥ 65536, and smaller for small n. Actually simpler: S = max(1, min(n, 2048))? If n < 2048 then B=1 and everything is in one block — the search loop has LOG=0 iterations (bit = 1<<0 = 1 for B=1: LOG = 1 iteration). Fine.

Hmm, one concern with B=1 for n ≤ 2048: fine.

Another thought: for really large n, maybe use S = 4096. Let me just compute S = max(1, int(n**0.5)) * 2 or something. Let's do: S = 2048 if n > 2048 else n... Actually let's do: 
```
S = 1024
while S < n // 64: S *= 2  # ensure at least 64 blocks? 
```
Meh. Let's simply pick B = max(1, min(n, isqrt(n))) hmm.

Let me think: optimal B ≈ n/S and cost ~ 2*log2(B)*c1 + (S/2)*c2 where c1 ≈ 0.13µs, c2 ≈ 0.05µs per element (0.4 ns/element?). Let's parametrize by B: S = n/B. cost = 2*log2(B)*0.13 + (n/(2B))*0.0004 µs... for n = 5e5: 
- B = 100: 2*6.6*0.13 = 1.72 + (5000/100... wait S = 5000, memmove avg 2500 elements * 0.0004 = 1.0) = 2.72
- B = 250: 2*8*0.13 = 2.08 + (1000 avg 500*0.0004 = 0.2) = 2.28
- B = 500: 2*9*0.13 = 2.34 + 0.1 = 2.44
- B = 64: 2*6*0.13 = 1.56 + (7813/2 = 3900*0.0004 = 1.56) = 3.12
So B ≈ 200-300 is optimal → S ≈ 2000 for n = 5e5. Fine, use S = 2048 (or scale with n: S = max(32, isqrt(n)*2)?). Let's just do: S = 2048 if n >= 2048 else 1... hmm, if n is small (say 100), S = 2048 gives B=1, which is optimal anyway. So S = 2048 constant works? For n = 5e5, B = 245 ✓. For n = 10^4, B = 5 ✓. Fine. Let's use S = 2048. Hmm, but for tiny n the overhead of the block lists is trivial.

Hmm, but wait: there's a subtlety with the initial block creation when B is small and n large: block size 2048 * 245 blocks — creating 5e5 ints total. Fine.

Now, let me reconsider whether there might be an issue with the answer output for large n: `' '.join(map(str, ans[1:]))` — fine.

Let me also handle reading input: the input might have P values spread over lines. `data = sys.stdin.buffer.read().split()` handles it.

Edge case: n=1 → P=[1], output "1".

Let me now write the final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]
    S = 2048
    B = (n + S - 1) // S
    blocks = []
    ap = blocks.append
    start = 0
    for b in range(B):
        end = start + S
        if end > n: end = n
        ap(list(range(start+1, end+1)))
        start = end
    # Fenwick over B blocks, 1-indexed
    tree = [0] * (2*B + 2)
    BIG = 1 << 62
    for i in range(2*B+2):
        tree[i] = BIG
    for b in range(B):
        tree[b+1] = len(blocks[b])
    for i in range(1, B+1):
        j = i + (i & -i)
        if j <= B:
            tree[j] += tree[i]
    bits = []
    v = 1 << (B.bit_length() - 1)
    while v:
        bits.append(v)
        v >>= 1
    ans = [0] * (n + 1)
    ai = n
    for s in reversed(P):   # s is bytes
        k = int(s)
        pos = 0
        rem = k
        for bit in bits:
            t = pos + bit
            tt = tree[t]
            if tt < rem:
                pos = t
                rem -= tt
        blk = blocks[pos]
        val = blk.pop(rem-1)
        ans[val] = ai
        ai -= 1
        j = pos + 1
        while j <= B:
            tree[j] -= 1
            j += j & -j
    sys.stdout.write(' '.join(map(str, ans[1:])))

main()
```

Hmm, `for s in reversed(P)` where P is a list of bytes objects, then `int(s)` per iteration — int() on bytes works in Python 3 ✓ but is a bit slow. Better: `P = list(map(int, data[1:1+n]))` then iterate `reversed(P)`.

Also `bits` as a list, iterate with `for bit in bits:` ✓.

One more consideration: the search loop uses `for bit in bits` — but we could break early... no, all bits are needed.

Let me reconsider the update loop: `while j <= B: tree[j] -= 1; j += j & -j`. 

Total per query: ~8 (search) + ~8 (update) iterations.

Alternatively, here's a micro-optimization: since the tree update for the found block is always "-1 at position pos+1", and the search path... no way to merge.

Hmm, another idea to speed things up: instead of a Fenwick over blocks, use a Fenwick over blocks but with the counts stored... it's fine.

Let me now think about whether we can reduce the LOG by using a different block-level search: e.g., a two-level structure where level 1 = counts of blocks (B entries) and we scan level 1 with C-level ops? Hmm: maintain `bcnt` list of block counts. To find the block for rank k, we need the first prefix ≥ k. If we maintain a cumulative array... 

Alternative: use a Fenwick over "superblocks" where each superblock has ~16 blocks, and scan within the superblock linearly (16 Python steps)? That's 16 + log2(B/16) = 16 + 4 = 20. Worse.

OK, let's finalize. Actually, let me reconsider one more time whether a smarter algorithm exists that avoids order statistics entirely.

Let me think about the problem from the "inversion table" angle once more. We have a_v = v - P_v = number of u < v with u after v. 

Reconstruct the permutation. Classic algorithm (I recall): Let's think about it as: we process values from 1 to N and maintain a "position counter"... 

Hmm, think about the array as built from the front. Let's think about which element is first: The element x at position 1 must have: all other elements after it. Hmm. Let's count inversions: the total number of inversions... 

Alternative: think about the "insert from the front" version: Let's define the process in reverse: B_v = B_{v-1} with v inserted at rank P_v. 

Alternatively, consider the "left-to-right" greedy: the first element of B_N. Let's think about element N: it's inserted at rank P_N into B_{N-1}. So B_N = (first P_N - 1 elements of B_{N-1}) + [N] + (rest). Hmm.

Let's think about the first element of B_N: if P_N = 1, it's N. Otherwise it's the first element of B_{N-1}. Recursively: the first element of B_N = N if P_N = 1, else first element of B_{N-1} = ... So: the first element is the largest v ≤ N such that P_v = 1, considering only v where all P_w ≠ 1 for w in (v, N]... wait: the first element of B_N is: if P_N = 1 → N; else first(B_{N-1}). So first(B_N) = max{v : P_v = 1}? Let's check: first(B_N) = the largest v ≤ N with P_v = 1, if such exists; else 1 (since B_1 = [1]). Because the recursion peels from the top: first(B_N) = N if P_N = 1; else first(B_{N-1}) = N-1 if P_{N-1}=1; else ... So yes! first(B_N) = max{v : P_v = 1} (or 1 if none). 

Hmm interesting, but that's just the first element. Then the rest? After determining the first element m, we know B_{m-1} starts with... hmm, this doesn't directly give the full array.

But it does suggest: the array can be constructed by a recursive/iterative peeling. Hmm, let's think about the second element: B_N without its first element (which is m = max{v: P_v = 1}). Hmm.

Hmm, here's another thought: consider the "suffix" structure. For the sub-problem of B_{m}: hmm.

Actually, let's think about a cleaner recursive structure: Let m = max{v : P_v = 1}. Then m is the first element of B_N. Now, what about the remaining elements? Consider B_m = the arrangement of {1..m}: it starts with m (since P_m = 1 means m is first in B_m). And B_N = B_m with elements m+1..N inserted at various positions. Hmm.

Alternatively: consider the elements {1..m}: their relative order in B_N = their relative order in B_m. And B_m = [m] + (arrangement of 1..m-1). Hmm, and for v < m with P_v > 1: the first element of B_{v}... this recursion seems to give a way to peel the front, but each peel requires a max-scan. Total O(N) with a stack? Let's think: 

Actually, we can compute the whole array by a different recursive decomposition. Let's think about "the last element" similarly: last(B_N) = max{v : P_v = v} (as shown earlier)? Let's double check with sample 1: P = [1,1,2,1]; v with P_v = v: v=3 (P_3 = 2 ≠ 3)... hmm: P_1 = 1 ✓ (v=1: P_1 = 1 = v ✓). P_2 = 1 ≠ 2. P_3 = 2 ≠ 3. P_4 = 1 ≠ 4. So max{v : P_v = v} = 1. But the last element is 1! ✓ (answer 4,2,3,1 → last is 1 ✓). And sample 2: P = [1,2,3,4,5] → all v with P_v = v: 1..5, max = 5 ✓ (last element 5 ✓). And the first element: max{v: P_v = 1} = 1 for sample 2 ✓, and for sample 1: max{v : P_v=1} = 4 ✓ (first element 4 ✓). 

So both ends are easy. Interesting. This suggests a recursive "divide" approach: peel from both ends? Hmm, but the middle requires solving subproblems.

Let's think: is there a recursive structure where the array splits into contiguous parts? Let's think: consider m = max{v : P_v = 1} (the first element). Then, what about elements after m? They form B_N without m, which is... hmm.

Let's think about the element at position 2, etc. Hmm, this might lead to an O(N log N) or O(N) algorithm but complicated.

Let's think about it via the "insert at rank" recursion differently. We have B_v = insert v at rank P_v into B_{v-1}. 

Claim: B_v's first element = max{u ≤ v : P_u = 1}. As v increases, this is non-decreasing! Because the set {u ≤ v: P_u = 1} only grows. So the first element of B_1, B_2, ..., B_N is a non-decreasing sequence of values! Interesting.

Hmm, that means the first elements over the sequence of B_v's are non-decreasing. Since the first element of B_N is the first element of the final array... and the first element of B_{v} is non-decreasing in v.

Hmm, can we exploit this? Think about the array as: the elements that are "first at some point" form a subsequence... Specifically, let v_1 < v_2 < ... be the indices with P_{v} = 1 in increasing order; then the first element of B_{v_i} is v_i. So at step v_i, the first element is v_i. And these v_i's appear in the final array in increasing order of v_i? Since the first elements are non-decreasing and each new "first" is a larger value... In the final array (B_N), the first element is v_k (the largest index with P=1). Then, among the elements that were ever "first", i.e., {v_1, ..., v_k}, their relative order in B_N: is it v_1, v_2, ..., v_k? Since at step v_i, v_i is first, and later elements don't reorder. Hmm, consider two indices v_i < v_j both with P = 1. At step v_j, v_j is first (before everything including v_i). So v_j precedes v_i in B_{v_j} and hence in the final array! So the order of the "P=1" elements in the final array is decreasing: v_k, v_{k-1}, ..., v_1. 

Interesting! So the elements with P_v = 1 appear at the front of the final array in decreasing order of v! Sample 1: elements with P=1: 1, 2, 4 → decreasing: 4, 2, 1 → and indeed the final array starts with 4, 2, ..., and 1 is at the end. Hmm, 4, 2 are at the front and 1 is last. So the "P=1 elements" appear in decreasing order but not necessarily contiguously at the front. Hmm.

OK so this is a "consistency" thing but not a full algorithm.

Let's try yet another approach for speed: maybe use PyPy-style optimizations... not available.

Let me reconsider: maybe I'm overestimating the Python loop cost. Let me estimate a typical loop:

```
for bit in bits:
    t = pos + bit
    tt = tree[t]
    if tt < rem:
        pos = t
        rem -= tt
```
Bytecodes per iteration: FOR_ITER, STORE_FAST (bit), LOAD_FAST pos, LOAD_FAST bit, BINARY_ADD (t), LOAD_FAST tree, LOAD_FAST t, BINARY_SUBSCR, STORE_FAST tt, LOAD_FAST tt, LOAD_FAST rem, COMPARE_OP, POP_JUMP_IF_FALSE, ... plus the "if" body ~4 more ops. Roughly 15-18 bytecodes. CPython 3.11+ is faster (~50-100M bytecodes/s?). Hmm, in CPython 3.8-3.10, maybe 30-50M simple ops/s → 15 bytecodes ≈ 0.3-0.5 µs?! That would be much worse than my estimate.

Hmm, that's concerning. Let's say 0.3µs per search iteration → 8 iterations = 2.4µs, update loop ~10 bytecodes * 8 = 0.2µs each → 1.6µs. Total ~4-5µs per query → 2-2.5s for 5e5. Plus the rest. Hmm.

Maybe CPython 3.11+ is used, which has specialized bytecodes making simple loops ~2-3x faster. Uncertain.

Given the uncertainty, maybe I should think about whether the tests would even be at max size. The problem says N ≤ 5e5. Typically, in these benchmark tasks, the tests are the official ones (including the max-size test). If the time limit is strict, we'd fail regardless of approach in pure Python (unless there's a linear-time trick).

Let me try REALLY hard to find an O(N) or vectorizable approach.

Let me think about the problem again: rank of v among {1..v} = P_v.

Equivalent: a_v = v - P_v = number of u < v with u after v in the array.

Hmm, let's think about the array construction using a "linked list built backwards":

Let's think about where element N goes: at rank P_N in B_N. Hmm.

Think about the reverse: we want to place elements N, N-1, ..., 1 into slots (the P_i-th free slot).

Alternative idea: think of the slots as being determined by a "counter" that we can update with a bit-parallel trick using Python big ints and `int.bit_count()`:

Maintain a big int `mask` where bit p = 1 if position p is free. To find the k-th free position: we need to count set bits from the left/right. Hmm, there's a trick: the k-th set bit can be found via binary search using `(mask & ((1<<m)-1)).bit_count()` — each step costs O(n/64) word operations in C (fast: 5e5 bits = 62KB; masking + popcount ≈ 2 passes over 62KB ≈ maybe 5-10µs). With 19 steps → 100-200µs per query. Way too slow.

Unless we use a hierarchical structure: level-0: 64-bit chunks... 

OK here's another thought: what about processing with `numpy` in a completely different way — a "parallel" simulation? Let's think about whether the process has enough structure to be parallelized.

Hmm, think about the "insert at rank" as a sorting problem: Let's think about the final array as a sequence and try to determine it via a "merge" of sorted runs. 

Idea: Let's define for each element v a value that determines its position among {1..v}: it's P_v. Hmm.

Alternatively, let's think about the inverse: for each element v, define R_v = the set of elements before v. |R_v ∩ {1..v}| = P_v - 1.

Hmm, let me think about the following greedy: build the array from left to right, maintaining a set of "available" elements. At each step, which element can be placed? Hmm, we need a criterion. 

Let's think about it from the "last element" side: the last element is m = max{v : P_v = v}. All other elements precede it. Now remove it: the remaining array is B over {1..N}\{m} with modified constraints? For v ≠ m: c'_v = number of u < v, u ≠ m, with u after v = c_v - [m < v] (m is after v iff m > v... wait m is at the last position, so m is after all others). So c'_v = c_v - [v < m]. Hmm, so the constraints change.

That's an O(N) update per removal → O(N^2). Unless we use a lazy representation...

Hmm. But maybe this suggests an approach with a Fenwick over "counts" — no.

Let me think about the problem as a known AtCoder problem. "Insert i at P_i-th position" — this is ABC 356? Hmm. Let me think... I believe this is from ABC (AtCoder Beginner Contest) problem "Insert" or from a past contest. The intended solution is Fenwick tree + binary search, O(N log N). Given N ≤ 5e5, Python solutions exist for such problems on AtCoder (with 2s limits, PyPy is usually used). Since we must write CPython, we just do our best.

Let me consider using the Fenwick with a smarter approach: maybe we can use the "sortedcontainers" trick with a list of blocks and `bisect`... 

Actually, WAIT. Let me reconsider the reverse-slot approach with a different data structure: a **"sorted list of free slots" maintained as a list of blocks where the block search is done via `bisect` on a cumulative-count array that we keep updated in O(B) with C-level operations**? 

Updating a cumulative array by +1/-1 for a suffix: `cum[i] += 1 for i in range(b, B)` — Python loop O(B). Unless we use numpy: `cum[b:] += 1` on a numpy array of size ~500: that's ~2-3µs (numpy overhead). Hmm, then the query: `idx = np.searchsorted(cum, k)` — another 2-3µs. Total ~6µs. Worse.

Hmm, what about doing the whole thing in a "batch" manner with numpy where we process ALL queries but recompute the Fenwick... 

Hmm, hold on. Let me think about a batch approach more seriously.

**Batch idea**: Process the reverse in chunks of size T. Within a chunk, we have T queries. The free set changes by T removals. If T is small (like 64), we can afford O(T^2) or O(T * something) work per chunk as long as it's vectorized.

Hmm, what if T is large, like 1024, and we do the chunk processing with O(T^2/64) bit-parallel ops? Hmm.

Alternative: think about the structure differently. The queries are "remove the k-th free element". Let's think about the answer positions as a permutation... 

Hmm, here's a classic technique for "k-th free" with offline processing: **parallel binary search / divide and conquer over positions**:

We want to determine, for each query i (from N down to 1), the position p_i. Let's do a D&C over the position range [1, N]:
- solve(queries, lo, hi): the queries in this list are those whose chosen position lies in [lo, hi], and each query has an associated rank k (relative to the free slots at its time).
- Split positions into two halves: L = [lo, mid], R = [mid+1, hi]. For each query, we need to know whether its target is in L or R. The target is in L iff k ≤ (number of free slots in L at that time). Hmm, we need to know the number of free slots in L at each query's time. The free slots in L at query i's time = (all positions in L) - (positions in L taken by queries j > i). 

So: for each query i, let m_i = the number of queries j > i whose position is in L. Then the target is in L iff k_i ≤ |L| - m_i.

So if we recursively solve for R first... but we need to know which queries go to L vs R, which requires knowing m_i, which requires knowing the positions of later queries in L. Circular. Hmm, but note: queries are processed in order i = N down to 1, and we need m_i = # of later (larger i... wait "later" = processed earlier = larger index in the reverse order) queries whose position is in L. So m_i depends on the answers of queries j > i. 

D&C: process the queries in the order i = N..1. Split into L and R. All queries with i > some threshold... hmm, this doesn't decompose cleanly because any query could go to either side.

Standard technique for this: it's like "offline dynamic order statistics" — hard.

OK let me think about yet another idea: maybe use the structure to compute the answer via a **Fenwick-free "counting sort" style approach**:

Hmm, let me think about the following: the answer slot(v) = P_v + (number of u > v with slot(u) < slot(v)). 

Let's define for each v, x_v = slot(v) - P_v = number of larger values placed before v. 

Hmm, what if we process values in increasing order and think about "how many larger values are before v"? Not helpful.

Let me try to think about the problem in terms of a **binary trie over the sequence of P values**? Hmm.

Alright, let me try to think about the actual constant-factor optimization differently: maybe we can reduce the number of Python-level operations by processing with `while` loops that handle multiple bits... 

Alternatively, consider implementing the Fenwick over the full N but using the **"Fenwick with precomputed jumps"**... no.

Hmm, let me reconsider the block approach but replace the Fenwick over blocks with a **linear scan using C-level `sum` and `itertools`**? No.

Hmm, what about this: use blocks with the block-level search done via **binary search over a cumulative array maintained lazily**: 

Idea: maintain the block counts `bcnt` (list of ints) and a "prefix sum cache" that's valid until B_dirty... Each query updates one block count. To find the block for rank k, we scan the counts from the start accumulating — O(B) Python steps. No good. Unless B is small (like 64): then a scan of 64 is worse than 8 Fenwick steps.

OK, accept ~2-4µs per query.

Actually hold on, hold on. Let me reconsider the problem size vs. the practical test data. Let me look at the problem statement again: "N ≤ 5×10^5". Sample tests are tiny. In many of these evaluation harnesses, the tests come from the original contest's test data (which includes a large test). Time limits in this harness might be more lenient (often they run with a generous limit like 10s or use the original limit).

I'll write the most efficient solution I can, and maybe add a fast path for small inputs.

Let me think about micro-optimizations:

1. Avoid the `int()` conversion overhead by parsing all at once: `P = list(map(int, data[1:n+1]))`.
2. Main loop over `for k in P_rev:` where P_rev is a reversed list.
3. Localize `tree`, `blocks`.
4. Precompute `bits` list.
5. For the update, use `while j <= B`.

Another micro-opt: combine the "find block" and the "get value": 

Alternatively, here's a thought: could we avoid the Fenwick update by using a **different decomposition where the block counts are stored in a Fenwick but the decrement is folded into the next search**? No.

Alternatively, use a **Fenwick over blocks with "lazy" updates**: maintain `bcnt` exactly and a Fenwick with periodic rebuild? The search requires accurate counts... Hmm, but here's an idea: maintain the Fenwick counts as "stale" and rebuild every R queries? The search result would be wrong. No.

Alternatively, use a structure with O(1) update and O(log) query: a Fenwick supports both. Fine.

Let me also think about the possibility of using **`array` module** instead of lists for the tree: `array('i')` indexing is slower than list indexing in CPython. Keep lists.

OK, let me write the final solution.

Actually, one more important consideration: maybe I should reconsider the algorithm to reduce the number of Python-level operations per query by using a **hybrid: for the search, use the "block" list with a "cumulative counts" list maintained via a Fenwick**... that's what we have.

Alternatively — hmm, here's a cute idea: **use the fact that positions in a block are contiguous to avoid the inner list**. Instead of a list of free positions per block, use a bitmask per block and `int.bit_count()` to find the k-th set bit... For a block of 2048 bits, finding the k-th set bit via binary search: 11 steps of big-int ops. Worse than list indexing. But the deletion (`mask &= ~(1 << off)`) is O(S/64) words in C — fast. But finding the offset requires the k-th set bit which is expensive. So keep lists.

Hmm, but with a list, we can index directly O(1) ✓ and delete in O(S) memmove ✓. Good.

Let me finalize with S = 1024 or 2048. I'll go with 1024 (B ≈ 489 for n = 5e5, LOG = 9).

Hmm, actually let me reconsider: maybe I should reduce LOG by using bigger blocks, since the memmove is quite fast. Let's do S = 4096 (B = 123, LOG = 7). Memmove: average 2048 elements * 8 bytes = 16KB per query → 5e5 * 16KB = 8 GB of memmove → at 10 GB/s that's 0.8s. Hmm, that's significant. With S = 1024: avg 512 elements = 4KB → 2 GB → 0.2s. With S = 2048: avg 1024 = 8KB → 4GB → 0.4s. 

Fenwick: S=1024 → LOG=9: search 9 + update ~9 = 18 iterations. S=2048 → LOG=8: 16 iterations. S=4096 → LOG=7: 14 iterations.

The difference between 18 and 14 iterations is ~4 * 0.25µs = 1µs per query = 0.5s over 5e5. And the memmove difference is 0.2-0.4s. So it's a wash. Let's use S = 2048.

Hmm, one more idea to cut the update cost: **use a Fenwick over blocks where we do the update lazily by tracking a "pending decrements" per block**? E.g., maintain exact counts in `bcnt` and a Fenwick that's stale by at most D entries... The search needs accurate prefix sums. Hmm, no.

Alternatively: **use a different query structure: "find the block" via binary search on a Fenwick**... same.

OK writing the code now.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    Pl = list(map(int, data[1:1+n]))
    S = 2048
    B = (n + S - 1) // S
    blocks = []
    apb = blocks.append
    st = 0
    for _ in range(B):
        en = st + S
        if en > n:
            en = n
        apb(list(range(st+1, en+1)))
        st = en
    size = 2*B + 2
    BIG = 1 << 62
    tree = [BIG] * size
    for b in range(B):
        tree[b+1] = len(blocks[b])
    for i in range(1, B+1):
        j = i + (i & -i)
        if j <= B:
            tree[j] += tree[i]
    bits = []
    v = 1 << (B.bit_length() - 1)
    while v:
        bits.append(v)
        v >>= 1
    ans = [0] * (n + 1)
    label = n
    tr = tree
    bl = blocks
    for k in reversed(Pl):
        pos = 0
        rem = k
        for bit in bits:
            t = pos + bit
            tt = tr[t]
            if tt < rem:
                pos = t
                rem -= tt
        b = bl[pos]
        val = b.pop(rem - 1)
        ans[val] =
</thinking>

