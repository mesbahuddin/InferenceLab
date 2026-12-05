<thinking>
We need to insert in order, using a BIT to find position. Process in reverse: the last inserted element is at position P_N, so... Standard approach: process i from N down to 1? Let's think.

Classic: build array from last to first. Actually a common trick: reverse thinking — the element inserted last (i=N) is placed at position P_N in the final array. Hmm, but positions shift.

Alternative known solution: Use a BIT where we mark "occupied slots". Process from i=1 to N: element i is the P_i-th element. But its position depends on future insertions... Actually the known trick is: consider the final array of N slots. Process from i=N down to 1: element i is the P_i-th element among elements 1..i after all insertions? Hmm.

Let me think differently. Think of insertion process reversed: remove elements from the front? Actually reverse the process: start with final array, remove N (which was inserted last), then N-1, etc. When we insert i at position P_i, the array before insertion has i-1 elements, and i goes to position P_i. In reverse: remove element from the array of size i, we get array of size i-1 — but which element to remove? The element that ends up at position P_i is i. So in the array of size i (which is the array after inserting i, before inserting i+1... hmm not exactly since further insertions change it).

Let's think: Let B_i be array after i insertions. B_N is final. B_{i-1} is obtained from B_i by deleting some element (the element i, since insertions i+1..N don't remove anything but reposition). Actually B_i is obtained from B_{i-1} by inserting i at position P_i. So B_{i-1} = B_i with element i deleted, and the rest in order. So going from B_N down to B_1, we delete one element at each step. The deleted element in step going from B_i to B_{i-1} is element i. And we know that in B_i, element i is at position... hmm, but positions shift after later insertions. In B_i, element i is at position P_i (immediately after insertion). In B_N (i<N), element i is somewhere later.

Hmm, so that doesn't directly give us positions in final array.

Better standard trick: process from i = 1 to N, maintaining a BIT of free positions? Let's think forward: final array has N positions. Hmm.

Alternative: think of it as: the answer can be constructed by processing i from N down to 1, where P_i tells... Let's think about relative order. Consider two elements i < j. Element j is inserted at position P_j in the array of size j-1, and then elements j+1..N inserted around. Relative order of i and j in the final array: element i is before j iff ... Let's check: when j is inserted at position P_j, the elements before it are the first P_j - 1 elements of B_{j-1}. So the elements among {1..j-1} that end up after j are those at positions P_j..j-1 in B_{j-1}. Since insertions of larger elements don't change relative order, the relative order of i and j in the final array equals their relative order in B_{j-1}.

So: define for element j, among the j-1 elements before it, exactly P_j - 1 are before it in final order and j-1 - (P_j-1) = j - P_j are after it. This gives us a way: we can determine, for each i, the number of elements greater than i that come before it... Hmm, actually we want a way to compute the final permutation.

Standard solution: Use BIT approach processing i from N down to 1: think of final positions. Let me think in terms of: for element j inserted at position P_j in array B_{j-1} of size j-1. Hmm, B_{j-1}'s arrangement is unknown at that point when processing forward.

Alternative approach: Reverse thinking with "insertion at position P_i in B_{i-1}" ⟺ "in B_i, element i is at position P_i". Then B_{i-1} = B_i minus element i. So processing from i = N down to 1: we need to know the position of element i in B_i, which we know: P_i. But B_i ≠ B_N.

Hmm. But wait — we can process in a different direction: think of assigning positions. Let's assign each element a final position 1..N. For element j, its final position is unknown, but the count of elements before it: In B_{j-1}, elements before j number P_j - 1. Those are elements from {1..j-1}. Elements of {1..j-1} that come before j in final order: exactly P_j - 1 of them. So for element j: #{i < j : i before j in final} = P_j - 1.

Equivalently, #{i < j : i after j in final} = j - P_j.

Now, we want to construct the final permutation. Let's process elements from largest to smallest? For element N: number of i<N before it = P_N - 1, after = N - P_N.

Hmm, think of it as: we build the final array by processing j from N down to 1, and deciding where j goes... Alternatively, process positions.

Actually a cleaner known trick: process i from 1 to N; think of the reverse problem: reverse the sequence of operations — the final array; then the last operation put N at position P_N. Consider constructing from the end: We know array B_N = final. B_{N-1} = final minus N. Then B_{N-2} = (final minus N) minus (N-1)... but we don't know where N-1 sits in final. Hmm.

OK here's another idea: think of it as a "reverse insertion" using a balanced BST / order-statistics. Standard approach: Use a BIT over final positions 1..N, mark positions as free. Process i from N down to 1: element i is at final position... we need to know.

Hmm, let's think about the relation differently: Let's define the process reversed but with positions in the final array. When we insert element i at position P_i into B_{i-1}, the elements at positions 1..P_i - 1 of B_{i-1} stay at the same final positions? No — later insertions shift things.

Let me think about the structure: Actually, note that later insertions don't change the relative order of existing elements. So consider the final array. The relative order of elements is determined by: for each pair i<j, i before j iff i is among the first P_j - 1 elements of B_{j-1}.

Now here's a thought: process j from N down to 1, and determine which elements are "after" j. Hmm, complex.

Alternative well-known technique for this exact problem (AtCoder ABC 258? Actually it's ABC 260? Let me recall — "Insert i as the P_i-th element"). I believe it's AtCoder ABC "Order Off By One"? Hmm. Let me think of a solution approach directly.

Approach: think in reverse. Start with the final array of N positions. Process i from N down to 1. Claim: element i occupies position ... Let's test with sample 1: N=4, P = [1,1,2,1] (1-indexed P_1=1,P_2=1,P_3=2,P_4=1). Final A = (4,2,3,1).

Positions: 4→1, 2→2, 3→3, 1→4.

Check: element 1: P_1 = 1, so 0 elements less than 1 before it. True (nothing).
Element 2: P_2=1 → elements <2 before it: none. In final, 2 is at position 2 with 4 before it, and 1 after. So indeed no element <2 before 2. ✓.
Element 3: P_3=2 → elements <3 before it: 1 of them (namely 2). In final: 4,2 before 3. Yes, 2 is before. ✓
Element 4: P_4=1 → 0 elements <4 before it. ✓

So the constraint is only among smaller elements. So the final permutation: for each j, exactly P_j - 1 of the elements {1..j-1} precede j.

Now how to construct? Let's think of processing j from 1 upward: element 1 must be placed such that no smaller element precedes — trivially true. Hmm, we need a smarter characterization.

Idea: think of it as building from the last element. Process j from N down to 1. For element j, we need to know the relative ordering. Hmm.

Let me think about the forward simulation with a BIT of "occupied" and reverse mapping. Actually the simplest correct approach: reverse the insertion process. Reverse of "insert i at position P_i into array of size i-1 to get array of size i" is "remove from array of size i the element at position P_i, and relabel it as i". Wait! Is that right? B_i is obtained from B_{i-1} by inserting i at position P_i. So B_i has i at position P_i. So going from B_i to B_{i-1}, we remove the element at position P_i — but that element must be i itself! Is i at position P_i in B_i? Yes. But is B_i = final array? Only for i = N.

Hmm, so the chain B_N → B_{N-1} → ... requires knowing positions in intermediate arrays, not the final.

But wait: here's the thing — the intermediate arrays are related to the final array by shifts? Hmm.

Let me reconsider: Another standard technique for "insert at position" problems: process operations in reverse order and use a BIT where you find the P_i-th free slot... Let's test: For the final array of N positions, process i from N down to 1: assign element i to the P_i-th free slot? Sample: N=4, P=[1,1,2,1]. i=4: P_4=1 → slot 1 → 4 at position 1. i=3: P_3=2 → 2nd free slot = position 3 → 3 at position 3. i=2: P_2=1 → 1st free slot = position 2 → 2 at position 2. i=1: P_1=1 → 1st free = position 4 → 1 at position 4. Result: positions: 1:4, 2:2, 3:3, 4:1 → A = 4 2 3 1. Matches!

Let's check sample 2: N=5, P=[1,2,3,4,5]. i=5: P_5=5 → 5th free = position 5. i=4: P_4=4 → 4th free = position 4. i=3: 3rd free = 3. i=2: 2. i=1: 1. A = 1 2 3 4 5. Matches!

Is this generally correct? Let's verify the reasoning. Hmm, intuitively: the element inserted last is at position P_N in the final array (nothing after changes it after that). Then element N-1: it was at position P_{N-1} in B_{N-1}, then N was inserted at position P_N in B_{N-1}. If P_N ≤ P_{N-1}, then N-1 shifts right by 1, so its final position would be P_{N-1}+1... but "P_{N-1}-th free slot" — the free slots after removing N's position: if P_N ≤ P_{N-1}, the free slots are all positions except P_N; the (P_{N-1})-th free slot is position P_{N-1}+1 (when P_N ≤ P_{N-1}). Hmm, if P_N > P_{N-1}, the P_{N-1}-th free slot is P_{N-1}, and indeed N-1 stays at P_{N-1}. 

So in general: element i's final position = the position of the P_i-th slot among slots not taken by elements i+1..N. Is this a theorem? Let's reason: The final array is B_N. Element j for j ≤ i: its position in B_N... Let's prove by induction: Consider the final array A = B_N. Claim: A equals: place element i at the P_i-th free position (processing i from N down). Equivalently, consider the subsequence of A consisting of elements {1,...,i}. Claim it equals B_i with the same relative arrangement... Hmm.

Let's define claim: For each i, the array formed by taking B_N and keeping only elements 1..i, is exactly B_i. That's true since insertions preserve relative order and B_{i} contains exactly elements 1..i with the relative order they have in B_N. So B_N restricted to {1..i} = B_i.

Now we need: in B_N, element i is at the P_i-th free position when positions of i+1..N are blocked. Equivalently: in B_N, the number of elements after... Let's define f(i) = final position of element i. Elements after element i in B_N: those are elements j>i with position > f(i), plus elements j<i with position > f(i).

We know: #{j < i : j after i in B_N} = (i-1) - (P_i - 1) = i - P_i.

We need f(i) = (number of free positions up to and including f(i)) = P_i, i.e., #{k ≤ f(i)} - #{j > i : f(j) ≤ f(i)} = P_i. Since f is a bijection to 1..N, #{k ≤ f(i)} = #{j ≤ i : f(j) ≤ f(i)} + #{j > i : f(j) < f(i)} = P_i + #{j>i : j after i}.

So we need: #{j > i : j after i} + #{j < i : j after i} = N - P_i... let's see: we need f(i) = P_i where f(i) = #{k ≤ f(i)} = #{j ≤ i, j before or at i} + #{j > i, j before i} = P_i... wait #{j ≤ i : f(j) ≤ f(i)} = number of j ≤ i that are at or before i = (P_i - 1) + 1 = P_i (using the known relation for j = i, and for j<i, those before i number P_i - 1). Hmm careful: #{j ≤ i : j at or before position f(i)} counts elements 1..i that appear at or before element i in B_N: that's exactly P_i (since among {1..i-1}, P_i - 1 are before i, plus i itself).

And #{j > i : f(j) ≤ f(i)} counts elements > i that appear before i, call it c_i. So f(i) = P_i + c_i. So the claim f(i) = P_i holds iff c_i = 0, i.e., no element greater than i appears before i. That's false in general (sample 1: 4 appears before 2). So the "P_i-th free slot" rule is not literally f(i) = P_i. But it's: f(i) = P_i + c_i, where c_i = #{j>i before i}. And the free-slot rule gives: f(i) = (position of P_i-th unoccupied slot given occupancy by i+1..N) = P_i + (number of occupied slots before that position) = P_i + c_i' where c_i' = number of elements >i before f(i) in the claimed construction. So the two coincide iff the construction gives the correct relative placement. Hmm, so we need to prove the construction is correct.

Let me just prove by induction: Process i from N down to 1, placing element i in the P_i-th free slot. Claim: the resulting arrangement is B_N.

Alternative proof: Show that in the constructed array, for each i, the number of elements {1..i-1} before i equals P_i - 1... but that's not enough to determine the permutation uniquely? Actually, the constraints "for each j, exactly P_j - 1 of {1..j-1} precede j" — do these determine the permutation uniquely? Hmm, maybe not obviously. Let's check: with N=3, P = [1,2,2]: element 1: 0 before; element 2: P_2=2 → 1 element <2 before it → 1 before 2; element 3: P_3=2 → 1 element <3 before it. Permutations of {1,2,3}: which satisfy? Let's enumerate: 1 2 3: before 2 → {1}: 1 ✓. before 3: {1,2}: 2 ✗. 1 3 2: before 2: {1,3}→ elements <2 before 2: {1}: 1 ✓; before 3: {1}: 1 ✓. So 1 3 2 works. 2 1 3: before 2: {} → 0 ✗. 2 3 1: before 2: {} ✗. 3 1 2: before 2: {3,1}→{1}: 1 ✓; before 3: {} ✗. 3 2 1: before 2: {3}→0 ✗. So unique: 1 3 2. Let's check actual process: insert 1: A=[1]. insert 2 at position 2: A=[1,2]. insert 3 at position 2: A=[1,3,2]. ✓ matches.

Free-slot rule: N=3, P=[1,2,2]: i=3: P=2 → 2nd free slot = position 2. i=2: P=2 → free slots {1,3}: 2nd free = 3 → element 2 at position 3. i=1: P=1 → free {1}: position 1. Result: position1=1, position2=3, position3=2 → [1,3,2] ✓.

Great. Let me try to prove the rule generally, or at least trust it (it's a known solution). Let me think about a proof.

Proof sketch by induction on i descending, showing that the partial assignment for elements i..N is consistent with B_N's arrangement of those elements in relative order.

Claim: Let C_i be the array formed by B_N restricted to elements {i, i+1, ..., N} (in order). The construction assigns to elements N, N-1, ..., i the free slots among positions 1..N when elements i+1..N are already placed. Claim: the relative order of elements i..N in the construction equals C_i.

Hmm, alternatively prove by induction that: if we run the construction and then "compress" (delete elements 1..i-1 from the constructed array), the result equals the compression of B_N (i.e., elements i..N in their relative order in B_N).

Base: i = N trivially. Suppose true for i+1: compression of constructed array to elements ≥ i+1 equals compression of B_N to elements ≥ i+1.

Now consider step i: we place element i into the P_i-th free slot of the current partial arrangement (free slots = positions not used by elements i+1..N). Hmm, but the placement in the construction uses actual positions. We need to relate.

Let's think about what B_{i-1} restricted... In B_i, element i is at position P_i (of an array of size i). The elements before it in B_i are exactly P_i - 1 elements from {1..i-1}. In B_N, the elements before i are: (P_i - 1) elements from {1..i-1}, plus some elements from {i+1..N}. Hmm.

Alternatively, let's think about the construction differently: in the construction, when placing element i, the P_i-th free slot. Among free slots (unoccupied by i+1..N), the P_i-th one. In the compressed array (removing elements i+1..N and beyond later), element i is at position P_i in the compression of elements {1..i}. Hmm! Indeed: in the construction, consider only positions of elements 1..i after all placements; the free slots at the time of placing i are exactly the positions not taken by elements i+1..N. The P_i-th free slot corresponds to the P_i-th position in the compressed sequence of slots for elements {1,...,i}... Not exactly: positions not taken by elements >i, in the full set 1..N; but positions taken by elements > i are spread. Among slots 1..N, remove those occupied by elements i+1..N: remaining N - (N-i) = i slots. The P_i-th of these corresponds to the P_i-th smallest of these slots, which corresponds to element i being at index P_i in the sorted order of slots assigned to elements 1..i. Since all slots for elements 1..i are among these remaining i slots, and element i gets the P_i-th smallest of them, in the compressed array (of elements 1..i, in position order), element i is at index P_i. ✓.

So: in the construction, for each i, element i is at index P_i in the array obtained by taking elements {1..i} in their constructed positional order. Which means: the compression of the construction to elements {1..i} equals B_i, IF the constraint determines B_i uniquely. Indeed, B_i is characterized by: the relative order of 1..i such that for each j ≤ i, #{elements < j before j} = P_j - 1. Hmm, does that determine the order uniquely? I showed for the N=3 example it was unique. Let's argue uniqueness: Given target ordering of {1..i}, we can determine positions greedily: element 1 must be at position 1 (no smaller elements before it, trivially satisfied by anyone... hmm).

Let's argue: Suppose two orderings satisfy the constraints. Actually, the number of elements before j among {1..j-1} is P_j - 1 for each j. This determines the permutation uniquely? Consider the inverse: position of element j = P_j + #{elements > j before j}. Hmm, circular.

Uniqueness argument: Let's think about the reverse process which is deterministic: given B_i, we know B_{i-1} = B_i with element i removed. So working backwards from B_N (or from any B_k), we uniquely get all B_j. But that requires knowing the position of element i in B_i, which is P_i! Wait — yes!! In B_i, element i IS at position P_i (right after its insertion). And B_N compressed to {1..i} = B_i. So: knowing B_i (the array of elements 1..i in final relative order), element i is at index P_i within it, and B_{i-1} = B_i minus element i.

So the algorithm: Start with the array of slots 1..N (all free). Process i = N down to 1: the element i goes to the P_i-th free slot. Why? Because in B_i, element i is at index P_i, and B_i = compression of B_N to {1..i}. Hmm, but we're computing from the outside in: we've placed elements N down to i+1 in the final array. Now element i's position in the final array: it's the P_i-th element of B_i, and B_i's elements occupy... The positions of elements i+1..N in the final array split the line; element i must be at the P_i-th position among positions not occupied by elements >i? Hmm, that's exactly the construction, but requires proof.

Let's prove it more carefully with an alternative argument. Let's think about the relationship between B_i and B_N restricted.

Let me define the final array A. Consider a "compression" map. Let's prove by induction on i (descending) the statement S(i): In the final array A, if we delete all elements > i... hmm, we need something about positions.

Let me try a different tack: think about which elements come before element i in A. The elements before i are: (P_i - 1) elements from {1..i-1} and c_i elements from {i+1..N}. In the construction, element i is placed at the P_i-th free slot. Let's show the construction satisfies: the elements before it in A that are > i are exactly the elements placed earlier that occupy slots before the P_i-th free slot.

Hmm, let's think about it inductively from the top. Alternative approach: Prove the construction by showing that the construction's induced order on {1..i} matches B_i, using induction on i and the recursion B_{i-1} = B_i \ {i}.

Construction: Let σ_i be the partial placement of elements i..N (positions). Define the constructed relative order R_i = order of elements {1..i} by their assigned positions.

We show R_i = B_i by induction downward: Suppose R_{i+1} = B_{i+1} (as relative orders of {1..i+1}). Now, in the construction, element i is placed at the P_i-th free slot where free slots are positions not taken by elements i+1..N. Hmm, but positions of elements 1..i aren't determined yet at that point — but their relative relation to elements i+1..N is determined by the construction: elements 1..i-1 are placed later, and we know that in the final compressed order, element i is the P_i-th slot of the i slots not occupied by elements >i.

Hmm, I realize a cleaner way to see it: define for the final array A, for each i, the "rank" of element i among {1..i}. Since B_i = A restricted to {1..i}, rank of i in B_i = P_i (as element i is at position P_i in B_i). So in A, the position of element i satisfies: pos(i) = P_i + (number of elements >i before i in A).

Now the construction: place elements N, N-1, ..., 1 in the P_i-th free slot. Let's show pos_construction(i) = P_i + #{j > i : pos(j) < pos(i)}.

In the construction, when we place element i, the free slots are those not taken by i+1..N. The P_i-th free slot: number of occupied slots before it = number of elements j>i with pos(j) < pos(i) (since all those are placed already and occupy slots, and any occupied slot before the P_i-th free slot must be occupied by an element >i). So pos_construction(i) = P_i + #{j>i : pos_construction(j) < pos_construction(i)}. ✓ consistent with the requirement derived above.

But we need that the constraints uniquely determine A. From pos(i) = P_i + c_i where c_i counts larger elements before i — this is self-referential but does it have a unique solution? The construction gives one solution. Is it unique? Suppose A is a valid final array. Then for each i, among {1..i-1}, exactly P_i - 1 are before i in A. Equivalently, B_i = A|{1..i} satisfies: element i is at index P_i.

Claim: A is uniquely determined. Proof: Suppose A and A' both satisfy. Hmm, we can prove by downward induction that A|{i,...,N} relative order equals... hmm, actually the constraint only concerns elements < j relative to j, so relative order among large elements isn't directly constrained. Let's just show A is determined by showing the relative order of any pair.

For i < j: i is before j in A iff i is among the first P_j - 1 of B_{j-1}. Hmm.

Alternative: Let's use a bijection argument. Let me define the position function. Suppose A is a valid array. Define pos(i). Then pos(i) = P_i + #{j > i: pos(j) < pos(i)}. Let's show by induction on i from N downward that pos is uniquely determined... but pos(i) depends on positions of larger elements, which are determined by induction? For i = N: pos(N) = P_N + 0 = P_N. Determined. For i = N-1: pos(N-1) = P_{N-1} + [pos(N) < pos(N-1)]. Since pos(N) known, this is a fixed-point equation: if pos(N) ≤ P_{N-1}, then pos(N-1) = P_{N-1}+1; else pos(N-1) = P_{N-1}. Both consistent (need check: if pos(N-1) = P_{N-1} then need pos(N) > P_{N-1} ✓; if pos(N-1)=P_{N-1}+1 then need pos(N) ≤ P_{N-1} ✓). So unique given pos(N). In general, by induction assume pos(j) determined for all j > i. Then pos(i) = P_i + c_i where c_i = #{j > i : pos(j) < pos(i)}. Let m = max{pos(j) : j > i}. Then define k = #{j > i : pos(j) < P_i}. Then candidate pos(i) = P_i + k. Check consistency: need #{j>i: pos(j) < P_i + k} = k. Since positions are a permutation, and all pos(j) for j>i are distinct... Let's verify: pos(i) = P_i + k, and we need #{j>i : pos(j) < P_i + k} = k. We know #{j > i : pos(j) < P_i} = k. Also, could any j > i have pos(j) in [P_i, P_i + k)? Possibly, which would break it. Hmm, so we need to check whether the fixed point is unique.

Hmm. Let's think: could there be another solution? Suppose pos(i) = P_i + k' for some other k'. Then the map i ↦ P_i + #{j>i: pos(j)<pos(i)} — is it injective/consistent? Actually A is a valid permutation by definition (it's constructed by the process), and the question is whether the constraints determine it. Since the actual process produces one A, and I've shown the construction produces an A satisfying pos(i) = P_i + c_i for all i, but maybe multiple A satisfy these constraints. To be safe, I should either prove uniqueness or find a different, definitely-correct algorithm.

Actually, let me prove uniqueness directly: Claim: A|{1..i} = B_i for all i, and this determines A completely (since A = A|{1..N}). And B_i is determined recursively: B_N = A, B_{i-1} = B_i \ {i} where i is at position P_i in B_i. Hmm, that recursion goes downward and needs B_N.

OK let's prove uniqueness of the constraints. Constraints: for each j, in A, #{i < j : i before j} = P_j - 1. Let's count: total pairs (i,j) with i<j and i before j = sum_j (P_j - 1). Hmm.

Let's prove uniqueness by strong induction from j=1 upward: Suppose the relative order of {1,...,i-1} in A is determined and equals B_{i-1}, and their positions in A are... hmm.

Alternative uniqueness proof: Show that for each i, pos(i) is determined as follows. Let's define the set of elements after i: N - P_i elements from {1..i-1} are after i. Hmm.

Let me just test the construction against a brute-force mentally for a tricky case. Let's take N=3, P = [1,1,3]. Process: A=[1]. Insert 2 at position 1: [2,1]. Insert 3 at position 3: [2,1,3]. Final: 2 1 3.

Construction: i=3: P=3 → 3rd free slot = position 3. i=2: P_2=1 → 1st free slot = 1. i=1: P=1 → remaining free slot = 2. Result: pos1=2, pos2=1, pos3=3 → A = [2,1,3] ✓.

Another: N=4, P=[1,2,1,2]. Process: [1]; insert 2 at 2: [1,2]; insert 3 at 1: [3,1,2]; insert 4 at 2: [3,4,1,2]. Final: 3 4 1 2.

Construction: i=4: P=2 → pos2 (2nd free). i=3: P=1 → 1st free = 1. i=2: P=2 → free slots now: {1,2,4} minus {1} = {2,4}; 2nd free = 4. So pos2 = 4. i=1: P=1 → remaining free = 2. So pos1=2, pos2=4, pos3=1, pos4=2? Wait pos4 = 2 and pos1 = 2 conflict! Let me redo: free slots initially {1,2,3,4}. i=4: P_4 = 2 → 2nd free slot = position 2. pos4=2. Free now {1,3,4}. i=3: P_3 = 1 → 1st free = 1. pos3 = 1. Free {3,4}. i=2: P_2 = 2 → 2nd free = 4. pos2 = 4. Free {3}. i=1: P_1 = 1 → pos1 = 3. Result: pos1=3, pos2=4, pos3=1, pos4=2 → A = [3,4,1,2] ✓. 

Another test where a big element goes before a small one and affects things: N=4, P=[1,1,1,4]. Process: [1]; insert 2 at 1: [2,1]; insert 3 at 1: [3,2,1]; insert 4 at 4: [3,2,1,4]. Final: 3 2 1 4.
Construction: i=4: P=4 → pos4=4. i=3: P=1 → pos3=1. i=2: P=1 → pos2=2. i=1: P=1 → pos1=3. A=[3,2,1,4] ✓.

Trickier: when element i is placed and larger elements occupy slots both before and around. N=5, P=[1,2,3,2,5]: 
Process: [1]; 2 at 2: [1,2]; 3 at 3: [1,2,3]; 4 at 2: [1,4,2,3]; 5 at 5: [1,4,2,3,5]. Final: 1 4 2 3 5.
Construction: free {1..5}. i=5: P=5 → pos5=5. i=4: P=2 → 2nd free = 2 → pos4=2. i=3: P=3 → free {1,3,4}: 3rd = 4 → pos3=4. i=2: P=2 → free {1,3}: 2nd = 3 → pos2=3. i=1: P=1 → free {1} → pos1=1. A: pos1=1,pos2=3,pos3=4,pos4=2,pos5=5 → [1,4,2,3,5] ✓.

Great, the construction works. It's a known solution (AtCoder ABC 258? whatever). I'm fairly confident.

Let me think about a proof for rigor: Claim: the final array A satisfies: element i is at the P_i-th free slot when processing i = N down to 1. 

Proof: We show by downward induction on i that the relative order of elements {1..i} in A equals B_i, and moreover that pos_A(i) = P_i + #{j>i: pos_A(j)<pos_A(i)}, and then the construction matches. Actually the construction satisfies the same equation, and we can show uniqueness of solutions to the system of equations, given they're a valid permutation... 

Actually, let's prove uniqueness differently: Suppose A is any permutation satisfying, for all j, #{i<j : i before j in A} = P_j - 1. Consider building A from left to right? Alternatively: consider the inverse permutation q where q(k) = element at position k. 

Alternative: Show A|{1..i} = B_i by downward induction. Base i=N: A|{1..N} = A = B_N ✓. Inductive step: assume A|{1..i+1} = B_{i+1}. Then B_i is determined from B_{i+1}: element i+1 is at position P_{i+1} in B_{i+1}, and B_i = B_{i+1} \ {i+1}. So B_i is uniquely determined by B_{i+1}. Now, is A|{1..i} = B_i? We know A|{1..i+1} = B_{i+1}. Removing element i+1 from A|{1..i+1} gives A|{1..i}, which equals B_{i+1}\{i+1} = B_i ✓. 

So indeed A|{1..i} = B_i for all i by downward induction. Hence A is uniquely determined and equals the compression of A|{1..i}. Now: in A|{1..i} = B_i, element i is at position P_i. The positions of elements {1..i} in A are a subset; element i is the P_i-th smallest among them. Now the construction: assign to each element > i its final position; then element i goes to the P_i-th slot not taken by elements > i, which is exactly the P_i-th smallest position among {1..i}'s positions? Hmm — we need: the set of positions of elements 1..i in A equals the set of free slots after placing elements i+1..N. That's true if the construction's positions for elements i+1..N match A's positions. By downward induction: Suppose construction positions for elements i+1..N match A. Then free slots at step i = positions of elements 1..i in A. Construction places element i at P_i-th free slot = P_i-th smallest position of elements {1..i} in A. But we just showed element i is the P_i-th smallest among positions of elements {1..i} in A. ✓ So construction matches A for element i too. Base: i=N: construction places N at P_N-th free slot = position P_N; in A, element N is at position P_N ✓.

So the algorithm is proven correct.

Now implement efficiently for N up to 5×10^5 in Python. Use a BIT with binary lifting for "find k-th free slot" (O(log n) per query). That's 5×10^5 * ~19 ops = ~10^7 basic operations in Python; might be ~5-10 seconds in pure Python. Hmm, could be slow. Let's think of a faster approach.

Alternative approach: think recursively / divide and conquer? Let's think about a smarter method.

Alternative: Use the reverse perspective: We process i from N down to 1 and want the P_i-th free slot. Alternatively, process i from 1 to N in a different manner.

Hmm, think about the structure: B_i relation: B_{i-1} = B_i \ {i} where i at position P_i. And A = B_N. So we know: in the final array A, consider the subsequence of elements ≥ i... hmm.

Alternative formulation to compute A: We know positions: pos(i) determined recursively: pos(N) = P_N; pos(i) = P_i + #{j > i : pos(j) < pos(i)}.

Equivalently: think of it as: for element i, consider the set S_i = {pos(j) : j > i}. pos(i) = P_i-th value not in S_i... same thing.

Alternative approach with sorted structure: Let's think of processing from i = 1 upward instead? pos(i) = P_i + #{j>i: pos(j)<pos(i)} — forward-dependent on unknown larger elements. Not helpful.

Another idea: think of the "free slot" query as a union-find "next free" plus... The P_i-th free slot requires order statistics.

Alternatively use a different algorithm: Note the structure of the recursion B_{i-1} = B_i \ {i}, with i at position P_i. This is like a "treap"/linked list. Hmm.

Alternative: Since we process i from N down to 1 and query the P_i-th free slot, we can use a BIT over positions with 1 = occupied? Actually let's think: we want the P_i-th position among free slots. Equivalent: find smallest position x such that (number of free slots ≤ x) = P_i, i.e., x - (number of occupied ≤ x) = P_i, i.e., x = P_i + occ(≤ x).

We can use a BIT storing occupied counts and do the "find k-th" via binary lifting on the BIT: standard algorithm with ~log n iterations each doing a BIT descent step. In Python, each step involves a few operations. 5e5 * 19 = 9.5e6 loop iterations — maybe 8-15 seconds. Risky but maybe acceptable? Depends on the time limit. Hmm.

Can we do something O(N log N) but with fewer operations, or O(N) / amortized?

Let's think about a smarter approach: Maybe there's an approach using the fact that we can process in a "block" manner.

Alternative approach using a balanced BST is not faster in Python.

Another idea: Since pos(i) = P_i + #{j > i : pos(j) < pos(i)}, and the answer is a permutation... Let's think about an offline approach with sorting.

Hmm, here's an idea: think of the problem as constructing the array from the largest element down, using a "sorted list of free positions". In Python, using a sorted list with bisect.insort is O(N) per insertion worst case due to memmove but memmove is fast in C; actually insort into a list of size 5e5 with 5e5 insertions: each insort is O(N) memmove (fast, ~5e5 * 8 bytes = 4MB memmove, at ~10GB/s that's 0.4ms → total 200s). Too slow.

Better: Use a bit-trick approach with a "binary indexed tree" but vectorized? Hmm.

Alternative: think of a divide and conquer / merge-based approach.

Let me think about the structure more. Note the recursion: B_i contains elements 1..i; element i is at position P_i; B_{i-1} = B_i without i. And A = B_N with all elements. So the final array: we can think of it as building up: Let's define the array forward: hmm.

Alternative idea: reverse the roles. Let's define the sequence of positions p_i = pos(i). We have p_N = P_N, and p_i = P_i + #{j>i : p_j < p_i}.

Consider processing i from N down to 1 and maintaining a sorted structure of placed positions. Equivalent to the free slot method.

Alternatively, we can compute using a different formulation: define for each i, the number of larger elements before it, c_i = p_i - P_i. Hmm.

Let's think about an approach based on "count of inversions"? Hmm.

Let me consider: we can compute the final array via a merge-sort-like divide and conquer? Consider elements N down to N/2 etc. Hmm, complex.

Alternatively, use a sqrt decomposition with numpy for the k-th free slot query: maintain a numpy array of counts per block, and recompute prefix sums occasionally. Query: find P_i-th free slot. With blocks of size ~700: maintain block counts array (numpy), do cumulative sum each query? That's O(number of blocks) per query with numpy = ~700 ops but vectorized... Actually we can maintain cumulative counts incrementally: when marking a position occupied, update block count (O(1)) and update cumulative array from that block onward (O(#blocks) numpy ops... that's 700 elements vectorized, fast-ish: ~1e3 ns). Then query: np.searchsorted on cumulative array — O(log #blocks) vectorized-ish (numpy call overhead ~1-2 µs). Total per operation maybe 5µs → 5e5 ops = 2.5 s. Hmm, borderline.

Alternatively pure Python BIT with fast loops. Let's estimate more carefully: standard BIT "find k-th" descent:

```
def update(i):
    while i <= n:
        tree[i] += 1
        i += i & -i

pos = 0
rem = k
bitmask = 1 << (n.bit_length())
while bitmask:
    nxt = pos + bitmask
    if nxt <= n and tree[nxt] < rem:
        pos = nxt
        rem -= tree[nxt]
    bitmask >>= 1
# answer pos+1
```
Each iteration is maybe 6-8 bytecode-heavy operations. 19 iterations * 5e5 = 9.5e6 iterations. In CPython, each iteration maybe 300-500 ns → 3-5 seconds. Plus update loop. Total maybe 5-7 s. Probably too slow for typical 2s limits, but the judge here... unknown. Let's try to do better.

Idea: Use a different algorithmic structure with amortized O(1) or O(log) but low constant.

Alternative: Use the "sortedcontainers"-like approach with a list of blocks (a simple sqrt decomposition in pure Python with lists of lists)? Query k-th free: iterate over blocks summing free counts — O(sqrt N) per query = 700 * 5e5 = 3.5e8 too slow in Python.

Hmm. Let's think about a completely different algorithm.

Observation: Let's think about the problem from the perspective of the reverse process: B_i built from B_{i+1} by deleting element i+1 at position P_{i+1}... but we don't know where in B_{i+1}.

Alternative formulation: Let's think of the final array A. We know A|{1..i} = B_i, and in B_i, element i is at position P_i. Consider building A by inserting elements in increasing order of i into the "compressed" views... Hmm.

Let's think about a clever recursive/divide-and-conquer: 

Think of the array B_N. The element N is at position P_N. Elements 1..N-1 form B_{N-1} which is A minus element N. Hmm.

New idea: Let's think about the "insertion" process forward and use a balanced approach with a BIT for counting: The classic forward approach requires knowing where each element goes in the final array, which we derived. But another classic technique: process operations in reverse and use a BIT to find the k-th empty slot — that's what we have.

Alternative: Since P_i ≤ i, and we process i from N down to 1... 

Let me think about the structure of the queries: p_i = P_i + #{j>i : p_j < p_i}. Let's define the "insertion into a sorted list" of positions. Hmm.

Maybe we can use a different, clever approach: Note that element i is placed at the P_i-th free slot. The number of free slots at the time is i. Think about the sequence of "gaps". 

Alternative approach with numpy vectorization for the whole thing? Hmm, hard.

Another thought: Maybe we can reformulate as: sort by some key. Let's compute: Let's think of each element i as an insertion into a list. Hmm, this is like the "list insertion" problem which is inherently order-statistics.

Practical approach: implement BIT in pure Python but optimized: use arrays (list of ints) and inline the loops, avoid function calls. Let's write:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]
    tree = [0]*(n+1)
    res = [0]*(n+1)
    LOG = n.bit_length()
    high = 1 << (LOG-1) if n>0 else 0  # start bitmask
    for i in range(n, 0, -1):
        k = int(P[i-1])
        # find k-th free slot: pos such that pos = k + occ(pos)
        # find smallest x with x - occ(x) = k
        pos = 0
        rem = k
        bm = high
        while bm:
            nxt = pos + bm
            if nxt <= n:
                t = tree[nxt]
                if t < rem:
                    pos = nxt
                    rem -= t
            bm >>= 1
        x = pos + 1
        res[x] = i
        # update BIT with 1 at x (occurred)
        while x <= n:
            tree[x] += 1
            x += x & -x
    sys.stdout.write(' '.join(map(str, res[1:])))
main()
```

That's about 19 iterations for the descent + up to 19 for update = ~38 loop iterations per element → 1.9e7 iterations total. That's too slow probably (~10s).

Optimization: instead of finding the k-th free slot among free positions, note that we can reformulate: We place elements in decreasing i. At step i, the number of free slots is i, and occupied count so far is N - i. The P_i-th free slot: equivalently, position x with occ(x) = x - P_i. 

Alternative trick: we could instead track "occupied" and find the (i - P_i + 1)-th occupied... no, free is what we need.

Alternative: think of it as finding the P_i-th free position = the position x such that the number of occupied positions < x equals x - P_i. Hmm.

Hmm, alternative approach: reverse the direction — process elements in increasing order and place them in the "remaining slots"? Let's think: the final array's elements {1..i} occupy i positions in increasing order matching B_i. When we add element i+1... no.

Let's think about an approach with a different data structure: a "van Emde Boas"-like two-level structure using bytes/bitmap with numpy popcount? For k-th free slot: maintain a bytearray bitmap of occupied positions plus block counts. Query: scan blocks accumulating free counts until reaching block containing the k-th free slot — O(number of blocks) in pure Python, too slow unless blocks are large.

Hmm, what about a smarter algorithm exploiting structure of P?

Let me think again about a divide and conquer approach: 

Actually here's an idea: think of the process reversed as a sequence of deletions. We have the final array A of positions 1..N. We process i from N down to 1 and pick the P_i-th free slot. 

Alternatively process the queries offline in a different order... The queries are inherently sequential since each placement affects later queries.

Hmm, but here's a thought: the queries are "P_i-th free slot" for i = N down to 1, where at step i there are exactly i free slots and P_i ≤ i. Equivalently, we can index queries by the number of free slots. Since at step i the number of free slots is i, and P_i ≤ i, the query is a valid index into the free list.

This is exactly the structure of building a "Cartesian tree"? Hmm.

Alternatively, use a balanced BST in a functional way... no.

Maybe use PyPy-style optimizations not available. Let's consider using numpy-based batch processing with a different algorithm.

Alternative algorithm idea: simulate the process with a different data structure: "insert into a list at position P_i" — we could use a rope/sqrt-decomposition list with block lists. Insert at position: find block by scanning cumulative sizes (O(sqrt)), then insert into a Python list within block (O(sqrt) memmove but fast in C). For N=5e5, block size ~700: per operation, scanning block sizes in pure Python is O(700) → too slow. Unless we use numpy cumsum maintained incrementally... 

Hmm. Let's think about the total cost of BIT approach more concretely. Perhaps we can reduce constant factor:

Trick: Instead of BIT for order statistics, use the fact that we need "the k-th free slot" where k = P_i and free = complement of occupied. We can maintain a BIT of occupied counts and find x with x - occ_prefix(x) = k. Alternatively, maintain BIT of "free" counts and find k-th: same.

We can reduce: use a "two-level" structure where the low level is a 64-bit bitmask? Let's think: with N=5e5, we can use a hierarchical bitmask: level 0 = bits of free (5e5 bits ~ 62500 bytes), level 1 = bits of "blocks of 64 free", etc. Finding k-th free: we can compute prefix counts via popcount of the mask up to a point. Using Python big ints, popcount via bin(x).count('1') is O(size) — for the whole 5e5-bit int that's 62500 bytes → 5e5 operations in C per query, too slow if done fully. But we can do a hierarchical descent: maintain three levels of bitmasks: mask0 (N bits), mask1 (N/64 bits ~ 7813 bits), mask2 (N/4096 bits ~ 123 bits). Descent: from mask2 find... Standard: 

To find the k-th free bit: 
- Use mask1 to find which block of 4096: we need cumulative counts of blocks... still needs order statistics across blocks.

Hmm, with mask2 (123 bits) we could iterate over its bits. Complicated.

Let's think about expected performance more concretely. CPython does roughly 3e7 simple bytecode ops/sec? Actually more like 5e7-1e8 simple ops/sec for simple operations in tight loops... A loop iteration with ~10 operations takes maybe 300-600ns. So 1.9e7 iterations ≈ 6-11 s. Too slow if limit is ~2s, but many of these judges allow longer. Hmm, but we should aim for efficiency.

Let me think of a fundamentally better algorithm.

Alternative idea using sorting/offline: Let's think about the structure of the recursion: p_i = P_i + #{j > i : p_j < p_i}.

Rewrite: Let's think of the final array as a permutation. Consider the inverse: for position x, element a_x. 

Hmm, think about it in terms of a "linked list built backwards": Let's define the process as inserting element i into a list of the elements i+1..N plus... no wait, elements smaller come later in the process.

Let's think recursively: A = B_N. B_N is obtained by inserting N into B_{N-1} at position P_N. And B_{N-1} is obtained by inserting N-1 into B_{N-2} at position P_{N-1}, etc.

So it's the forward process! We can compute B_1 = [1], then insert 2 at P_2, ..., up to N. That's the naive simulation which is O(N^2) with a list. With a balanced BST or order-statistic tree it's O(N log N) but insertion at a given rank in the "current array" requires knowing the array's size, which is i-1 at step i. That's easy: it's the same problem but with "insert at position P_i in an array of current size i-1". That's also order-statistics insertion — same complexity, no easier.

Hmm, both directions need order statistics.

But here's an important observation for the reverse direction (which we derived): "place i at the P_i-th free slot". This is a k-th empty slot query which can be done with a BIT. In the forward direction we'd need "insert at rank in a dynamic array" which needs a balanced BST (harder).

So BIT reverse approach it is. Let's optimize the BIT.

Optimization ideas:
1. Use a BIT over blocks: Since we only need the k-th free slot, and we know the number of free slots decreases by 1 each step, maybe there's a smarter way.

2. Use a "sqrt decomposition with numpy" where per query we do:
   - Maintain `cnt` numpy array of free counts per block, and `cum` = cumulative sum (numpy, int32).
   - Query: b = np.searchsorted(cum, k, side='left') → block index. Then within block, find the k - (cum[b]-cnt[b])-th free position in the block: we'd need to scan within the block (size B). With block size ~1000, scanning in pure Python is 1000 ops per query → too slow. Use numpy: positions of free slots in block... we could maintain per-block a numpy array of free positions sorted? Insertion into a numpy array is O(B) but vectorized memmove → fast. So: maintain blocks as numpy arrays of free positions. Query: find block via searchsorted over cumulative counts (numpy op ~ 2µs?), then within the block index directly: free_positions[b][idx] — O(1). Update: remove that position from block array (numpy delete → O(B) memmove, fast) and update cum[b] -= 1 and cum[b+1:] -= 1? That's the expensive part: updating the cumulative array. Instead, maintain just block counts and do np.cumsum per query? That's O(#blocks) with numpy — #blocks = N/B; with B=1000, #blocks=500; cumsum of 500 elements ~ 2-3 µs, plus overhead. Per query maybe 10 µs → 5 s. Not better.

Alternatively maintain cumulative counts as a Python list and update with a loop over blocks: O(#blocks) pure Python = 500 ops per query → way too slow.

Hmm, so BIT it is. Let's estimate BIT cost more carefully and optimize:

Standard k-th query descent with LOG=19 steps. Let's write it tightly:

```
    pos = 0
    rem = k
    for bm in masks:  # precomputed list of bitmasks descending
        nxt = pos + bm
        if nxt <= n and tree[nxt] < rem:
            pos = nxt
            rem -= tree[nxt]
```
We can avoid the `nxt <= n` check by padding the tree size to a power of two! Let n2 = 1 << (n.bit_length()) (or use ceil power of 2 ≥ n). Build tree of size n2+1 where positions > n don't exist. Then all `nxt ≤ n2` always hold. But careful: tree[nxt] for nxt beyond n — we never update those, so their values are 0. But the descent might go to positions > n if rem is small... Let's check: we want the k-th free slot; free count in [1..n] is ≥ k always (since we query valid). With a padded tree of size n2, the total is still the number of occupied ≤ n... Let's think: the descent finds the smallest pos such that occ(pos) ≥ ... Standard: we find pos = the largest index with occ_prefix(pos) < rem, then answer pos+1 for "k-th occupied". For "k-th free", let's define: we want the k-th free = the position x with x - occ(x) = k where occ(x) = number occupied in [1..x]. Let's do: find the position x = the smallest x such that (number of free in [1..x]) ≥ k, and it will be exactly k since free counts increment by at most 1 per step... Actually number of free in [1..x] as a function of x increases by 0 or 1, so smallest x with count ≥ k has count exactly k. And that x is free. 

Using the "k-th one" BIT formulation: free_count_prefix(x) = x - occ(x). We can maintain a BIT for occ and find the position via: we want smallest x with x - occ(x) = k. Equivalent: find x such that... The standard BIT descent works for prefix sums: we want the smallest x with prefix_sum(x) ≥ k where prefix_sum(x) = x - occ(x). But BIT descent requires monotonic prefix sums which holds (non-decreasing). But the descent trick works on the tree structure: we descend to find the largest pos with prefix(pos) < k, then answer pos+1. That works with any BIT since prefix is monotone and prefix(pos+1) - prefix(pos) ∈ {0,1}: then pos+1 has prefix ≥ k, and since pos is the largest with prefix < k, prefix(pos+1) ≥ k. And it's the smallest such. ✓ 

But careful with padding: with n2 > n, positions in (n, n2] have occ=0 so free=1 each; prefix(n2) = n2 - occ(n) ≥ n ≥ k, fine. And the descent will find pos ≤ n always? Since prefix(x) = k has a solution x ≤ n (the k-th free slot ≤ n), the largest pos with prefix < k is < that, so ≤ n. ✓ 

So pad the tree to size n2 = 2^ceil(log2(n)) + 1, and skip the `nxt <= n` check. That saves one comparison per step.

Also the descent: masks list precomputed descending [n2>>1? ...]. Standard: start with bm = highest power of two ≤ n2, go down to 1.

Let me write it:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    if n == 0:
        return
    size = 1
    while size < n:
        size <<= 1
    tree = [0] * (size + 1)
    res = [0] * (n + 1)
    masks = []
    bm = size
    while bm:
        masks.append(bm)
        bm >>= 1
    idx = 1
    for i in range(n, 0, -1):
        rem = int(data[i])  # P_i
        pos = 0
        for bm in masks:
            nxt = pos + bm
            t = tree[nxt]
            if t < rem:
                pos = nxt
                rem -= t
        x = pos + 1
        res[x] = i
        while x <= size:
            tree[x] += 1
            x += x & -x
    out = ' '.join(map(str, res[1:]))
    sys.stdout.write(out + '\n')

main()
```

Wait, there's an issue with the descent when padded: the loop starts with bm = size. nxt = 0 + size = size, tree[size]... BIT of size `size`: indices 1..size. tree[size] represents sum of the range covered. Hmm, with BIT of size `size` (power of 2), tree[size] = total sum of all elements 1..size. That's occ total. Initially 0 < rem (rem = P_n ≥ 1) → pos = size, rem -= 0 → rem stays. Then bm = size/2, nxt = size + size/2 > size → out of range! Bug. Need to start with bm = size >> 1 or handle bounds. Standard descent starts with the highest power of 2 ≤ n: bm = size>>1? Let's re-derive: standard:

```
pos = 0
for pw in powers:  # descending from highest power of two <= n
    if pos + pw <= n and tree[pos+pw] < k:
        pos += pw; k -= tree[pos]
answer = pos+1
```
with powers starting from highest power of 2 ≤ n. Then pos+pw ≤ n check needed... Actually with the standard formulation, pos+pw ≤ n: since pos < n always? Hmm, in standard BIT k-th query, if all elements are before... Let's just avoid: use n2 = size (power of 2 ≥ n) as the BIT size, and set masks starting from size>>1? No: if n = size exactly (n is a power of 2), then the first step bm = size gives nxt = size ≤ n, tree[size] = total occupied, if total < rem then pos = size which would be wrong (beyond array). But as argued, rem = P_i ≤ i ≤ number of free slots, and total occupied = N - i... Let's check: prefix(size) = size - occ_total ≥ n - (N-i)... hmm, for i = N, size ≥ N = n, occ_total = 0, so tree[size] = 0 < rem → pos = size = n. Then next bm = size/2, nxt = n + n/2 > n. Out of range for tree array of length size+1 = n+1 → index n + n/2 which is > size → IndexError.

To fix: allocate tree of length 2*size + 1 and ensure masks start from size (the top). Hmm, let's just allocate tree with length size+1 but pad masks to start at size, and ensure that indices pos+bm never exceed size: if pos can reach size, then all subsequent... Let's just do: masks = descending powers from highest power of two ≤ size, i.e., starting at size. To avoid out-of-range, allocate tree of length 2*size+2 (so indices up to 2*size). Then tree values at indices in (size, 2*size] are always 0 (we never update them since updates only go while x ≤ size... hmm, but if we allocate bigger and updates stop at size, then indices > size are 0 forever). Then the descent: pos starts 0, bm=size: nxt=size, tree[size]=total occ. If total occ < rem: pos=size. Then bm=size/2: nxt = size*3/2 ≤ 2*size ✓ in range, tree = 0 < rem → pos = 3size/2. This grows wrongly. That breaks correctness because those phantom positions would be counted as free slots.

Better approach: use the "find k-th" only among actual positions ≤ n, with careful masking. Simplest robust fix: set size = smallest power of two ≥ n, and do the descent with the standard check `nxt <= size` where size is the BIT length = power of two ≥ n, but treat the effective domain as [1..size] where positions n+1..size don't exist but also aren't free... Hmm, they'd act as free, which could give answers > n. But can the descent produce an answer > n? The descent finds the largest pos with prefix(pos) < rem where prefix(x) = x - occ(x) counting positions 1..x (with positions n+1..size having occ=0, so free=1 each). Since the true k-th free slot x* ≤ n and prefix(x*) = rem exactly, the largest pos with prefix < rem is < x* ≤ n. So answer = pos+1 ≤ x* ≤ n. But the descent's intermediate steps might visit indices > size (out of range) even if the final answer is fine? Let's see: descent goes from high to low; pos accumulates. Since the final answer pos_final ≤ n, but intermediate pos values are ≤ pos_final (monotonically increasing) — yes, pos only increases and the final value is the answer - 1... wait, the descent finds the largest pos with prefix(pos) < rem; intermediate positions are increasing and all < x*, so all ≤ n ≤ size. And the candidate nxt = pos + bm might exceed size (out of range) — that's the only issue. E.g., pos=0, bm=size: nxt = size ≤ size ✓ (in range, size = power of 2 ≥ n). If tree[size] < rem, pos = size, then nxt = size + size/2 > size ✗ out of range. Can tree[size] < rem happen? tree[size] = occ in [1..size] = occ in [1..n] = N - i (number already placed). rem = P_i ≤ i. Is N - i < i possible? Yes (e.g., i large, N-i small). E.g., N=100, i=99: occ=1, rem could be 99 → tree[size] = 1 < 99 → pos = size. Then nxt out of range.

Hmm, but wait: prefix(size) = size - occ_total. If size > n, prefix(size) > n - occ = free total ≥ rem. So prefix(size) ≥ rem, meaning we shouldn't take that step. But the BIT descent compares tree[node] (the range sum of that node) not prefix. The standard descent is correct only when the tree size equals the domain size (each node covers a range). If size > n but the tree is built as a BIT over indices 1..size with zeros beyond n, then tree[size] = total = occ_total, and the condition tree[size] < rem means occ_total < rem, which does NOT correspond to prefix(size) < rem. So the descent is incorrect for padded trees where the root covers extra zeros. Hmm, no — actually let's re-derive. The BIT descent invariant: after processing node with value v at position nxt: if tree[nxt] < rem then we can skip the whole range (nxt-2^k, nxt] because its sum is < rem. This is correct for any BIT where tree[nxt] = sum of the range it covers. The final answer pos+1 where pos is the largest index with prefix(pos) < rem. The issue: with a padded tree (zeros beyond n), tree[nxt] for nxt covering ranges that include phantom positions is still correct as "sum over that range" (phantom positions contribute 0 free? No! Phantom positions are not occupied, so free=1 each, but occ=0). The prefix function we compute is occ_prefix, and we want the k-th free. Let me redo: I want to find the k-th free position. Free prefix(x) = x - occ_prefix(x). The descent as written works on occ BIT with condition tree[nxt] < rem, which finds the largest pos with occ_prefix(pos) < rem — that's the (rem)-th occupied position, not the k-th free!

Right. I conflated. Let's redo properly.

We want: smallest x such that free_prefix(x) = x - occ_prefix(x) ≥ k, equivalently the k-th free position. 

Trick: The k-th free position x satisfies: occ_prefix(x) = x - k, i.e., x - occ_prefix(x) = k. Alternative formulation: the k-th free position = (k + occ_prefix(x)). Hmm.

Standard trick: maintain the BIT with 1's at FREE positions and find the k-th one. Then updates: initially all positions free — building a BIT with all 1's is O(n) (can be done directly: tree[i] = i & -i). Then when we place element i at the k-th free slot x, we set position x to occupied: BIT update -1 at x. Then queries: find k-th free. That's cleaner! The BIT stores free counts, all 1's initially.

Descent for k-th one in BIT of size m (power of 2 ≥ n):
```
pos = 0; rem = k
for bm in masks:  # descending powers of two, starting from the highest ≤ m
    nxt = pos + bm
    if nxt <= m and tree[nxt] < rem:
        pos = nxt; rem -= tree[nxt]
answer = pos + 1
```
With phantom positions n+1..m being free (value 1), the answer for k ≤ (number of real free slots) will still be ≤ n as argued (since the descent finds the largest pos with free_prefix(pos) < k, and free_prefix(x*) = k where x* is the k-th real free slot ≤ n, so pos < x* ≤ n). But the out-of-range issue with nxt > m remains: nxt = pos + bm. Since pos < x* ≤ n ≤ m and... pos can be up to n-1, bm up to m. If m > n, pos + bm could exceed m. E.g., m = 2n... Let's bound: the descent: pos is always < x* (since prefix(pos) < k and prefix(x*) = k with prefix non-decreasing... pos < x*? The largest pos with prefix < k: since prefix(x*) = k, pos < x*. Yes.) So pos ≤ n - 1. Then nxt = pos + bm ≤ n - 1 + m. With bm ≤ m... could exceed m. Hmm. Example: n=5, m=8, pos=4, bm=8 → nxt=12 > 8. But would that happen? The first step has pos=0, bm = highest power of 2 ≤ m = 8: nxt=8, tree[8] = free count in [1..8] = 8 - occ. If that's < rem (rem ≤ number of free real slots ≤ 5, and tree[8] ≥ 8 - (N - i) hmm). Let's think: at step i, free real slots = i, occupied = N - i. tree[m] where m = 2^ceil(log2 N) ≥ N: free in [1..m] = m - (N-i) ≥ N - N + i = i ≥ rem. So tree[m] ≥ rem → we don't take that step, pos stays 0. Then bm = m/2: nxt = m/2 ≤ m ✓. Then pos ≤ m/2, etc. In general, does pos + bm ever exceed m? In the standard BIT descent with tree sized exactly m, nxt = pos + bm ≤ m always holds when the descent is done properly (it's a known fact: because pos is always a multiple of bm... hmm, actually pos is a sum of distinct powers greater than current bm, and pos < m. Since pos < m and pos's binary representation... Let's think: after processing bm = 2^k, pos is a multiple of 2^{k+1}. Next bm = 2^{k-1}. Hmm, the claim nxt ≤ m: since pos < m and pos is a multiple of 2^{k+1}? Let's verify with m = 8: powers 8,4,2,1. Start pos=0. Step bm=8: nxt=8 ≤ 8 ✓. If taken, pos=8 — then next bm=4: nxt=12 > 8 ✗. So the check is needed in general. But in our case, since tree[m] ≥ rem always (shown above), we never take the bm=m step. Then pos < m/2 * ... let's just keep the check but structure to make it cheap, or handle by: since we never take the top step... but intermediate: pos multiple of 8? Let's think again: after the first step (bm = m), pos is either 0 or m. Since we never take it (proven), pos = 0. Then bm = m/2: nxt = m/2 ≤ m ✓ always in range. If taken, pos = m/2. Then bm = m/4: nxt = 3m/4 ≤ m ✓. Then pos ∈ {0, m/2}. bm = m/8: nxt = m/8 or 5m/8 ≤ m ✓. In general, pos after processing powers down to 2^j is a multiple of 2^{j+1} and pos ≤ m - 2^{j+1}? Hmm: is pos ≤ m - 2^{j+1} always? We have pos < x* ≤ n ≤ m. Not necessarily ≤ m - 2^{j+1}.

Let's bound: after processing power 2^j, pos = sum of some powers ≥ 2^{j+1} that were taken. Suppose pos = m - 2^{j+1}·0? Hmm. Let's just prove nxt ≤ m: nxt = pos + 2^j. Suppose pos + 2^j > m. Since pos is a multiple of 2^{j+1} (all taken powers are > 2^j i.e., ≥ 2^{j+1}), pos + 2^j > m and pos ≤ m. Write m = 2^L (power of two). pos is a multiple of 2^{j+1}, pos < m = 2^L, so pos ≤ 2^L - 2^{j+1}. Then pos + 2^j ≤ 2^L - 2^{j+1} + 2^j = 2^L - 2^j < m ✓ (for j < L). Great — so nxt ≤ m always, provided pos is a multiple of 2^{j+1} and pos < m. pos < m: is that guaranteed? The taken steps sum to less than m... Since each taken step keeps prefix(pos) < rem ≤ total, and prefix(pos) < k... we showed pos < x* ≤ n ≤ m ✓. 

But wait, this argument requires the powers to start from 2^L = m and pos < m. If pos could equal m... we showed pos < x* ≤ n ≤ m so pos < m unless n = m and pos < n = m ✓. OK so with tree sized exactly m (power of 2 ≥ n), the descent needs no bounds check. 

So: masks = [m, m>>1, ..., 1]? But the first step bm = m: nxt = m ✓ in range. Good. And it never gets taken (as shown tree[m] ≥ rem), but harmless.

Hmm wait, careful: I need to double check tree[m] ≥ rem. tree[m] = number of free in [1..m] = m - occupied. Since all real positions ≤ n ≤ m and occupied count = N - i at step i, tree[m] = m - (N - i) ≥ n - N + i ≥ i ≥ P_i = rem ✓. 

So descent:
```
pos = 0
rem = k
for bm in masks:
    t = tree[pos + bm]
    if t < rem:
        pos += bm
        rem -= t
x = pos + 1
```
No bounds check. 

Then update: at position x (which is free), mark it occupied:
```
while x <= m:
    tree[x] -= 1
    x += x & -x
```

Initialization: tree[i] = i & -i for i in 1..m. That's the BIT for all-ones. ✓ (tree[i] stores sum of range (i - lowbit(i), i] which has i-lowbit(i) elements each 1... wait: for all-ones array of length m, the BIT node i covers range (i - lowbit(i), i] which has lowbit(i) elements → value = lowbit(i) = i & -i ✓.)

Great. Now performance: the descent loop is LOG = log2(m) ≈ 19-20 iterations with ~6 operations each; update loop up to 20 iterations with ~5 ops. Total ~40 iterations per element → 2e7 iterations for N=5e5. Too slow (~10s+).

Can we speed up? Alternative: use a smaller BIT with two-level structure:

Two-level approach: Level 1: blocks of size B (power of 2, e.g., 512 or 1024). Maintain a BIT over blocks (size m/B ≈ 1000 blocks, log ≈ 10 levels) storing free counts per block, plus a per-block bitmap (as an integer bitmask) for fast within-block search.

Query k-th free:
1. Use block BIT to find the block index b such that cumulative free before b < k ≤ cumulative free up to b. Descent over ~10 levels.
2. Within block: need the (k - cum_before_b)-th free position within the block using the bitmask. Use a second-level trick: maintain per-block a 64-bit... if B = 512 bits, we can use a sub-level: e.g., maintain a second bitmask level for all blocks? 

Alternative structure: hierarchical bitmasks (like a "bit trie" with Python ints):
- L0: single big int of N bits (free positions), but popcount operations on huge ints are O(N/64) words — 5e5/64 ≈ 7800 words per popcount — too slow per query unless done cleverly.

Better: classic "bit trick" using three levels:
- level0: bits (N bits)
- level1: bits indicating whether a group of 64 in level0 has any free... no, we need counts.

Hmm, order-statistics with bitmasks requires prefix counts, which need popcounts over prefixes — expensive.

Alternative: use a sqrt decomposition with numpy:
- Maintain `blockfree` as a numpy array of size (#blocks) and a cumulative array `cum` (numpy). Query: idx = np.searchsorted(cum, k) — but searchsorted with numpy scalar has overhead ~ 1-2 µs? Actually np.searchsorted with Python int k: ~ 1µs maybe less (it's a fast C routine, maybe 0.5µs). Then within block find the (k - cum_before)-th free: need within-block order statistics. If we keep per-block free positions in a Python list and remove by index (list.pop(idx) → O(B) memmove in C, fast for B~1000 → ~ maybe 1µs?), plus we need to decrement blockfree[b] and cum[b..] — updating cum array is O(#blocks) numpy op (fast, ~1-2µs for 500 elements? np.cumsum of 500 ints ~ 3µs including overhead). Hmm, per query maybe 5-8 µs → 3-4 s for 5e5. Not clearly better than BIT.

Let me reconsider the BIT cost. Let's count actual operations per descent iteration:
```
    for bm in masks:
        t = tree[pos + bm]
        if t < rem:
            pos += bm
            rem -= t
```
Operations: loop iteration overhead, pos+bm (int add), list index (with bounds check), comparison, and branch. Roughly ~8-10 "bytecode ops". At ~30-50M bytecode ops/sec... CPython 3.11+ is faster. Let's say 100ns per iteration → 19 * 100ns = 2µs per query; 5e5 queries = 1 s. Plus update loop ~20 iterations * 80ns = 1.6µs → 0.8 s. Plus parsing/output. Total maybe 2-3 s. Might be acceptable. Modern CPython (3.11/3.12) can do ~50-100M simple bytecode ops per second. Let's estimate 19 iterations ≈ 19 * ~15 bytecodes = 285 bytecodes ≈ 3-5 µs on 3.10, ~2µs on 3.11. Hmm.

We can reduce the descent length: note that at step i, the number of free slots is i, and we query the P_i-th free. Hmm.

Alternative optimization: reduce the number of levels by using a hybrid: first level uses blocks of 256 with a Python list of block counts scanned linearly? No.

Alternative idea: process with a different algorithm entirely — maybe there's an O(N) or O(N log N) with small constant approach.

Let me think about the structure again: p_i = P_i-th free slot. Hmm, think about "gaps": Let's think about the problem in terms of a stack? No.

Hmm, wait. Let's think about the forward simulation with an implicit structure: Actually here's another thought — the reverse process (deleting element i+1 from B_{i+1} where it's at position P_{i+1}) can be done with a doubly linked list if we knew the element at that position... no.

Let me think about a completely different approach: sorting-based. 

Observation: p_i = P_i + #{j > i : p_j < p_i}. Consider processing i from N down to 1 and think of the "insertion" of value p_i into the sorted list of previously placed positions. This is exactly the "insert into sorted list" problem, which is Θ(N log N) with a balanced BST but can be done with a "merge-based" approach in O(N log N) with good constants? Hmm.

Alternatively, maybe we can use the fact that positions are 1..N and use a bitset with numpy for the k-th free query, doing the whole thing in chunks... 

Actually, here's a neat idea: use a "binary indexed tree" implemented over a numpy array? No, numpy scalar indexing is slow.

Alternative: use the `array` module or plain lists — plain Python lists are fine.

Alternatively use a two-level structure with a flat bytearray/bitmask and a "popcount prefix" computed via cumulative arrays at block level:
- Split positions into blocks of size 64 (or 128). Number of blocks = N/64 ≈ 7813.
- Maintain a BIT over blocks (log2(7813) ≈ 13 levels) with block free counts. Descent over 13 levels instead of 20: saves ~35%. Then within the block, find the j-th free bit using a bitmask of 64 bits: find the j-th set bit in a 64-bit int — we can precompute? Iterating: we can use a loop with clearing lowest set bits (j iterations, average up to 64) — too slow. Or use a hierarchical sub-bitmask within the block: keep for each block two 8-bit masks (bytes) → find j-th free in block via small tables. Hmm, complexity.

Actually, we could handle the within-block search using a lookup: maintain for each block a 64-bit mask; to find the j-th free bit, we can use the "popcount prefix over bytes" via a small precomputed table: split the 64-bit mask into 8 bytes; iterate over bytes accumulating popcounts from a 256-entry table until reaching j: up to 8 iterations. That's 8 iterations with table lookups — comparable to a couple of BIT levels. Total ~13 + 8 = 21 iterations. Not better than 19.

So the simple BIT with ~19 levels for n=5e5 (m = 524288, log2 = 19) is fine.

Alternatively, we can reduce work: note the update loop also has up to 19 iterations. Combined ~38. Hmm.

Could we avoid the update entirely by using a different query formulation? At step i, we query the P_i-th free slot. The free slots are all except placed ones. Alternative: think of the complement — we could instead determine positions incrementally differently...

Alternative approach: process from i = 1 upward using the relation A|{1..i} = B_i? Hmm, B_i is built by inserting element i at position P_i into B_{i-1}. But we don't know B_{i-1}'s embedding in the final array. Hmm, but actually there's a classic alternative: since B_i's elements occupy the i positions of A restricted... no, positions unknown.

OK here's another thought: maybe use a completely different method: Since B_{i} = A|{1..i}, and element i is at index P_i in B_i, we can think of it as: in the final array, consider the subsequence formed by elements {1..i}: element i is at index P_i within it. So if we know the final array's positions... it's the same problem.

Let's think about an approach with a "treap via sorting"? Hmm.

Alternatively, exploit that queries are "k-th free" with k = P_i ≤ i and free count = i. Hmm, note that as i decreases by 1, the free count decreases by 1. Maybe there's a monotone structure we can exploit? Like a "queue"? Not obviously.

I think BIT is fine. Let's also consider using PyPy-style optimization: not applicable. Let's write efficient code.

One more optimization: combine the descent and update by using a "Fenwick with 1's for free" and note the update only decreases by 1 at one position. Alternatively, we can precompute the initial BIT as list(map(...))? tree = [i & -i for i in range(m+1)] — that's a list comprehension of 524289 elements, fast (~50ms).

Let me also consider memory: tree list of 524289 ints — fine (Python ints small, cached for small values... values up to 524288 are not cached but each is an int object; ~28 bytes each + 8 bytes pointer → ~19MB. Hmm, that's OK but let's consider using array('i') — array indexing is slower than list? Actually array module indexing creates int objects too; list is generally faster for indexing. Let's use a list.

Alternatively use `bytearray`? Values can exceed 255. Use list.

Now, output: ' '.join(map(str, res[1:])) for 5e5 numbers — fine (~100ms).

Reading input: sys.stdin.buffer.read().split() → 5e5 tokens, then int conversions. Converting via map(int, ...) is fast.

Let me restructure: read all tokens, P list = list(map(int, data[1:n+1])). Then loop i from n down to 1 with k = P[i-1].

Let me write final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    Ps = data[1:1+n]
    m = 1
    while m < n:
        m <<= 1
    tree = [0] * (m + 1)
    for i in range(1, m + 1):
        tree[i] = i & -i
    res = [0] * (n + 1)
    masks = []
    bm = m
    while bm:
        masks.append(bm)
        bm >>= 1
    for i in range(n, 0, -1):
        rem = int(Ps[i-1])
        pos = 0
        for bm in masks:
            t = tree[pos + bm]
            if t < rem:
                pos += bm
                rem -= t
        x = pos + 1
        res[x] = i
        while x <= m:
            tree[x] -= 1
            x += x & -x
    sys.stdout.write(' '.join(map(str, res[1:])))

main()
```

Wait: careful — the tree initialized with i&-i assumes ALL m positions are free, including phantom positions n+1..m. That's fine since queries never return those (as argued, the answer is ≤ the true k-th real free slot which is ≤ n). But the updates decrement counts at phantom-affected nodes, which is consistent (treating phantom positions as always free). ✓

Hmm, but one subtlety: does treating phantom positions as free break the descent correctness? The descent finds the largest pos with free_prefix(pos) < rem. free_prefix over the padded domain: free_prefix(x) = x - occupied(≤x, ≤n). For x ≤ n, correct. The answer x* = k-th free real slot satisfies free_prefix(x*) = k and pos (largest with < k) < x*. So the descent returns pos+1 = x* ✓ — but only if the descent correctly computes the largest pos with free_prefix(pos) < rem, which the BIT descent does (standard). ✓

Let me double check the standard BIT descent correctness with the initial masks including m: masks = [m, m/2, ..., 1]. The descent: pos=0; for bm: if tree[pos+bm] < rem: pos += bm; rem -= tree[pos+bm]. Standard. Since we established pos+bm ≤ m always (proved), no index errors. Let me re-verify the proof: pos is always a multiple of 2^{j+1} after processing power 2^j... Actually initially pos = 0 (multiple of everything). After processing bm = 2^j, pos is a multiple of 2^j. Next bm = 2^{j-1}: nxt = pos + 2^{j-1}. Need ≤ m = 2^L. If pos ≥ 2^L - 2^{j-1} + 1 then problem. pos < x* ≤ n ≤ 2^L. Hmm, so pos could be up to 2^L - 1 (if n = 2^L). Then pos + 2^{j-1} could exceed 2^L? pos < x* and rem = k ≤ free count, and free_prefix(x*) = k means x* is the k-th free. For the descent to reach pos close to 2^L - 1, we'd need free_prefix(pos) < k ≤ k = free_prefix(x*) ≤ pos+1... Since free_prefix is non-decreasing and free_prefix(x*) = k, if pos < x* then free_prefix(pos) ≤ k... we need free_prefix(pos) < k, so pos is the LARGEST index with free_prefix < k. Since free_prefix increments by at most 1 and equals k at x*, free_prefix(pos) ≤ k - 1 for pos < x*, and the largest such pos is exactly x*-1 (as free_prefix(x*-1) = k-1 typically, unless there are phantom... for x* ≤ n it's fine: free_prefix(x*-1) = k-1 exactly). So pos = x* - 1 ≤ n - 1.

Now nxt = pos + 2^{j-1} where pos is a multiple of 2^{j-1}? Hmm, pos is built from bits ≥ 2^j (the powers already processed), so pos is a multiple of 2^j. nxt = pos + 2^{j-1}. Since pos ≤ n-1 ≤ m-1 and pos multiple of 2^j:
- If pos < m - 2^{j-1}, then nxt < m ✓.
- If pos ≥ m - 2^{j-1}: since pos is a multiple of 2^j and m = 2^L is a multiple of 2^j (j ≤ L), pos ≥ m - 2^{j-1} and pos multiple of 2^j implies pos ≥ m (because the largest multiple of 2^j that is ≤ m - 2^{j-1}... m - 2^{j-1} is not a multiple of 2^j when j ≤ L; the multiples of 2^j near: m - 2^j < m - 2^{j-1} < m). So pos ≥ m - 2^{j-1} and pos ≡ 0 mod 2^j and pos < m → impossible. ✓ So nxt < m always (strictly). 

But wait, is j ≤ L guaranteed? The smallest power in masks is 1 = 2^0, and L ≥ 0. For the last step (bm = 1), we need pos + 1 ≤ m: pos ≤ m - 1 ✓ since pos < x* ≤ n ≤ m. ✓

Also note when n = 0? Constraints say N ≥ 1. Fine.

Hmm, but the proof "pos = x*-1" requires x* ≤ n, i.e., the k-th free real slot exists, which holds since P_i ≤ i = number of free real slots ✓.

Also need pos to be a multiple of 2^j: yes since we only add powers 2^{j'} with j' > j... wait, powers processed before 2^{j-1} are m, m/2, ..., 2^j, all multiples of 2^j ✓.

Good, no bounds checks needed.

Now let's double check the update loop: x from the answer; while x ≤ m: tree[x] -= 1; x += x & -x. Standard ✓.

Let me re-verify with sample 1: n=4, m=4, tree = [0, 1, 2, 1, 4] (indices 0..4: tree[1]=1, tree[2]=2, tree[3]=1, tree[4]=4). masks=[4,2,1].
i=4: rem = P_4 = 1. pos=0. bm=4: tree[4]=4 not < 1. bm=2: tree[2]=2 not < 1. bm=1: tree[1]=1 not < 1. pos=0 → x=1. res[1]=4. Update: x=1: tree[1]=0; x=2: tree[2]=1; x=4: tree[4]=3.
i=3: rem=P_3=2. bm=4: tree[4]=3 not<2. bm=2: tree[2]=1 < 2 → pos=2, rem=1. bm=1: tree[3]=1 not < 1. pos=2 → x=3. res[3]=3 ✓. Update: tree[3]=0; x=4: tree[4]=2.
i=2: rem=P_2=1. bm=4: tree[4]=2 not<1. bm=2: tree[2]=1 not<1. bm=1: tree[1]=0 < 1 → pos=1, rem=0. Hmm! Then x=2. res[2]=2 ✓. But rem becomes 0 — that's fine since the loop ends. Wait, but the descent with rem=0: careful, if rem becomes 0 the subsequent condition t < 0 is false for t ≥ 0 ✓. OK. x = pos+1 = 2 ✓.
i=1: rem=1. bm=4: tree[4]=2 not <1. bm=2: tree[2]=1 not < 1. bm=1: tree[1]=0<1 → pos=1, rem=0. x=2?? That's already occupied! 

Hmm, bug: tree[2] = 1 but positions 1 and 2 are occupied, so free in [1..2] = 0. Let me recheck the updates. After i=2: update at x=2: tree[2] -= 1 → tree[2] = 0 (was 1); x=4: tree[4] -= 1 → 1. I made an arithmetic error above. Let me redo:

tree initial: [_,1,2,1,4].
i=4: x=1. Update: tree[1]=0, tree[2]=1, tree[4]=3.
i=3: query rem=2: bm=4: tree[4]=3 not <2 → skip. bm=2: tree[2]=1 < 2 → pos=2, rem=2-1=1. bm=1: tree[3]=1 not <1 → skip. x=3 ✓. Update at 3: tree[3]=0, then x=4: tree[4]=2.
i=2: query rem=1: bm=4: tree[4]=2 not<1. bm=2: tree[2]=1 not<1. bm=1: tree[1]=0 <1 → pos=1, rem=0. x=2 ✓. Update at 2: tree[2]=0, tree[4]=1.
i=1: query rem=1: bm=4: tree[4]=1 not<1. bm=2: tree[2]=0 <1 → pos=2, rem=1. bm=1: tree[3]=0 <1 → pos=3, rem=1. x=4 ✓.
res = [_,4,2,3,1] → "4 2 3 1" ✓.

Now let's also double check the second sample quickly — it should give identity.

Now, performance. Let me think about whether we can speed up further with a smarter approach. 

Idea: Use a BIT over blocks of size 64 with a per-block bitmask for the final step, but the block BIT descent is ~13 levels + within-block ~ few ops using precomputed tables. Might reduce from 19 to ~15. Meh.

Alternative speedup: reduce Python-level work by using a "flat" approach: since m is a power of two, tree as list; masks as a list; the inner loop over masks uses `for bm in masks`.

Micro-optimizations:
- Avoid `int(Ps[i-1])` conversion inside the loop by pre-converting: `P = list(map(int, data[1:1+n]))`. Then use `P[i-1]`. Or iterate with reversed: `for k in reversed(P)`. That avoids index arithmetic: 
```
for i, k in zip(range(n,0,-1), reversed(P)):
```
Hmm, zip adds overhead. Better:
```
i = n
for k in reversed(P):
    ... uses i
    i -= 1
```
That's fine.

- The masks list iteration is efficient.

Let me write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:1+n]))
    m = 1
    while m < n:
        m <<= 1
    tree = [i & -i for i in range(m + 1)]
    res = [0] * (n + 2)
    masks = []
    b = m
    while b:
        masks.append(b)
        b >>= 1
    i = n
    for k in reversed(P):
        pos = 0
        rem = k
        for bm in masks:
            t = tree[pos + bm]
            if t < rem:
                pos += bm
                rem -= t
        x = pos + 1
        res[x] = i
        while x <= m:
            tree[x] -= 1
            x += x & -x
        i -= 1
    sys.stdout.write(' '.join(map(str, res[1:n+1])))

main()
```

Wait, tree = [i & -i for i in range(m+1)] creates m+1 elements where index 0 gets 0 & -0 = 0 ✓.

Hmm, but is the all-free initialization correct for a BIT of size m? tree[i] should equal sum of arr[i-lowbit(i)+1 .. i] = lowbit(i) ✓.

Time: For n=5e5, m=524288, 19 masks. Per iteration: 19 inner iterations. Let's estimate ~2-4 s worst case in CPython 3.8. Hmm. Risky but probably acceptable. Can we do better?

Alternative: implement the "find k-th free" using a bit-parallel trick with Python big integers:

Maintain a big int `mask` where bit (p-1) is 1 if position p is free. Then the k-th free slot: we need to find the position of the k-th set bit. Using `mask & ((1<<k)-1)` popcount... no, that's O(size).

Hmm, but here's a trick: we can iterate: take the k-th set bit via repeated `x = mask & -mask`? That's k operations.

Hierarchical: maintain level0 (bits, N bits), level1 (N/64 bits, indicating blocks with ≥1 free? or count?), ... Order statistics needs counts, not just existence.

Alternative approach: "prefix popcount" using cumulative sums at block level with numpy, as discussed.

Hmm, what about this: since we know at step i there are exactly i free slots and we want the P_i-th, maybe we can invert: think about the answer positions in terms of a sorted structure... 

Let me think about an entirely different algorithm: a "merge sort"-like approach. 

Consider processing elements from N down to 1 and inserting into a sorted list. Equivalent formulation: We want the final permutation. Hmm, think of it as: this is like building a Cartesian tree / treap by insertion. 

Alternatively use a "sqrt decomposition" where the block-level structure is a small Python list scanned linearly with early exit, and the block size chosen to balance. Query cost: scanning blocks O(N/B) in pure Python + within-block find O(B)? Both too slow.

Actually, maybe a better idea: use a BIT but with fewer levels by using a larger base: e.g., a 2-level BIT with base 512? Hmm: Level A: counts per block of 512 positions (1024 blocks), maintained as a plain Python list of prefix... no, updates need O(#blocks) if prefix sums.

Hmm what about: since updates are always -1 at a single position, we could maintain a simple "block free count" array and a "prefix over blocks" recomputed lazily? Query needs to find the block containing the k-th free: linear scan over 1024 blocks = too slow (5e8 ops).

OK, what about the following numpy-based approach: maintain a numpy int32 array `free` of size N (1 = free), and its cumulative sum array `cum` (numpy int64). Query: b = np.searchsorted(cum, k) (returns first index where cum ≥ k). Then the position = b if cum[b] == k else ... Actually since free entries are 0/1, cum is non-decreasing with steps 0 or 1. searchsorted(cum, k, side='left') gives the first index where cum ≥ k → that's the k-th free position ✓ (0-indexed). Then we need to set free[b] = 0 and update cum: cum[b:] -= 1 — that's a numpy op on ~N elements = 5e5 int ops vectorized (~0.2 ms?) plus allocation of a new array (or use np.subtract with out). 5e5 queries * (0.1-0.5 ms) = 50-250 s. Way too slow.

Instead update cum via a Fenwick over blocks... 

OK, the BIT approach in pure Python is probably the best simple option. Let me estimate better by thinking about known results: Competitive programmers write Python solutions with BIT for N=5e5 and they typically run in ~3-6 seconds on AtCoder (with PyPy it's fine). Since this environment presumably runs CPython, there's risk. But the grader might be lenient.

Alternatively, maybe there's a smarter algorithm with O(N log N) but using sorting only (vectorizable with numpy)?

Let me think harder about a possible O(N) or clever approach.

Think about the recursion: p_i = P_i + #{j>i : p_j < p_i}.

Hmm, let's think about the "inverse" view: Let's define the final array A (positions 1..N). We know for each j, the number of elements before j among {1..j-1} is P_j - 1. 

Let's think about scanning the final array from left to right. Suppose we scan and we see elements a_1, a_2, ..., a_N. The constraint: for each element v = a_t, the number of elements before it that are < v equals P_v - 1.

Hmm, this is like a "reverse" of the insertion process. 

Alternative construction: Build the final array by determining, for each position, ... hmm.

Let me think about a different decomposition: The problem is symmetric-ish to a known "sort by insertion" that can be done with a "binary lifting" over the permutation? 

Alternative approach using the structure: Let's define f(i) = the final position of element i. We have f(i) = P_i + #{j > i : f(j) < f(i)}. 

Consider the permutation σ defined by... hmm.

Let's consider processing in the order N, N-1, ..., 1 and think of the "rank" among placed elements. At step i, element i is inserted into a sorted list of positions of elements i+1..N (size N-i), at index P_i - (number of larger elements before it). Circular again.

I think BIT is the way. Let me try to micro-optimize the BIT loop as much as possible.

One idea: combine descent and update: note that the descent visits nodes and the update visits nodes; both are ~19 steps. Could we instead do a "lazy" approach where we don't update the BIT but recompute? No.

Alternative optimization: Use a BIT with the "1-indexed" but implemented over a bytearray for small levels? No.

Another idea: Use a two-level structure with the low level as a bitmask int and using int.bit_count() (Python 3.10+) or bin().count('1'):

Structure: block size B = 4096 (power of 2). Number of blocks nb = ceil(N/4096) ≤ 123. Maintain:
- `mask`: a big int of N bits with 1 = free (or use per-block masks).
- A BIT over nb blocks (log2(123) = 7 levels) with block free counts.

Query k-th free:
1. Descend over the block BIT (7 levels) to find block b and remaining k'.
2. Within block b: find the k'-th free bit in the block's 4096-bit mask. Using the big-int mask for the block: we need the k'-th set bit. Approach: use sub-levels: split each block into 8 sub-blocks of 512 bits each... this becomes a hierarchy again but with popcounts.

Alternatively, within a block, use the "popcount prefix over bytes with a 256-table": iterate over 64 bytes of the block, accumulating popcount; up to 64 iterations — too slow.

Hmm, hierarchical bit masks with popcounts: level0 bits (N), level1 = for each group of 64 bits in level0, the count? Not a bitmask.

This is getting complicated. Let me estimate the BIT approach time more concretely and consider that it's probably fine. Actually, let me think about the actual operation count:

Descent loop body: `t = tree[pos + bm]` (2 ops: add, list index), `if t < rem:` (compare), then in the taken branch: `pos += bm; rem -= t` (2 ops). Average maybe 40% taken. Loop overhead per iteration (for loop): ~2 ops. So ~7-8 bytecode-ish ops per iteration → ~150 ops for 19 iterations. Update loop: ~5 ops per iteration, average ~10 iterations taken? (average number of iterations in Fenwick update is about log2(m)/... For Fenwick update, the number of steps is about log2(m) but average is around 10 for random positions? Actually the number of steps equals the number of times we can add lowbit, roughly log2(m) in the worst case but average is smaller, maybe ~ log2(m)/... let's just say ~12 average.) → ~60 ops.

Total ~200-250 "ops" per element → 1.25e8 for 5e5 elements. At ~50M ops/sec (CPython 3.11 maybe 100M) → 1.2-2.5 s. Plus parsing (5e5 tokens → ~0.15s), int conversion (~0.1s), output join (~0.2s). Total ~2-3 s. Acceptable-ish.

Could we reduce the descent by noting that at step i, the free count is i, so the query index k ≤ i, and we're removing one free slot per step... 

Hmm! Here's an idea to reduce levels: process i from N down to 1. At step i we want the P_i-th free among i free slots. Alternatively, think of the complement: the number of occupied is N - i, and we want the position x with x - P_i = occ(x). 

Alternatively, think of the "insertion into sorted list" formulation with a different data structure: a skip-list-ish approach with numpy... no.

Let me consider another approach that could be much faster: use the fact that this is equivalent to constructing a binary indexed structure where we can use `sortedcontainers.SortedList`? Not available in standard judge environments typically. Hmm, but many judges do have it... risky.

Let's consider implementing a "list of lists" sqrt decomposition where the query for the k-th free uses a cumulative-count list maintained with... hmm.

Alternatively use `bisect` on a sorted list of occupied positions? We want the k-th free = the smallest x with x - occ_prefix(x) = k. Hmm, we could binary search over the sorted list of occupied positions: find the position in the sorted list of occupied positions... Since occ(x) is determined by how many occupied positions are ≤ x. We want x = P_i + occ(x). Let's think: suppose there are q occupied positions. Consider candidate: we scan the sorted occupied list. This is like finding x such that x - (#occupied < x) = k. Since we're inserting one occupied position at a time, hmm.

Alternative formulation via "gaps": the free positions are partitioned into gaps by occupied positions. If we maintain a sorted list of occupied positions with gap sizes, finding the k-th free = finding the gap containing it. That's order statistics again.

OK, let's go with the BIT and try to optimize the constant factor.

Micro-optimization idea: Instead of `for bm in masks`, unroll? No, 19 levels.

Alternative: use a BIT over a smaller "compressed" domain? Hmm, here's an idea: since at step i there are exactly i free positions and P_i ≤ i, maybe we can use a "lazy" BIT that only needs to distinguish... no.

Another thought: We could avoid the update loop by using a different BIT representation: the "Fenwick with implicit updates"? No.

Alternatively: implement the whole thing with a segment-tree-free approach: use a "binary trie" over bits with a list of children? Similar cost.

I'll go with the BIT. Let me also handle potential recursion/IO issues.

One more consideration: maybe use `sys.setrecursionlimit`? Not needed.

Let me also think: could we use a faster method for the initial tree? `[i & -i for i in range(m+1)]` — fine.

Final check on output format: print A_1..A_N separated by spaces. Add newline.

Let me finalize:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = data[1:1+n]
    m = 1
    while m < n:
        m <<= 1
    tree = [0] + [i & -i for i in range(1, m+1)]
    res = [0]*(n+1)
    masks = []
    b = m
    while b:
        masks.append(b)
        b >>= 1
    i = n
    for tok in reversed(P):
        rem = int(tok)
        pos = 0
        for bm in masks:
            t = tree[pos+bm]
            if t < rem:
                pos += bm
                rem -= t
        x = pos + 1
        res[x] = i
        while x <= m:
            tree[x] -= 1
            x += x & -x
        i -= 1
    sys.stdout.write(' '.join(map(str, res[1:])) + '\n')

main()
```

Using `int(tok)` on bytes: `int(b'123')` works ✓. Converting inside the loop is fine; or pre-convert with map(int, ...). Pre-conversion is probably faster overall (map(int, P) in C loop). Let's do `P = list(map(int, data[1:1+n]))` and iterate `for k in reversed(P)`. reversed() on a list gives an iterator — fast.

Let me finalize with that.

Edge case: n=1 → m=1, tree = [0,1], masks=[1]. i=1: k=1: bm=1: tree[1]=1 not < 1 → pos=0 → x=1 ✓. res=[0,1] → "1" ✓.

I'm fairly confident. Let me write the final answer.

Actually, let me reconsider whether the "k-th free slot" rule is really right with one more nontrivial test, comparing against simulation. Let's do N=6, P = [1,2,3,4,5,1] (arbitrary).

Simulation: 
A=[1]
insert 2 at 2: [1,2]
insert 3 at 3: [1,2,3]
insert 4 at 4: [1,2,3,4]
insert 5 at 5: [1,2,3,4,5]
insert 6 at 1: [6,1,2,3,4,5]
Final: 6 1 2 3 4 5.

Construction: i=6: P=1 → 1st free = 1. i=5: P=5 → free {2..6}: 5th = 6. i=4: P=4 → free {2,3,4,5}: 4th = 5. i=3: P=3 → free {2,3,4}: 3rd = 4. i=2: P=2 → free {2,3}: 2nd = 3. i=1: P=1 → free {2}: 1st = 2. So pos1=2, pos2=3, pos3=4, pos4=5, pos5=6, pos6=1 → A = [6,1,2,3,4,5] ✓.

Another: N=6, P=[1,1,1,1,1,1]: simulation: 1; then 2 at 1: [2,1]; 3 at 1: [3,2,1]; 4: [4,3,2,1]; 5: [5,4,3,2,1]; 6: [6,5,4,3,2,1]. Construction: i=6: P=1→pos1. i=5: P=1→ free{2..6}: 1st=2. i=4: P=1 → 3. i=3: 4. i=2: 5. i=1: 6. A=[6,5,4,3,2,1] ✓.

A mixed one: N=5, P=[1,1,1,4,4]:
Simulation: [1]; 2 at 1: [2,1]; 3 at 1: [3,2,1]; 4 at 4: [3,2,1,4]; 5 at 4: [3,2,1,5,4]. Final: 3 2 1 5 4.
Construction: i=5: P=4 → 4th free = 4. i=4: P=4 → free {1,2,3,5}: 4th = 5. i=3: P=1 → 1st free = 1. i=2: P=1 → free {2,3}: 1st = 2. i=1: P=1 → free {3}: 3. A: pos1=3,pos2=2,pos3=1,pos4=5,pos5=4 → [3,2,1,5,4] ✓.

Great.

Final code ready.
</thinking>

## Approach

**Key insight:** Let `B_i` be the array after `i` insertions (so `B_N` = final answer). Since later insertions never change the *relative order* of existing elements, we have:

> `B_i` = (final array `A`) restricted to elements `{1..i}`

So for every `i`: in `A`, if we delete all elements greater than `i`, element `i` ends up at index `P_i` — because that's exactly where it sat in `B_i`.

This gives the construction rule (process `i = N, N-1, …, 1`):

> **Place element `i` into the `P_i`-th still-free position of the final array.**

*Proof sketch:* By downward induction. For `i=N` it's immediate (nothing comes after). Assume positions of `i+1..N` are correct. The free slots at step `i` are precisely the positions occupied by `1..i` in the true answer, and in that compressed view element `i` sits at index `P_i`, i.e. at the `P_i`-th smallest of those slots. ∎

Verified on both samples (`4 2 3 1` and `1 2 3 4 5`).

**Implementation:** A Fenwick tree storing 1 for every free slot (initialized as `tree[i] = i & -i`), then each step: descend to find the `k`-th free slot (`O(log N)`), mark it occupied (`-1` update). The tree size is padded to a power of two, which makes the descent provably stay in range (no bound checks), saving time.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    P = list(map(int, data[1:1 + n]))
    m = 1
    while m < n:
        m <<= 1
    tree = [0] + [i & -i for i in range(1, m + 1)]
    res = [0] * (n + 1)
    masks = []
    b = m
    while b:
        masks.append(b)
        b >>= 1

    i = n
    for k in reversed(P):
        rem = k
        pos = 0
        for bm in masks:
            t = tree[pos + bm]
            if t < rem:
                pos += bm
                rem -= t
        x = pos + 1
        res[x] = i
        while x <= m:
            tree[x] -= 1
            x += x & -x
        i -= 1

    sys.stdout.write(' '.join(map(str, res[1:])) + '\n')

main()
```