<thinking>
Classic problem: greedy with stack. Process elements: maintain stack. For each i, we decide: if A_i is negative, we might want to append it and then later delete... Actually the standard approach: we process and keep track. Known solution: use a stack, simulate: push A_i, but if the last element... hmm.

Let me think. Standard solution (AtCoder ABC ... "Sum of Sum of..."? Actually it's ABC 209? Let me think it's "Tenka1"? Let's just reason.

Key insight: We want max sum. Each element we append either stays or is deleted later. Constraint: deletion operations use indices; each index used either append or delete. So essentially we choose a set of indices to be "deletions" and the rest appended, and the structure must be valid (prefix condition).

Actually the classic solution: maintain a stack of "current" values. Greedy: process i from 1 to N. Maintain a stack S and current sum. For each A_i:
- If A_i >= 0: append it (it can only help... but wait, appending a non-negative element could block? No, appending never hurts because deletion is optional and we can delete later if needed). Hmm, but appending uses an index that could be used for deletion. Actually each index does exactly one operation, so appending a non-negative number: is it ever better to use that index for a deletion instead? Yes potentially: e.g., A = [5, -10]. If we append 5, then for i=2 we can't... S = (5,-10) sum -5. Alternatively... we must append at i=1 (S empty), then i=2 delete -> sum 5, or append -> -5. Max is 5. So greedy: append 5, then at i=2 since A_2 = -10 < 0 and current last is 5 > -10... we should delete the last element instead? That gives sum 5. Hmm, but that's using index 2 for deletion. But then also we could compare.

Standard greedy: maintain stack; for each new element x: if x >= 0, push x. Else, we consider: push x, then possibly delete pairs. Actually let me think about known editorial: ABC 221? Hmm.

Let me think more carefully with a DP/stack approach.

Think of it as: the final S consists of a subsequence of appended elements. The operations sequence is a balanced-ish bracket structure where "append" = open bracket, "delete" = close bracket matching.

Let me think greedily: process elements left to right, maintaining a stack. Invariant: the stack is optimal for the prefix.

For element x:
- If x > 0: pushing seems safe? Suppose stack top is t. Consider whether pushing x now is optimal. Since later we may delete it (paying one deletion op) — but that deletion op could have deleted something else... Hmm.

Alternative known solution: iterate, and use a stack, and at the end sum the stack. The greedy rule: 
- If A_i >= 0: push A_i.
- If A_i < 0: if the stack is non-empty and the top element is > ... hmm.

Let's think of it differently. Reverse thinking: The final sum = sum of appended elements minus sum of deleted elements... no, deleted elements are just not counted.

Think of it as: choose a matching. Let me think about the structure: We have N operations, each is push or pop. Valid sequence. Total sum = sum of pushed elements that are not popped.

Equivalently: choose subset T of indices as "pops" with the condition that... Let's characterize: a push/pop sequence is valid iff for every prefix, #pops <= #pushes, and #pops total <= #pushes, and specifically the pops match the most recent pushes.

Actually, the final stack content: it's determined by the sequence. Let's think: given a set P of pop indices (|P| = k) satisfying validity, the resulting stack is determined.

Claim: the result equals: take the sequence, and simulate.

Let me think about the optimal strategy with a different approach: think of "pairs" (i, j) where i is a push and j is a pop with i < j and the element pushed at i is popped at j. Non-paired pushes remain.

Alternative approach — think about the well-known solution to this problem (AtCoder ABC "Sum of Maximal..."?). Let me search memory: "You are given an integer sequence of length N... Print the maximum possible value of the sum of the elements of S after all operations." I recall this is AtCoder ABC 209 or maybe "Tenka1 Programmer Contest 2019 D"? Hmm. I believe the solution is: greedy with stack, going forward: maintain stack; for each a_i, if stack non-empty and a_i < top... no wait.

Let's think from the end backwards. Actually a clean approach: think greedily forward with the following rule:

Maintain stack S and sum. For each new element x:
- If x >= 0: push x (sum += x).
- If x < 0: if S is non-empty and (top of S > ... ) hmm.

Consider example: A = [5, -10]. Greedy: push 5. Then x = -10 < 0. Options: pop (sum 5) or push (sum -5). Clearly pop is better here since the popped value 5 > -10... but we might want to keep 5 for a later element. E.g. A = [5, -10, 7]. Options: push5, pop(sum5), push7 => final (7) sum 7. Or push5, push-10, then push 7 => -8, or push5,push-10,pop=>5, then need op for 7: push => 12. Wait: ops: i=1 push 5, i=2 push -10, i=3 ... we've used i=1,2. i=3 push 7 gives sum 2. Hmm, but with i=2 as pop, i=3 push 7: stack (5,7) sum 12. Alternatively i=1 push, i=2 push -10, i=3 pop -> (5) sum 5. So best is 12? Let's check other: i=1 push 5, i=2 pop (S empty), i=3 push 7 => sum 7. So 12 is best.

So the greedy "if x<0 and top > x then pop" — with [5,-10,7]: at i=2, top is 5 > -10, pop -> stack empty, sum 5. Then i=3 push 7 -> sum 12. Correct!

But what if top is small? E.g., A = [1, -10, 5]. i=1 push 1. i=2: x=-10, top=1 > -10, pop -> empty, sum 0. i=3: push 5 -> sum 5. Alternative: push 1, push -10, push 5 => -4; push1, push-10, pop => 1; push1, pop, push5 => 5. So 5 is best. Greedy gives 5. 

Another: A = [3, -1, 4]. i=1 push 3. i=2 x=-1, top 3 > -1 → pop, sum 3. i=3 push 4 → sum 7. Alternative: push 3, push -1, push 4 → 6; push3, push-1, pop → 3; so 7 best. Good.

But what about A = [3, 5, -1, ...]. Hmm, when x < 0 and top is very negative already? E.g., stack = [-5] and x = -1. Then pushing -1 keeps sum -6. Popping -5 gives 0. But we might need -5? No — negative elements in stack only reduce the sum. Actually why would -5 be in the stack? Because of the greedy rule: if x<0 and stack non-empty and top > x then pop; otherwise push. Hmm, with stack = [-5] and x = -1: top (-5) > x (-1)? No, -5 < -1, so push -1 → stack [-5, -1]. Then a later element... hmm, that's weird: we'd want to pop both eventually maybe.

Hmm, so the greedy rule as stated might not be optimal. Let's think properly.

Better formulation: think recursively/greedily. Let me define the problem: we want to maximize sum of remaining. Equivalent: we choose which indices are pushes and which are pops.

Alternative viewpoint: Process from the end? Or think of it as: the answer = max over valid choice.

Let me think of the DP: Let's think about what the final stack looks like. Hmm.

Let me think of an exchange argument / known editorial. I'm fairly confident this is AtCoder ABC 209 E? No... Let me think it's "AtCoder Beginner Contest 213 ..."? Hmm.

Let me think about a solution myself.

Observation: A push at index i whose element is later popped is a waste (it uses index i, and the element contributes nothing) unless it enables... Actually a pop at index j "removes" the element pushed at some index i<j. Pairs.

Total sum = sum of A_i over pushed indices not popped.

Let me think: which sets of pushes/pops are feasible? Let P = set of push indices, D = set of pop indices, P ∪ D = [N], |D| ≤ ... validity: for each prefix, #D in prefix ≤ #P in prefix. Also we need the pop matching to be a valid stack matching — with the prefix condition satisfied, the popping is always possible (pop the most recent unpopped push). But careful: the last element(s) must be popped in a stack manner: the pop at index j removes the most recently pushed still-unpopped element. Given the prefix condition (each prefix has #pops ≤ #pushes), the process is always valid. And the final stack contains the unpopped pushes, and the sum is sum of A_i for i in P \ popped ones. But which pushes get popped depends on the stack matching — it's determined: pops pop in LIFO order.

So the final stack content: hmm, given the choice of P and D, the popped ones are determined by LIFO. Sum = sum of A_i for i in P not popped.

We want to maximize. Equivalently: choose the final stack contents (set of surviving push indices) and delete the others via pops. The surviving indices must form... Let's think: the surviving set is {i_1 < i_2 < ... < i_k} ⊆ P, and the popped pushes are before and interleaved with... For each surviving i, all indices between previous surviving and i that are in P are popped before i is pushed (they must be popped since i survives and LIFO means everything pushed after them and before i must be popped before i). Also after the last surviving element, pops must come from the stack: pops after last survivor pop earlier survivors. Hmm, so total pops needed = number of popped pushes = |P| - k, plus each pop is an index in D, and D indices must satisfy the prefix constraint.

Let's think of it as: we choose the survivors k elements. The popped pushes must each be paired with a distinct pop index after it. Also the interleaving structure.

Hmm, let me think about a simpler characterization: We need to select a subsequence of "kept" indices K = {i_1 < ... < i_k}. All other indices are either pops. For each pop index j, it must pop something: i.e., there's an unpopped pushed element above... Let's think: the elements not in K are all used as pops (since every index is either a push that survives, a push that's popped, or a pop). Wait — every index is a push or a pop. Surviving pushes: those in K. Other indices: could be pops OR pushes that are later popped.

So we need: assign each index j ∉ K to be "pop" or "push-to-be-popped" such that the sequence is valid.

Simplify: think of the algorithm: we process indices in order, maintaining a count of pushed-and-not-yet-popped items (call it c). For index i: if i ∈ K: push (c += 1). Else: we choose: it's a pop if c > 0 (c -= 1), or it's a push that will be popped later — but a push that is later popped is equivalent in effect to... it just occupies the index and adds 1 to c temporarily, allowing a later pop. Hmm, pushing then popping is same as doing nothing except it delays. Actually a "push-to-be-popped" is only useful if it lets you pop something else that would otherwise not be poppable. Since c ≥ 1 needed for a pop, pushing adds to c. But pushing an element and popping it doesn't change c net. So pushing extra elements only matters to increase c at a certain time — but that requires the pushed element to be popped later, which decreases c later anyway.

Hmm, so essentially: a pop at index j requires c ≥ 1 at that time where c counts pushes so far minus pops so far. Extra pushes that are later popped are useless (they contribute net 0). So WLOG, all indices not in K are pops, and we need c ≥ 1 before each pop.

Wait, but that's not quite right: c = (#pushes so far) - (#pops so far). If all non-K indices are pops, then c = |{i ≤ j, i ∈ K}| - |{i < j, i ∉ K}|. Validity: for every pop index j: (number of K elements before j) ≥ (number of non-K elements before j... plus 1)? Let's be careful: pop at j requires c ≥ 1 at that moment, i.e., #K in [1, j-1] ≥ #non-K in [1, j-1] + 1. Hmm, and since non-K in [1,j-1] = (j-1) - #K in [1,j-1], we need #K in [1,j-1] ≥ (j-1) - #K[1,j-1] + 1, i.e., 2·#K[1,j-1] ≥ j. So condition: for each pop index j: #K elements among indices < j ≥ #non-K elements among indices < j, i.e., #K[1..j-1] ≥ j - #K[1..j-1].

Hmm wait, but is "all non-K are pops" WLOG valid? Consider: a push that is popped later — removing it (making it a pop instead) would require validity still hold. If we convert a "push-then-popped" index i into a pop index, then at index i we need c ≥ 1 at that time: c = #pushes so far - #pops so far. Before: at index i we push (c increases). Since it's pushed and later popped, hmm, c before index i might have been 0. E.g., N=2, A = [-1, -2]: we must push at i=1 (c=0 → push). Then i=2: pop (c=1→0). Final sum -1. K = {1}. Here index 2 is a pop. Fine.

Consider N=3, A = [5, -1, -2]. Options: K = {1}: pushes 5, pops at 2 and 3: valid (c=1 after push, pop →0, pop needs c≥1 → invalid). So K={1} infeasible with all pops. Alternative: push 5, push -1, pop → sum 5? That's K={1} but with index 2 being a push that's popped. So here the "push-then-pop" IS useful: sequence: push 5 (c=1), push -1 (c=2), pop (c=1), ... wait we only have 3 indices. push 5, pop, ... hmm. Let's enumerate: ops for i=1,2,3. Best sum: 5. Sequences achieving 5: (push, push, pop) → stack (5) sum 5. (push, pop, push) → stack (-1) sum -1. So best is (push, push, pop) = 5, where index 2 is a "sacrificial push". So indeed, extra pushes that get popped can be useful! Because we need to consume indices.

Hmm right. So my characterization was wrong. Let me redo.

So the general model: each index is push or pop, validity = prefix condition #pops ≤ #pushes for every prefix. Sum = sum of A_i over surviving pushes.

Now which sets survive? Let's think about it as: we want to maximize.

Let's think greedily with a stack, processing left to right, and think of the invariant: The optimal solution has a structure where at each point, the stack contains elements that we've decided to keep... but we may also have to keep "junk" negative elements.

Let me think of the DP differently. Reverse the problem: process from the last index backwards? Hmm.

Alternative: think of the known solution for this problem. Let me recall: I think this is AtCoder ABC 209 "D"? no. Let me think — maybe it's "AtCoder Grand Contest"? Hmm, the problem might be from AtCoder Beginner Contest 205 or... Actually I recall a problem "Max is OK"? No.

Let me just derive an algorithm.

Observation: Negative elements that stay in the final stack are bad; but they may be forced. Positive elements staying are good.

Let's think about the structure of an optimal solution. Claim: In an optimal solution, consider the final stack. Let me think about greedy from the perspective: process left to right maintaining a stack, and maintain the invariant that the stack is "optimal" in the sense that we could still complete optimally.

Let's think about what happens at each element:

Case A_i ≥ 0: Should we always push it? Consider the alternative of popping. If we pop instead, the stack loses its top element t (sum decreases by t) and we keep A_i out. Since A_i ≥ 0 and t ≥ 0 possibly... Hmm. Let's think: pushing a non-negative element is never harmful? Suppose we have an optimal solution where index i (with A_i ≥ 0) is a pop. Then modify: hmm, the pops in the solution need pushes to pop.

Let's think about a cleaner combinatorial characterization: Given a valid op sequence, the surviving pushes are those elements which are never popped. Equivalently, define the "unmatched" pushes.

Alternative approach: think of the problem as maximizing over a "selection". Let's think about what's achievable: Let's denote the final stack elements as indices i_1 < i_2 < ... < i_k (surviving). Condition for feasibility: We need to assign the other indices as push/pop such that validity holds. Note: any index j < i_1 can be a pop only if there's an unmatched push before it. Index j < i_1: if j is a pop, we need a push before j that's unmatched at that time; but any push before i_1 that's pushed must be popped before i_1 (since survivors are all > i_1... wait no, survivors could be interleaved? No, survivors are i_1 < ... < i_k, and i_1 is the smallest survivor, so all indices < i_1 are non-survivors). So indices before i_1 must pair up: pushes and pops among them, needing #pops ≤ #pushes in each prefix, and total pops ≤ total pushes among indices < i_1. Also the pops after i_1 pop survivors' predecessors... hmm, complicated. Let's define:

Let me think of the sequence as blocks. Let's think about feasibility condition for a chosen survivor set K = {i_1 < ... < i_k}:

Between consecutive survivors and around them, we have "gaps" of non-survivor indices. For a gap of non-survivor indices between survivor i_t and i_{t+1}: these indices are pushes (that get popped later, or... they can't survive) and pops. Within the gap, we can also have pops that pop earlier elements (before i_t). Hmm, but the pops of elements before i_t: at the time we pop, c = #unmatched pushes. Since i_t is unmatched (survives) and pushed at i_t, c ≥ 1 always after i_t. So any pop after i_t is fine as long as... yes, c ≥ 1 after pushing i_t since i_t itself is unmatched. So after the first survivor i_1 is pushed, all subsequent non-survivor indices can be pops (they'd pop... well, pops pop the most recent unmatched, which could be i_t or a sacrificial push — either way valid, and the popped ones are non-survivors, fine).

Wait, but careful: if a pop pops i_t, then i_t is not a survivor. So we need to make sure the survivors survive. Hmm, so it's about the matching. Let me reconsider: The final stack contains exactly the unmatched pushes. If we designate K as the survivors, we need the matching to leave exactly K unmatched. Given a push/pop assignment with prefix validity, the unmatched set is determined. So we need to design assignments such that the unmatched set = K.

LIFO matching: unmatched = elements that are pushed and never popped. The pops pop in LIFO order. So the unmatched set: an element i is popped iff there are later pops. Specifically, the pops pop the most recent unmatched ones. So the last elements of the stack survive; the survivors are the "bottom" part of the final stack.

So: the survivors are exactly a "suffix" (bottom part) of the stack.

Hmm OK, so let's think of a cleaner DP or greedy.

Let me think about the greedy differently: Let's process from right to left? Or let's think about the answer structure:

Claim: The optimal solution: consider processing left to right, maintain a stack. Hmm, let's think about known editorial approach: I'm now fairly sure this problem is AtCoder ABC "Sum of Lengths"? Hmm.

Let me search memory harder: "There is also a sequence S, which is initially empty. For each i = 1..N, you perform exactly one of: Append A_i, or Delete the last element. Print max sum." This is AtCoder ABC 209? Hmm, or maybe it's from "AtCoder Beginner Contest 219"? I think I recall a problem "Stacks"? Hmm.

Let me just derive.

Let's define f(i) = maximum final sum considering indices 1..i where we're free to leave the stack as-is at the end (no requirement). Hmm, but the state is the whole stack, not just sum.

Greedy idea with stack and "regret": Process elements; maintain stack. For element x:
- If x ≥ 0: push x.
- If x < 0: we might push x, hoping to pop it later, or pop something.

Hmm, let's think about the total: the final sum = sum of survivors. Let me think of it as: we "select" survivors, and each survivor i must have enough "support" — each pop index consumes... Let's count: total ops N. Let k = #survivors, p = #pops, and q = #sacrificial pushes (pushed then popped). k + p + q = N, p = q + k'? No: number of pops = number of popped pushes = q. So p = q. Then k + q + q = N → k = N - 2q. So the number of survivors ≡ N mod 2 and survivors = N - 2q where q = number of sacrificial pushes.

Also ordering constraint: for each sacrificial push at index i, its matching pop is after it. And survivors: the pops pop LIFO. Let's figure out the exact feasibility condition for a set K of survivors with |K| = k, and q = (N-k)/2 sacrificial pushes.

Structure: Since survivors are bottom of the stack, and pops happen after... Let's think about where the sacrificial pushes are: they're interleaved among the non-survivor indices.

Let's think about the constraint: consider index j that is a pop. At that time, c = #unmatched pushes ≥ 1. Unmatched pushes at that time include survivors already pushed and sacrificial pushes not yet popped.

Simplest sufficient structure: Let i_1 = min survivor. All indices before i_1 must be sacrificial pushes and pops paired (valid bracket sequence within, with #pops ≤ #pushes in prefixes). Then after i_1, all remaining non-survivor indices can be pops (popping the most recent unmatched, which will be... hmm, careful: after i_1, when we pop, the most recent unmatched is either a sacrificial push or a survivor if no sacrificial push is on top. We must ensure survivors i_1..i_k are never popped. If after i_1 all non-survivors are pops, then a pop after i_1 pops the most recent unmatched = either a sacrificial push (fine) or a survivor (bad!). So we need, at each pop after i_1, there's a sacrificial push above it that's still unmatched.

Hmm. Let's simplify: The pops after i_1 pop the topmost unmatched. If a survivor i_t is on top of stack, we can't pop. So we need each pop after i_1 to have a sacrificial push above it currently unmatched.

Alternatively: maybe simpler: think about the condition as a "matching" problem: each sacrificial push i must be matched to a pop j > i, and the matching must be non-crossing (stack matching), and additionally no survivor lies "inside" a sacrificial pair (i.e., between i and j) — because that would mean when j pops, it pops the survivor instead (LIFO). Actually in stack matching, matched pairs are non-crossing and nested properly: if (i,j) is a matched pair, then all pushes strictly between i and j that are unmatched at j... no. In a valid stack matching, pair (i,j) means everything pushed between i and j is popped before j. So no survivor strictly between i and j.

So feasibility: given survivor set K = {i_1 < ... < i_k}, and q sacrificial pushes matched to q pops. The conditions:
1. All indices before i_1: they form a balanced bracket sequence of sacrificial pushes and pops? Or some could be pops that pop... nothing before i_1 (no unmatched push exists before i_1 other than sacrificial pushes). So yes, indices < i_1 must be paired among themselves: valid bracket sequence (with #pops ≤ #pushes in prefixes and total balanced).
2. Each sacrificial push i is matched to a pop j > i, with no survivor in (i, j).
3. Pops must not pop survivors: automatically satisfied by the pairing rule (the pop j matches sacrificial push i).
4. Total pops = q, all accounted for.

So: the indices are partitioned into: survivors K, sacrificial pushes with their matched pops. Between consecutive survivors i_t and i_{t+1}, we have a set of indices; each sacrificial push in that range must be matched to a pop in the same range? Not exactly — a sacrificial push in range (i_t, i_{t+1}) must have no survivor between it and its pop, and survivors are only i_t and i_{t+1} in that vicinity, so the pop must be < i_{t+1}. Yes. Similarly, for indices before i_1: paired among themselves. And after i_k: pops there must pop survivors! Wait: after the last survivor i_k, a pop pops the most recent unmatched, which is i_k or a sacrificial push. If there's no sacrificial push above i_k unmatched, the pop pops i_k, making it not a survivor. Hmm. So after i_k, pops must be matched to sacrificial pushes that occur after i_k. So sacrificial pushes after i_k are matched to later pops after i_k.

So the condition: the non-survivor indices form pairs (push, pop) where each pair (i, j) contains no survivor, i.e., pairs are contained within "blocks" of non-survivors: blocks = [1, i_1-1], (i_1, i_2), ..., (i_{k-1}, i_k), (i_k, N]. Each block must have an equal number of pushes and pops among its indices, AND the bracket sequence within must be valid... wait, no: within a block, we just need a perfect matching where each push is matched to a later pop within the block, and each pop matched to an earlier push within the block. That's a valid bracket sequence condition: we can assign each index in the block freely as push or pop, requiring the counts to be equal and... hmm, but we get to choose which indices are pushes and which are pops within the block! So the only requirement for a block of size m is that m is even (half pushes, half pops)? Let's check: block of size 2: indices j < j+1: index j = push, j+1 = pop: valid. Yes. Block of size 4: push,push,pop,pop: valid. So any block with even size works. Blocks with odd size are infeasible.

Wait, but is that all? Let's double check with the block before i_1: block [1, i_1 - 1], size m must be even. Yes with pairs (1,2),(3,4),...: push,pop,push,pop... valid.

Hmm wait, but careful about a subtlety: the pops inside a block — do they pop things inside the block only? In the actual process, the stack is global. Let's verify: Suppose K = {3} with block [1,2] before and block [4..N] after. Indices 1,2: push, pop. Index 3: push survivor. Then indices 4..: pairs within the block, e.g., push,pop. Each pop at index j pops the most recent unmatched which is the sacrificial push just before. Good, the survivor is never popped. Valid.

Another subtlety: what if a block has size even but the natural assignment... we get to choose the assignment, so fine.

So the feasibility condition: there exists i_1 ∈ K such that the number of indices before i_1 is even (i.e., i_1 is odd, since indices before i_1 = i_1 - 1 must be even → i_1 odd), and all blocks between consecutive survivors have even size, and the last block (after i_k) has even size.

Block sizes: i_1 - 1 (even → i_1 odd), i_{t+1} - i_t - 1 (even → i_{t+1} - i_t odd, i.e., survivors at positions of alternating parity... consecutive survivors differ by an odd amount, so they alternate in parity), N - i_k (even → i_k and N have the same parity).

So: survivors alternate parity (consecutive survivors differ by odd number → alternate parity: odd, even, odd, ...). First survivor i_1 is odd. Last survivor i_k: N - i_k even → i_k ≡ N (mod 2). And i_k has parity: since it alternates starting from odd at position 1, i_k is odd if k is odd, even if k is even.

So: we need to select indices i_1 < i_2 < ... < i_k such that i_1 odd, alternating parity, i_k ≡ N mod 2. Maximize sum of A over selected.

Let's verify with examples.

Example 1: N=6, A = [3, -1, -4, 5, -9, 2]. Indices 1..6, N=6 even.
Candidates: i_1 ∈ {1,3,5} (odd). Then alternating: from odd → even → odd → ...
Final parity must be even (since N even, i_k ≡ N ≡ 0 mod 2 → i_k even). So k even.
Options: select indices with alternating parity ending even.
Let's enumerate: to maximize sum: we want to pick 5 and 2 and 3 (values 3, 5, 2 = 10) but parity: 3 (index1, odd), 5 (index4, even), then next must be odd: index 5 (A=-9) or... then index 5 is odd, then we need even end... but then we'd continue: after index5 (odd), next survivor must be even: index 6 (A=2). So selection {1,4,5,6}: sum = 3+5-9+2 = 1. Hmm. Alternatively {1,4,6}: parity: 1 odd, 4 even, 6 even — violates alternation (4→6 differ by 2, even). Not allowed. {3,4,6}? 3 odd, 4 even, 6 even - no. {1,4} sum 8: 1 odd, 4 even, and last i_k=4 ≡ N=6 mod 2 → both even. Yes! Valid. Sum 8. Matches sample output 8. 

Let's check: could we do better? Any selection with sum > 8: possible selections: {1,3,...}: 1 and 3 both odd — not allowed consecutively? Wait, alternation means consecutive survivors differ by odd → 1 and 3 differ by 2 (even) → not allowed. Right. So selections must alternate parity. Max: {1,4} = 8, {3,4} = -4+5 = 1, {1,6}: 1 odd, 6 even, k=2, i_k=6 ≡ 6 mod 2 ok. Sum = 3+2 = 5. {1,4,5,6} = 1. {5,6}: 5 odd, 6 even, i_k = 6 ≡ 6 ✓. Sum = -9+2 = -7. {3,6}: -4+2=-2. {1,2,...}: 1 odd, 2 even, then must be odd: 3, then even: 4, then odd: 5, then even: 6 → all: sum = 3-1-4+5-9+2 = -4. Hmm. What about {1,4} = 8 is the best. ✓ matches.

Example 2: N=1, A=[-1]. i_1 odd → index 1. i_k = 1, N = 1, parity same ✓. Sum = -1 ✓.

Example 3: N=20, answer 369. Let's trust.

Let me verify example 3 partially. A = [-14, 74, -48, 38, -51, 43, 5, 37, -39, -29, 80, -44, -55, 59, 17, 89, -37, -68, 38, -16], indices 1..20, N even → last survivor even index.

We want to select an alternating-parity increasing sequence starting at odd index, ending at even index, maximizing sum.

Values by index:
1: -14
2: 74
3: -48
4: 38
5: -51
6: 43
7: 5
8: 37
9: -39
10: -29
11: 80
12: -44
13: -55
14: 59
15: 17
16: 89
17: -37
18: -68
19: 38
20: -16

We want max sum. Greedy: pick positive ones with proper alternation. Let's think DP: define dp[i][parity] = max sum of a valid selection ending at index i with i having that parity... Actually the constraint is just: consecutive selected indices alternate parity (difference odd). Start must be odd index. End must be even index (N even).

Hmm, wait: alternation means each step changes parity. So the sequence of parities is odd, even, odd, even, ... So selected indices: i_1 odd, i_2 even, i_3 odd, ...

DP: Let O[i] = max sum of a valid chain from an odd start up to index i, where i is odd. E[i] = max sum ending at i where i is even (chain started at odd index). Transitions: O[i] = A_i + max(E[j] for j < i, j even, and E[j] defined) — also O[i] = A_i alone (start). E[i] = A_i + max(O[j] for j<i odd).

Also we need the final index to be even. So answer = max over even i of E[i].

Wait, but also, do we need to be careful: can a chain start at an even index? No, i_1 must be odd (block before it must be even size). And also, hmm — could the survivor set be empty (k=0)? Then all indices are in one block of size N, requiring N even. If N is even, k=0 is allowed (sum 0)? Let's check: N=2, A = [-5, -6]: options: push -5, pop → sum 0. Yes! So for even N, sum 0 is achievable (answer ≥ 0). Hmm, wait — but is it? N=2: push, pop → S empty, sum 0. Yes valid. So for even N the answer is ≥ 0. And for odd N, k must be ≥ 1 (N odd → last block N - i_k even requires i_k odd; and i_1 odd... consistent with k odd). Actually for odd N: k odd, and the survivor set is non-empty.

Hmm, so answer = max(0 if N even else -inf, max over even i of E[i]).

Wait but also for even N, could we have chains ending at odd index? i_k must satisfy N - i_k even, so i_k ≡ N mod 2. For N even, i_k even. So chains end at even indices only. And k=0 corresponds to sum 0 (empty selection). So answer = max(0, max_{even i} E[i]) for N even; for N odd: answer = max over even... no: for N odd, i_k ≡ N ≡ 1 mod 2, so i_k odd, and k odd. So answer = max over odd i of O[i].

Hmm, but hold on. Is the alternation requirement exactly "consecutive survivors differ by odd"? Let me re-derive: block between consecutive survivors i_t and i_{t+1} consists of indices i_t+1 ... i_{t+1}-1, size = i_{t+1} - i_t - 1, must be even → i_{t+1} - i_t odd. Yes.

But wait, I should double check the claim that any block of even size can be internally handled. Let me re-examine with a concrete potential issue: block between survivors, say indices 3 and 6 are survivors, block = {4, 5}. Assign 4 = push (sacrificial), 5 = pop. Process: ... push 3, push 4, pop (pops 4), push 6. Valid. ✓.

Block of size 2 before first survivor: indices 1,2: push 1, pop 2, then survivor 3. ✓.

Block after last survivor: indices i_k+1, i_k+2: push, pop. ✓.

But what about the global validity: pops must always have something to pop, and never pop a survivor. Since each block's pushes are matched within the block and LIFO order works out, yes.

But one more check: what if a block is huge, e.g., size 4 at the end: indices 5,6,7,8 after survivor 4: push 5, push 6, pop 7, pop 8. ✓ (LIFO: pop 7 pops 6, pop 8 pops 5). Good.

Great, so the characterization: Choose survivors i_1 < ... < i_k with i_1 odd, alternating parity, and i_k ≡ N (mod 2), including k=0 allowed if N even. Maximize sum.

Hmm wait, but is k=0 with N even consistent? All indices in one block of size N (even) ✓.

Let me double-check with sample 1: N=6 (even), answer 8 = E[4] from chain {1,4}: 1 odd ✓, 4 even ✓ (difference 3 odd ✓), 4 ≡ 6 mod 2 ✓. Sum 8 ✓.

Let me verify sample 3 = 369 with this DP mentally... that's harder but let's try to see if we can get 369.

A: idx:val
1: -14
2: 74
3: -48
4: 38
5: -51
6: 43
7: 5
8: 37
9: -39
10: -29
11: 80
12: -44
13: -55
14: 59
15: 17
16: 89
17: -37
18: -68
19: 38
20: -16

Chains alternate parity, start odd, end even (N=20).

We want max sum. Let's compute DP:
Let bestO[i] = max sum of chain ending at odd index i (chain starts at i itself or earlier odd). Let bestE[i] = max sum ending at even index i.

O[1] = -14.
E[2] = 74 + O[1] = 60. Also could E[2] start at 2? No, chain must start at odd index. So E[2] = 74 + max over odd j<2 of O[j] = 74 + (-14) = 60.
O[3] = -48 + max(E[j], j<3 even) = -48 + 60 = 12; or start: -48. So 12.
E[4] = 38 + max(O[j] for odd j < 4) = 38 + max(-14, 12) = 50.
O[5] = -51 + max(E[j] j<5 even: 60, 50) = -51+60 = 9; or -51. → 9.
E[6] = 43 + max(O[j] odd j<6: -14, 12, 9) = 43 + 12 = 55.
O[7] = 5 + max(E even <7: 60, 50, 55) = 65.
E[8] = 37 + max(O odd <8: -14,12,9,65) = 37+65 = 102.
O[9] = -39 + max(E even <9: 60,50,55,102) = 63.
E[10] = -29 + max(O odd <10: ...,65,63) = -29+65 = 36.
O[11] = 80 + max(E even <11: 60,50,55,102,36) = 80+102 = 182.
E[12] = -44 + max(O odd<12: ...,65,63,182) = -44+182 = 138.
O[13] = -55 + max(E even <13: ..., 138) = -55 + 138 = 83. (max over E even <13 is 138? E[12]=138, E[10]=36, E[8]=102, so yes 138.)
E[14] = 59 + max(O odd <14: O[13]=83, O[11]=182, ...) = 59 + 182 = 241.
O[15] = 17 + max(E even<15: E[14]=241) = 258.
E[16] = 89 + max(O odd <16: O[15]=258) = 347.
O[17] = -37 + max(E even <17: E[16]=347) = 310.
E[18] = -68 + max(O odd<18: O[17]=310) = 242. Hmm, also O[15]=258 → -68+258=190 < 242. So 242.
O[19] = 38 + max(E even<19: E[18]=242) = 280.
E[20] = -16 + max(O odd<20: O[19]=280, ...) = 264.

Max over even E: E[20]=264, E[18]=242, E[16]=347, E[14]=241... So max = 347. But expected answer is 369! Hmm, discrepancy. Let me recheck.

Hmm. So my characterization must be wrong somewhere, or I made an arithmetic error.

Let me recheck the DP. Actually wait — maybe the chain doesn't need to end at an even index? Let me re-derive: the last block is indices i_k+1 .. N, size N - i_k, must be even → i_k ≡ N mod 2 = 0 → even. So ends at even. E[16] = 347: chain: 16 (even) preceded by odd 15, preceded by even 14, ... let's reconstruct: E[16] = 89 + O[15] = 89 + (17 + E[14]) = 89+17+ (59 + O[11]) = 89+17+59+ (80 + E[8]) = 89+17+59+80+ (37 + O[7]) = ... O[7] = 5 + E[6] = 5 + (43 + O[3]) = 5+43+ (−48 + E[2]) = 5+43-48+ (74 + O[1]) = 5+43-48+74-14 = 60. Then E[8] = 37+60 = 97? Wait, I had E[8] = 37 + max(O odd <8) where O[7] = 65? Let me recompute O[7]: O[7] = 5 + max(E[j] for even j < 7) = 5 + max(E[2]=60, E[4]=50, E[6]=55) = 65. And E[6] = 43 + max(O odd < 6) = 43 + max(O[1]=-14, O[3]=12, O[5]=9) = 43+12 = 55. And O[5] = -51 + max(E even <5) = -51 + max(60, 50) = 9. O[3] = -48 + max(E[2]) = -48+60 = 12. OK. So O[7] = 65, E[8] = 37 + max(O[1..7 odd]) = 37 + 65 = 102 ✓. O[11] = 80 + 102 = 182 ✓. E[14] = 59 + 182 = 241 ✓. O[15] = 17 + E[14] = 258 ✓. E[16] = 89 + O[15] = 347 ✓. Chain: 1,3,6,7,8,11,14,15,16 → let's verify: values: -14, -48, 43, 5, 37, 80, 59, 17, 89 = -14-48 = -62; -62+43 = -19; -19+5 = -14; +37 = 23; +80 = 103; +59 = 162; +17 = 179; +89 = 268. Hmm that's not 347. Let me recheck: E[16] = 89 + O[15]; O[15] = 17 + max(E even < 15) = 17 + E[14] = 17+241 = 258; E[14] = 59 + O[11] = 59+182 = 241; O[11] = 80 + E[8] = 182; E[8] = 37 + O[7] = 37+65 = 102; O[7] = 5 + E[6] = 5+55 = 60?? 

I previously wrote O[7] = 65 using max(E[2]=60, E[4]=50, E[6]=55) → max is 60, so O[7] = 5+60 = 65. But then E[6] = 55 and E[2]=60 > 55. Hmm, E[2] = 60 means chain {1,2} sum -14+74 = 60 ✓. Then O[7] = 5 + E[2] = 65 means chain {1,2,7}: parities odd, even, odd: 1→2 differ by 1 (odd ✓), 2→7 differ by 5 (odd ✓). Sum = -14+74+5 = 65 ✓. OK good. I mistakenly used E[6]. Fine, O[7]=65.

So chain: {1,2,7,8,11,14,15,16}: -14+74+5+37+80+59+17+89 = let's compute: -14+74=60; +5=65; +37=102; +80=182; +59=241; +17=258; +89=347 ✓. And last index 16, N=20, N - 16 = 4 (even ✓). Blocks: before 1: size 0 ✓. Between 1 and 2: size 0 ✓. Between 2 and 7: indices 3,4,5,6 → size 4 ✓ even. Between 7 and 8: 0 ✓. 8→11: 9,10 size 2 ✓. 11→14: 12,13 ✓. 14→15: 0 ✓. 15→16: 0 ✓. After 16: 17..20 size 4 ✓. Great, so 347 achievable.

But expected answer is 369 > 347. So my characterization is too restrictive! Let me find what's missing.

Hmm. Let me reconsider. Maybe blocks don't need even size — maybe pops after the last survivor can pop survivors? No wait, that would remove survivors. But maybe we should reconsider: maybe a survivor doesn't need to be a "survivor" in the matching sense... Hmm, let me reconsider the model.

Oh wait. I think I made an error: the pops in the block after the last survivor: I claimed they must pop sacrificial pushes within that block. But actually, could a pop after i_k pop a survivor i_t and then... no, then i_t isn't a survivor.

Hmm, so where's the discrepancy? Let me try to find an op sequence achieving 369 for sample 3. Let's think: 369 = ? Let's look for a subset with sum 369 satisfying some structure.

Values: 
1: -14
2: 74
3: -48
4: 38
5: -51
6: 43
7: 5
8: 37
9: -39
10: -29
11: 80
12: -44
13: -55
14: 59
15: 17
16: 89
17: -37
18: -68
19: 38
20: -16

Sum of all positives: 74+38+43+5+37+80+59+17+89+38 = let's compute: 74+38=112; +43=155; +5=160; +37=197; +80=277; +59=336; +17=353; +89=442; +38=480.

369 is less than 480. Hmm.

Let's think: maybe we can select indices {2,4,6,7,8,11,14,15,16,19}: sum = 74+38+43+5+37+80+59+17+89+38 = 480. Parities: 2 even — not allowed as start. Hmm.

Let me reconsider the problem. Maybe my feasibility analysis is wrong. Let me reconsider.

Hmm, wait. Maybe I'm wrong that "survivors" must be a set with the block structure. Let me reconsider: I assumed all non-survivor indices are either pops or sacrificial pushes, with pairs matched, and pairs can't contain survivors. Let's double check with a simple case: N=3, A = [1, 2, 3]. Best? Options: push all 3 → sum 6. So survivors = all 3 indices: K = {1,2,3}: blocks: before 1: size 0 ✓; between 1 and 2: 0 ✓; between 2,3: 0 ✓; after 3: N - i_k = 0 ✓. Fine.

Now consider N=3, A=[1,2,-3]: push,push,push = 0. Or push, push, pop = 3. So survivors {1,2}: block after = {3} size 1 — odd! But we found it works: push 1, push 2, pop 3 → the pop pops index 2's element (a survivor!). Hmm! So indeed the pop pops a "survivor" — but we designated survivors as {1,2} which is wrong; the actual survivors are {1}. So in my model, survivor set K = {1}: blocks: before 1: 0 ✓; between 1 and ... no more survivors; block after 1: indices 2,3 → size 2 ✓ even. Sum = 1 ✓. OK so consistent — I need to be careful about the definition, but the model seems right: with K={1}, index 2 is a sacrificial push matched with pop 3. ✓.

So where does 369 come from? Let me think about whether the model allows more.

Hmm, maybe I'm wrong that pairs must be within a block. Let's reconsider: pair (i, j) with sacrificial push i and pop j. Must there be no survivor strictly between i and j? In LIFO matching, when j pops, it pops the most recently pushed unmatched element. If a survivor s with i < s < j exists and s is unmatched at time j... s was pushed at s and never popped before j, so at time j, s is unmatched and is above i in the stack. So j pops s, not i. Then s is not a survivor. Contradiction. So yes, pairs can't contain survivors. Correct.

Unless... the survivor set K isn't the set of unmatched pushes but something else. No, survivors = unmatched pushes by definition.

Hmm, so maybe I mis-derived. Let me recompute the DP or find the actual optimum for sample 3 by another method to check whether 347 or 369 is right. The expected output says 369. Let me carefully recompute my DP; maybe I made an error, or maybe the model is wrong.

Actually hold on. Let me reconsider the "first survivor must be odd" condition: block before i_1 has size i_1 - 1, which must be even → i_1 odd ✓.

Let me re-derive the whole thing more carefully, maybe with a different approach: let's just think about the problem as a DP over the actual process and see.

Alternative DP: process indices left to right, state = number of unmatched pushes (stack size)? That's too big.

Hmm, let's think again about the structure. Actually wait. I want to re-examine: within a block, must the pairing be "half pushes half pops"? The block is a maximal run of non-survivor indices. Each non-survivor index is either a pop or a sacrificial push. Pairs are within blocks. So #pushes in block = #pops in block → even size ✓. And validity within block: we can arrange. But hmm — is there additional constraint linking blocks? The pops in a block pop elements within the same block (since pairs are within blocks). So the global process is valid. ✓.

So the model says answer ≤ 347 for sample 3, but expected 369. Contradiction → my model is wrong. Let me re-examine.

Hmm, let me reconsider: maybe the pops don't have to be matched one-to-one with sacrificial pushes in a non-crossing way... they are by LIFO.

Wait, wait. Maybe I've got the direction wrong: maybe survivors are the TOP part of the stack and the popped ones... no. Let's recheck: the final stack contains unmatched pushes; the unmatched ones are at the bottom (since pops remove from the top). Yes survivors are bottom part in order.

Hmm, let me reconsider: is it possible that an index is a push and its element survives but the pairing... no.

Let me test the model on a small case by brute force mentally. Take N=3, A = [5, -100, 6]. Model: possible K: 
- K = {1,3}? Blocks: before 1: 0; between 1 and 3: index 2, size 1 — odd ✗.
- K = {1}: after block {2,3} size 2 ✓ → sum 5.
- K = {3}: before block {1,2} size 2 ✓ → sum 6, and i_1 = 3 odd ✓.
- K = {1,2}: after block {3} size 1 ✗.
- K = {2}: before block {1} odd ✗.
- K = {1,2,3}: after block size 0 ✓ → sum 5-100+6 = -89.
- K = {} : N odd ✗.
Max = 6. Check by hand: options for [5,-100,6]: 
 - push,push,push: -89
 - push,push,pop: 5
 - push,pop,push: 6
 - pop invalid at start.
So max 6 ✓ matches model.

Now let me reconsider sample 3. Let me recompute the DP more carefully, maybe I made an arithmetic mistake. Let me redo with careful bookkeeping.

A[1..20] = [-14, 74, -48, 38, -51, 43, 5, 37, -39, -29, 80, -44, -55, 59, 17, 89, -37, -68, 38, -16]

Odd indices: 1(-14), 3(-48), 5(-51), 7(5), 9(-39), 11(80), 13(-55), 15(17), 17(-37), 19(38)
Even indices: 2(74), 4(38), 6(43), 8(37), 10(-29), 12(-44), 14(59), 16(89), 18(-68), 20(-16)

Chains: odd start, alternate, end even.

Let me define arrays.

O[i] for odd i: max chain sum ending at i (starting anywhere valid at odd index).
E[i] for even i.

O[1] = -14
E[2] = A[2] + O[1] = 74 - 14 = 60
O[3] = A[3] + E[2] = -48 + 60 = 12
E[4] = A[4] + max(O[1], O[3]) = 38 + 12 = 50
O[5] = A[5] + max(E[2], E[4]) = -51 + 60 = 9
E[6] = A[6] + max(O[1],O[3],O[5]) = 43 + 12 = 55
O[7] = A[7] + max(E[2],E[4],E[6]) = 5 + 60 = 65
E[8] = A[8] + max(O[1..7]) = 37 + 65 = 102
O[9] = A[9] + max(E[2..8]) = -39 + 102 = 63
E[10] = A[10] + max(O[1..9]) = -29 + 65 = 36
O[11] = A[11] + max(E[2..10]) = 80 + 102 = 182
E[12] = A[12] + max(O[1..11]) = -44 + 182 = 138
O[13] = A[13] + max(E[2..12]) = -55 + 138 = 83
E[14] = A[14] + max(O[1..13]) = 59 + 182 = 241
O[15] = A[15] + max(E[2..14]) = 17 + 241 = 258
E[16] = A[16] + max(O[1..15]) = 89 + 258 = 347
O[17] = A[17] + max(E[2..16]) = -37 + 347 = 310
E[18] = A[18] + max(O[1..17]) = -68 + 310 = 242
O[19] = A[19] + max(E[2..18]) = 38 + 347 = 385
E[20] = A[20] + max(O[1..19]) = -16 + 385 = 369

Ah, E[20] = -16 + 385 = 369! And O[19] = 38 + 347 = 385. I made an error before (I computed O[19] = 38 + max(E even < 19) = 38 + E[18] = 280 — but max over E[2..18] is E[16] = 347, not E[18]=242!). Yes, I mistakenly took the last one rather than the max. So the answer is 369 ✓✓.

So the model and DP are correct. The DP is simply: max over even i of E[i], with running maxima.

Actually, the DP simplifies: since consecutive selected indices alternate parity, and we take the max prefix, we can note that E[i] = A[i] + max_{odd j < i} O[j], O[j] = A[j] + max_{even i' < j} E[i']. And since we take max over all previous, the prefix maxima are monotone-ish. We can just maintain running best: bestO = max over odd indices seen so far of O, bestE = max over even indices seen so far of E.

Process i from 1 to N:
 if i odd: O = A[i] + (bestE if exists else 0 as start); bestO = max(bestO, O)
   — careful: chain can start at i (sum = A[i]) or extend a previous even. So O[i] = A[i] + max(bestE, 0) where bestE = -inf if none. Using 0 means "start fresh". Since if bestE exists and is negative, starting fresh is better. So O[i] = A[i] + max(bestE, 0).
 if i even: E = A[i] + (bestO if bestO > 0 else 0)? Similarly E[i] = A[i] + max(bestO, 0), but also the chain must have started at an odd index — if bestO exists it started at an odd index, so it's fine. If bestO doesn't exist, then i must start a chain — but chains start at odd indices, so an even index can't start a chain. So for even i: E[i] = A[i] + bestO if bestO exists, else -inf.

Wait, but for even i, could the chain start at i? No — i_1 must be odd. So for i even and bestO doesn't exist (no odd index < i processed), E[i] = -inf. But that only matters for i=2 where bestO = O[1] exists. Fine, since i=2 always has O[1] available (if N ≥ 2).

Similarly for odd i: chain can start at i, so O[i] = A[i] + max(bestE, 0) where bestE is the max over even indices < i of E (or "no previous" → start fresh). Since bestE could be negative, using max(bestE, 0) is right.

Hmm, careful: For odd i, we also might not want to include any prior: starting fresh gives A[i]. And extending gives A[i] + bestE. So O[i] = A[i] + max(bestE, 0) ✓.

For even i: E[i] = A[i] + bestO (must extend, since chain can't start at even). But if bestO is negative, hmm, we still must extend? E[i] must be part of a chain starting at odd index. Yes. So E[i] = A[i] + bestO where bestO = max over odd j<i of O[j]. If no odd j < i, then undefined (i=1 is odd so this only arises for i=2 with O[1] defined). Fine.

Answer: max over even i of E[i], and also 0 if N is even (empty selection, k=0). Also for N odd, answer = max over odd i of O[i] (since final survivor must be odd when N is odd).

Wait, let's double check for N odd: i_k ≡ N ≡ 1 mod 2 → last survivor odd. So answer = max over odd i of O[i]. And k ≥ 1 necessarily (since k=0 requires N even). ✓.

For N even: i_k even or k=0. Answer = max(0, max over even i of E[i]).

Hmm, but wait: is k=0 really allowed for even N? All N indices in one block of even size → pairs (1,2),(3,4),... → push,pop,push,pop,... Valid ✓. Sum 0.

Let me double check sample 1 with DP: N=6 even, A = [3,-1,-4,5,-9,2].
bestE = -inf initially.
i=1 (odd): O = 3 + 0 = 3. bestO = 3.
i=2 (even): E = -1 + 3 = 2. bestE = 2. candidate answer 2.
i=3 (odd): O = -4 + max(2,0) = -2. bestO stays 3.
i=4 (even): E = 5 + 3 = 8. bestE = 8. answer candidate 8.
i=5 (odd): O = -9 + max(8,0) = -1. bestO = 3.
i=6 (even): E = 2 + 3 = 5. bestE = 8.
Answer = max(0, 8) = 8 ✓.

Sample 2: N=1 odd: answer = max over odd i of O[i] = O[1] = -1 ✓.

Sample 3: computed above: max E[even] = 369 ✓ (E[20]=369). Let's just double check E[16]=347 < 369 ✓. Answer 369 ✓.

The DP works. Let me now write the code.

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    NEG = float('-inf')
    bestO = NEG  # best over odd indices of O
    bestE = NEG  # best over even indices of E
    ans = 0 if n % 2 == 0 else NEG
    for idx in range(n):
        i = idx + 1
        x = a[idx]
        if i % 2 == 1:  # odd
            prev = bestE if bestE > 0 else 0
            cur = x + prev
            if cur > bestO:
                bestO = cur
        else:
            if bestO != NEG:
                cur = x + bestO
                if cur > bestE:
                    bestE = cur
                if cur > ans:
                    ans = cur
    print(ans)

main()
```

Careful with bestE > 0 check: if bestE is NEG, NEG > 0 is False → prev = 0 ✓.

Also for even i, bestO might be NEG only when i=2 and... i=1 is odd so bestO is set. Actually for i=2, bestO = O[1] ✓. So bestO is never NEG when i is even and i ≤ n... unless n=1 where there's no even index. Fine.

Hmm, but let me double check the "must extend for even index" logic once more, and also reconsider whether even indices could be chain starts in some valid configuration. The first survivor i_1 must be odd because the block before it must have even size (i_1 - 1 even). Yes. So chains start at odd indices. ✓.

But wait — for odd i, I use prev = max(bestE, 0), meaning we can start fresh at odd i. ✓. And the answer for odd N is max over odd i of O[i] — I need to track that too. Let me restructure: track bestO and bestE, and at the end: if N odd → answer = bestO; if N even → answer = max(0, bestE).

Let me verify sample 2 (N=1): bestO = -1 → answer -1 ✓.

Let me re-verify sample 3 with this final formulation: bestE final = 369 (N even) → answer max(0, 369) = 369 ✓.

Let me also sanity check a tricky small case by brute force reasoning: N=2, A = [-5, -6]: bestO = -5 (i=1); i=2 even: E = -6 + (-5) = -11. bestE = -11. Answer = max(0, -11) = 0 ✓ (push then pop → 0).

N=2, A=[5, 6]: O[1] = 5; E[2] = 6+5 = 11; answer max(0,11) = 11 ✓ (push both).

N=3, A=[1,2,3]: O[1]=1; E[2] = 2+1 = 3; O[3] = 3 + max(3,0) = 6; N odd → answer = bestO = 6 ✓.

N=3, A=[-1,-2,-3]: O[1] = -1; E[2] = -2 + -1 = -3; O[3] = -3 + max(-3,0)= -3; answer = -3. Let's brute force: [-1,-2,-3]: sequences: push,push,push = -6; push,push,pop = -1; push,pop,push = -3. Max = -1. Hmm! My DP gives -3 but the true answer is -1!

Let's check: K = {1} (survivor index 1): blocks: before 1: size 0 ✓; after 1: indices 2,3 size 2 ✓ even. Sum = -1. So K={1} is feasible with sum -1. But my DP: O[1] = -1, and answer for odd N = max over odd i of O[i] = max(O[1], O[3]) = max(-1, -3) = -1. Oh, I made an arithmetic error: O[3] = -3, so max is -1 ✓. Good, answer -1 ✓. I mis-stated. Fine.

Another check: N=3, A = [10, -100, -100]: O[1] = 10; E[2] = -100+10 = -90; O[3] = -100 + max(-90, 0) = -100. Answer = max(10, -100) = 10 ✓ (push 10, push -100, pop).

Another: N=4, A=[10,-1,-1,-1]: O[1]=10; E[2] = -1+10 = 9; O[3] = -1+9 = 8; E[4] = -1 + max(10, 8) = 9; answer = max(0, 9) = 9. Brute: push 10, then three ops: options... push10, push-1, pop, pop → 10! Wait: push (10), push (-1) [c=2], pop [c=1], pop [c=0] → stack {10}, sum 10. That's better than 9! Let's check: survivors K = {1}: blocks: before 1 size 0 ✓, after 1: indices 2,3,4 size 3 — odd ✗. Hmm! But the sequence push,push,pop,pop has unmatched = {1}, and the pairs: (2,3) and... index 4 pops element 1! Wait: stack after push10, push-1: [10, -1]. Pop → pops -1 → [10]. Pop → pops 10 → []. So unmatched = {} — empty! Sum 0. Oops. Right, the final stack is empty. So sum 0, not 10. Let me redo: my model: K = survivors = unmatched = {} → block of size 4 ✓ even → sum 0. So the true options: 

For [10,-1,-1,-1]: let's brute force all valid sequences:
Ops: op1 must be push (stack empty). Then:
- push,push,push,push: sum 7.
- push,push,push,pop: stack [10,-1] sum 9.
- push,push,pop,push: stack [10] sum 10.
- push,push,pop,pop: stack [] sum 0.
- push,pop,push,push: [-1,-1] sum -2.
- push,pop,push,pop: [-1] sum -1.
- push,pop,pop,...: invalid.
Max = 10. But my DP gives 9?! Let me recheck.

Sequence push,push,pop,push: survivors = {1} (index 4 pushed, unmatched too!). Wait: push 10 (index1), push -1 (index 2), pop (index3) pops -1, push -1 (index4). Final stack: [10, -1] where the last -1 is A[4] = -1. Sum = 10 + (-1) = 9. Hmm, A = [10,-1,-1,-1] so A[4] = -1. Sum = 9 ✓. OK so 9 is right. I confused myself. And push,push,push,pop: stack [10, -1] (indices 1 and 3): sum 9. So max 9? Let's check "push,push,pop,push" = 10 + A[4] = 9 ✓. Any way to get just 10? That would require final stack = [10] only, using 3 more ops on indices 2,3,4: push,pop,pop — but that requires 2 pops with only 1 push → invalid. Or push,pop then... only 3 indices: possible sequences with final stack [10]: indices 2,3,4 must be: push,pop,pop (invalid: after pop of index2's element, stack is [10], popping again removes 10). So 9 is the max. And DP gives 9 ✓. 

Now let me double check the DP handles the case where the chain "extends" but it might be better to think again... The DP seems right.

Hmm, but one more consideration: for even index i, E[i] = A[i] + bestO — must extend. But what if bestO is negative and it's better to... there's no alternative; an even index can only be in a chain that started at an odd index. ✓.

But hold on: what about the empty chain for even N — I handle with ans initialized to 0 for even N. But for even N, is it also possible that the best is achieved with a chain? Yes, we take max.

Hmm, wait. One more: for odd N, is k=0 possible? No. And the answer must be max over odd i of O[i] ✓.

Let me also verify the model handles a case where the chain uses a "start fresh" at odd i after a negative bestE. E.g., N=3, A = [5, -1, 100]: O[1] = 5; E[2] = -1+5 = 4; O[3] = 100 + max(4, 0) = 104. Answer (N odd) = max(O[1], O[3]) = 104. Check: push 5, push -1... hmm, to have survivor {3} only: block before = indices 1,2 (size 2 ✓): push1, pop2, push3 → sum 100. Plus... chain {1,2,3}: blocks all size 0 → sum 5 - 1 + 100 = 104 ✓. Best: push, push, push = 104 ✓.

Another test: N=4, A = [-5, 10, -5, 10]: O[1] = -5; E[2] = 10 + (-5) = 5; O[3] = -5 + 5 = 0; E[4] = 10 + max(-5, 0) = 10. Answer = max(0, 10) = 10. Check: K = {4}? Then block before = {1,2,3} size 3 odd ✗. K = {2}: block before {1} size 1 ✗. Hmm, so which K gives 10? The chain for E[4] = A[4] + bestO where bestO = max(O[1]=-5, O[3]=0) = 0 → chain {3,4}: K={3,4}: blocks: before 3: {1,2} size 2 ✓; between 3,4: 0 ✓; after 4: 0 ✓. Sum = -5 + 10 = 5. Hmm, that's 5, not 10. But bestO should be 0 = O[3] = A[3] + max(E[2], 0) = -5 + 5 = 0 (chain {2,3}), so O[3] chain = {2,3} = 10 - 5 = 5?? Wait: O[3] = A[3] + max(bestE, 0) where bestE = E[2] = 5 → O[3] = -5 + 5 = 0. Chain {1,2,3} = -5 + 10 - 5 = 0 ✓. Then E[4] = 10 + max(bestO, 0)? No — for even index, must extend: E[4] = A[4] + bestO = 10 + max(O[1]=-5, O[3]=0) = 10 + 0 = 10, chain {1,2,3,4} = -5+10-5+10 = 10 ✓. 

I need to make sure in code: for even i, cur = x + bestO (bestO is max over odd, which is never NEG when i ≥ 2). ✓. But careful: should it be max(bestO, 0)? No! Because an even index cannot start a chain. Right.

Hmm, but wait. Hmm, what if bestO < 0 but we could still... no, we must extend.

Let me now also double check the model against a brute-force on a small random example mentally... Actually, let me trust the sample verification (all three samples matched) plus the derivation.

Actually, let me do one more sanity check with a tricky case: N=2, A = [-100, 100]. O[1] = -100; E[2] = 100 - 100 = 0; answer = max(0, 0) = 0. Brute: push -100, push 100 → 0; push -100, pop → 0. ✓.

N=4, A = [100, -100, -100, 100]: O[1] = 100; E[2] = -100+100 = 0; O[3] = -100 + 0 = -100; E[4] = 100 + max(100, -100) = 200. Answer 200. Check: chain {1,4}? Not allowed (1 and 4 differ by 3, odd — wait, alternation: 1 odd, 4 even, difference 3 odd ✓ — that IS allowed!). Hmm, chain {1,4}: block between 1 and 4 = indices 2,3 (size 2 ✓), block after 4: size 0 ✓. Sum = 100+100 = 200 ✓. Sequence: push100 (1), push-100 (2), pop (3), push100 (4) → [100, 100] sum 200 ✓. 

Now the DP for even i uses bestO = max over all previous odd indices ✓ = 100 ✓.

Code it up. Also note that using floats NEG with ints is fine, but better to use a large negative int.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    NEG = -(1 << 62)
    bestO = NEG
    bestE = NEG
    ans = 0 if n % 2 == 0 else NEG
    for idx in range(n):
        x = int(a[idx])
        i = idx + 1
        if i & 1:
            prev = bestE if bestE > 0 else 0
            cur = x + prev
            if cur > bestO:
                bestO = cur
            if i == n:  # last index odd → answer is bestO
                ans = bestO
        else:
            cur = x + bestO
            if cur > bestE:
                bestE = cur
            if cur > ans:
                ans = cur
    print(ans)

main()
```

Hmm, careful with the ans update for odd i: only when i == n. Actually simpler: after the loop, if n odd: print(bestO) else print(max(0, bestE)). Since bestE is NEG only if no even index (n=1), which won't happen when n is even.

Let me write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    bestO = None
    bestE = None
    for idx in range(n):
        x = int(a[idx])
        i = idx + 1
        if i & 1:
            prev = bestE if (bestE is not None and bestE > 0) else 0
            cur = x + prev
            if bestO is None or cur > bestO:
                bestO = cur
        else:
            cur = x + bestO
            if bestE is None or cur > bestE:
                bestE = cur
    if n % 2 == 1:
        print(bestO)
    else:
        print(max(0, bestE))

main()
```

For even n, bestE is set (n ≥ 2 there's index 2, and bestO is set from index 1) ✓. For n odd ≥ 1, bestO set ✓.

Wait, one concern for n even: is 0 always a valid answer (empty stack)? Yes as shown. But is max(0, bestE) correct — could bestE be greater? Yes handled.

Hmm, but also should we consider: for even n, could a chain ending at an odd index be better? The final survivor must have parity ≡ N mod 2 = even. So no.

Let me also double check the derivation of "block before first survivor must be even" in an edge case: N=1, survivor {1}: block before size 0 ✓; block after size 0 ✓. Sum = A[1] ✓ (must push).

I'm fairly confident. Let me also write a quick mental brute-force test on a slightly tricky case: N=5, A = [1, 2, 3, 4, 5]. Odd n → answer = max over odd i of O[i]. O[1]=1; O[3] = 3 + max(E[2], 0); E[2] = 2 + 1 = 3 → O[3] = 6; O[5] = 5 + max(E[4], 0); E[4] = 4 + max(O[1], O[3]) = 4+6 = 10 → O[5] = 15. Answer 15 = push all ✓.

Another: N=5, A = [1, -10, -10, -10, 100]. O[1] = 1; E[2] = -10+1 = -9; O[3] = -10 + max(-9,0) = -10; E[4] = -10 + max(1, -10) = -9; O[5] = 100 + max(-9, 0) = 100. Answer = max(1, -10, 100) = 100. Check: K = {5}: blocks before: {1,2,3,4} size 4 ✓ → push1,pop2,push3,pop4,push5 → 100 ✓. Better: chain {1,2,...}? {1,5}: difference 4 even ✗ not allowed. Chain {1,4,5}: 1 odd, 4 even ✓, 4→5 ✓ odd diff; last survivor 5, N=5 ✓. Blocks: before 1: 0; between 1 and 4: {2,3} ✓ even; between 4 and 5: 0; after 5: 0. Sum = 1 - 10 + 100 = 91 < 100 ✓. DP: O[5] = 100 + max(bestE, 0) where bestE = max(E[2]=-9, E[4]=-9) = -9 → max(-9,0) = 0 → 100 ✓ (starting fresh is better). ✓.

Great. The code is correct.

One more thought about performance: N up to 2e5, trivial.

Let me finalize.
</thinking>

## Analysis

Every index is either a **push** (that later survives, is "sacrificed"/popped, or... ) — let's characterize which sets of indices can survive.

The final stack contains exactly the *unmatched* pushes (LIFO matching). Matched pairs (sacrificial push `i`, its pop `j`) can never contain a survivor in between (otherwise the pop would remove that survivor).

So the non‑survivor indices split into **blocks** (before the first survivor, between consecutive survivors, after the last), and each block must be internally pairable ⇒ **each block has even size**.

Hence for survivors $i_1<i_2<\dots<i_k$:
- $i_1-1$ even → $i_1$ is **odd**
- $i_{t+1}-i_t-1$ even → consecutive survivors have **different parity**
- $N-i_k$ even → $i_k \equiv N \pmod 2$
- $k=0$ is allowed exactly when $N$ is even (answer ≥ 0 then)

So we need the maximum sum of an increasing sequence of indices starting at an odd index, alternating parity, ending with parity $= N \bmod 2$.

DP: let `O[i]` (odd i) and `E[i]` (even i) be the best chain ending there.
- odd `i`: `O[i] = A[i] + max(bestE, 0)` (a chain may start here)
- even `i`: `E[i] = A[i] + bestO` (a chain **cannot** start at an even index)

Answer: `max(0, bestE)` if N is even, else `bestO`.

Verification: sample 1 → 8 ✓, sample 2 → −1 ✓, sample 3 → 369 (chain 1,2,7,8,11,14,15,16,19,20) ✓.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1 + n]

    bestO = None  # best chain sum ending at an odd index
    bestE = None  # best chain sum ending at an even index

    for idx in range(n):
        x = int(a[idx])
        i = idx + 1
        if i & 1:
            # odd index: may start a fresh chain or extend a best even chain
            prev = bestE if (bestE is not None and bestE > 0) else 0
            cur = x + prev
            if bestO is None or cur > bestO:
                bestO = cur
        else:
            # even index: must extend a chain that started at an odd index
            cur = x + bestO
            if bestE is None or cur > bestE:
                bestE = cur

    if n % 2 == 1:
        print(bestO)
    else:
        print(max(0, bestE))

main()
```