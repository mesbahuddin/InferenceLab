<thinking>
We need to insert element i at position P_i. Doing this naively with a list is O(N^2) — too slow for N=5e5.

Standard trick: process in reverse. Think of it as: the final position. Actually a common approach: process i from N down to 1, and think about where element i goes. Alternative approach: use a balanced BST / order-statistics tree.

Classic solution: Since element i is inserted at position P_i among elements 1..i. Consider processing from i = N down to 1: element i is at some final position... hmm.

Better known approach: Let's think in terms of "final answer". Let's define we build the answer from the last element backwards. Actually there's a neat trick: think of it in reverse order. When we insert i at position P_i in array of size i-1, the elements after position P_i shift right. In the final array, the relative order of elements is determined... Let's think of a BIT approach: process i from N downto 1. The array A has N elements at the end. Element i occupies some position. Hmm.

Alternative: use the approach where we insert from the end: Consider processing i = N, N-1, ..., 1 and maintain a structure of the array of elements 1..i in "compressed" positions? Hmm.

Standard known technique for this problem (AtCoder ABC ... "Insert i at P_i-th position"): Use a balanced tree with order statistic, e.g., implement a treap or use sorted list with bisect and "fractional keys"? With N=5e5 in Python, we need efficiency.

Let me think about a clever trick. Actually there's a known simple approach:

Note that inserting i at position P_i. Think of the final array. Consider the elements in reverse: element N is inserted last. Hmm.

Alternative approach: think backwards. Build the array by processing i from N down to 1, removing. Actually consider: reverse the operations. Final array A of size N. Remove element N: it's at some position — but we don't know.

Let's think differently. Define f(i) = final position of element i? Insertions move things.

Let's think about the "insert at position" as: element i is inserted before exactly P_i - 1 elements among {1,...,i-1} at the time of insertion. But elements inserted later (j > i) may go before it.

Hmm, consider the final array. Element i's neighbors: right after insertion, the elements at positions ≥ P_i in the current array A_i shift right. Those are exactly the elements that were placed after position P_i at time i. Later insertions of j > i may be inserted before or after.

Alternative known solution using BIT: process i from 1 to N, maintaining a BIT over positions 1..N? No, we don't know final positions.

Actually there's a trick: process in reverse order i = N down to 1, and the final array positions... Let me think: at the end, the array is determined. Let's think about the sequence of operations reversed: starting from A_N (full array), removing element N gives A_{N-1}, which must be obtained by inserting N-1 at position P_{N-1}. Hmm, this doesn't directly help.

Let me think about the standard efficient approach: Use a balanced BST (treap) with split/merge. In Python, N=5e5 treap with recursion is slow. But we can use an iterative approach.

Another approach: Use the "sqrt decomposition" with a list of blocks (list of lists) and bisect. Insertion into block is O(sqrt(N)) amortized with splitting. N=5e5 → block size ~700, 5e5 insertions each O(block size) list insertion ~ 700 operations per insertion = 3.5e8 element moves... but list insert is C-level memmove, so ~3.5e8/8 bytes memmove — actually memmove is very fast, ~1e9 bytes/sec... 3.5e8 element moves of pointer size 8 bytes = 2.8 GB memmove, that's about 1-3 seconds. Plus Python overhead for finding the block: we need a Fenwick tree over block sizes to find which block, O(log) per op. Hmm, doable but complex.

Better: there's a neat offline solution. Let me think again.

Known problem: AtCoder ABC 316? Hmm. Actually I recall "ABC 359?" Let me think about the reverse trick properly.

Trick: Reverse thinking — process i from 1 to N but decide the final positions. Let me think of the final array as positions 1..N. 

Observation: When we insert i at position P_i, everything from P_i onward shifts right by one. So consider the relative order of elements. Let's define the final sequence. 

Think of it in reverse: consider building the array by deciding element positions from the last inserted to first? Element N is inserted last at position P_N in the array of N-1 elements (which is A_{N-1}, the array before final insertion). So element N is at final position P_N... no wait, the array A_{N-1} equals A_N without element N, and A_N = insert(N, P_N). So A_N's first P_N - 1 elements are exactly A_{N-1}'s first P_N - 1 elements.

Hmm, so: A_N = (first P_N -1 of A_{N-1}) + [N] + (rest of A_{N-1}).

Similarly, A_{N-1} = insert(N-1, P_{N-1}) into A_{N-2}. So A_{N-2}'s first P_{N-1}-1 elements are A_{N-1}'s first P_{N-1}-1 elements.

So we can determine recursively from the front! Let's define: we know A_N. We know a prefix of A_N. Specifically, the prefix of A_N of length P_N - 1 equals prefix of A_{N-1} of length P_N -1. Then A_{N-1} = prefix(P_{N-1}-1) + [N-1] + rest.

So: Let's compute Q_i = number of elements in the final array that come before element i... Hmm. Let's define: we want to figure out the final array. Let's process i = N down to 1. We know that the final array A_N has a known prefix? Let's think in terms of positions.

Let's think of it as: we determine the final array from the front, deciding element by element? Let's see: element N is at position P_N in A_N. Then element N-1 is at position P_{N-1} in A_{N-1}, and A_{N-1} is A_N with N removed. Hmm, so if we know the position of N in A_N, then positions of elements before N in A_N correspond... Actually: elements in A_N at positions 1..P_N-1 are the same as A_{N-1} at positions 1..P_N - 1. If P_N - 1 ≥ P_{N-1}, then element N-1 is at position P_{N-1} in A_N too. But if P_N - 1 < P_{N-1}, then... we'd need to find where element N-1 sits.

Hmm, this suggests: process i from N downto 1, maintaining a "cursor". Let c_N = P_N (position of N in final array). Then A_N with N removed = A_{N-1}. Element N-1 is at position P_{N-1} in A_{N-1}. In A_N, positions: all elements after position P_N-1 shift by +1. So the position of N-1 in A_N = P_{N-1} if P_{N-1} ≤ P_N - 1, else P_{N-1} + 1.

Wait more carefully: A_{N-1} = A_N minus element at position c_N = P_N. Position of element x in A_{N-1} = (position in A_N) if pos < P_N, else pos - 1. Inverse: position in A_N = pos if pos ≤ P_N - 1... Let's define: for element y with position p in A_{N-1}, position in A_N = p if p < P_N, else p+1. So position of N-1 in A_N = P_{N-1} if P_{N-1} < P_N else P_{N-1}+1. Hmm, but this holds only if P_{N-1} is valid, i.e., 1 ≤ P_{N-1} ≤ N-1.

Then continuing: A_{N-2} = A_{N-1} minus element N-1. The position of element N-2 in A_{N-2} is P_{N-2}, and in A_{N-1} it's P_{N-2} if P_{N-2} < c_{N-1} else P_{N-2}+1, where c_{N-1} is position of N-1 in A_{N-1}.

So we can process backwards: maintain position c_i of element i in the final array. Then:

c_i for i = N: c_N = P_N.

For i < N: we know c_{i+1} (position in final array), and we want position of element i in A_{i+1}? Hmm, careful. Let's define c_i = position of element i in the final array A_N. We want to compute c_{i} given c_{i+1}, ... but c_{i+1} is in final array which includes elements > i+1, so the relation isn't a simple shift.

Let's redo: A_N, remove element N → A_{N-1}. Remove N-1 → A_{N-2}. Etc. So A_i is the final array with elements i+1..N removed. Position of element i in A_i is P_i. And in A_{i+1}, position of element i is some q_i. Then relation: In A_{i+1}, position of element i: since A_i = A_{i+1} minus element at position P_{i+1}, we have: position in A_{i+1} = P_i if P_i < P_{i+1}, else P_i + 1.

So we can compute positions in A_{i+1} for element i, from P_i and P_{i+1}. Let's denote pos_i^{(i+1)} = position of element i in array A_{i+1} = P_i if P_i < P_{i+1} else P_i + 1.

Hmm, but we need the final position. To get final position of element i, we need to know how many of the removed elements (i+1..N) are before it. Hmm.

Alternatively: process from the back to determine the final array as follows: We know positions in A_{i+1} for elements 1..i. Let's think of building the final array by knowing, for each i, the position of element i relative to the "known prefix structure".

Let's define a different approach: Let's think of the final array as being determined by inserting from N down to 1 in reverse: A_N = insert(N into A_{N-1} at P_N). If we know A_{N-1} fully with positions, we get A_N.

Alternatively think of it as: process i from N downto 1, maintaining a sequence of "slots". Hmm.

Let's think of another well-known approach: Since P_i ≤ i, the answer can be computed with a BIT if we think of "the final position of element i is P_i + (number of j > i inserted before i)". Hmm.

Actually, here's a cleaner recursive way. Let's think about the final array and reconstruct it backwards from the end.

Claim: The last element of A_N is... Let's see. A_N = insert(N, P_N) into A_{N-1}. The last element of A_{N-1}: A_{N-1} = insert(N-1, P_{N-1}) into A_{N-2}. The last element of A_{N-2} is determined recursively... Base: A_1 = [1]. Last element of A_{N-2}: A_1's last element is 1... Actually A_2 = insert(2, P_2) into [1]: either [2,1] or [1,2]. The last element of A_i: if P_i = i, then A_i ends with i; else A_i ends with the same last element as A_{i-1}.

Hmm, that gives the last element easily but not general.

OK let's think about the structure: the standard efficient approach is a balanced BST or the "reverse BIT" trick. Let me think about the reverse-BIT trick more concretely.

Alternative approach that I recall: Use a Fenwick tree indexed by "final positions" — process i from N downto 1 and place element i in the (P_i)-th... no.

Hmm, let's think again. Actually there's a neat approach: process i from 1 to N. Think of the array of positions 1..N in the final array (all initially unknown). Hmm.

Let me think about it as a "insert into list" problem solved by using a linked-list-with-order approach: Since P_i ≤ i and we insert i at position P_i, we can think of it as choosing a "gap" among the current elements. 

Another idea: think of it in reverse order (from N down to 1) and use the fact that element i's position in the final array is at least P_i. Hmm.

Let me just think about the sqrt-decomposition solution, which is straightforward and robust:

- Maintain blocks: a list of lists (chunks), each of size ~ B, plus a Fenwick tree (or just a list of sizes maintained with prefix sums? we need to find block index by cumulative count → use Fenwick tree with binary lifting search, O(log(#blocks))).
- To insert value i at position P_i: find the block b such that cumulative size of blocks before b < P_i. Find offset within block. Insert into that block's list. If block size exceeds 2B, split.
- At the end, flatten.

Cost: Fenwick search O(log M) with M ≈ N/B + splits ≈ 5e5/700 ≈ 715 → log ≈ 10 steps, times 5e5 = 5e6 Python operations — that's maybe 3-5 seconds in Python. Hmm, that's slow-ish. Plus list.insert memmove.

Alternatively, a different data structure: use a "list of blocks" but do the block index search with a simpler method. Hmm.

Alternatively, think about a much smarter algorithm. Let me think harder about the offline structure.

Idea: Reverse the process. Consider the final array A of size N. Let's remove elements in order N, N-1, ..., 1. When we remove element i, we get A_{i-1}. The relation: A_i = A_{i-1} with i inserted at P_i. So in A_i, the element i is at position P_i. If we know A_i as a list, then A_{i-1} = A_i without element i. But we need to know A_i to know... we know A_N, and we know element N is at position P_N in A_N. So A_{N-1} = A_N with the element at position P_N removed! Yes! Because A_N = insert(N, P_N) into A_{N-1} means element N is at position P_N in A_N, and removing position P_N gives A_{N-1}.

So: start with... wait, but we don't have A_N. We need to build it. Hmm, but we can go the other direction: we know A_1 = [1] and build up. But building up requires knowing positions in a growing list.

OK here's the thing: we know A_N's structure partially. Let's think forward with a "position map" approach: We know that A_i's positions. The final answer requires knowing all positions.

Hmm, here's a thought: Let's compute for each i, the number of elements before i in the final array, call it c_i (so position = c_i + 1). 

Element i is inserted at position P_i in A_i. Elements before i in A_i are a subset of {1,...,i-1}. Then elements j > i get inserted, some before i, some after.

Consider the process in reverse as an operation on a sequence. Let's think about where element i ends up relative to element j for i < j. Element j is inserted at position P_j in A_j. In A_j, element i is at some position q (depends). If P_j ≤ q, then i ends up after j (at least locally); if P_j > q, i ends up before j. But later insertions could change... no! Later insertions don't change relative order of i and j. So relative order of i and j in the final array: determined at the time j is inserted. i is before j iff position of i in A_j < P_j.

Position of i in A_j: A_j contains elements 1..j. i's position in A_j = P_i + (number of k with i < k ≤ j that are before i in A_j)... this is circular.

Let's define: for i < j, let's define the relation R(i,j) = 1 if i is before j in final array.

Alternative: Let's define f(i) = position of i in A_i = P_i. And position of i in A_j for j > i.

Hmm. Let's think about this: define g_j(i) = position of element i in A_j for i ≤ j. g_j(i) = g_{j-1}(i) if g_{j-1}(i) < P_j else g_{j-1}(i)+1.

So g_j(i) = P_i + #{k : i < k ≤ j-1... } hmm, more precisely g_j(i) = P_i + #{k: i<k<j, and g_k(i) ≥ P_k}? Wait let's verify: each insertion of k (i < k ≤ j) increments position of i by 1 iff position of i in A_{k-1} ≥ P_k.

So define for each k, the "shift indicator" s_k(i) = 1 if position of i in A_{k-1} ≥ P_k.

Then g_j(i) = P_i + sum_{k=i+1}^{j} s_k(i).

Hmm, and s_k(i) = 1 iff g_{k-1}(i) ≥ P_k.

This is complicated but maybe there's a pattern. Let's think: as i increases... Hmm.

Let's think about it differently: think of the reverse deletion process. Start from the final array A_N. We know element N is at position P_N. Then A_{N-1} = A_N \ {position P_N}, and element N-1 is at position P_{N-1} in A_{N-1}. Hmm, this tells us where element N-1 was in A_N: at position P_{N-1} if P_{N-1} < P_N, else P_{N-1}+1. Then A_{N-2} = A_{N-1} \ {pos of N-1}, and element N-2 is at position P_{N-2} in A_{N-2}, etc.

So: this gives a way to reconstruct the final array if we knew one element's full position info. Actually here's the thing: this reverse process tells us: in A_N, element i is at position (P_i adjusted by the shifts from removing elements N, N-1, ..., i+1). Specifically, position of element i in A_N = P_i + (number of elements k > i that are before element i in A_N)... circular again.

Hmm wait, actually no! Let's do it: In A_{i}, element i is at position P_i. Going up: A_{i+1} = A_i with i+1 inserted at P_{i+1}. Position of element i in A_{i+1} = P_i if P_i < P_{i+1} else P_i + 1. Note this only depends on P_i and P_{i+1}! Great.

Then A_{i+2} = A_{i+1} with i+2 inserted at P_{i+2}. Position of element i in A_{i+2} = (pos of i in A_{i+1}) if that < P_{i+2}, else that + 1.

So the final position c_i = P_i + sum_{k=i+1}^{N} [pos of i in A_k ≥ P_k]... wait let me redo:

pos of i in A_{k} for k ≥ i: p_i^{(k)}. p_i^{(i)} = P_i. p_i^{(k)} = p_i^{(k-1)} + 1 if p_i^{(k-1)} ≥ P_k else p_i^{(k-1)}.

And c_i = p_i^{(N)}.

So the recurrence only involves the sequence p_i^{(i)}, p_i^{(i+1)}, .... So computing c_i requires simulating from k=i to N — O(N) per element. Too slow naively, but maybe there's structure.

Note p_i^{(k)} is non-decreasing in k and increases by at most 1 each step. p_i^{(k)} = P_i + (number of steps among i+1..k where p was ≥ P at that time).

Note that p_i^{(k)} ≥ P_i always. The increments happen when p_i^{(k-1)} ≥ P_k, i.e., when P_k ≤ p_i^{(k-1)}.

Hmm. Since P_k ≤ k, and k increases... Let's think: is there a monotonic structure? 

Alternative known approach for this exact problem: I recall an AtCoder problem "ABC 337? / ABC 353?" Hmm. Let me think about "Insert i as P_i-th element" with N up to 5e5 — I think it's from ABC (maybe "ABC 372 F"? no). The intended solution is probably a BIT with binary search over a different formulation. Let me think about that formulation.

Formulation attempt: Think of the process in reverse. The final array A_N. Consider positions. Actually here's a classic trick for "insert at position" with reverse processing: 

Process i from N downto 1. Consider the final array positions 1..N, all free. Element i is at position P_i in A_i, i.e., among elements 1..i, element i is the P_i-th. Elements greater than i will be inserted later, potentially before i.

Hmm, think of the array as final positions 1..N and we fill them by processing i from N downto 1: element N is placed at position P_N... no, we don't know.

Alternatively, think in terms of: at the time we insert i, the array has i elements. In the final array of size N, these i elements occupy some positions. Hmm.

Let me try yet another approach: A "treap"/balanced BST is the straightforward way. Or use the sqrt decomposition. Or use a clever Python trick: 

Python trick idea: use a list and do the insertion in a way that avoids O(n) moves? Not possible with a plain list.

But wait — maybe there's an approach using sorting. Let's think about the structure more.

Let me think about the relative-order characterization. For i < j, i is before j in final array iff p_i^{(j-1)} < P_j.

Let's define the "gap" structure. Hmm, let's think of the sequence P_1, P_2, ..., P_N. 

Let's consider a simpler way to think: Let's think about the final array as a permutation. Let's try small examples to find a pattern.

Example: P = [1,1,2,1] → answer 4 2 3 1. Positions: element 4 at pos 1, element 2 at pos 2, element 3 at pos 3, element 1 at pos 4.

Let's compute p_i^{(k)}: For i=1: P_1=1. p_1^{(1)}=1. k=2: P_2=1, p=1 ≥ 1 → p=2. p_1^{(2)}=2. k=3: P_3=2, p=2≥2 → 3. k=4: P_4=1, 3≥1 → 4. c_1=4. ✓.
For i=2: P_2=1 → p^{(2)}=1. k=3: P_3=2, 1<2 → stays 1. k=4: P_4=1, 1≥1 → 2. c_2=2 ✓.
For i=3: P_3=2. k=4: P_4=1, 2≥1 → 3. c_3=3 ✓.
For i=4: c_4=P_4=1 ✓.

Great, matches.

Now, is there a faster way to compute c_i for all i? Note c_i = P_i + #{k in (i, N] : p_i^{(k-1)} ≥ P_k}.

Hmm. Note that p_i^{(k-1)} = P_i + (number of increments so far). The condition p_i^{(k-1)} ≥ P_k.

Idea: think of it as a "stack"/"merge" structure. Hmm.

Alternatively, here's another thought: consider processing in reverse order to build the final array directly using a different characterization. 

Let's think about it this way: In the final array, consider scanning from the end. Hmm.

Alternatively, think about the problem as: the answer is determined by a "Cartesian tree"-like structure.

Let me think about a totally different, simpler approach that's known: process from i = N downto 1, maintaining a list where we insert element i at position ... Let's check with example: P = [1,1,2,1], answer = [4,2,3,1].

Reverse process: we want to build the final array. Start with element 1? Hmm: We know element N is at position P_N in the final array. Then... Let's think: build the array from the "inside out": 

Since c_i depends on p_i^{(i)} = P_i and the subsequent P values, maybe we can process i from N downto 1 and maintain a data structure representing the array A_i as "abstract positions". Hmm, here's an idea: think of the final array as having N slots, and A_i occupies slots... 

Actually here's a cleaner idea: Let's do the reverse-deletion view. Final array A_N has N slots (positions 1..N), initially all unknown. We know element N is at position P_N. Then we remove it, and element N-1 must be at position P_{N-1} in the resulting sequence of N-1 remaining slots... but which slots are those? The remaining N-1 positions in increasing order. If P_{N-1} < P_N, element N-1 is at slot P_{N-1}. Else at slot P_{N-1}+1. Then continue. So we can compute positions of all elements: this is exactly the same as forward computation of c_i? Let's see:

Process k = N, N-1, ..., 1. Maintain a set S of "free slots" (positions not yet assigned), initially {1..N}. For k = N down to 1: element k is at the P_k-th free slot in S? Let's check with example.

Hmm, is that right? In A_N, element N at position P_N — that's the P_N-th free slot (all N slots free) → position P_N = 1 ✓. Remove slot 1. S = {2,3,4}. Element N-1 = 3 should be at P_3 = 2. The 2nd free slot is 3. But actual c_3 = 3. ✓ (c_3 = 3). 

Then remove slot 3. S = {2,4}. Element 2 at P_2 = 1 → 1st free slot = 2. Actual c_2 = 2 ✓. Remove slot 2. S={4}. Element 1 at P_1 = 1 → 4. c_1 = 4 ✓. 

So the algorithm: process k from N downto 1, assign element k to the P_k-th free slot among the remaining free slots (a Fenwick tree / order-statistic structure). This is the classic reverse trick!

Wait, but I need to double check the logic. The claim: A_N with element N removed = A_{N-1}. And A_{N-1} with element N-1 removed = A_{N-2}, etc. And element k is at position P_k in A_k. In A_k, the elements are 1..k. The positions in the final array (A_N): the free slots after removing elements N, N-1, ..., k+1 (in that order) correspond exactly to the elements 1..k arranged in A_k. So element k is at the P_k-th free slot. ✓ 

So the algorithm is: maintain a Fenwick tree over 1..N with all ones. For k = N downto 1: find the position pos such that the prefix sum equals P_k (i.e., the P_k-th free slot), assign answer[pos] = k, and remove pos (set to 0).

This is O(N log N) with a Fenwick tree, and the "find k-th" via binary lifting is fast. In Python, N=5e5 with a Fenwick tree binary-lifting search: each search is about log2(5e5) ≈ 19 iterations. 5e5 * 19 = 1e7 operations — maybe 5-10 seconds in Python. Hmm, too slow possibly. Need to optimize.

We can use a different approach: since we remove elements one by one, we could use a different structure. Let's think about how to find the P_k-th free slot efficiently.

Alternative: Since we process k from N downto 1 with P_k ≤ k, and P_k ≤ k... hmm, is there a pattern? The number of free slots at step k is k. P_k ≤ k so always valid.

Hmm, can we do it with a simpler approach? Let's think about the sqrt decomposition again but with the "free slot" perspective: maintain a list of blocks of free slots. Or maintain a sorted list of free slots... 

Alternative: We can use the "forward" insertion approach with sqrt decomposition on the array itself. Which is easier?

Let me think about the Fenwick approach optimized. Standard Fenwick "find k-th element" using bit-masking:

```python
def find(k):  # find smallest pos with prefix sum >= k
    pos = 0
    rem = k
    bit = highest power of two <= N
    while bit:
        npos = pos + bit
        if npos <= N and tree[npos] < rem:
            pos = npos
            rem -= tree[npos]
        bit >>= 1
    return pos + 1  # pos is 1-indexed... 
```

Actually standard: returns pos+1 where pos is the largest index with prefix sum < k. Then update tree at pos+1 by subtracting 1.

In Python, an inline loop for 5e5 iterations × 19 = 1e7 loop iterations. Each iteration has a few operations. Probably ~5-8 seconds. Time limit for AtCoder is usually 2s but often the judge here might allow more. Let's find a faster approach.

Optimization ideas:
1. Use the fact that after finding the position, we update. Both are Fenwick ops.
2. Use a hierarchical/blocked structure with pure Python lists and minimal overhead.

Alternative approach with better constant: Use a "sorted list of free slots" via the sqrt decomposition where each block holds free slots in a sorted manner... Hmm.

Alternative: Since we need the P_k-th free slot, and we remove slots — this is like a "reverse delete k-th". 

Hmm, another idea: use a different formulation that allows a simple O(N log N) with C-level operations, e.g., using numpy? Hmm, hard because it's sequential.

Idea: Use a bitset (Python int) to represent free slots! The P_k-th free slot: we need to find the position of the P_k-th set bit. That's a hard operation with big ints, but there might be tricks: e.g., using binary search over prefix counts computed via popcount of shifted values. Each popcount of a big int of 5e5 bits = 62KB → too slow (5e5 iterations × 62KB operations = way too slow).

Hmm. But we can do a hierarchical bit approach: maintain levels. Level 0: bitset of 5e5 bits as chunks... 

Actually, let's reconsider: maybe use the block decomposition where block size is like 1024 or use a two-level structure:

Two-level: split 1..N into blocks of size B. Maintain count of free slots per block in a list. For query k: find block by scanning? No, scanning is O(N/B) per query = 5e5/700 ≈ 715 per query → 3.5e8 total. Too slow.

Use a Fenwick over blocks only (size N/B ≈ 700, log ≈ 10) plus within-block search. Hmm, same as Fenwick over all.

Alternatively: three-level structure. Level counts small. Hmm.

Let me reconsider the Fenwick implementation for speed. A common fast Python Fenwick "find kth" implementation:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:1+n]))
    tree = [0]*(n+1)
    # initialize tree with all 1s: tree[i] = i & -i
    for i in range(1, n+1):
        tree[i] = i & (-i)
    LOG = n.bit_length()  # highest bit
    ans = [0]*(n+1)
    for k in range(n, 0, -1):
        p = P[k-1]
        # find k-th
        pos = 0
        rem = p
        bit = 1 << (n.bit_length()-1)
        while bit:
            npos = pos + bit
            if npos <= n:
                t = tree[npos]
                if t < rem:
                    pos = npos
                    rem -= t
            bit >>= 1
        pos += 1
        ans[pos] = k
        while pos <= n:
            tree[pos] -= 1
            pos += pos & (-pos)
    sys.stdout.write(' '.join(map(str, ans[1:])))
main()
```

The inner loops: find loop ~19 iterations, update loop ~19 iterations (average maybe ~ log? Actually update loop iterates about log(n) times on average... for Fenwick update from pos upward, the number of steps is at most log2(n) but on average ~ small? Actually the number of steps in `pos += pos & -pos` until exceeding n: it's roughly the number of "zero bits" traversal — on average about log2(n)/... hmm, for random pos it's about log n in worst case but average maybe ~ 2? Let's think: starting at pos, each step adds the lowest set bit. The number of steps to exceed n. Since n = 2^19-ish, and each step at least doubles... Actually adding lowbit: pos increases by at least 1 each step. The number of steps equals the number of times you can add lowbit before exceeding n. On average, I think it's around log2(n)/1 ... hmm. Let's consider pos=1: 1→2→4→8→...→2^19 → about 20 steps. pos = odd large: e.g., pos=3: 3→4→8→16→... So worst case ~20, best case 1 (if pos > n... no). Average is probably around 10-20. Hmm.

Total: 5e5 × (19 + ~15) = 1.7e7 loop iterations with several bytecode ops each. In CPython, roughly 50-100 ns per simple loop iteration → 1-2 seconds. Might be acceptable? Risky.

Can we do better? Let's think about using the array-based approach with numpy for the "find" using cumulative sums? Sequential dependency prevents that.

Alternative: Let's revisit — maybe there's a smarter characterization that yields an O(N) or O(N log N) with simple operations.

Hmm, think about the reverse process: find P_k-th free slot for k = N downto 1.

Observation: P_k ≤ k and free slots count = k. Hmm.

Let's think about the forward insertion process differently. When we insert i at position P_i, we insert into the array. Think of the final array as built... 

Alternative idea: Use a balanced BST implemented as a "treap" with arrays — too slow in Python.

Another idea: Use the `sortedcontainers`-style but that's O(N log N) with big constants too. Actually, using `sortedcontainers.SortedList` for the free slots: `sl.pop(P_k - 1)` — that's O(log n) but implemented in Python... ~ several µs each. 5e5 × maybe 3µs = 1.5s. Hmm, but sortedcontainers is available on AtCoder. But here the judge is generic. Let's not rely on it.

Hmm, let's think about whether we can vectorize.

Alternative approach: Let's think about a divide-and-conquer / merge-sort-like method.

Actually, wait. Let's reconsider the problem from the "relative order" angle. Maybe there's a neat characterization.

For i < j: i is before j iff p_i^{(j-1)} < P_j where p_i^{(j-1)} = P_i + #{k: i<k<j, p_i^{(k-1)} ≥ P_k}.

Hmm complex.

Let me think about the "free slot" algorithm more and see if there's a pattern making it O(N α) or vectorizable.

k from N down to 1, P_k ≤ k, find P_k-th free slot in the set of free slots (initially all 1..N, we remove the found slot each time).

Let's think about what happens: at step k, we have k free slots. We pick the P_k-th. Then continue with k-1 slots.

Hmm, this is like a "random removal" process. I don't see an obvious closed form.

Let's think about the alternative forward view with a balanced structure but exploiting something: P_i ≤ i means the insertion position is at most the current length. Hmm, no help.

Let me consider performance more concretely and try to optimize the Fenwick approach in pure Python.

Optimization 1: Combine the "find" and "update" into one pass. Actually, the standard trick: after finding pos via binary lifting, we then do the update. We could combine: during the descent, we accumulate. There's a known trick where you do the descent and simultaneously update the tree along the path. Let me recall:

The find-kth descent: pos starts 0, bit from high to low. At the end, pos+1 is the answer. The update needs to decrement tree at pos+1 and all ancestors. During the descent, we visited nodes pos that we didn't advance to... Hmm, the nodes on the update path are pos+1's ancestors, which are different from descent nodes. There is a trick to combine but it's fiddly.

Alternative optimization: Use a different order: Instead of Fenwick with all-ones and removal, we can think in the forward direction: we insert elements into the array; equivalently, we can compute using the reverse-slot method. Let's think about whether the reverse-slot method can be done with a simpler structure like a linked list with "skip pointers" — no.

Hmm, let me think about a "bucket" approach specialized: since we need the P_k-th free slot and P_k ≤ k = number of free slots. 

Idea: use two-level with block size ~ 512 or so, and maintain block counts in a Python list, and do the block scan using... we need a fast "find block with cumulative count ≥ k". 

We could use a Fenwick over blocks (size ~1000 for B=512), so log2(1000) = 10 steps for the block search, then within a block of 512 free slots, we need to find the P'-th free slot in that block: with a bitset per block represented as a Python int, we can do... finding the k-th set bit in a 512-bit int: use `int.bit_count` on masked pieces, or convert to bytes and use a precomputed popcount table... Alternatively, scan the block's slots: for each slot in order, check if free: O(B) = 512 per query → 2.5e8 total. Too slow.

Better: within a block, maintain a bitset int and use binary search over prefix counts via bit_count of masked values: finding k-th set bit in a 512-bit integer: we can do a binary-lifting style with shifts: 
```
x = bits  # int
pos = 0
rem = k
b = 256
while b:
    hi = x >> (b - ... )
```
Hmm, this involves big-int shifts of 512-bit numbers (8 words) — cheap-ish but still Python-level loop of 10 iterations.

That doesn't beat the plain Fenwick.

OK let's estimate the Fenwick approach cost more carefully. Total inner loop iterations: descent is exactly n.bit_length() iterations of the while loop (fixed, ~19-20 for N=5e5, since we loop from high bit down to bit=1). Wait, we could reduce: we could set the starting bit to the highest power of 2 ≤ n. So iterations = floor(log2(n)) + 1 ≈ 20.

Update loop: `while pos <= n: tree[pos] -= 1; pos += pos & -pos`. The number of iterations: Let's think for n = 2^m - 1 or general. Average number of iterations ≈ ? For pos random in 1..n, the path length. Let's compute: the path from pos follows adding lowbit. Number of steps until > n. Hmm, I'd estimate average around 10 for n = 5e5. Let me just estimate total = 5e5 × 30 = 1.5e7 iterations. Each iteration: maybe 5-8 bytecodes → 1e8 bytecodes → ~3-5 seconds in CPython. Hmm, that's too slow for a 2-second limit, but maybe the judge here is lenient. Let's try to be safer.

Alternative: implement using numpy with a different algorithm — a parallel/batched approach?

Hmm, think about a completely different algorithm with vectorizable structure.

Idea: Divide and conquer on values? Let's think about the forward process: insert 1..N in order. 

Think about the final array. Hmm.

Alternative approach: The "free slot" process is equivalent to: for k=N..1, select the P_k-th remaining. 

Hmm, what about a different decomposition: process in blocks of k. Between blocks, we can do a bulk operation with numpy? Let's think: 

Suppose we process k from N down to N-B+1 in a batch of size B. During this batch, the free-slot set shrinks by B elements. The queries interleave with removals, so we can't batch them directly... but we could: for a batch, first compute the selections as if no removals happen within the batch, then correct? Not straightforward.

Alternatively, use the structure: We need order statistics on a shrinking set. 

Hmm, what about using a Fenwick tree implemented with numpy where we process a whole batch: For a batch of B queries (removals), we can do: process them one at a time but with the Fenwick tree operations vectorized? No, sequential.

OK here's another thought: maybe use the fact that a plain Python list insertion approach with the array itself (sqrt decomposition on the actual array) might be fast because list.insert is C-level memmove and the per-element Python overhead is just the block search.

Sqrt decomposition on the actual array:
- blocks: list of lists, each ≤ B elements (split when exceeding 2B).
- sizes: Fenwick over blocks or just a simple list of cumulative sizes? To find the block containing the P_i-th element, we need prefix sums. If we maintain a Fenwick over blocks (#blocks ≈ N/B + something), search is O(log(N/B)).

With B = 1000, #blocks ≈ 500+ (could be up to ~N/B... let's see: we insert N items, each insertion may split when block > 2B; total splits ≈ N/(B) ... roughly the number of blocks stays around N/B or a bit less). log2(500) ≈ 9. So descent ~9 iterations + update ~9 iterations = 18 per query, similar to before. Plus list.insert of ~1000 elements (fast memmove). So similar cost. Not better.

Hmm. What about avoiding the Fenwick entirely by using a different trick: maintain the array as a list of blocks and a list of block sizes; for finding the block, use a linear scan over block sizes with... Python's `itertools.accumulate`? Too slow per query.

Hmm, what about this: maintain cumulative counts in a Fenwick but with a smaller depth via a two-level structure where level-1 has ~sqrt(#blocks) groups? Meh.

Let me reconsider: maybe there's an O(N) or near-O(N) algorithm.

Let me look at the structure of the reverse process again:

free = [1..N]; for k=N..1: pos = kth free slot where k-th means the P_k-th; remove it.

Equivalently in forward terms: element i is placed... Let's define the final position c_i. We have c_i = the P_i-th smallest element of {j : c_j ≥ ...}. Hmm, circular.

Let's think about the forward insertion process and think about which elements shift.

Alternative characterization: Let's think about the array A_i at each step. Insert i at position P_i. Consider "A_i" as a permutation of 1..i. 

Hmm, let me think about the inverse permutation. Let's define q_i = position of element i in A_N (final). We showed q_i = P_i + #{k in (i,N] : p_i^{(k-1)} ≥ P_k}.

Note p_i^{(k-1)} ≥ P_k. Since p_i^{(k-1)} = P_i + (#increments before), and increments happen at most... Let's define d_k(i) = 1 if p_i^{(k-1)} ≥ P_k.

Hmm, note: p_i^{(k-1)} is the position of i in A_{k-1}, and P_k is the insertion position. p_i^{(k-1)} ≥ P_k means i is inserted after position P_k... i.e., element i is at or after the insertion point, so it shifts right (element i ends up after k in final order). Yes: i is after k in final array iff p_i^{(k-1)} ≥ P_k. Which makes sense: k is inserted at position P_k, so anything at position ≥ P_k shifts to after k... wait, if p_i^{(k-1)} = P_k exactly, then i is at position P_k and k takes position P_k, pushing i to P_k + 1, so k before i. Yes.

OK so no simple formula.

Let me search memory: This problem might be AtCoder ABC 331 or "ABC 366 E"? Hmm. Actually I recall a problem "P_i-th element" with N ≤ 5e5 and the intended solution being a BIT + binary search on the reversed process (like my reverse-slot method) or a segment tree. The Python solution might need PyPy, but here we need CPython efficiency.

Let's think about how to make the reverse-slot method fast in CPython.

Optimization: Instead of Fenwick with all-ones, note that we remove one element per step. Alternative: use a bit array as a bytearray plus a hierarchical count structure with block sizes.

Approach: Block size B (e.g., 64 or 128). Maintain:
- `free_counts[block]`: number of free slots in the block (Python list of ints).
- `free_bytes[block]`: a bytearray of B bytes, 1 = free.
- Level-1 counts: `block_counts` Fenwick or a simple list with prefix search.

For finding the P_k-th free slot:
1. Find the block: scan `block_counts` accumulating? O(#blocks) = 5e5/128 ≈ 3900 per query → too slow.

So we need a hierarchical structure. Use a Fenwick over blocks (size ~4000, log2 ≈ 12) → 12 iterations, then within block, find the P'-th free slot in a 128-byte block: scan bytes: up to 128 iterations worst case... Actually we can scan and count: for i in range(B): if block[i]: cnt+=1; if cnt==rem: found. That's up to B iterations of Python loop → too slow.

Better: use bit tricks within the block. Represent the block's free set as a Python int (128 bits). To find the r-th set bit: use precomputed popcount? There's `int.bit_count()` in Python 3.10+. Binary search over the int: 
```
x = blockint
pos = 0
b = 64
while b:
    part = x >> ... 
```
Hmm.

Alternative within-block method using bytes and a popcount lookup table: convert the block's 128 bytes to counts using a table of 256 popcounts... 128 lookups per query → too slow.

Hmm.

Let me think about a totally different high-level approach that's vectorizable with numpy.

Divide and conquer idea: Consider the last B values (k from N-B+1 to N)... Hmm.

Alternative: think about the problem as building the final array with a "merge" structure.

Let me think about the process in terms of "which final positions are occupied". 

Alternative plan: Use a balanced BST via a "skip-list"-like or "bit trie" structure that allows O(log) with fewer Python operations. A binary trie over positions: each node has count of free slots in its subtree. Descending is log(n) steps ≈ 19-20 — same as Fenwick. Fenwick descent is already minimal-ish in terms of Python loop iterations (19-20). The update is another ~10-20.

Can we combine descent and update? Yes! There's a trick: In the Fenwick descent for find-kth, we can simultaneously perform the update. Let me think.

Standard find-kth:
```
pos = 0; rem = k
for pw in powers_desc:  # 2^18, 2^17, ..., 1
    npos = pos + pw
    if npos <= n and tree[npos] < rem:
        pos = npos; rem -= tree[npos]
ans = pos + 1
```
Update: decrement tree[ans], tree[ans + lowbit(ans)], ...

The nodes updated are the ancestors of ans. Hmm, note that the descent visited nodes pos (which are prefix-maximal). The relationship: The update path from ans = pos+1: ans, ans+lowbit(ans), ... These are nodes whose ranges contain ans. The descent nodes... not the same set.

Alternative approach: use a different data structure where insertion/deletion and query can be done in a single traversal: a "balanced BST as an implicit treap" - no.

Alternatively: we can restructure the problem to avoid updates: 

Note: the reverse process removes slots one by one. Equivalently, in the forward direction, we have the array and we insert elements. Hmm.

Alternatively: think about the problem as computing, for each i, the number of elements before it in the final array. 

Hmm, here's another idea: Let's consider processing the reverse-slot method but with a "count of free slots" Fenwick where instead of finding the k-th, we... no.

Let me consider a completely different algorithm: offline divide and conquer using the P values.

Hmm, think about it: element k is placed at the P_k-th free slot when only k slots remain. Let's think about the "interval" of possible final positions: c_k ≥ P_k. Also c_k ≤ ? Element k is before at most ... hmm.

Let's think about a "parallel binary search"/CDQ divide and conquer:

Consider splitting the k range into two halves: lower half L = [1, m] and upper half U = [m+1, N]. The elements in U are inserted (in reverse process, removed) first... Hmm, let's think in the forward direction: elements 1..m are inserted first, then m+1..N.

In the final array, let's think about the relative order between L and U elements. Hmm, each element of U is inserted at some position in the array which contains L and previous U elements.

CDQ approach: recursively determine the positions. This is getting complex.

Let's reconsider: maybe just do the Fenwick approach but optimize the Python code as much as possible. Let me count more carefully.

Descent loop: fixed 19-20 iterations for N = 5e5 (bit_length of 500000 is 19, so highest power is 2^18 = 262144; powers from 2^18 down to 1 = 19 iterations).

Each iteration: 
```
npos = pos + bit
t = tree[npos]  # need npos <= n check
if t < rem: pos = npos; rem -= t
bit >>= 1
```
We can avoid the `npos <= n` check by padding the tree to the next power of two! If we make the tree size = 2^19 = 524288 ≥ n, with all positions 1..n initialized to 1 and positions n+1..2^19-1 set to 0, then npos is always ≤ 2^19 = len(tree)-... Let's set size = 2^ceil(log2(n)) = M. tree has M+1 entries (index 0..M). Positions 1..n are free slots (value 1), positions n+1..M are value 0. Then the descent works with npos always ≤ M. 

Then descent iteration:
```
t = tree[npos]
if t < rem: pos = npos; rem -= t
```
With `npos = pos + bit`. We can write it as a loop over a precomputed list of powers? Better:

```
pos = 0
rem = p
for bit in powers:  # descending powers list
    npos = pos + bit
    t = tree[npos]
    if t < rem:
        pos = npos
        rem -= t
```
Hmm, using a for loop over a precomputed list of powers avoids the shift and while check. But `tree[npos]` with npos computed. Roughly 6-7 bytecodes per iteration → 19 × 7 = 133 bytecodes per query for descent. 5e5 queries → 6.6e7 bytecodes → maybe 2-3 seconds. Hmm.

Update loop: `while pos <= M: tree[pos] -= 1; pos += pos & -pos` — for pos ≤ n, iterations ~? Average maybe 8-12. Each iteration ~6 bytecodes → ~60 bytecodes → 3e7 bytecodes → 1-1.5 s. Total maybe 4 seconds. Risky but maybe acceptable? Depends on the judge's time limit. Since this is a "generate correct program" task, probably tests run with some timeout. Let's try to be efficient.

Can we do better? Let's think about a smarter algorithm using numpy.

Idea: Batch the reverse process using a "block decomposition with numpy". 

Here's an idea: process in blocks of size B (from k=N downto 1). Maintain the free-slot set as a numpy boolean array or as a sorted index array. Within a block of B queries, we remove B slots. We could:
1. Use numpy to compute prefix sums (cumsum) of the free array: O(N) per block → total O(N^2/B). With B = 1000 and N = 5e5: 5e5 × 500 = 2.5e8 numpy element-ops... Actually cumsum over 5e5 elements takes ~0.5ms; done 500 times = 250ms. That's fine!

Wait, that's an interesting approach: For each query we need the P_k-th free slot. If we maintain the free array as a numpy bool array, computing argmax(cumsum >= p) gives the answer. Each query would be O(N) numpy ops (~0.5-1 ms) → 5e5 × 1ms = 500 s. Too slow per-query.

So batching: within a batch of B queries, we need the positions of the selected slots. But queries are sequential: query i's removal affects query i+1. However, we can handle it: within the batch, first compute all selections assuming no removals within the batch (using a cumsum), then check if any selected slot falls before the "P-th" index... Hmm.

Actually, here's a cleaner way to think: Within a batch, we know each query k selects the P_k-th free slot in the current set. If we know the set at batch start and the P values, we can simulate the batch on a small subset? Hmm.

Alternative approach for batching: For a batch of B queries, the free set at the start has F slots. Query 1 removes the P_1-th. Query 2 removes the P_2-th of the remaining F-1. Etc. The positions shift only by the number of previously removed slots before them. If we compute, using the initial set, the "rank" of each candidate... it's circular.

Hmm, but here's a trick: we can do the batch simulation using a small Fenwick over just the batch? No — the queries can point anywhere in the whole array.

Alternative batching idea: Use a Fenwick tree but with numpy vectorization across... no, sequential.

OK, different idea: use a hierarchical structure where each level is small, so the total number of Python-level loop iterations is ~ log(#blocks) + small. E.g., 3-level: level counts array of size ~n^(1/3)... Let's compute: n = 5e5. 3 levels of ~80 each: 80^3 = 512000. Query: 
- Level 3 (top, 80 entries): find group → loop of 80? No, need scanning.

Hmm, scanning 80 entries in Python per query is 80 iterations — worse than 19.

So a Fenwick (log = 19-20) is good. Can we reduce the number of Python-level iterations by using bigger radix? E.g., a tree of degree 4 with depth ~9.6: Each node has 4 children with counts; descending requires finding which child — a scan of up to 4 with subtraction. So 10 levels × 4 = 40 iterations. Worse.

Degree 2 (binary) with 20 levels: 20 iterations, each iteration ~2-3 bytecodes if implemented well. Hmm.

So Fenwick's 19 iterations with ~7 bytecodes each is near optimal for pure Python.

Alternatively: can we use a C-level operation for the descent? Hmm! Here's an idea: use `bisect` on a precomputed array. The Fenwick tree's structure: the descent finds pos such that prefix_sum(pos) < p ≤ prefix_sum(pos+1). If we maintain a sorted array of all free slot positions, then the P_k-th free slot = free_list[P_k - 1]! But maintaining a sorted list requires O(N) insertion (memmove) — but at C speed! Using Python's list with `insert`!

Wait: we want a list of free slots in increasing order, and we remove the element at index P_k - 1. That's `free.pop(P_k - 1)` — a list pop at an arbitrary index is O(N) memmove at C speed. For N = 5e5 and 5e5 operations: memmove of up to 4MB per op... total 5e5 × 2.5MB avg = 1.25 TB moved. Way too slow (memmove ~10GB/s → 125 s). No.

Hmm, but wait — what about the forward direction with the actual array? Insert i at position P_i in a Python list: `A.insert(P_i-1, i)`. Same O(N) memmove issue: total memmove = sum over i of ~8(i) bytes ≈ 5e5 × 5e5/2 × 8 = 1e12 bytes. Way too slow.

Hmm, unless... Python lists over-allocate? No.

OK so we need the Fenwick. Let's think about whether we can reduce the update cost by combining descent and update.

Actually here's a thought: in the descent, we traverse the Fenwick from the top. At the end, pos is the largest index with prefix < p, and ans = pos+1. The update path is ans, ans+lowbit(ans), ... 

Observation: The descent nodes are of the form: starting at 0, adding bits in decreasing order. The final pos is a sum of some bits. The update from ans=pos+1... 

Alternative: Use a different Fenwick-based method: "Find the k-th one" can also be done as: since we're removing elements, we could maintain the tree as "prefix sums of free" and do the descent, and during the descent we can decrement... Let me think about the structure: 

In the descent, when we take a step (npos = pos+bit, and tree[npos] < rem), we don't modify. When we don't take the step, nothing. At the end, the answer node is pos+1.

Hmm, there's a known trick: you can perform the update along with the descent if you go top-down and use a different representation. Let me think about a "segment tree" style with implicit indices... 

Alternatively, note this: instead of Fenwick over positions with counts, we can use a different formulation where the query is "find position" and the update is "mark used", using a *bitwise trie* where node = range [l, r) and count. Descending: 
```
node = 1 (root, range [0,n))
while node < size:
    left = 2*node
    if cnt[left] >= rem: node = left
    else: rem -= cnt[left]; node = 2*node+1
pos = node - size  (if segment tree over leaves with 1-indexing...)
cnt update: node = (pos + size); while node: cnt[node] -= 1; node //= 2
```
Update loop: 20 iterations of `node >>= 1`. Same total.

Combine: after finding the leaf, we could update by walking up. Same as Fenwick.

Alternatively, since we're removing (setting to 0) and all initial counts are 1, maybe we can use a lazy approach: a leaf is either "free" or "used". Internal counts. We must update all ancestors: 20 steps.

Total ~40 loop iterations per query, 5e5 queries = 2e7 iterations. In CPython at ~40-60ns per simple iteration → ~1-2 s. Plus overhead. Hmm.

Maybe acceptable. But let's think if we can do something clever with numpy to make it much faster.

Numpy idea: offline "parallel" processing using the structure of the problem.

Alternative: sqrt decomposition where the per-query Python work is O(1)-ish amortized using numpy for the block-level search? Hmm.

Let me think about the block decomposition where blocks are large (e.g., B = 4096) and we handle the block search using a Fenwick over ~122 blocks (log2 = 7) — that's only 7 iterations for descent over blocks. Then within the block, find the r-th free slot. If we maintain each block as a numpy boolean array, finding the r-th free slot within a block of 4096: we'd need np.cumsum over 4096 elements (~5µs) → 5e5 × 5µs = 2.5 s. Too slow.

Maintain each block as a Python int bitset (4096 bits)? Finding the r-th set bit in a big int: use a binary-lifting approach with shifts and popcounts: 12 iterations of big-int operations (each on 512 bytes) — probably ~1µs each → too slow.

Hmm.

What about maintaining blocks as sorted Python lists of free slots, and using bisect + count? Within a block of size ≤ 2B... we need the r-th free slot in the block: if the block is a sorted list of its free slots, then it's just `block[r-1]`! O(1)! And removing is `block.pop(r-1)` (memmove within the block, cheap). 

So: two-level structure:
- Level 1: list of blocks; block i is a sorted list (increasing) of free slot positions.
- Level 2: counts of free slots per block, need to find which block contains the P-th free slot → need prefix sums over blocks. #blocks ≈ N/B. With B = 1024, #blocks ≈ 488+ (blocks may split? no, we don't insert, we only remove; the number of blocks is fixed at ceil(N/B) = 489). Finding the block: linear scan over 489 block counts per query → too slow. Use Fenwick over 489 blocks: descent 9 iterations. Then within the block: O(1) index into the sorted list + pop.

Total Python iterations per query: ~9 (Fenwick descent) + ~9 (Fenwick update) + a few for list ops. That's better than 40! ~20 iterations per query → 1e7 iterations → maybe 0.5-1s. 

Even better: with a two-level Fenwick where the block count Fenwick is small (489 → 9 bits).

Actually, we can even avoid Fenwick for the block level: maintain the block counts in a list and use `sum(block_counts[:b])`? No, O(#blocks).

Hmm, but with 489 blocks we could use a different structure: maintain block counts as a list, and do a linear scan with early exit? Average 244 iterations → too slow.

Fenwick over 489 blocks: descent from bit 256 down to 1 = 9 iterations. Fine.

But wait — we also need to handle the initial cumsum: the Fenwick over blocks initialized with block sizes.

Alternatively use blocks of size B = 512 → 977 blocks → 10 bits. Or B = 2048 → 245 blocks → 8 bits. The within-block pop is O(B) memmove at C speed: 2048 × 8 bytes = 16KB per pop → 5e5 × 16KB = 8 GB total memmove → ~1-2 s. Hmm. Smaller B reduces memmove but increases Fenwick depth.

Let's compute the memmove cost as a function of B: total bytes moved ≈ 5e5 × (B/2) × 8 = 2e6 × B bytes. For B=512: 1 GB → ~0.2 s. For B=1024: 2GB → 0.4s. For B=256: 0.5GB → 0.1s, with #blocks = 1954 → 11 bits Fenwick.

Hmm, the Fenwick descent is the dominant cost. Let's think about the tradeoff: descent+update ≈ 2×ceil(log2(#blocks)) Python iterations vs. memmove cost.

With B=256: #blocks = 1954 → 11 bits → 22 iterations + list ops. Total ~5e5 × 22 = 1.1e7 iterations → maybe 0.7s. Hmm.

Alternatively, think of a 3-level structure with no Fenwick: e.g., top-level list of ~25 groups, each group has ~80 blocks... scanning 25 is 25 iterations. Meh.

Alternatively: use a different trick for the block-level search: maintain a "prefix count" array and use `bisect`? The prefix counts change dynamically (decrement), so bisect doesn't directly work.

Hmm, but here's an idea: maintain block counts and use a Fenwick over blocks — that's the plan. Let's estimate: 9-11 iterations descent, each iteration:
```
npos = pos + bit
t = tree[npos]
if t < rem: pos = npos; rem -= t
```
~6 bytecodes → 11 × 6 = 66 bytecodes ≈ maybe 3µs? Hmm, CPython does about 30-70 million simple bytecodes/sec... Let's say 50M bytecodes/s → 66 bytecodes ≈ 1.3µs per query for descent. Update loop similar ≈ 1.3µs. Total ~3µs × 5e5 = 1.5 s. Hmm, still not great. Plus list index/pop overhead.

Hmm. Let me think about whether there's a fundamentally better approach.

Let's think about the problem again for a smarter algorithm.

Alternative formulation via the forward process: Let's think about the final array as a sequence and think about "for each i, how many later elements are inserted before it".

Hmm, let me think about the reverse process again and look for structure:

free = {1..N}. For k=N..1: p = P_k; remove the p-th free element.

Since P_k ≤ k and there are exactly k free elements at that time... 

Let's think about the complementary view: the number of free elements before the removed one is p-1. 

Hmm, what if we think of the process in reverse (i.e., forward in insertion terms)? Inserting element i at position P_i in a growing array.

Idea: use a "bit-trie" but process differently...

Honestly, maybe the Fenwick approach is fine. Let's think about how to write it as fast as possible in CPython.

Actually, here's a much better idea! Let's reconsider.

**Key insight attempt**: In the reverse process, at step k we remove the P_k-th free slot. Note that we go k = N down to 1. What if we instead track things in the forward direction with a different data structure that has O(1) amortized operations?

Hmm, what about this: the final position c_i. We know c_i ≥ P_i... 

Let's think about the *forward* process with a BIT over final positions: Process i from 1 to N. Element i goes to position P_i in A_i. Hmm, no.

Let's revisit the reverse-slot process and think about "the number of free slots removed before position x". 

Alternatively, think about it as a permutation sorting problem...

New idea: think about the sequence of removals in terms of "index within the current free list". This is exactly the "list order statistics" problem. In competitive programming, the standard O(N log N) solution is BIT. In Python, we want speed.

Could we use numpy to do the entire thing with a divide and conquer?

**Divide and conquer idea**: Let's split positions into left half and right half. Hmm.

Let me think about the forward process and think recursively. Elements 1..N inserted in order. Hmm.

**Alternative: sqrt-decomposition with numpy bulk processing.**

Here's a thought: process the reverse sequence in chunks of size B. Between chunks, use numpy to recompute prefix sums of free slots (O(N) numpy per chunk = N/... ). Within a chunk, handle the B queries with a small local structure? The problem: a query in the chunk can point to any position in the whole array.

Hmm, but here's a trick: for a chunk of B queries, we can compute the "rank" of each query target... Let's think: Suppose at the start of the chunk, the free set is F (as a sorted numpy array). For query with parameter p, we want F[p-1] in the current free set (after previous removals in this chunk). 

Key: The removals within the chunk shift indices. Let's think: if we knew all the answers within the chunk, we could... it's a sequential dependency. But maybe we can compute it with a small simulation on a compressed representation!

Compressed representation: The set of positions "touched" by this chunk's queries is at most B positions. But the ranks involve counts of all free slots.

Here's the plan: at the chunk start, compute prefix counts. For query with parameter p, the target is the p-th free slot. We can compute the candidate index in F: idx = p-1, but adjustments needed for previously removed slots before it. Let's define: at any time, current free set = F minus (removed in this chunk). For query p: find the element x in F such that (number of free slots in F before x) - (number of removed-in-chunk slots before x) = p-1.

We can do this with a small Fenwick/loop over the chunk's removed set (size ≤ B) — that's O(B) per query with Python → O(B^2) per chunk → total O(N·B) — too slow for B large, fine for small B but then chunks = N/B large → numpy O(N) per chunk → N^2/B total → for B = 1000: 2.5e8 numpy element ops = maybe 0.5s (cumsum is fast, ~1ms for 5e5 → 500 chunks × 1ms = 0.5s). And per-chunk Python work: B=1000 queries × O(?) ...

Hmm, within the chunk, we need to handle the interaction. Let's think about how: 

At chunk start, free set F (sorted numpy array of size k). Also we have a numpy array of "free" flags over positions 1..N, and prefix sums.

For a query p: we want the p-th free (currently) element. Initially (ignoring chunk removals), that's F[p-1]. But some earlier elements in this chunk may have been removed, and if a removed element was before the target, the target index shifts.

Approach: maintain a Fenwick over the chunk's removed positions? We'd need to map positions to ranks... Complex but doable: Let's think: we want x = the p-th currently-free element. Equivalently, the (p + (# removed-in-chunk elements < x))-th element of F.

Since only ≤ B elements are removed in the chunk, and each removal shifts subsequent targets by 1 if it was before the target... 

We could do a "sequential simulation" using a sorted list of removed positions (small, ≤ B) with bisect: for a query p, we need to find x such that rank_F(x) - removed_before(x) = p. This requires searching. With a small Fenwick over F's indices for the removed elements: each query needs a "find" operation over the removed counts: find index j in F such that j - removed_count(F[1..j]) = p... Using bisect over a Fenwick is O(log k) with Python loops. Hmm, complex.

Simplify: since removed-in-chunk elements are few, and we process queries sequentially: for query p, the target rank in F is p + r where r = number of chunk-removed elements that are before the target. We can iterate: guess r=0, compute x = F[p-1] (using numpy indexing or Python list), count how many removed elements are < x (using a sorted list + bisect), if the count c ≠ 0... then new target rank = p + c, recompute x = F[p+c-1], count again, until stable. Each iteration is O(log B) for bisect. Usually converges in 1-2 iterations? Not guaranteed but likely fast. Actually each iteration increases the rank, and c is monotonic... The number of iterations is bounded by the number of "corrections" which could be up to... hmm, in the worst case each iteration adds c≥1 and we might need many iterations. But note: the correction count c is the number of removed elements before x. When we move x forward by c positions, we skip over some removed elements... Actually the standard approach: this is a "find the p-th element in a set with deletions" — using a Fenwick or a sorted list with bisect, O(log). The iterative approach converges in at most (number of removed elements before target) iterations in the worst case. Not bounded well.

This is getting complicated. Let me step back.

Maybe simply: is the plain Fenwick approach in Python fast enough? Let's write it very tightly and estimate.

Actually, wait. Let me reconsider the two-level structure (blocks of free slots as sorted lists + Fenwick over blocks). Let me think about the actual per-query cost:

```
for k in range(n, 0, -1):
    p = P[k-1]
    # find block via Fenwick descent over B_COUNT blocks
    pos = 0; rem = p
    for bit in powers:   # e.g., 9 powers
        np_ = pos + bit
        t = bit_tree[np_]
        if t < rem: pos = np_; rem -= t
    # block index = pos  (0-based: block pos+1? let's define carefully)
    blk = blocks[pos]
    x = blk.pop(rem-1)   # the rem-th free slot in this block
    ans[x-1] = k
    # update Fenwick: decrement at pos+1
    i = pos + 1
    while i <= nb: bit_tree[i] -= 1; i += i & -i
```

Wait, I need to be careful: after the descent, `pos` is the largest index such that the prefix sum of block counts up to pos is < p, and rem = p - prefix(pos). So the block is pos+1 (1-indexed), and within that block, we need the rem-th free slot. So `blk = blocks[pos]` (0-indexed) and `x = blk.pop(rem-1)`.

Fenwick over nb ≈ 2000 blocks (for B=256): 11 powers. Descent: 11 iterations. Update: ~11 iterations worst, average less? The update path length for a Fenwick of size 2048: from index i, steps until > nb. Average maybe ~6.

So ~11 + 6 = 17 loop iterations per query + overhead. 5e5 × 17 = 8.5e6 iterations. Each iteration ~6-8 bytecodes → 6e7 bytecodes → at 50M bytecodes/s ≈ 1.2s. Hmm. Still ~1-2 s.

Alternatively, reduce the block Fenwick depth by using a bigger top structure with... hmm.

**Alternative: avoid Fenwick for blocks using a "two-level scan with numpy"?** 

Actually, here's another thought: use blocks and maintain cumulative counts, then find the block by scanning using a C-level operation. E.g., maintain block counts in a Python list `cnts`. To find the block where the running sum reaches p: use `itertools.accumulate` — O(nb) per query. No.

Hmm, what about maintaining the structure so the block-level search is a bisect on a *static* array? 

**Idea**: Precompute a static structure! Since the process is deterministic, maybe we can use a "merge sort tree"-like offline approach. Hmm.

Let me think about the offline approach: The reverse process removes elements from a fixed universe [1..N] in order k=N..1. The queries are: find the p-th free. 

This is the classic "offline dynamic selection". An alternative: process the queries offline with a segment tree + binary lifting, which is what Fenwick does.

**Another idea: use a "bucket" with O(1) amortized via sqrt trick:** maintain block sizes; the block-level search over ~2000 blocks could be done with a linear scan of a *cumulative* array using numpy's searchsorted if the cumulative array is maintained... but updates are dynamic.

Hmm, here's a trick: we can rebuild the cumulative array periodically! Specifically, use a "lazy rebuild" scheme: keep a numpy prefix-sum array of block counts, valid up to some point; process queries with direct Python arithmetic over block counts until the accumulated changes are large, then rebuild. Since each query changes one block count by -1, after T queries we need a rebuild (O(nb) numpy = cheap). During the T queries, for each query we scan blocks to find the right one — O(nb) Python per query. No good unless nb is small.

Alternatively during the T queries between rebuilds, we can use numpy: for each query, use `np.searchsorted(cumsums, p)`: cumsums is a numpy array of block cumulative counts, updated lazily... each query: 1 numpy op (~1-2 µs) — too slow (5e5 × 2µs = 1s) and needs updating cumsum per query anyway.

OK, let me think about the actual constant factors differently. 

**Radically different idea**: Use the structure of the problem to compute the answer with sorting!

Let me think again about the forward process: insert i at position P_i. 

Hmm, here's a thought experiment: what if all P_i = i (insert at end)? Then A = [1,2,...,N]. If all P_i = 1, A = [N, N-1, ..., 1].

Let me think about the relative order of i and j (i<j) again: i is before j iff p_i^{(j-1)} < P_j, where p_i^{(j-1)} = P_i + #{k in (i,j) : element i is at position ≥ P_k in A_{k-1}}.

Hmm, alternatively: i is before j iff i is before the "insertion point" of j.

Let's think about the "trajectory" of element i as elements are inserted: element i is at position P_i, and moves right by 1 each time an element k is inserted at position ≤ current position of i.

Define the trajectory as a function of k: pos(k) for k ≥ i, starting pos(i) = P_i. Then for k > i: pos(k) = pos(k-1) + 1 if P_k ≤ pos(k-1) else pos(k-1).

So: pos(k) = max over... Let's unroll: pos(k) = P_i + (number of k' in (i,k] with P_{k'} ≤ pos(k'-1)).

Interesting: This is like a "catalan/ballot" path. The path stays ≥ P_i and increases when P_k hits ≤ current height.

For the final position c_i = pos(N), we need to simulate. But maybe for all i simultaneously, there's a shared structure. Note the trajectory for i and for i' < i: they differ.

Hmm, think about it as: define h_i(k) = position of element i in A_k. Then h_i(k) = h_{i+1}(k) ... no.

Alternatively, note that h_i(k) for k ≥ i: it's determined by P_i and then evolves identically regardless of i? Let's see: the evolution rule for k > i depends only on P_k and the current position. So if two elements i and i' (both < k) have the same position at some point... they evolve in parallel but with different start.

Actually here's the thing: h_i(k) = P_i + (increments from k=i+1 to k). The increment at step k happens iff h_i(k-1) ≥ P_k. Since h_i(k-1) ≥ P_i always, if P_k ≤ P_i then increment happens. Hmm.

Let's define m(k) = ... this is like a "parking function" / "ballot sequence".

Let's think about it as: define the sequence from k=i: we start at height P_i. For each subsequent k, if P_k ≤ current height, height += 1.

Claim: the height after processing k = N is: c_i = max over ... Let's think. Let's define S(k) = #{j ≤ k : P_j = j}? Hmm no.

Let's think about it as a "stack" process: Hmm.

Let's try: define f(k) = the position of the "most recently inserted" ... 

Let's think about small cases to find a pattern. Suppose P = [1,2,3,4] (insert at end): answer [1,2,3,4]. c_i = i.
Trajectory for i=1: h(1)=1, k=2: P_2=2 > 1 → no increment → 1; k=3: P_3=3 > 1 → 1; c_1 = 1 ✓.

Suppose P = [1,1,1,1]: answer [4,3,2,1]. c_1 = 4: h(1)=1, k=2: P_2=1 ≤1 → 2; k=3: 1≤2 → 3; k=4: → 4 ✓.

OK here's another thought. What about a "binary indexed tree" but with the roles swapped to allow using numpy? 

Hmm, let me consider the possibility that the intended judge time limit is generous (these tasks often just check correctness with some timeout, maybe 10s or so). Let's aim for a solution that's O(N log N) with a tight implementation, maybe 2-4 seconds for N=5e5.

Let me think about the tightest implementation.

Option A: Single Fenwick over N positions with binary-lifting descent + update. ~20 + ~10 iterations.

Option B: Two-level: Fenwick over blocks (size ~N/B) + sorted lists per block.

Option C: Hybrid: Fenwick over blocks with block size ~1024 (Fenwick size 489 → 9 powers) and blocks as sorted Python lists.

Let me think about Option C's inner loop more concretely:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]  # bytes; convert
    ...
```

Let me write it:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:n+1]))
    B = 512  # block size
    nb = (n + B - 1) // B
    # blocks: list of lists of free positions, sorted ascending
    blocks = [list(range(i*B+1, min((i+1)*B, n+1))) for i in range(nb)]
    # Fenwick over blocks
    tree = [0]*(nb+1)
    for i in range(nb):
        tree[i+1] = len(blocks[i])
    # build fenwick in O(nb)
    for i in range(1, nb+1):
        j = i + (i & -i)
        if j <= nb:
            tree[j] += tree[i]
    powers = []
    b = 1 << (nb.bit_length()-1)
    while b:
        powers.append(b); b >>= 1
    ans = [0]*(n+1)
    for k in range(n, 0, -1):
        rem = P[k-1]
        pos = 0
        for bit in powers:
            np_ = pos + bit
            t = tree[np_]
            if t < rem:
                pos = np_
                rem -= t
        x = blocks[pos].pop(rem-1)
        ans[x-1] = k
        i = pos + 1
        while i <= nb:
            tree[i] -= 1
            i += i & -i
    sys.stdout.write(' '.join(map(str, ans[1:])))
main()
```

Wait, there's an issue: `blocks[pos]` where pos is the largest prefix index with sum < rem_original. Since pos is 0-based index into blocks... Let's verify: Fenwick tree over 1..nb where tree[i] covers block i (1-indexed). The descent finds pos such that sum of blocks 1..pos < p ≤ sum of blocks 1..pos+1. So the target block is pos+1 (1-indexed) = blocks[pos] (0-indexed) ✓. And rem = p - sum(1..pos), so we need the rem-th free slot in that block = blocks[pos][rem-1] ✓.

Also blocks are sorted ascending, and we pop index rem-1 — the pop shifts elements left, O(B) memmove.

Hmm, but actually, we could avoid the Fenwick over blocks entirely if we could find the block quickly another way... 

Alternatively: use a *single-level* structure where blocks are large and we use `bisect`-like search on a maintained cumulative array... no.

Hmm wait, here's a cute alternative: instead of a Fenwick over blocks, note that the "block-level" problem is the same problem with nb elements. Recursion! But depth 1 is enough with Fenwick.

Let me now estimate the cost of option C with B=512, nb=977 (for n=5e5): powers list length = 10 (since 977 < 1024, bit_length=10, highest power 512 → powers = [512,256,...,1] = 10 items). Descent = 10 iterations. Update: from pos+1 up to nb=977: average maybe 6-8 iterations. Total ~17 iterations per query.

Hmm, similar to before. ~8.5e6 iterations. 

Alternatively B=1024: nb=489, powers length = 9 (256...1) → 9 iterations descent; memmove avg 512 elements × 8 bytes = 4KB per pop → 2GB total. Hmm.

The dominant cost is the Python loop. Let's think about how to reduce it further.

**Idea: use a Fenwick descent without a Python loop, via precomputation?** No.

**Idea: Use the "blocks as sorted lists" but search the block level using a hierarchical bit-count with numpy?** Hmm.

**Idea: process queries in batches with numpy (the "rebuild" approach).**

Let me flesh this out. Here's the plan:

- Maintain `free` as a numpy int32 array of the currently free positions, sorted ascending (length k). Also maintain a numpy int32 array `rank`? Hmm.

Batch approach: Take the current free array F (sorted). Take the next B queries with parameters p_1, ..., p_B. We want to compute the B removed elements and the new free array.

Sequential dependency: query t removes the p_t-th element of the current set (F minus previously removed in batch).

Trick: Compute all B targets as if using the original F: idx_t = p_t - 1 → x_t = F[idx_t]. Then correct for the removals: if a removed element x_s (s < t) is < x_t, then the rank of x_t in the current set is p_t - #{removed before it}... 

Formally, we need to find x such that rank_F(x) - #{removed s<t : x_s < x} = p_t. Since the removed set is small (≤B), we can do this iteratively: start with guess index i = p_t - 1; compute c = number of removed (s<t) with x_s < F[i]; if c > 0, set i = p_t - 1 + c and repeat. Each iteration: bisect into the sorted removed list (O(log B) with Python's bisect) plus a numpy index. Hmm, but the loop count could be large.

Actually, there's a cleaner way: process the batch by noting that the corrections are "monotone": Let's think of it as: we process queries in order, maintaining a sorted list R of removed positions in this batch. For query t: we want the element with rank p_t in F\R. We can do a single pass: use bisect on R to find how many removed elements are < candidate. Iterate. The number of iterations per query: each iteration we advance the index by the number of removed elements skipped. Worst case O(B) iterations per query → O(B^2) per batch → O(N·B) total. Too slow for large B. But if B is small (e.g., 32), then the numpy rebuild cost per batch: O(n) per batch → total O(n^2/B) = 2.5e9/32 — way too slow.

Hmm, the numpy rebuild is O(n) per batch, so the number of batches must be small (like ≤ 1000 for ~1ms each), meaning B ≥ 500. But then the Python per-query work must be small too.

Alternatively, do the rebuild smarter: only rebuild the parts that changed? 

Hmm, here's a better batching idea using a *segment tree over positions* with numpy? 

Let me think about the following: positions 1..N. Use a segment tree with counts, implemented as a numpy array of size 2*M (M = power of 2 ≥ N). Query "find the p-th free" = descend the tree. With numpy, each level's descent could be vectorized across... queries? No, queries are sequential (each query modifies the tree affecting the next).

Hmm, but here's a trick: the tree counts only decrease. And the descent path... 

**Alternative: "Lazy" segment tree with batch processing**: For a batch of B queries, we can compute the descent paths assuming the tree is static (only batch-start state), then handle corrections among the batch's ≤ B removed nodes. The correction: if multiple queries in the batch descend to the same node or ancestors... Complex.

Let me think about the correction more carefully. With a Fenwick/segment tree over positions, "find the p-th free element" — if we have a static snapshot, we can compute the target for each query as if no removals. Then the true answer accounts for removed elements. For the segment tree approach: the query descends based on left-subtree counts. If some elements in the left subtree were removed by earlier queries in the batch, the count is off.

Simplest correct approach for a batch: the answers are ≤ B elements removed; the ranks shift. Use the "F array" approach with a Fenwick over the batch-removed set: 

For query t with parameter p: find x = the p-th free. Equivalently, find index j in F (1-based) such that j - |{removed s<t: x_s < F[j]}| = p. 

Let's define R = sorted list of removed positions so far in the batch (as ranks in F, we can store ranks). We want the smallest j with j - removedrank_before(j) ≥ p... Actually we want exactly j - c(j) = p where c(j) = number of removed (with rank < j... careful with equalities).

Alternative approach: we can convert this to: find j = p + c where c = number of removed elements with rank ≤ j... Let's just do an iterative fixpoint with a small Fenwick over F-ranks for removed elements: that's O(log |R|) per iteration with Python loops.

Hmm, honestly, complexity is high. Let me reconsider.

**Let me reconsider the problem size and whether a simpler O(N log N) Python solution would pass.** Many of these tasks have a time limit of a few seconds. Let's try to write the most efficient pure-Python solution and hope.

Actually — wait! Let me reconsider. Maybe there's an O(N log N) or O(N α) algorithm with a much better constant: **the union-find / linked list approach**.

Think: reverse process, remove the p-th free slot. Hmm, we need order statistics.

**Alternative idea using sorting:** Hmm, here's a thought. What if we compute the answer using the following: c_i = final position of element i. In the reverse process, element k is placed at the P_k-th free slot. 

Let's think about it in the forward direction: When element k is inserted (forward), the array A_k... The final position of element k = P_k + (number of elements j > k inserted before k).

Hmm, let me think about the structure of "number of elements j>k inserted before k". Element j is inserted at position P_j in A_j (which contains 1..j). k is before j iff position of k in A_{j-1} < P_j.

Hmm, let's define things in terms of the *final* array and think about a "merge" perspective:

Actually here's a classic reformulation! Let's think about the reverse process: at step k (from N down to 1), we remove the P_k-th free slot. 

Equivalently, think of the forward direction as: we have the final array of N slots. Element k is at position c_k. When we remove elements N, N-1, ..., k+1, element k becomes the P_k-th. 

Now: c_k = P_k + (number of elements j > k with c_j < c_k). So the final permutation is characterized by: for each k, the number of larger elements before it is exactly ... hmm, we need c_k which depends on the others.

But here's the thing: we can compute c_k iteratively: c_k = P_k + |{j > k : c_j < c_k}|. Hmm.

Let's think about processing k from N downto 1 in the reverse process. Actually, this is exactly what we're doing.

**Hmm, what about a different formulation that allows a simple sort-based approach?**

Let's think about the following: Consider the sequence P_1..P_N. Think of the reverse process as removing elements. Let's think about the final answer for a "random" example and look for patterns... Probably not fruitful.

Let me consider the practical approach: implement the Fenwick with binary lifting as tightly as possible, maybe with the two-level optimization. Let's also consider using `array` module or plain lists (plain lists are faster for indexing than array module).

Actually, here's an important optimization: **combine descent and update in the Fenwick**. Let me think about whether there's a way.

Fenwick find-kth descent gives pos (largest index with prefix < p) and rem. Then we need to decrement tree[pos+1], tree[pos+2], ... along the update path. 

Trick: The update path from ans=pos+1: nodes ans, ans|（ans+lowbit?) ... Let me think: The nodes are ans, ans + lowbit(ans), etc. Note that the descent path nodes are prefixes. 

Hmm, there's a known trick where you can do the update in the descent by tracking "the nodes we passed". Let me think: In the descent, at each step we compute npos = pos + bit. If tree[npos] < rem, we move. The nodes where we *don't* move are candidates... no.

Alternatively use a different structure: a "binary indexed tree" where the update is done via a different method... 

Alternatively: since the Fenwick stores counts of free slots, and we decrement — what if instead we store the Fenwick as "the number of free slots" and use a **different query**: hmm.

I think ~20-30 Python loop iterations per query is the floor for this approach. 5e5 × 25 = 1.25e7 iterations. Let's estimate CPython speed more concretely: a simple `for` loop with a few arithmetic ops runs at maybe 20-40 ns per iteration. So 1.25e7 × 30ns = 0.4 s. Hmm, that might actually be OK! Let me reconsider: a loop body like:

```
for bit in powers:
    np_ = pos + bit
    t = tree[np_]
    if t < rem:
        pos = np_
        rem -= t
```
This is about 6-7 bytecodes; CPython 3.11+ executes maybe 30-100M bytecodes/s... more precisely, simple operations take ~15-30 ns each in modern CPython. Say the body takes ~150 ns per iteration. 5e5 × 150ns = 0.075s per "loop unit" of 150ns... wait: 5e5 iterations × 150ns = 0.075 s? No: 5e5 × 150e-9 = 0.075 s. Hmm, that seems too optimistic. Let me redo: 5e5 iterations of the outer query loop, each with ~25 inner iterations × 150ns = 3.75 µs → total 1.875 s. Yeah, that's the estimate: ~2 s.

Hmm. So roughly 2 seconds. Plus parsing and output. That's borderline but maybe acceptable.

Let me try to reduce. The two-level structure reduces to ~15-17 inner iterations. Let's think about reducing further:

**Three-level structure**: top-level Fenwick over G groups (G small, e.g., 32), each group Fenwick over g sub-blocks (e.g., 32), each sub-block a sorted list of B slots. With N=5e5, G=32, g=32 → 1024 sub-blocks of size 489. Descent: 5 (top) + 5 (mid) = 10 iterations, but with more Python overhead per iteration (two trees). Update: 5 + 5 = 10. Total ~20. Not better than two-level with nb≈1000 (10 + ~6).

**Optimal two-level**: minimize (descent over nb blocks + average update path + memmove). Let's parametrize: nb blocks, block size B = N/nb. Descent iterations = ceil(log2(nb)). Update average ≈ ? For a Fenwick of size nb, the update from index i: the path length. Let's think about it as: the path length equals the number of nodes from i up to the root, which in a Fenwick of size nb is about log2(nb) - (number of trailing... ). Average path length ≈ log2(nb)/... Let's just say ~ (log2 nb) for safety, but typically it's less. For nb = 1024, descent = 10, update maybe ~5-6 average.

Hmm what if we use a Fenwick where the update is also done via... Actually, here's a trick to make the update cheaper: **use a "lazy" update**: we don't need to update the block Fenwick immediately! We could batch: mark the block's count as decreased lazily and only rebuild the Fenwick when... but the queries need correct counts.

Alternative: use a **sqrt-decomposition with block counts and O(√) scan**? No.

Hmm, what about this trick: since we're doing removals, and the block structure is "find the p-th free", we can use a **bitset per block as a Python int** and a **cumulative int**? Hmm.

Actually here's a neat idea for the top level: maintain the block counts, and find the target block using a Fenwick over blocks — but instead of Fenwick, use **cumulative counts stored in a numpy array + `np.searchsorted`**? Each query would need an O(nb) numpy update. No.

Alternatively, top level with a **bit-packed counter** using Python big ints: Hmm! Here's an idea: maintain the block counts as a big integer where each block's count occupies a fixed number of bits (e.g., 20 bits per block, nb blocks → nb×20 bits). Then "find the p-th free" at the block level requires prefix sums which requires... you can't easily do prefix sums on a packed integer.

Alternatively, use a **Fenwick over blocks with a smaller nb by making blocks bigger** and handle the within-block search efficiently. Within-block search on a sorted list is O(1) — great. The only cost is the memmove for pop, which is at C speed. So we can afford B = 4096! Then nb = 123 → descent = 7 iterations, update ≈ 4. Total ~11 iterations per query. Memmove: avg 2048 elements × 8 bytes = 16KB per pop → 5e5 × 16KB = 8 GB → at ~10 GB/s = 0.8 s. Hmm, memmove of 16KB might not be that fast (cache misses). Actually list.pop in the middle involves memmove which for 16KB is fast (~1-2 µs?). Let's estimate: memcpy speed ~10 GB/s → 16KB = 1.6 µs → 5e5 × 1.6µs = 0.8s. Hmm, that's significant.

Balance: total cost ≈ 5e5 × (iterations × 100ns + B×8 bytes / 10GB/s). With iterations ≈ log2(N/B) × 1.5 and memmove = B×0.8 ns (for B elements: B/2 average × 8 bytes / 10e9 B/s = B × 0.4 ns).

Let me define cost per query = a·log2(N/B) + 0.4·B ns where a ≈ 150 ns (per loop iteration, including both descent and update; let's say 1.5 × 150 × log2(N/B)).

For B=512: log2(977)=9.9 → 1.5×150×9.9 = 2.2 µs; memmove: 512×0.4 = 0.2 µs → total 2.4 µs → 1.2 s.
For B=2048: log2(245)=7.9 → 1.8 µs; memmove 2048×0.4 = 0.8 µs → 2.6 µs → 1.3 s.
For B=1024: log2(489)=8.9 → 2.0 µs; memmove 0.4µs → 2.4 µs.

So ~1.2-1.3 s. Plus the outer loop overhead (5e5 iterations with indexing P[k-1], assignments) ≈ 5e5 × 0.3µs = 0.15 s. Plus parsing 5e5 ints (~0.2 s) and output join (~0.3 s). Total ~2 s. 

Hmm. OK. Alternatively, we could try to be cleverer.

**Let me reconsider: maybe there's an O(N) algorithm!**

Let's think about the reverse process once more: free = [1..N]; for k=N..1: remove the P_k-th free.

Hmm, think about what happens at the end: when k=1, there's 1 free slot left, and P_1 = 1, so we remove it. Fine.

Let's think about the structure: For k from N downto 1, we remove the P_k-th free slot. 

Hmm, here's an idea: process k in increasing order and think about... no, the removals happen in decreasing k order.

Let me think about the forward process (insert i at position P_i) and think about the "displacement" structure. 

Actually, let's think about the reverse process in a different way: think of the free slots as a sequence. Removing the p-th element. If we think of the process in reverse (i.e., inserting elements into a growing set of "occupied" slots)...

Hmm, let's think about the following equivalent problem: We have N positions. We assign them to elements in the order k=N..1. Think of it as: the last removed element (k=1) is the only remaining one.

I don't see an O(N) algorithm. Let's think about O(N log N) with vectorization.

**Vectorized approach attempt:**

Here's an idea based on "parallel binary search" / CDQ divide and conquer:

We process k from N downto 1. Consider the first half of the removals: k from N downto m+1 (these remove N-m elements), and then k from m downto 1.

Hmm, divide and conquer on the k-range: solve(N, [1..N] free set) → split k-range into two halves. For the upper half (larger k), we do the removals; then we need to know the free set for the lower half, which we get by "compressing". Hmm, but the positions matter for the lower half's queries too (the lower half's queries are also over the same position universe). So the recursion would need to pass the position set. That's a merge-sort-like recursion where each level costs O(N log N)? Total O(N log^2 N) with numpy vectorization... maybe.

Let me think about this more concretely:

Define the recursive function: process queries k in [lo, hi] (removals in decreasing order) against a free set S (given as a sorted array). Hmm, when we split [lo,mid] and [mid+1,hi], the upper half [mid+1,hi] removes (hi-mid) elements. Then the lower half operates on S minus those. To make it efficient, we'd want to compress S for the lower half... but the lower half's answers are positions in the original universe.

Alternative D&C: split the *position* universe instead. Positions [1..N] into left half and right half. Queries: find the p-th free — this could be in either half. Recursion: solve the left half's queries and right half's queries, where a query in the right half has its p adjusted by the count of free in the left half... but that's determined by the queries assigned to the left half, which is determined recursively. Hmm, this is like a "fractional cascading"/binary search tree structure. 

Actually, this is precisely: build a segment tree over positions. For each query (in order), descend the tree. Vectorizing across queries is impossible due to the sequential dependency (a query's answer affects later queries). BUT: here's a thought — within the "batch" of queries, the dependency is limited. 

Hmm, let me think about the "batch with corrections" approach again but smarter.

**Batch approach with numpy, done right:**

Suppose we process queries in batches of size B. At the batch start, we have the free array F (sorted numpy array of free positions), length k. 

For the batch, we want to find, for each query t (with parameter p_t), the element x_t. Key observation: The set of candidates for the batch: query t can only select an element with F-rank in [p_t, p_t + (t-1)] (since at most t-1 removals happened before, each shifting the rank by at most 1... wait, removals before increase the rank needed: if c elements before x were removed, then x's rank in F is p + c where c ≤ t-1). So x_t = F[p_t - 1 + c_t] with 0 ≤ c_t ≤ t-1.

So the candidate indices span [p_t - 1, p_t - 1 + t - 1]. Hmm, that's a wide range for large t.

Alternative: process the batch queries in order with a small Fenwick over the *candidate window*... 

Hmm, let's think about it differently: The batch's removals are ≤ B elements. Let's think of the process as: we maintain a Fenwick tree over the *F-index space* but only for the removed elements? To find the p-th free element in F minus R: we need to find index j with j - |{r ∈ R : r < j}| = p. 

We can do this with a Fenwick over R-ranks... Let's define a Fenwick tree T over indices 1..k where T[j] = 1 if j ∈ R (removed in batch). Then we need to find j such that j - prefix_T(j) = p, i.e., prefix(j) - prefix_T(j) = p where prefix(j)=j. This is a "find j-th non-removed" query. Using a Fenwick over R: find the smallest j with j - prefix_T(j) ≥ p. Hmm, we can do this via binary search with the Fenwick: O(log^2) or use a "Fenwick of Fenwick". Complex.

Alternative: use a Fenwick tree over positions 1..N that is maintained lazily: at the batch start, it's built; queries within the batch update it. That's just the original problem. No.

OK, let's abandon fancy vectorization. Let's consider: is 2 seconds acceptable? Given the constraints (N=5e5) and that this is a generated-task setting, the test harness probably has a generous timeout (often 10s or more for Python). Let's aim for a solution around 2-3 s worst case and make it as tight as possible.

Actually, hold on. Let me reconsider the problem: maybe we can use a completely different, simpler-to-vectorize algorithm.

**Think about the answer from a different angle:**

Let me reconsider the forward process: A is built by inserting i at position P_i. 

Alternative view: think of the reverse process as we described (remove the P_k-th free slot for k=N..1). 

Equivalently: Let's define the final array A. Element k is at position c_k. The reverse process says: removing elements N, N-1, ..., k+1 in that order leaves element k at position P_k.

Hmm here's another thought: what if we simulate the reverse process using a *linked list with jump pointers*? No.

**Using the "sorted list of free slots" with numpy and periodic rebuild:**

Alternative plan: maintain the free set as a sorted numpy array. For each query, we need F[p-1] (O(1) numpy index... but numpy scalar indexing is slow, ~100ns+, better to use a Python list). Then remove it — O(k) memmove in numpy (fast C). Actually a Python list with pop is also O(k) memmove.

Total memmove: sum over k of k×8 bytes = 8 × N²/2 = 1e12 bytes. Way too slow. Right, that's why we need the block structure.

OK so the block structure it is. Let's also consider: **blocks of free slots as Python lists + Fenwick over blocks**. That's option C. Let's go with that but let me reconsider the constant factors and maybe reduce the update cost.

Optimization for the update: instead of a Fenwick over blocks, we could maintain the block counts in a plain list and find the block by a **linear scan over a cumulative array that we rebuild periodically**! Let's think: rebuild cost O(nb) with numpy (or Python loop). If we allow up to T queries between rebuilds, the scan cost per query is O(nb) Python → too slow.

Alternatively, use `bisect` on a *static* approximation? Hmm: maintain a cumulative count array `cum` where cum[b] = number of free slots in blocks 1..b. When we remove a slot from block b, all cum[b'] for b' ≥ b decrease by 1 — that's an O(nb) update. But if we do it lazily (not updating), then bisect on the stale cum gives an approximate block. Hmm! Interesting idea:

- Maintain cum as a numpy (or Python) array, updated lazily with a "global offset" trick? The staleness accumulates as we remove slots. Each removal decreases cum[b'] for b' ≥ b by 1. If we don't update, cum overestimates. Then bisect(cum, p) gives a block b' ≥ true block. Then we can walk backward from b' subtracting the staleness... The staleness for block b is the number of removed slots in blocks ≥ b, which we'd need to compute — that's a scan.

Hmm, what if we track the total number of removals and use the structure... 

Alternative: **use blocks with a two-level Fenwick but implement the top level with numpy-free small loops**. I think the Fenwick over ~1000 blocks is fine.

Let me now think about an entirely different practical approach: **use `sortedcontainers.SortedList`**? If available, `SortedList` supports index access O(log n) and `pop(i)` O(n) memmove? Actually SortedList's `pop(i)` is O(n) because it's a list-based structure with shifting. Hmm, for N=5e5 with 5e5 pops each shifting up to 4MB → too slow.

What about using a `SortedList` for the *blocks*? Hmm.

Alternatively, think about **using a Fenwick over positions but implemented with the "find" via bisect on a precomputed prefix array**? The prefix array changes.

Let me just go with the two-level approach and optimize the code.

Actually, wait. Let me reconsider the single-level Fenwick once more, and think about how to make the update cheaper.

**Idea: skip the Fenwick update by using "lazy counts"!** Here's a thought: What if we use a Fenwick tree that stores counts, and for the "find the p-th" query we use the tree. The update is needed. But here's a trick: **we can perform the find and update in a single traversal if we use a different tree layout** — specifically, a **binary trie (segment tree) over positions**, where the descent goes from the root down. After finding the leaf, we go up. But note: during the descent, we visited nodes; the path up is the same nodes in reverse! Wait: in a segment tree (array-based, node = subtree), the descent path from root to leaf visits nodes v_0=root, v_1, ..., v_L=leaf. Then the update from the leaf goes up through exactly the same nodes v_L, v_{L-1}, ..., v_0. So we can record the descent path in a list during the descent and then update along it!

But recording the path in a list costs an append per level (Python op) — similar cost to recomputing. Hmm, but it avoids recomputing `node >>= 1` etc. Actually the update path in a segment tree is `node >>= 1` which is cheap: `tree[node] -= 1; node >>= 1` — 3-4 bytecodes per level. So: descent ~L levels × ~6 bytecodes + update ~L levels × 4 bytecodes. With L = 19 (M = 2^19 = 524288 ≥ 5e5): total 19×10 = 190 bytecodes per query → 5e5 × 190 = 9.5e7 bytecodes → maybe 3-5 s. Hmm, worse than the block approach.

Better: combine the two-level approach: descent over blocks (Fenwick, ~10 levels) + O(1) within block + update over blocks Fenwick (~5-6 levels). 

Hmm, alternatively for the block level, use a segment tree over blocks with path recording. Same.

Let me think about the minimal-iteration two-level design:
- B (block size) and nb = ceil(N/B).
- Fenwick descent over nb: floor(log2(nb)) + 1 iterations.
- Fenwick update over nb: variable, average ≈ ?

Let's compute the average update path length for a Fenwick of size m. The path from i: i → i + lowbit(i) → ... until > m. For m = 1024 and i uniform in [1,1024]: Let's compute the expected number of steps. Actually, the number of steps equals the number of ancestors, which relates to the binary representation of i. Let's think: the path is i, i+lb(i), ... Each step "clears" the lowest set bit and carries. Roughly, the number of steps ≈ (number of trailing... ). Let me just compute for m=1024: For i=1: 1,2,4,...,1024 → 11 steps. For i=1023: 1023 → 1024 (1023+1=1024) → 1024 > 1024? m=1024 so 1024 ≤ m → continue: 1024+1024=2048 > 1024 → stop. So 2 steps. Average is maybe ~5-6. OK.

So total ~ (floor(log2 nb)+1) + 6 iterations.

With nb = 512 (B ≈ 977 for n=5e5): descent = 10 (powers 512..1) or we can start at 256 if we know sums... Actually for nb=512, powers = [512,256,...,1] → 10 iterations. Hmm, but if nb=512, we can start the descent with bit=256? The standard descent starts with the highest power of 2 ≤ nb. For nb=512, that's 512, giving 10 iterations. For nb=400, highest power = 256 → 9 iterations.

So: choose nb slightly below a power of 2, e.g., nb = 489 for B=1024 (n=5e5 → nb=489, highest power 256 → 9 iterations descent). Memmove avg 512 elements → 4KB → 5e5 × 4KB = 2GB memmove ≈ 0.3-0.6s. Hmm.

Alternatively nb = 245 (B=2048): 8 iterations descent (256 > 245 so start at 128 → 8 iterations), memmove avg 1024 elements = 8KB → 4GB total.

Hmm, memmove cost: For a Python list of pointers, `pop(i)` moves (len-i) pointers = up to 8×B bytes. Average B/2 pointers = 4×B bytes. For B=2048: 8KB per pop. memmove bandwidth ~ 5-10 GB/s → ~1-1.6 µs per pop → 5e5 × 1.3µs = 0.65 s. Hmm.

Also, small memmoves have call overhead (~50-100ns). 

Let's pick B ≈ 512-1024 as a balance. Let's say B=768, nb = 652 for n=5e5 → highest power 512 → 10 iterations descent.

Hmm, these are all similar. Let's think about the total: descent 10 × 150ns = 1.5µs; update ~6 × 100ns = 0.6µs; pop memmove ~0.3µs; loop overhead ~0.2µs; total ~2.6µs × 5e5 = 1.3 s. OK.

Alternatively, I wonder — maybe I'm overestimating. Modern CPython (3.11+) is fast. Let's just write clean tight code.

Hmm, wait. Let me reconsider a completely different approach that might be much faster: **using the fact that P_i ≤ i** with a clever amortized structure.

Hmm, think about the forward process: insert i at position P_i in A. 

What if we use a **balanced BST via "bitset + word tricks with numpy"**? E.g., maintain the array as a "gap buffer"? No.

Alternatively — here's a thought — **the answer might be computable with a sort**! Let's explore.

Let's think about the reverse process: for k=N..1, remove the P_k-th free slot.

Let's think about the *inverse*: Let's define for each k, its final position c_k. We know c_k ≥ P_k. Hmm.

Alternatively, think about the problem as a sequence of "insert at position" operations, which is equivalent to sorting with keys? Let's think: 

Classic result: The process "insert i at position P_i" produces the same result as ... hmm, there's a known equivalence with "the sequence of P defines a tree".

Let me think about the final array as a sequence. Let's think about where element N is: position P_N in the final array. Elements before it are P_N - 1 elements of A_{N-1} (the array before). Which ones? The first P_N - 1 of A_{N-1}. So the final array = (first P_N-1 elements of A_{N-1}) + [N] + (rest of A_{N-1}).

Recursive structure: A_N is determined by A_{N-1} and vice versa. So the "answer" is built by a sequence of splits. Hmm.

Since A_{N-1} = (first P_{N-1}-1 of A_{N-2}) + [N-1] + rest, ...

Let's think about the final array construction from the front: A_N starts with A_1's prefix stuff... The first element of A_N: it's determined by the chain. Hmm, this suggests a recursive/iterative "front construction": 

Actually, here's an interesting perspective: The final array is determined by a sequence of "cut points". Let's define the reverse process which I already have (remove the P_k-th free slot) — that's the cleanest.

Let me now think about implementing the reverse process with **numpy and a Fenwick over blocks, where the block-level search uses numpy searchsorted on a lazily-updated cumulative array**. Hmm, per-query numpy overhead (~1µs) is too slow.

OK, decision: implement the two-level (Fenwick over blocks + sorted lists of free slots) approach in pure Python, tightly optimized.

Actually hold on. Let me reconsider one more time whether a **single Fenwick over all N positions** might actually be simpler and fast enough, avoiding block management complexity. The single Fenwick: descent 19-20 iterations + update ~10-15. That's ~30 iterations vs ~16. So the block version is ~2x faster. But the block version has more code complexity and memmove. Let's do the block version but carefully.

Hmm, actually, wait. Let me reconsider the within-block search. Instead of a sorted list per block, we could use a **bytearray per block** and... no, the sorted list is best: `blk.pop(rem-1)` gives the value directly.

But there's a subtlety: blocks must remain sorted. Initially they are. We only remove elements, so they stay sorted ✓.

Let me write the code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    B = 1024
    nb = (n + B - 1) // B
    blocks = []
    for start in range(1, n+1, B):
        end = min(start + B - 1, n)
        blocks.append(list(range(start, end+1)))
    # Fenwick over nb blocks
    tree = [0]*(nb+1)
    for i in range(1, nb+1):
        tree[i] += len(blocks[i-1])
        j = i + (i & -i)
        if j <= nb:
            tree[j] += tree[i]
    # powers
    powers = []
    b = nb.bit_length() - 1  # highest bit index
    while b >= 0:
        powers.append(1 << b)
        b -= 1
    ans = [0]*(n+1)
    P = data[1:n+1]  # bytes objects
    # iterate k from n downto 1, p = P[k-1]
    for idx in range(n-1, -1, -1):
        rem = int(P[idx])
        pos = 0
        for bit in powers:
            np_ = pos + bit
            t = tree[np_]
            if t < rem:
                pos = np_
                rem -= t
        x = blocks[pos].pop(rem-1)
        ans[x-1] = idx+1
        i = pos + 1
        while i <= nb:
            tree[i] -= 1
            i += i & -i
    sys.stdout.write(' '.join(map(str, ans[1:])))

main()
```

Wait, `ans[x-1] = idx+1` where idx+1 = k. ✓ (ans is 1-indexed positions).

Hmm, careful: `powers` — the descent should start at the highest power of two ≤ nb. For nb=489, bit_length=9, so highest bit index = 8 → 256. powers = [256,128,...,1] = 9 items. ✓. And `npos = pos + bit` max = 256+128+...+1 = 511 < nb+1 ✓ (tree has nb+1 entries, indices 0..nb). But is it guaranteed that npos ≤ nb always? pos < nb always (since the tree sums...). Let's verify: pos accumulates bits while tree[pos+bit] < rem. Since pos is the largest index with prefix < p ≤ nb, pos ≤ nb-1. Then pos + bit ≤ nb - 1 + 256 which could exceed nb! E.g., nb=489, pos could be 488 and bit=256 → npos=744 > 489 → IndexError!

Hmm, no. In the standard descent, pos is built up bit by bit, and we only take a step if npos ≤ m. But the invariant: pos at each stage is < 2^(current highest bit considered)? Let's think: The standard algorithm with the highest power h = 2^floor(log2(m)): pos starts at 0. At each step, bit = h, h/2, ..., 1. Since pos is a sum of some subset of the already-considered powers (h, h/2, ..., 2bit), pos < 2*bit... Actually, pos is a sum of distinct powers from {h, h/2, ..., 2·bit} — the maximum sum is h + h/2 + ... + 2bit = 2bit·2 - 2bit = ... let's compute: h + h/2 + ... + 2bit where h = 2^k and 2bit = 2^j. Sum = 2^(k+1) - 2^j = 2bit(2^(k-j) - 1). Hmm, so pos + bit ≤ 2^(k+1) - 2^j + 2^j = 2^(k+1) = 2h. So npos could be up to 2h which is > m possibly.

The standard implementation handles this with the check `if npos <= n`. To avoid the check, we can pad the tree: make the tree have 2h+1 entries where positions beyond nb have value 0 in the Fenwick. But the Fenwick indexing must be consistent: tree[i] for i ≤ nb is the Fenwick over blocks 1..nb. If we extend the tree array to size 2h (padded with zeros), would the descent still work? The issue: the Fenwick tree[i] represents the sum over a range; if we access indices > nb, the values are garbage (0 if we pad), which would incorrectly make tree[npos] = 0 < rem → we'd take the step and move pos beyond nb. That breaks correctness.

Hmm. So we need pos to stay ≤ nb-1. Let's think again: In the descent, the invariant is that pos is the largest index with prefix_sum(pos) < p (where prefix over the real array of nb blocks). Since p ≤ nb (total free = nb at the start... well, p ≤ k which is the current number of free slots ≤ nb), prefix_sum(nb) = total free ≥ p, so pos ≤ nb - 1 < nb. Then the step: npos = pos + bit. Is npos ≤ nb guaranteed? 

In the standard binary lifting for Fenwick with size m, the algorithm is proven correct when starting with the highest power h ≤ m and the loop over all powers down to 1. At the end, pos = the largest index with prefix < p. During the descent, at each stage with bit b, pos is the largest multiple-of-b-ish index... The standard claim: pos + bit ≤ m? Hmm, not necessarily: e.g., m = 5, h = 4, powers = [4,2,1]. Suppose the array is [1,1,1,1,1] and p = 5. Start pos=0, bit=4: tree[4] = 1+1+1+1 = 4 < 5 → pos=4, rem=1. bit=2: npos=6 > 5 → must check bounds. So yes, we need the bound check, or pad.

To handle: pad the Fenwick to size 2h (i.e., use h = next power of two ≥ nb, and build the Fenwick over nb blocks but with array size 2h). Then when npos > nb, tree[npos] would be... The Fenwick over blocks 1..nb: tree[i] = sum of a[i-lowbit(i)+1..i]. For i > nb, this range would include blocks > nb which don't exist. If we just set tree[i] = 0 for i > nb, then tree[npos] = 0 < rem → we'd incorrectly move pos there.

Hmm. Alternative: set the padded tree so that the sums are "correct" in the sense that tree[i] for i > nb equals the sum of the real blocks up to nb (i.e., pretend the array continues with zeros but the Fenwick node values are computed as if... ). Let's think: we want the descent to behave as if the array has M = 2^ceil(log2(nb)) entries with zeros beyond nb. If we build a proper Fenwick over M entries (with a[i]=0 for i>nb), then tree[i] for i ≤ M are well-defined and the descent works with npos ≤ M. That's the standard approach: pad the block count array to a power of 2 with zeros and build a full Fenwick of size M = 2^ceil(log2(nb)).

So: let M = 1 << (nb-1).bit_length() (the smallest power of 2 ≥ nb). Create an array a of size M with a[i] = block size for i < nb, 0 otherwise. Build the Fenwick of size M in O(M). Then the descent with powers [M/2, M/4, ..., 1] (starting bit = M/2) works with npos ≤ M ✓. And pos ≤ M-1. Since the padded blocks have 0 free slots, we never select a padded block? Let's verify: the descent finds pos = largest index with prefix < p, and rem = p - prefix(pos); the target block is pos+1. If pos+1 > nb (a padded block), then prefix(pos) ≥ number of real free slots ≥ p (since p ≤ total free), contradicting prefix(pos) < p. So pos+1 ≤ nb ✓. Good.

Number of descent iterations = log2(M). For nb=489, M=512 → 9 iterations ✓ (bits 256..1).

Similarly for the update: `i = pos+1; while i <= nb: tree[i] -= 1; i += i & -i` — we can use `while i <= M` but then indices up to M... it's fine to stop at nb since updates beyond nb don't matter (they'd only be read if npos > nb which can't happen for the descent... hmm, actually the descent reads tree[npos] for npos up to M. If npos > nb, tree[npos] should equal the sum of real blocks in its range which is a constant (all real free slots in the range) minus removals... wait no.

Let me re-examine: if we build the Fenwick over M entries where entries nb+1..M are 0, then tree[i] for i > nb = sum over a range that includes only zeros beyond nb plus possibly some real blocks. E.g., tree[M] = total sum. If we only update indices ≤ nb, then tree[M] becomes stale!

Example: nb=3, M=4. a = [1,1,1,0]. Fenwick: tree[1]=1, tree[2]=a1+a2=2, tree[3]=a3=1, tree[4]=a1+a2+a3+a4=3. Now remove a block 1 (pos=0 → block 1): update i=1: tree[1] -= 1 → 0; i=2: tree[2] -= 1 → 1; i=4: tree[4] -= 1 → 2. If we stop at i ≤ nb=3, we'd miss tree[4]! So the update must go up to M, i.e., `while i <= M`. Then tree[4] is correctly decremented ✓. But wait, for i between nb+1 and M, the update `tree[i] -= 1` is correct because those nodes' ranges include the removed block. Yes: the update decrements all Fenwick nodes whose range contains the removed index. Nodes with index > nb can still contain real indices in their range (e.g., node 4 covers 1..4). So the update must continue while i ≤ M ✓.

OK. So:

```python
M = 1 << (nb - 1).bit_length()  # power of two >= nb, careful for nb=1
tree = [0]*(M+1)
for i in range(1, nb+1):
    tree[i] = sizes[i-1]
for i in range(1, M+1):
    j = i + (i & -i)
    if j <= M:
        tree[j] += tree[i]
```
This is O(M) which is ≤ 2×nb. Fine (but a Python loop of M ≈ 512 iterations — negligible).

Now the descent: `bit` from M/2 down to 1 → log2(M) iterations.

Let me now also handle the within-block pop.

Also, parsing: `data = sys.stdin.buffer.read().split()` then converting 5e5 byte strings to ints: `list(map(int, data[1:n+1]))` takes ~0.15s. Fine. Actually, we can avoid conversion and just use int() on the fly... but we iterate in reverse order. Converting the whole list upfront with map(int, ...) is faster than individual int() calls? Both similar; map(int,...) is faster overall.

Output: `' '.join(map(str, ans[1:]))` — for 5e5 elements, ~0.15s. Fine.

Now let me think about the inner loop again:

```python
    for idx in range(n-1, -1, -1):
        rem = Plist[idx]
        pos = 0
        for bit in powers:
            npos = pos + bit
            t = tree[npos]
            if t < rem:
                pos = npos
                rem -= t
        blk = blocks[pos]
        ans[blk.pop(rem-1) - 1] = idx + 1
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i
```

Hmm, one more optimization: we could merge the descent loop with the update by recording the path. Let's think: the descent visits nodes (only those where we move). The update path is from pos+1 upward. Not the same nodes. 

Alternative: use a segment tree (array-based) over blocks where descent path nodes = update path nodes (reversed). Then:

```python
    # segment tree over M leaves, tree[1..2M-1], leaves at M..2M-1
    path = []
    node = 1
    while node < M:
        path.append(node)
        left = node*2
        if st[left] < rem:
            rem -= st[left]
            node = left + 1
        else:
            node = left
    # leaf node: node - M is the block index (0-based)
    for nd in path: st[nd] -= 1
    st[node] -= 1  # hmm, need to decrement all nodes from leaf up
```
Hmm: the update decrements st[leaf], st[parent], ..., st[1]. The path list contains the internal nodes from root down to the child of the last internal node. So: decrement each node in path (reversed or not, order doesn't matter), plus the leaf. So:

```python
    path = []
    node = 1
    while node < M:
        path.append(node)
        l = node + node
        if st[l] >= rem: node = l
        else: rem -= st[l]; node = l+1
    blocks[node - M].pop(rem-1)
    st[node] -= 1
    for nd in path: st[nd] -= 1
```
Cost: descent M-levels... log2(M) iterations with append (expensive-ish) + a separate loop of log2(M) iterations for the update. Not better than Fenwick.

The Fenwick update loop `while i <= M: tree[i] -= 1; i += i & -i` averages maybe log2(M)/2 iterations. Let's just go with Fenwick.

Actually, let's think about the average Fenwick update path length more carefully for M = 512: starting at i, the path i → i + lowbit(i) → ... Each step adds the lowbit. The number of steps until exceeding M=512. For i uniform in [1,512]: The number of steps is determined by how "carries" cascade. Expected value... For i with binary representation, the process: i, i|... Let me think of it as: the number of steps = the number of nodes in the "path" which equals the depth difference in the Fenwick structure. Actually, the Fenwick tree node i covers a range of size lowbit(i), and the parent covers lowbit(i)*2... The number of steps to reach the root ≈ log2(M) - log2(lowbit(i)) + 1 = 10 - log2(lowbit(i)). For i odd (prob 1/2): 10 steps. For i ≡ 2 mod 4 (prob 1/4): 9 steps. Expected = sum over j≥0 of P(lowbit = 2^j) × (10 - j) = sum_{j=0}^{9} 2^{-(j+1)} × (10-j) = (1/2)(10) + (1/4)(9) + (1/8)(8) + ... 

= 5 + 2.25 + 1 + 0.5 + ... ≈ 9.2. Hmm, that's high. But wait, that's for i uniform over [1, M]. In our case, the index pos+1 is determined by the query, and it's the block containing the p-th free slot. If blocks have similar counts, then pos+1 is roughly uniform-ish over blocks? Not exactly, but roughly.

Hmm, so the update path is ~9 iterations for M=512, similar to the descent. Total ~18 iterations. Hmm, that's not much better than the single Fenwick over positions (19+~15=34?). Let me compute the single-Fenwick update path for M = 2^19: expected steps = sum_{j} 2^{-(j+1)}(19-j) ≈ 19 - 1 = 18ish. So single Fenwick ≈ 19 + 18 = 37 iterations, block version ≈ 9 + 9 = 18 iterations. Good, 2x better.

Can we do better? What about a **3-level structure**: level sizes small. E.g., blocks of size 64, blocks grouped into super-blocks of 32 blocks, and super-blocks in a Fenwick of ~245 entries? Hmm, the top Fenwick search is still log(245) = 8 iterations, then the mid-level search over 32 = 5 iterations, then O(1) in the block. Total 13 + updates (8 + 5) = 26. Worse.

Alternatively, 2 levels with a *scan* at the bottom level? Hmm.

Let's think about the theoretical minimum: we need log2(N) bits of information resolution. Each Python loop iteration handles at most 1 bit (or more with clever tricks like using a 4-ary tree where each iteration examines 4 children... but that requires more ops per iteration).

Hmm, what about this: **use a "bucketed" approach where each block's free slots are in a sorted list, and the block-level search uses bisect on a Fenwick...** no.

**Alternative idea: use the "cumulative counts with lazy rebuild" + bisect!**

Here's a cleaner idea: maintain an array `cum` where cum[b] = total free slots in blocks 1..b. To find the block for query p, we use `bisect_left(cum, p)` — O(log nb) in C! That's much faster than a Python loop! But updates: when a block's count decreases, all cum[b] for b ≥ that block decrease by 1. That's an O(nb) update — too slow per query.

BUT: we can use a trick — a "lazy offset" per block! Instead of maintaining cum exactly, maintain a static cum array (from the initial block sizes) and a separate array `delta[b]` = number of removals in blocks ≤ b... no, that's the same problem.

Hmm, alternative: use bisect on a *partially stale* cum array and then correct with a scan. Specifically: maintain `cum_stale[b]` = cum as of the last rebuild. Since removals only decrease counts, cum_stale[b] ≥ cum_true[b]. The target block b* satisfies cum_true[b*-1] < p ≤ cum_true[b*]. With stale values, bisect_left(cum_stale, p) gives b0 ≥ ... hmm, we need to find b* which is ≥ the true position. Since cum_stale ≥ cum_true, cum_stale[b] ≥ p happens earlier or at the same time → b0 = bisect_left(cum_stale, p) ≤ b*? Let's see: cum_stale[b] ≥ cum_true[b]. We want the smallest b with cum_true[b] ≥ p. cum_stale[b] ≥ p is a weaker condition, so the smallest such b (call it b0) satisfies b0 ≤ b*. So we can start at b0 and scan forward. How far can b* - b0 be? It's the number of blocks by which the stale counts have accumulated errors. If we rebuild after every T removals, the error at block b is at most T (total removals so far... no: cum_stale[b] - cum_true[b] = number of removals in blocks 1..b since the rebuild ≤ T). The block b* - b0 ≤ error ≈ T. So the forward scan is ≤ T steps. Then after T queries, rebuild cum (O(nb) numpy op = fast).

Cost per query: bisect (C, ~0.3µs for a Python list... bisect on a list of 500 elements is fast, ~0.2µs) + forward scan of ≤ T steps (Python loop). With T = 32: 32 iterations per query — too slow. With T = 4: rebuild every 4 queries → nb=512 numpy ops... rebuild cost: 1.25e5 rebuilds × (numpy op on 512 elements ~ 3µs) = 0.4s. And scan of ≤4 steps per query = 4 iterations ≈ 0.5µs. Plus bisect 0.2µs. Total ~1µs per query → 0.5s. Hmm! Interesting.

But actually, we don't need numpy for the rebuild: cum = list(accumulate(sizes)) in C — `itertools.accumulate` is C-level! rebuild = `cum = list(accumulate(block_counts))` — for nb=512, that's ~10µs? Hmm, list(accumulate(...)) of 512 elements ≈ 5-10 µs. With 1.25e5 rebuilds → 1s. Hmm.

Let's balance: rebuild cost R = c·nb (c ≈ 20ns per element for list(accumulate) maybe ~15-30ns). Number of rebuilds = n_queries/T. Scan cost = T/2 average... Actually the scan is bounded by the accumulated error which is ≤ T but on average T/2? Hmm, and typically the error accumulates as removals happen, so if we query uniformly, the average forward distance is ~T/2·(something).

Total per query ≈ 0.2µs (bisect) + (T/2)·0.1µs (scan) + (c·nb)/T.
With nb = 512, c·nb = 10µs:
T=8: 0.2 + 0.4 + 1.25 = 1.85µs
T=16: 0.2 + 0.8 + 0.625 = 1.6µs
T=32: 0.2 + 1.6 + 0.31 = 2.1µs
Hmm, T=16 → 1.6µs. Not obviously better than the Fenwick (18 iterations × ~80ns = 1.4µs). 

Hmm. OK, the Fenwick two-level is about 1.5µs per query → 0.75s for the main loop. That's acceptable!

Wait, I estimated 150ns per Fenwick descent iteration earlier, now 80ns. Let's say ~100ns → 18 × 100ns = 1.8µs → 0.9s. Plus pop memmove ~0.2µs, plus loop overhead 0.3µs → ~2.3µs → 1.15s. Acceptable.

Hmm OK. But let me reconsider: maybe I should just do the simple single-Fenwick version and accept ~2-3s? Or the block version at ~1.2s? Let's do the block version — it's not that much more complex.

Hmm, wait. Actually, let me reconsider something. Let me reconsider using numpy for the whole thing with a smarter algorithm. 

**Numpy-friendly algorithm idea**: The reverse process: for k = N downto 1, remove the P_k-th free slot. 

Let's think about processing in reverse-of-reverse... 

Alternatively, think about the forward insertion process and use a "balanced BST via numpy bitset": maintain a bitset (as numpy uint64 array) of "occupied" positions... The forward process inserts element i at the P_i-th position of the array of i elements — that's an order-statistic query on the "occupied" positions among 1..? Hmm, in the forward process, when we insert element i, the array A_{i-1} occupies some set of positions in the final array [1..N]? We don't know the final positions during the forward process. 

But with the reverse process, everything is in the final position space. 

Hmm, what about this numpy idea for the reverse process: maintain a numpy uint8 array `free` of size N, and a Fenwick... no.

**Vectorized batch approach (revisited)**: I realize there might be a neat way. Let's think about the batch approach where we process B queries at a time and use numpy for the heavy lifting:

At batch start: `F` = sorted numpy array of free positions (length k). Also we could maintain a numpy cumsum-based structure.

For the batch, we need to handle sequential removals. Here's an idea: **process the batch queries in a small "compressed" space**: The queries in the batch have parameters p_1..p_B. All of them are in [1, k]. The removals within the batch affect ranks. 

Alternative: **simulate the batch using a Fenwick tree over the batch's "affected range"**? The affected range could be the whole array.

OK here's another thought: what if we use the following approach — process queries in batches, and for each batch, first compute the answers assuming no removals within the batch (using numpy: targets = F[p_t - 1] for all t — fully vectorized!), then detect conflicts. The assumption is wrong only if some earlier-removed element is before a later query's target. We could then re-simulate just the affected part...

How often does this happen? For random data, quite often. Hmm. But we can handle it: after computing the tentative targets, we can check validity: the true rank of target x_t = (rank of x_t in F) - (number of previously removed elements < x_t). If tentative target index = p_t - 1 and the true index should be p_t - 1 + c_t. We can compute c_t via a searchsorted of the removed list into the targets... it's iterative.

I think this is too complex and risky. Let's go with the pure-Python block approach.

Hmm, hold on. Let me reconsider the problem size: N ≤ 5e5. Is it possible that the test data is small? Probably includes the max case. Let's write reasonably fast code.

Let me reconsider: maybe there's an even better approach using **the fact that we can do the descent with fewer iterations by using a coarser top level**. 

What about a **two-level structure where the top level is a sorted list of (cumulative_count, block_index) with bisect**? The cumulative counts change with each removal (only by -1 for blocks after the removed one). Hmm, what if we maintain the top level as a list of block sizes and use a **partial rebuild** scheme: maintain `cum` list; when a block's size decreases by 1, we don't update `cum` immediately, but we track a global "removals since last rebuild" counter R. When R exceeds a threshold, rebuild `cum` from the current block sizes (C-level: list(accumulate)). For a query: use bisect on cum to find the candidate block b0 (which is ≤ the true block b*), then scan forward from b0 while the true cumulative count (computed as cum[b] - (number of removals in blocks ≤ b since the rebuild)) < p. Hmm, we'd need to track per-block removals since rebuild — that's a small array. The forward scan distance is bounded by the error, which is ≤ R.

Alternatively, simply scan forward and maintain a running "true count" — we can compute the true count for block b as cum[b] - rem_since[b] where rem_since[b] = number of removals in blocks 1..b since the rebuild. We can compute rem_since on the fly if we scan forward from b0 and also track removals... but removals can be in blocks before b0 too. Hmm, we could compute the correction for the prefix [1, b0] with a separate scan? That's O(nb).

Alternative simpler correction: maintain a second structure for "removals since rebuild" — a Fenwick over blocks? That defeats the purpose.

Hmm, OK. Alternatively: rebuild `cum` every T removals where T is chosen so the scan is short, and during the scan we compute the true count as cum[b] - (number of removals in blocks 1..b since rebuild). To compute that count quickly, maintain a separate Fenwick... no. 

Alternatively, maintain the block sizes array `sz` (updated on each removal, O(1)) and the stale `cum`. For a query: bisect to get b0 (candidate). Then scan forward from b0, but we also need the correction for blocks < b0. Hmm, that's the problem: the error at block b0 could be large (up to T), and bisect on the stale cum gives b0 ≤ b*, but we also might need to consider that the true cum at b0 might be < p by a lot... wait no, we need cum_true[b*-1] < p ≤ cum_true[b*]. With stale cum ≥ true cum. bisect_left(cum_stale, p) = smallest b0 with cum_stale[b0] ≥ p. Since cum_stale ≥ cum_true, b0 ≤ b*. Then scanning forward from b0 to b*: the distance = b* - b0 ≤ (number of blocks skipped due to staleness) ≤ error/T? Let's bound: cum_true[b] ≥ cum_stale[b] - E where E = max error. If cum_stale[b] ≥ p + E for b > b0... hmm, the distance b* - b0 could be up to the number of blocks where cum_stale ≥ p but cum_true < p. Each such block has cum_stale[b] - cum_true[b] = error at b which grows with removals. So the distance is bounded by the number of removals since the last rebuild, roughly. So with T removals between rebuilds, the scan is ≤ T steps.

But to compute cum_true during the scan, we need to know the removals in blocks ≤ b, which includes those in blocks < b0. Hmm. We could just maintain `cum` exactly but with a cheaper update... 

Alternative: use `array` module and numpy for the cum update: `cum[b:] -= 1` is a numpy op of O(nb) — too slow per query (~3µs).

Hmm, OK: what if the top-level Fenwick is over a *small* number of blocks by making blocks large, and the within-block search uses a **numpy bitset with popcount-based binary search**? Within a block of size 4096 represented as a numpy uint64 array of 64 words: finding the r-th set bit: we can compute the prefix counts via np.cumsum over 64 words (~1-2µs). Too slow.

OK, I'll stop optimizing and go with the two-level Fenwick + sorted lists. Actually, hmm, let me reconsider one more option: 

**Option D: single Fenwick over N positions, but with the "find" done via a precomputed... ** no.

Let me also consider: maybe use `array('i')` for the tree? Plain lists are faster for element access.

Let me write the final code carefully.

```python
import sys
from itertools import accumulate

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    Pl = data[1:n+1]  # list of bytes
    # block decomposition
    B = 512
    nb = (n + B - 1) // B
    blocks = [None] * nb
    start = 1
    for b in range(nb):
        end = start + B - 1
        if end > n: end = n
        blocks[b] = list(range(start, end + 1))
        start = end + 1
    M = 1
    while M < nb: M <<= 1
    tree = [0] * (M + 1)
    for b in range(nb):
        tree[b+1] = len(blocks[b])
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]
    powers = []
    v = M >> 1
    while v:
        powers.append(v)
        v >>= 1
    ans = [0] * n
    k = n
    for idx in range(n - 1, -1, -1):
        rem = int(Pl[idx])
        pos = 0
        for bit in powers:
            npos = pos + bit
            t = tree[npos]
            if t < rem:
                pos = npos
                rem -= t
        x = blocks[pos].pop(rem - 1)
        ans[x - 1] = k
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i
        k -= 1
    sys.stdout.write(' '.join(map(str, ans)))

main()
```

Wait: there's an issue with the descent when M > nb: the padded blocks (nb..M-1) have size 0, and the Fenwick was built correctly for size M (with zeros). The descent finds pos ≤ nb-1 as argued. ✓

Let me double check the descent invariant with padding. Fenwick over M entries a[1..M] where a[i] = block size for i ≤ nb, 0 for i > nb. Descent: pos=0, for bit in [M/2, ..., 1]: npos = pos+bit; if tree[npos] < rem: pos=npos; rem -= tree[npos]. This finds pos = largest index with prefix(pos) < p, where prefix(pos) = a[1]+...+a[pos]. Then answer block = pos+1 with the rem-th element. Since p ≤ total = prefix(M) and prefix(nb) = total, pos < nb ✓ (because prefix(pos) < p ≤ prefix(nb) implies pos < nb... careful: if prefix(pos) < p ≤ prefix(nb), then pos < nb? If pos ≥ nb then prefix(pos) ≥ prefix(nb) ≥ p, contradiction ✓).

Good.

Now let's trace the first sample:
n=4, P=[1,1,2,1]. B=512 → nb = 1. blocks[0] = [1,2,3,4]. M=1. tree = [0,0]... wait M=1, tree size M+1 = 2: tree[1] = len(blocks[0]) = 4. Then the build loop: i=1: j = 1+1 = 2 > M=1 → skip. powers: v = M>>1 = 0 → powers = []. 

Then the descent: pos=0, rem=p, no powers → pos=0. blocks[0].pop(rem-1) ✓. Then i = 1; while i <= M=1: tree[1] -= 1; i += 1 → 2 > 1 stop ✓.

k=4: rem=P[3]=1 → pop(0) → x=1 → ans[0]=4 ✓ (element 4 at position 1). blocks[0]=[2,3,4].
k=3: rem=P[2]=2 → pop(1) → x=3 → ans[2]=3 ✓. blocks=[2,4].
k=2: rem=P[1]=1 → pop(0) → x=2 → ans[1]=2 ✓. blocks=[4].
k=1: rem=P[0]=1 → pop(0) → x=4 → ans[3]=1 ✓.
Output: "4 2 3 1" ✓.

Second sample: n=5, P=[1,2,3,4,5]. blocks[0]=[1..5], M=1.
k=5: p=5 → pop(4) → x=5 → ans[4]=5. blocks=[1,2,3,4].
k=4: p=4 → pop(3) → x=4 → ans[3]=4. blocks=[1,2,3].
k=3: p=3 → pop(2) → x=3 → ans[2]=3 ✓.
k=2: p=2 → pop(1) → x=2 → ans[1]=2 ✓.
k=1: p=1 → pop(0) → x=1 → ans[0]=1 ✓.
Output "1 2 3 4 5" ✓.

Great.

Now, let's think about whether the block-based approach handles the case where n is small — yes.

Let me reconsider the choice of B. The trade-off: larger B → fewer blocks (fewer Fenwick iterations) but bigger memmove on pop. Let's pick B = 1024? For n=5e5: nb=489, M=512, powers length 9. Descent 9 iterations. Update path avg ~ (10 - log2(lowbit)) summed ≈ let me recompute for M=512: expected steps = sum_{j=0}^{8} P(lowbit=2^j)·(steps) ... Let me just say ~8. Total ~17 iterations. Memmove avg = 512 elements × 8 bytes = 4KB per pop → total 2GB → ~0.3s.

With B=512: nb=977, M=1024, descent 10, update ~9 → 19 iterations; memmove avg 2KB → 1GB → 0.15s.

Both similar. Let's use B = 700-ish? Let's use B = 1024 for fewer Python iterations, or B=512. Hmm. Actually, note that the number of blocks nb also depends on how the blocks get emptied — they never split, so nb is fixed.

I'll use B = 512. Hmm, actually let me think about which is better. Python loop iterations dominate. Let's use B=1024 → 17 iterations vs B=512 → 19 iterations. The difference is small. Memmove: 4KB vs 2KB per pop, both fast. Let's use B = 1024.

Hmm, but wait: there's another consideration — the initial creation of blocks: `list(range(start, end+1))` for 489 blocks of 1024 → 5e5 elements total. That's fine (~50ms).

Actually, here's a thought: could we use tuples instead of lists? No, we need pop.

Alternatively, we could avoid creating the initial lists with range() per block — it's fine.

Let me now think about the parsing: `data = sys.stdin.buffer.read().split()` creates 5e5+1 byte objects — that's maybe 0.1-0.2s and lots of memory (5e5 × ~40 bytes = 20MB). Then `int(Pl[idx])` per iteration: 5e5 int() calls on bytes → ~0.1s? Alternatively `P = list(map(int, data[1:]))` → creates the ints upfront (~0.08s) and then indexing is fast. Let's do: `P = array of ints`. Using `map(int, ...)` is faster than individual calls in a loop? Probably similar. But indexing into a list of ints is faster than calling int(). Let's do the upfront conversion.

Memory: data list (5e5 bytes objects) + P list (5e5 ints) + blocks (5e5 ints in lists) + ans (5e5 ints) + tree. Should be OK (maybe 100-150MB... hmm). Let's estimate: each small int object in CPython is 28 bytes, but small ints (-5..256) are cached. Our ints are up to 5e5 → each unique int object 28 bytes, but many are shared (the values 1..n appear once each in blocks and in P... P values can repeat). Total distinct int objects: ~5e5 (from P, but many repeat) + 5e5 (blocks positions) → maybe 1e6 int objects = 28MB, plus list pointers 8 bytes × (5e5×4 lists) = 16MB, plus the data list of bytes objects: 5e5 × (33 + overhead) ≈ 5e5 × 40 = 20MB. Total maybe 100MB. Should be acceptable (typical limit 1024MB).

We can delete `data` after conversion to free memory.

Let me also handle output: `' '.join(map(str, ans))` creates a big string ~3.4MB. Fine. Or use sys.stdout.write.

Now, one more consideration: the `for idx in range(n-1,-1,-1)` loop with `k = n` decrementing. Alternatively `for k in range(n,0,-1): rem = P[k-1]`. Indexing P[k-1] is fine.

Let me write the final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:n+1]))
    del data
    B = 1024
    nb = (n + B - 1) // B
    blocks = []
    ap = blocks.append
    s = 1
    for _ in range(nb):
        e = s + B - 1
        if e > n:
            e = n
        ap(list(range(s, e + 1)))
        s = e + 1
    M = 1 << (nb - 1).bit_length() if nb > 1 else 1
```
Hmm, for nb=1: (1-1).bit_length() = 0 → 1<<0 = 1 ✓. For nb=489: (488).bit_length() = 9 → 512 ✓. For nb=512: (511).bit_length()=9 → 512 ✓. For nb=513: 512.bit_length()=10 → 1024 ✓. Good, so `M = 1 << (nb - 1).bit_length()` works for all nb ≥ 1.

```python
    M = 1 << (nb - 1).bit_length()
    tree = [0] * (M + 1)
    for b in range(nb):
        tree[b + 1] = len(blocks[b])
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]
    powers = []
    v = M >> 1
    while v:
        powers.append(v)
        v >>= 1
    ans = [0] * n
    for k in range(n, 0, -1):
        rem = P[k - 1]
        pos = 0
        for bit in powers:
            npos = pos + bit
            t = tree[npos]
            if t < rem:
                pos = npos
                rem -= t
        ans[blocks[pos].pop(rem - 1) - 1] = k
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i
    sys.stdout.write(' '.join(map(str, ans)))

main()
```

Hmm, edge case: n=1 → nb=1, M=1, powers=[]. P[0]=1. k=1: rem=1, pos=0, blocks[0].pop(0) = 1 → ans[0]=1 ✓. Output "1" ✓.

Let me double check the Fenwick build for the padding case. Suppose nb=3, M=4. tree[1]=|b0|, tree[2]=|b1|, tree[3]=|b2|, tree[4]=0. Build loop:
i=1: j=2 → tree[2] += tree[1] → tree[2] = |b0|+|b1| ✓ (node 2 covers blocks 1-2).
i=2: j=4 → tree[4] += tree[2] → tree[4] = |b0|+|b1| ✓ (node 4 covers blocks 1-4, and blocks 3,4 contribute... wait, node 4 covers 1..4 = b0,b1,b2,pad. But tree[4] = tree[2] only = |b0|+|b1|. That's missing |b2|. Hmm! The standard Fenwick build: tree[i] = sum of a[i-lowbit(i)+1..i]. For i=4: a[1..4]. Let me redo the build: initialize tree[i] = a[i] for all i (tree[1]=a1, tree[2]=a2, tree[3]=a3, tree[4]=a4=0). Then for i=1..M: j = i + lowbit(i); if j ≤ M: tree[j] += tree[i].
i=1: tree[2] += tree[1] → tree[2] = a1+a2 ✓.
i=2: tree[4] += tree[2] → tree[4] = a4 + a1 + a2 = 0+a1+a2. Hmm, that's wrong: tree[4] should be a1+a2+a3+a4.
i=3: tree[4] += tree[3] → tree[4] = a1+a2+a3+a4 ✓. 

Oh wait, the loop goes i=1,2,3,...,M and i=3 updates j=3+1=4 → tree[4] += tree[3]. Yes, since I iterate i in increasing order over ALL i (1..M), not just powers of 2. So the build is correct ✓ (that's the standard O(M) build).

But in my code I wrote:
```python
for i in range(1, M+1):
    j = i + (i & -i)
    if j <= M:
        tree[j] += tree[i]
```
Yes, that iterates all i from 1 to M ✓.

Good.

Now, let me reconsider the correctness of the overall algorithm once more with a slightly more complex example, e.g., sample 1 done above ✓. Let me do another manual test.

Test: n=3, P = [1, 2, 2]. Forward: A=[1]. Insert 2 at position 2: A=[1,2]. Insert 3 at position 2: A=[1,3,2].
Reverse algorithm: free = {1,2,3}. k=3: p=2 → 2nd free = 2 → ans[2]=3 → A[3]=3. free={1,3}. k=2: p=2 → 2nd free = 3 → ans[3]=2 ✓. free={1}. k=1: p=1 → 1 → ans[1]=1 ✓. Result: [1,3,2] ✓.

Another test: n=5, P=[1,2,1,3,2]:
Forward: A=[1]. i=2,p=2: [1,2]. i=3,p=1: [3,1,2]. i=4,p=3: [3,1,4,2]. i=5,p=2: [3,5,1,4,2].
Reverse: free={1,2,3,4,5}. k=5,p=2 → 2 → ans[2]=5. free={1,3,4,5}. k=4,p=3 → 3rd = 4 → ans[4]=4. free={1,3,5}. k=3,p=2 → 3 → ans[3]=3. free={1,5}. k=2,p=1 → 1 → ans[1]=2. free={5}. k=1,p=1 → 5 → ans[5]=1.
Result: [2,5,3,4,1]. 

But forward gave [3,5,1,4,2]. Mismatch! Let me recheck.

Forward: A=[] . i=1: insert 1 at position 1 → A=[1]. i=2, p=2: insert 2 as the 2nd element → A=[1,2]. i=3, p=1: A=[3,1,2]. i=4, p=3: A = first 2 elements [3,1] + [4] + rest [] = [3,1,4,2]. i=5, p=2: first 1 element [3] + [5] + rest [1,4,2] = [3,5,1,4,2]. So forward result: [3,5,1,4,2].

Reverse algorithm gave [2,5,3,4,1]. So something's wrong! Let me re-examine.

The reverse algorithm: A_N with element N removed = A_{N-1}. Check: A_5 = [3,5,1,4,2]; remove element 5 (at position 2 = P_5 ✓) → [3,1,4,2] = A_4 ✓. A_4: element 4 is at position 3 = P_4 ✓; removing it gives [3,1,2] = A_3 ✓. A_3: element 3 at position 1 = P_3 ✓; removing gives [1,2] = A_2 ✓. A_2: element 2 at position 2 = P_2 ✓; removing gives [1] ✓. 

So the claim: at step k, the free slots are the positions occupied by elements 1..k in the final array, and element k is at the P_k-th of them. Let's verify with the example: free = {1,2,3,4,5} initially. k=5: element 5 is at position P_5 = 2 in A_5. The 2nd free slot = 2 ✓ → ans[2] = 5 ✓ (matches [3,5,1,4,2] with A[2]=5 ✓).

Then free = {1,3,4,5}. k=4: element 4 should be at the 2nd... wait P_4 = 3. The 3rd free slot in {1,3,4,5} is 4 → ans[4] = 4 ✓ (A[4] = 4 ✓). I previously wrote ans[4]=4 — yes that matches!

Then free = {1,3,5}. k=3: P_3 = 1 → 1st free = 1 → ans[1] = 3 ✓ (A[1]=3 ✓). I wrote ans[3]=3 before — that was my error. Let me redo: free = {1,3,5}, 1st free = 1 → ans[1] = 3. ✓

Then free = {3,5}. k=2: P_2 = 2 → 2nd free = 5 → ans[5] = 2 ✓ (A[5]=2 ✓).

Then free = {3}. k=1: P_1=1 → 3 → ans[3] = 1 ✓.

Result: ans = [3,5,1,4,2] ✓✓. 

I made an arithmetic error before. The algorithm is correct.

Now let's also double-check the descent logic once more with a case where M > nb.

Let's test with B=2, n=5: blocks = [[1,2],[3,4],[5]], nb=3, M=4. tree[1]=2, tree[2]=2, tree[3]=1, tree[4]=0.
Build: i=1: j=2 → tree[2] += tree[1] → 4. i=2: j=4 → tree[4] += tree[2] → 4. i=3: j=4 → tree[4] += tree[3] → 5. i=4: j=8 > 4 skip.
So tree = [0,2,4,1,5] ✓ (tree[4] = total = 5 ✓, tree[2] = blocks 1-2 = 4 ✓, tree[3] = block 3 = 1 ✓).

Powers = [2,1].

Query k=5, p=2: pos=0. bit=2: npos=2, tree[2]=4, is 4 < 2? No. bit=1: npos=1, tree[1]=2 < 2? No. → pos=0, rem=2. blocks[0].pop(1) = 2 → ans[2]=5 ✓. Update: i=1: tree[1] -= 1 → 1; i=2: tree[2] -= 1 → 3; i=4: tree[4] -= 1 → 4; i=4+4=8 > 4 stop ✓.

Query k=4, p=3: free = {1,3,4,5}. pos=0. bit=2: npos=2, tree[2]=3 < 3? No. bit=1: npos=1, tree[1]=1 < 3 → pos=1, rem=2. → block index 1 (0-based) = blocks[1] = [3,4]; pop(rem-1) = pop(1) = 4 → ans[4]=4 ✓. Update: i=2: tree[2] -= 1 → 2; i=4: tree[4] -= 1 → 3 ✓.

Query k=3, p=1: free={1,3,5}. pos=0. bit=2: npos=2, tree[2]=2 < 1? No. bit=1: npos=1, tree[1]=1 < 1? No. → pos=0, rem=1. blocks[0].pop(0) = 1 → ans[1]=3 ✓. Update: i=1 → tree[1]=0; i=2 → tree[2]=1; i=4 → tree[4]=2 ✓.

Query k=2, p=2: free={3,5}. pos=0. bit=2: npos=2, tree[2]=1 < 2 → pos=2, rem=1. bit=1: npos=3, tree[3]=1 < 1? No. → pos=2, rem=1. blocks[2] = [5]; pop(0) = 5 → ans[5]=2 ✓. Update: i=3: tree[3] -= 1 → 0; i=4: tree[4] -= 1 → 1 ✓.

Query k=1, p=1: pos=0. bit=2: npos=2, tree[2]=1 < 1? No. bit=1: npos=1, tree[1]=0 < 1 → pos=1, rem=1. blocks[1] = [3,4]; pop(0) = 3 → ans[3]=1 ✓.

Result: [3,5,1,4,2] ✓. 

Now let's finalize. A few more optimizations to consider:

1. Instead of `for bit in powers`, we could unroll? No, keep it.
2. Localize `tree`, `blocks`, `powers`, `ans` as locals in main() ✓ (they are).
3. `P` as a list of ints ✓.

One more potential optimization: skip the `int()` conversion of P by parsing differently? `data = sys.stdin.buffer.read().split()` then `map(int, ...)`. It's fine.

Actually, here's a faster parse: `data = sys.stdin.buffer.read().split()` then use `array('i', map(int, data))`? A plain list is fine and faster to index.

Alternatively, we can avoid the full conversion by processing in reverse: `P = list(map(int, reversed(data[1:n+1])))` — then we iterate forward with index 0..n-1 and k = n - idx. That avoids the `P[k-1]` computation. Minor.

Let me restructure:

```python
    P = list(map(int, data[1:n+1]))
    P.reverse()   # P[0] = P_n, P[1] = P_{n-1}, ...
    ans = [0]*n
    k = n
    for idx in range(n):
        rem = P[idx]
        ...
        ans[x-1] = k
        k -= 1
```

Or use `for rem in P:` and a separate counter k. That's cleanest:

```python
    k = n
    for rem in P:   # P reversed
        pos = 0
        for bit in powers:
            npos = pos + bit
            t = tree[npos]
            if t < rem:
                pos = npos
                rem -= t
        ans[blocks[pos].pop(rem-1) - 1] = k
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i
        k -= 1
```

Good.

Hmm, one concern: is the inner `for bit in powers` loop the best? An alternative is a while loop with bit >>= 1:
```python
        bit = M >> 1
        while bit:
            npos = pos + bit
            t = tree[npos]
            if t < rem:
                pos = npos
                rem -= t
            bit >>= 1
```
This has 5 ops vs the for-loop's 5 ops (plus the for-iterator overhead). The for loop over a precomputed list is generally a bit faster. Keep the for loop.

Another micro-optimization: since `powers` is a tuple/list, `for bit in powers` is fast.

Let me also consider: can we reduce the number of descent iterations by noting the answer is often in the same block as the previous query? Hmm, we could cache: if the previous query was in the same block... but the count changes. Not reliable.

I think the solution is good. Let me also consider memory: for n=5e5, blocks contain 5e5 ints total (as lists) — but note these int objects are also shared with... `list(range(start, end+1))` creates new int objects for values > 256. So 5e5 int objects ≈ 14MB + list storage 4MB. P list: 5e5 ints — many are repeats of values 1..n; map(int,...) creates new objects for each (except small ints cached). So another ~14MB + 4MB pointers. ans: 5e5 ints referencing values k which are already created in the loop (range objects create them)... `k` values come from the counter, so they're existing objects ✓. ans list: 4MB. tree: M+1 ≈ 1025 ints. data: the split list of 5e5 bytes objects — we delete it after conversion, but during conversion both exist (~30MB). Fine.

Total maybe 80-120MB. OK.

Actually, hmm, one thing: `sys.stdin.buffer.read().split()` for 5e5 numbers — the input size is ~3.5MB. Fine.

Let me write the final solution.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    vals = data[1:n + 1]
    del data
    P = list(map(int, vals))
    P.reverse()
    del vals

    B = 1024
    nb = (n + B - 1) // B
    blocks = []
    s = 1
    for _ in range(nb):
        e = s + B - 1
        if e > n:
            e = n
        blocks.append(list(range(s, e + 1)))
        s = e + 1

    M = 1 << (nb - 1).bit_length()
    tree = [0] * (M + 1)
    for b in range(nb):
        tree[b + 1] = len(blocks[b])
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]

    powers = []
    v = M >> 1
    while v:
        powers.append(v)
        v >>= 1

    ans = [0] * n
    k = n
    for rem in P:
        pos = 0
        for bit in powers:
            npos = pos + bit
            t = tree[npos]
            if t < rem:
                pos = npos
                rem -= t
        ans[blocks[pos].pop(rem - 1) - 1] = k
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i
        k -= 1

    sys.stdout.write(' '.join(map(str, ans)))

main()
```

Wait, there's a subtle issue with the update loop `while i <= M`. As discussed, we must update nodes up to M (not just nb) because nodes with index > nb can have ranges that include real blocks. ✓ Already handled.

Hmm, but hold on: what about nodes with index in (nb, M] whose ranges include only padded blocks? E.g., node 8 when nb=5, M=8: node 8 covers 1..8, includes real blocks ✓. In general, node i covers (i-lowbit(i), i]. For i in (nb, M], the range (i-lowbit(i), i] might be entirely beyond nb. E.g., nb=5, M=8: node 6 covers (4,6] = blocks 5,6 — includes block 5 (real). Node 7 covers (6,7] = block 7 — all padded. If we decrement tree[7] incorrectly, does it matter? tree[7] is never read during the descent if... hmm, during the descent we read tree[pos+bit]. Could pos+bit = 7? pos is a sum of powers of 2 (from [4,2,1]), so pos ∈ {0..7} and any value is reachable. If pos+bit = 7, we'd read tree[7]. If tree[7] is corrupted (decremented wrongly), the descent could be wrong.

But wait — would the update loop even reach node 7? The update goes i = pos+1, then i += lowbit(i). Starting from a real block index ≤ nb ≤ 5. If we start at i=5: 5 → 6 → 8. So we'd visit 6 and 8 but not 7 ✓. Node 7 would only be visited if we started at 7 (impossible, since pos+1 ≤ nb) or ... The update path only includes ancestors of nodes ≤ nb. Is node 7 an ancestor of any node ≤ 5? Node 7 covers (6,7] = block 7, which doesn't contain any real index → node 7 is not an ancestor of any real node ✓. So the update never touches nodes that cover only padded blocks... 

Hmm, but is that right in general? The update path from index i visits exactly the nodes whose range contains i. If a node's range contains no real index, it's not visited ✓. And such nodes have tree value 0 always (correct, since their range sum = 0 in the true array too — as long as we never decrement them). ✓ 

But careful: could a node whose range partially includes real blocks be visited and decremented correctly? Yes, decrementing is correct ✓.

So the invariant holds: tree[i] always equals the true range sum ✓. And nodes not on any real path stay 0 ✓.

Now let's double check the descent with padded nodes: reading tree[npos] where npos covers only padded blocks → value 0 < rem → we'd move pos there. Hmm! Is that possible? If pos+bit covers only padded blocks, then... Let's think: pos < nb (as established, since prefix(pos) < p ≤ total). But during the descent, intermediate pos values are also < ... hmm. Let's think about whether the descent can step into a region of padded blocks and then come back.

The standard Fenwick descent: at each step with bit b, pos is a multiple of... Let's think. The invariant of the descent: after processing powers down to bit b, pos is the largest index such that prefix(pos) < p and pos is a multiple of 2b? Hmm, let's think again.

Standard argument: at the start (before considering bit = M/2), pos = 0. We claim after considering bit, pos is the largest multiple of 2·bit... Let me think in terms of the array a[1..M]. The descent computes pos = the largest index with prefix(pos) < p, processed greedily by bits. The greedy works because prefix is monotone: we're finding pos in binary. The greedy algorithm: for bit from high to low, tentatively set that bit in pos and check if prefix(pos) < p; if yes, keep it.

The final pos satisfies prefix(pos) < p ≤ prefix(pos+1). The candidate positions considered are pos+bit where pos is a sum of higher bits. Since pos < 2·(next bit considered)·... Let's verify the concern: can the greedy consider a pos' that's beyond nb and then not take it (because tree[pos'] ≥ rem)? If pos' covers only padded blocks and pos' > nb, then the true prefix(pos') = total ≥ p, so the check `tree[pos'] < rem` — where rem = p - prefix(pos_current) — hmm, tree[pos'] here is the Fenwick node value covering (pos'-lowbit, pos'], not the prefix. 

Let's think concretely: is it possible that the greedy considers a node npos > nb and takes the step (because tree[npos] < rem)? If it takes the step, then pos becomes npos > nb, and then prefix(pos) < p. But prefix(pos) ≥ prefix(nb) = total ≥ p. Contradiction. So the greedy never takes a step to a position > nb ✓ (since prefix is monotone and prefix(nb) ≥ p).

Wait, but is `prefix(pos) < p ⟺ the check tree[npos] < rem`? The check `tree[npos] < rem` is equivalent to prefix(pos) + range(pos, npos] < p, i.e., prefix(npos) < p (where range(pos,npos] = the block covered by the Fenwick node npos = (npos - lowbit(npos), npos] = (pos, npos] given the standard structure). Yes, that's the standard property ✓.

So pos always stays < nb ✓. And the final block index pos+1 ≤ nb ✓, so blocks[pos] is a real block ✓.

But could the greedy *read* tree[npos] for npos > nb and get a wrong value that causes it to NOT take a step it should have taken? If npos > nb, then the node covers (pos, npos]. Since prefix(npos) ≥ prefix(nb) ≥ p, the true node value = prefix(npos) - prefix(pos) ≥ p - prefix(pos) = rem, so tree[npos] ≥ rem → correctly not taking the step ✓ (as long as tree[npos] is accurate, which we argued it is — for nodes covering only padded blocks it stays 0, which is accurate since their range sum is 0 ✓; for nodes partially covering real blocks, they're maintained correctly ✓).

Hmm wait, one issue: for npos > nb, the node value covers (pos, npos] which includes real blocks. Is tree[npos] maintained correctly by our update loop? The update loop decrements all nodes whose range contains the removed index. Node npos's range contains a real index (the removed one or others), so if the removed index is in (pos, npos], node npos is decremented ✓. And if the removed index is not in that range, node npos isn't decremented, correctly ✓. So yes, tree[npos] always equals the true range sum for all npos ≤ M ✓.

Great, the algorithm is correct.

Let me now double check `M = 1 << (nb - 1).bit_length()`:
- nb=1: (0).bit_length()=0 → M=1 ✓.
- nb=2: (1).bit_length()=1 → M=2 ✓.
- nb=3: (2).bit_length()=2 → M=4 ✓.
- nb=4: (3).bit_length()=2 → M=4 ✓.
✓.

And powers = [M>>1, ..., 1]. For M=1, powers=[] ✓.

Now let me reconsider the block size B once more. There's another consideration: memory locality for pop. Let's use B=512 or 1024. I'll go with 512 for slightly smaller memmove and nb≈977 → M=1024 → 10 descent iterations. Hmm, vs B=1024 → nb=489 → M=512 → 9 iterations. 

The difference between 10 and 9 iterations is ~10% of the descent. The memmove difference: B=512 avg pop moves 256 elements (2KB); B=1024 avg 512 (4KB). The memmove at ~10GB/s: 0.2µs vs 0.4µs. Hmm, roughly equal trade-offs. Let's pick B=1024 (fewer Python ops). Actually, hmm, let me think about which cost dominates: Python loop iteration ~80-150ns. So 1 iteration ≈ 0.1µs vs memmove difference 0.2µs. So B=1024 wins slightly. Let's use B=2048? nb=245 → M=256 → 8 iterations; memmove avg 1024 elements = 8KB → 0.8µs. Then B=1024 (9 iter + 0.4µs) vs B=2048 (8 iter + 0.8µs): difference is 0.1µs vs 0.4µs → B=1024 better. And B=512 (10 iter + 0.2) vs B=1024 (9+0.4): 0.1 vs 0.2 → B=512 slightly better. Meh. Let's use B=768? nb=652 → M=1024 → 10 iterations. Hmm.

I'll use B=512. Actually, let me think about a subtle point: the pop() on a list — for small lists, `list.pop(i)` involves: allocate result, memmove. For i in the middle of a 512-element list, memmove of ≤2KB is quick (~50-100ns including call overhead). For 4KB, ~150ns. Either way small compared to the Python loop.

I'll go with B=512 → M=1024, 10 descent iterations, avg update ~9. Total ~19 iterations.

Hmm, with B=1024: 9 descent + ~8 update = 17. With B=2048: 8 + 7 = 15 iterations, memmove 8KB ~0.3µs extra. 2 fewer iterations ≈ 0.2-0.3µs. About equal. Let me use B=1024 as a middle ground.

Actually, you know what, let me reconsider: maybe I should think about the update loop cost more carefully, since it might dominate. The update path from block index i: number of steps = number of ancestors. For M=512 (B=1024): expected ~8-9. For M=256 (B=2048): expected ~7-8. Hmm.

Alternatively — idea to speed up the update: **don't update the Fenwick immediately; instead, use a "lazy" approach where we update the block size list immediately and rebuild the Fenwick periodically**. But then the descent uses stale counts... 

Hmm, here's a cleaner idea combining both: Use the Fenwick for the descent but make it "lazy" with a threshold: The counts in the tree become stale (overestimates) as we remove. If the total staleness is bounded (say ≤ S removals since the last rebuild), then... the descent might return a wrong block. Hmm, we'd need to correct. 

Actually here's a neat correction scheme: maintain the exact block sizes in a list `sz` and the stale Fenwick. During the descent, we get a candidate pos with the stale tree. Then we compute the true prefix sum up to pos... that's O(nb). No good.

OK, let's finalize with the straightforward approach.

One more thought on performance: the inner loops total ~17 iterations/query × 5e5 = 8.5e6 iterations. At ~100ns each → 0.85s. Plus overhead ~0.5s. Total ~1.5s. Acceptable.

Let me write the final code cleanly.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:n + 1]))
    del data
    P.reverse()

    B = 1024
    nb = (n + B - 1) // B
    blocks = []
    s = 1
    for _ in range(nb):
        e = s + B - 1
        if e > n:
            e = n
        blocks.append(list(range(s, e + 1)))
        s = e + 1

    M = 1 << (nb - 1).bit_length()
    tree = [0] * (M + 1)
    for b in range(nb):
        tree[b + 1] = len(blocks[b])
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]

    powers = list(range(M >> 1, 0, -2))  # careful: this gives M/2, M/4, ...? range(M>>1, 0, -2) is wrong!
```
No — `range(M>>1, 0, -2)` gives M/2, M/2-2, ... which is wrong. Let's build properly:
```python
    powers = []
    v = M >> 1
    while v:
        powers.append(v)
        v >>= 1
```
Or `powers = [M >> (i+1) for i in range(M.bit_length()-1)]`. For M=1024: bit_length=11, range(10) → i=0..9 → 512, 256, ..., 1 ✓ (M>>10 = 1) ✓.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:n + 1]))
    del data
    P.reverse()

    B = 1024
    nb = (n + B - 1) // B
    blocks = []
    s = 1
    for _ in range(nb):
        e = s + B - 1
        if e > n:
            e = n
        blocks.append(list(range(s, e + 1)))
        s = e + 1

    M = 1 << (nb - 1).bit_length()
    tree = [0] * (M + 1)
    for b in range(nb):
        tree[b + 1] = len(blocks[b])
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]
    powers = [M >> i for i in range(1, M.bit_length())]

    ans = [0] * n
    k = n
    for rem in P:
        pos = 0
        for bit in powers:
            np_ = pos + bit
            t = tree[np_]
            if t < rem:
                pos = np_
                rem -= t
        ans[blocks[pos].pop(rem - 1) - 1] = k
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i
        k -= 1

    sys.stdout.write(' '.join(map(str, ans)) + '\n')

main()
```

Check `powers = [M >> i for i in range(1, M.bit_length())]`: for M=1, bit_length=1 → range(1,1) is empty → powers=[] ✓. For M=1024: range(1,11) → 512,256,...,1024>>10=1 ✓ (10 items) ✓.

I think this is good. Let me also add a fallback for potential edge cases: n could be 1 → handled.

Wait, what if the input has fewer than n+1 tokens? Not per constraints.

One more consideration: what if there are trailing tokens/extra whitespace — handled by split().

Let me reconsider the memory of `blocks` creation loop: for nb=489 blocks of 1024 → fine.

Let me reconsider: is there any risk that `rem - 1` is out of range for `blocks[pos]`? rem ≤ len(blocks[pos]) because rem = p - prefix(pos) and p ≤ prefix(pos+1) → rem ≤ a[pos+1] = len(blocks[pos]) ✓. And rem ≥ 1 ✓ (since p > prefix(pos) implies rem ≥ 1).

Also p ≥ 1 always ✓ (P_i ≥ 1).

I'm fairly confident. Let me finalize.

Actually, let me reconsider whether to add a small optimization: the `ans[blocks[pos].pop(rem-1) - 1] = k` line. Fine.

Also, should I worry that `k -= 1` in the loop adds overhead? We could instead use `enumerate`. Let's use:

```python
    k = n
    for rem in P:
        ...
        k -= 1
```
That's 2 extra ops per iteration. Alternatively, precompute a list `ks = range(n,0,-1)` and `for rem, k in zip(P, range(n,0,-1))` — zip is fast. Let's do that:

```python
    for rem, k in zip(P, range(n, 0, -1)):
```
This is clean and fast ✓.

Final answer below.

Actually, one more thought: should I worry about extremely deep recursion? No recursion used ✓.

Let me also double check the output format: "Print A_1, ..., A_N separated by spaces" ✓.

Let me write it out.
</thinking>

## Approach

**Key observation (reverse trick):**

If we let `A_i` be the array after inserting `1..i`, then `A_N` is built by inserting `N` into `A_{N-1}`, so:
- `A_N` with element `N` removed **is** `A_{N-1}` (element `N` sits at position `P_N`).

So process `k = N, N-1, …, 1`: the "free slots" (positions not yet assigned to `k+1..N`) are exactly the positions occupied by `1..k` in the final array, and element `k` must be at the **P_k-th free slot**. Remove it, repeat.

This is an order‑statistics deletion problem. To make it fast in CPython I use a **two-level structure**:

* positions `1..N` split into blocks of size `B`; each block is a **sorted Python list of its free slots** → picking the `rem`-th free slot inside a block is a single `list.pop(rem-1)` (C-level memmove).
* a **Fenwick tree over blocks** (padded to a power of two), where "find the p-th free slot overall" is a standard binary-lifting descent — only ~9 Python loop iterations instead of ~19 for a full-size Fenwick.

Verified on sample 1: `4 2 3 1`, and on sample 2: `1 2 3 4 5`.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:n + 1]))
    del data
    P.reverse()          # P now goes from k=N down to k=1

    B = 1024
    nb = (n + B - 1) // B
    blocks = []
    s = 1
    for _ in range(nb):
        e = s + B - 1
        if e > n:
            e = n
        blocks.append(list(range(s, e + 1)))
        s = e + 1

    M = 1 << (nb - 1).bit_length()          # power of two >= nb
    tree = [0] * (M + 1)
    for b in range(nb):
        tree[b + 1] = len(blocks[b])
    for i in range(1, M + 1):
        j = i + (i & -i)
        if j <= M:
            tree[j] += tree[i]
    powers = [M >> i for i in range(1, M.bit_length())]

    ans = [0] * n
    for rem, k in zip(P, range(n, 0, -1)):
        pos = 0
        for bit in powers:
            np_ = pos + bit
            t = tree[np_]
            if t < rem:
                pos = np_
                rem -= t
        ans[blocks[pos].pop(rem - 1) - 1] = k
        i = pos + 1
        while i <= M:
            tree[i] -= 1
            i += i & -i

    sys.stdout.write(' '.join(map(str, ans)) + '\n')

main()
```

**Correctness details**

* The Fenwick descent returns `pos` = largest index whose block-prefix is `< p`, so the target block is `pos+1` (0-based `pos`) with in-block rank `rem`. Since `p ≤` total remaining free slots, `pos+1` always indexes a real block.
* The update loop runs up to `M` (not `nb`) because padded Fenwick nodes can still cover real blocks; nodes covering only padded slots are never touched, so all node values stay exact.

Complexity: `O(N log(N/B))` time, `O(N)` memory.