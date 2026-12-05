<thinking>
Greedy: maintain stack, keep running sum. For each element, if stack non-empty and current sum + A_i < sum (i.e., A_i < 0)... wait, standard approach: we process, and greedily we maintain the stack. Actually the standard solution: iterate, maintain a stack and total sum. When A_i is negative and S non-empty... hmm, careful.

Let me think. The classic solution: we go greedily, and we want to maximize sum. The trick: use a stack, maintain the sum. For each i, if the top of stack... Actually known solution for this AtCoder problem (ABC ... "Sum of length N"?). Let me think properly.

Think of it as: we choose a set of operations. The result: the final S. Actually let's think in reverse: the final content of S is determined by which appends remain.

Alternative known approach: process greedily maintaining stack: at each step, if S is empty, push. If A_i >= 0, push. If A_i < 0: we can either push it (and possibly delete later) or delete the last element. Hmm, but deleting the last element removes a previously pushed element which might be positive.

Actually a key insight: If A_i < 0, appending it and then deleting it later is equivalent to deleting the last element of S. So if we append a negative and then later delete it, that's same as... Actually appending A_i<0 then deleting it later: net effect removes A_i. But between them, S had one more element — but since S content only matters at end, and the delete operations remove from top... Hmm, the operations form a nested structure. Let's think: the operations form a well-matched bracket structure. Each append is a "(" and each delete is a ")". Each delete matches a unique append (stack). Final S consists of appends whose matching delete never occurred... actually final S = appends not matched by any delete.

So essentially: choose a matching where some deletes are matched to appends. The final S = appends that aren't "deleted". An append is deleted only if there's a delete after it assigned to it, and the nesting structure... Actually the structure: we can choose any set of pairs (i, j) with i<j forming a non-crossing matching (each index in at most one pair), where matched pairs mean append i then delete j. The remaining appends form S in order. The sum is sum of unmatched appends.

But wait — a matched pair means A_i is appended and later deleted. Since deletion removes the top, the pairs must be non-crossing and nested. Indeed any non-crossing partial matching is achievable.

So we want to choose a maximum... we want to maximize sum of unmatched elements subject to: exists non-crossing partial matching pairing deleted elements, where each deleted element i has a partner j > i, and non-crossing condition.

Non-crossing matching of a subset: think of it as balanced parentheses. Hmm, condition: Let D = set of deleted indices (with |D| matched to a set of "deleted" appends). Hmm, actually each delete operation can be assigned to any earlier append that's still on top... Let's reconsider: the sequence of operations: append or pop. Pops must be matched to appends still present. Standard: think of "depth". Let's think of it as: we need a set P of appends to be popped, and the assignment must satisfy non-crossing: if append i is popped by delete j, then... Let's think of the necessary and sufficient condition.

Claim: A subset M of appends is popped-able (each by a distinct later delete, with the whole being feasible) iff for the matched pairs it's non-crossing, which is automatically satisfiable if we match greedily? Hmm.

Actually let's think simpler: feasibility condition on which appends get popped. Given a set of positions to pop, we can assign greedily: process left to right, maintain stack of unpopped appends; a pop operation... but we also choose positions of pops (which index in 1..N hosts each pop). Actually the pops can be placed anywhere after the append. Hmm, but the constraint is a pop must be at a time when S is non-empty, which is automatic if we place them properly.

Let's think: choose set of appends to keep K, and rest popped. Condition: The popped ones must be matchable. Think of the sequence of keeps and pops in original order. Hmm, this is like: we need a non-crossing matching between popped appends and delete slots placed after them, and delete slots can be placed anywhere in the timeline (but each delete is one operation at a specific i, and each i is either an append or a delete).

Hmm, so each index is either an append or a delete. So the number of deletes = number of indices minus number of appends. And the final sum = sum of kept appends. We need N operations total.

Let me think of the standard solution: I recall this problem — AtCoder ABC 253? Or "ABC 288 ...". Hmm. Let me just think about the greedy.

Standard approach: maintain a stack and sum. Process each A_i:
- If we can, we treat it as: maintain the current sum. For negative A_i: if S is non-empty, we consider popping? But popping might remove a positive element that's needed.

Hmm, alternative known solution: The answer = we greedily decide with a stack: push all, and if current element is negative and stack non-empty... hmm no.

Let me think about it differently. Let's think about the structure. Note that appending a negative and later deleting it is neutral (no change to final sum) compared to doing nothing... but it uses up an operation slot which could instead be a delete of some positive element. So effectively: negative elements that we don't want are always deletable "for free" — no wait. Let's count: N operations, each is append or delete. If S is empty we must append.

Key observation: If A_i < 0 and S is non-empty, appending A_i then deleting it later gives sum unchanged and consumes 2 operations — same total effect as just deleting something else... but consumes an extra op. Hmm, actually the number of ops is fixed at N. Let me think about total structure differently.

Let's define: the final S. Think of the process as a stack. The final stack content: let's think of it as a sequence of positions. Let's characterize which sets are achievable.

Alternative: think backwards. Hmm.

Let me think about the greedy solution that I'm fairly confident about: This is AtCoder ABC 259? Let me search memory: "You are given an integer sequence of length N... Print the maximum possible value of the sum of the elements of S after all operations." I believe it's ABC 260? Hmm. Actually I recall a problem where the solution is: maintain a stack; for each element, if the stack is non-empty and A_i <= top... no.

Let me reason from scratch with the matching formulation.

Let's index operations 1..N. Each op is A (append) or D (delete). The stack behavior: this is a well-formed structure where deletes match appends. The final content = appends not matched.

Now, we choose which positions are A and which are D, then the matching is forced (stack-based). The final sum = sum over unmatched appends.

Given the forced stack matching: An append at position i is unmatched iff the number of deletes... Let's define prefix: after processing positions 1..k, the stack size = (#A in 1..k) - (#D in 1..k), and this must be >= 0 at all times. An append at position i is popped at the first time after i where the stack returns to (stack size just before i) - 1... The matching is non-crossing and determined by stack.

Unmatched appends: those that survive to the end. The stack content at the end.

So essentially: we want to choose a sequence of +/-1 steps (append = +1, delete = -1) that stays non-negative, ends at height h >= 0, with N steps, and the final stack content determined by which appends survive. Hmm, but which appends survive depends on the choice.

Let's think: given a step sequence (+1 for append, -1 for delete) that's valid, the surviving elements: process from the end? Let's think: an append at position i survives iff ... Let's think recursively: the last op must be... Consider the stack matching. An append i is matched (popped) by the delete at position j where j is minimal such that ... 

Hmm, here's a cleaner way: The stack at any point contains a subset of appends. When a delete happens, the most recent unmatched append is popped. So an append i is popped by the first delete after i "at a time when i is on top".

Let's think about it as: process from the end backwards. Hmm.

Alternative approach — think of the problem as: we want to select a subsequence to keep, in increasing order of positions, keeping indices k_1 < k_2 < ... < k_m, and we need feasibility. Let's find the feasibility condition.

We have N positions. Positions not in K are "removed". Each removed position is either used as an append-then-delete (i.e., an append that gets popped) or as a delete.

Given we keep set K = {k_1 < ... < k_m}, we need to build a valid operation sequence where the appends at positions in K survive, and other positions are used for pops. The total number of operations is N, of which m are surviving appends; N - m positions are used as either "popped appends" (which contribute both an append and a delete = 2 positions) or plain deletes (1 position).

Hmm, so it's a bit complex. Let's think about the condition for a keep-set K to be feasible.

Think of the "height" of each kept element. Since all N ops are used, and the deletions must be assigned.

Let me think about it via a simpler equivalent: Consider the process. At any point, S has some elements. Claim: we can achieve keeping K iff for each j, ... hmm.

Let's think about small example: N=2, A = [5, -1]. Options:
- append 5, append -1 → sum 4.
- append 5, delete → sum 5. Best = 5.
So keeping {0} feasible.

N=2, A=[-1, 5]: 
- append -1, append 5 → 4
- append -1, delete → sum 0.
Best 4.

N=3, A = [5, -1, -2]:
- append 5, append -1, delete → 5. 
- append 5, append -1, append -2 → 2
- append 5, delete, append -1 → -1 (invalid? after delete S empty, then append -1) sum -1.
Best 5.

Sample 1: N=6, [3,-1,-4,5,-9,2] answer 8 = 3+5, keeping indices 0 and 3.

Let's think about feasibility condition more concretely. Intuition: The kept elements are at positions k_1 < ... < k_m. Between them we need to do the deletions. Hmm.

Let me think about the "reverse" view: Think of the sequence as a bracket sequence where append = open, delete = close, and final height h = m - (#popped). Total ops N: a appends, d deletes, a - d = h, a + d = N, so a = (N+h)/2, d = (N-h)/2.

The unmatched appends are the last h... not exactly, but: think of the stack. The unmatched appends form a set; the matched ones are nested/non-crossing.

Hmm, let's think about it as follows: the final stack from bottom to top corresponds to appends in increasing order. The unmatched appends: an append i is unmatched iff... Let's think about the "suffix" structure. Consider processing positions from N down to 1 with a counter: Actually here's a thought. In the bracket sequence, matched pairs = non-crossing matching. The unmatched opens: those that never get closed.

Given the sequence of +1/-1 steps (with validity), which appends survive: A surviving append is one at "height" >= h at the end? Hmm, let's think. The stack at end has height h. An append i that's on the stack at the end: The stack at the end consists of the last h "unmatched" appends. In the standard bracket matching, unmatched opens: scanning from right to left, we track... 

Alternative: Let's think about it as a lattice path. Position in stack at time t. The surviving elements: The final stack (bottom to top) = elements at heights 1..h at the end.

Let me just think about the greedy algorithm differently. I recall a solution for a similar problem: 

Greedy with stack: for each i, push A_i, then while the top of stack is negative and... no.

Hmm, let's think about it as: since deletions are "free" in the sense that we can always delete the last element (if non-empty), and we have exactly N operations. Let's think about the optimal strategy:

Observation: it's never beneficial to have a pop-delete a positive element if there's a negative element available? Not necessarily.

Let's think about the structure of the optimal solution. Since every op is used, and we have exactly N ops, there's an important parity/count constraint: we need N ops. If we decide the set of kept elements, we need enough "slots" for deletions.

Let me think about the total: The answer = max over valid configurations.

Let me think of a DP-ish approach... but N is 2e5, and values up to 1e9, so we need something O(N log N) or O(N).

Let me reconsider. I found it: this is AtCoder ABC 297? Hmm. Let me think about the intended solution.

I think the intended solution is greedy with a stack:

Maintain a stack S and current sum. Process elements:
- If A_i >= 0 or S is empty: push A_i, sum += A_i.
- If A_i < 0: Hmm.

Hmm wait. Let's think about when it's optimal to delete. Intuitively: we want the final sum max. Let's think about a simpler characterization: I claim that the process is equivalent to: we process the array and at each step we can decide to "remove" the current element from consideration by deleting something. 

Let me think about the reversed thinking: The final S is determined by the sequence. Let's think about which final sets are reachable.

Key lemma attempt: Let's define the process. Claim: A set K of indices (to keep) is feasible iff, letting D = complement (indices to be deleted/popped), we can match each deleted index to a "delete operation". Let me think about the count constraint: |D| positions are used for pops. Each pop requires an append. So the pops that pop elements not in D require... wait, if a pop pops element at index j (an append), then j must be an append (not a delete position). Hmm, but j could be in D — no, D positions are used for either delete ops or append+pop. 

Let me restructure: partition positions into:
- K: kept appends.
- For each other position p: it's either a "delete op" or an "append that will be popped" (call it P).

Each P element must be popped by some delete op. Number of delete ops = |complement| - |P|. Each delete op pops one P element. So #delete ops = |P| (each delete pops exactly one P element? No — a delete pops the top element, which must be a P element since K elements are never popped). Yes! So every delete pops a P element, so #delete ops = |P|, and P and delete ops partition the complement: complement = P ⊔ Delete, with |Delete| = |P|. So |complement| must be even... plus the constraint that S is non-empty when needed (if S empty must append — that just means the sequence is valid: prefix sums of (+1 for append incl. both K and P appends, -1 for deletes) >= 0).

So: we choose K, and a pairing between P and Delete (non-crossing, matching each P append at position p with a Delete at position q > p), such that:
1. complement = P ⊔ Delete, |P| = |Delete| (so complement size is even).
2. Non-crossing matching.
3. Validity: at each prefix, #appends - #deletes >= 0, where appends = K ∪ P.

Hmm, and actually the validity condition with the matching: since it's a stack matching, the pops are nested. Condition 3 combined with non-crossing matching being a valid stack run.

Hmm, this is getting complex but let's find the greedy.

Simplification: Note that a P element (append then pop) contributes nothing to the sum but consumes 2 positions. A Delete op alone consumes 1 position and pops some P element. Alternatively, we could think of "Delete op at position q popping P element at position p" as... hmm, they're at different positions.

Hmm, here's a cleaner way to think: The final answer = sum over kept elements. Let's think of the process in terms of the stack: 

Simpler idea: think of the "useless" positions. Let's think about the total number of positions used for "junk". Each junk delete pops one junk append. So junk pairs. Effectively, we have N positions: m kept appends, and (N - m) positions that are either the append or the delete of a junk pair. So N - m must be even, i.e., m ≡ N (mod 2). Also the kept elements: m = |K|.

Also validity: at each prefix, the running stack height must be >= 0.

Additionally, the pairing must be non-crossing. Let's think about when a non-crossing pairing exists. Hmm, consider K = {0} with N=3, A = [5, -1, -2]. Then m = 1, N - m = 2, so P has 1 element and Delete has 1 element. The P element could be at index 1 (append -1) with delete at index 2. Sequence: append 5 (K), append -1 (P), delete (pops -1). Valid: heights 1, 2, 1. Sum = 5. ✓.

Consider N=4, A=[5,-1,-2,-3], K = {0}: m=1, N-m=3 odd → infeasible. Indeed with N=4 and keeping only index 0... Let's check: we need 4 ops. Possible: append 5, append -1, delete, append -2 → sum 3; append 5, append -1, delete, append -3 → sum 2; append 5, delete, append -1, delete → 0... wait after delete S empty, then append -1, delete → sum 5! Let's check: ops: append(5) [height 1], delete [height 0], append(-1) [height 1], delete [height 0]. All valid! Sum = 5. Here m=1, N-m=3. Hmm, but my derivation said complement = P ⊔ Delete with |P| = |Delete|. Here complement = {1,2,3}: position 1 = delete op, positions 2,3 = append -1 then delete. So P = {2}, Delete = {1,3}? That's 2 deletes and 1 P element. Contradiction!

Ah I see, the delete at position 1 pops the kept element 5! Wait no — then 5 wouldn't be kept. Let me re-examine: append 5 (height 1), delete (height 0) — this pops the 5. So sum = 0 at that point. Then append -1, delete → sum 0. So the final sum is 0, not 5. I made an error. Right.

OK so my analysis holds: kept elements are never popped.

So constraint: |complement| even, m ≡ N mod 2. Plus validity (prefix heights >= 0) and non-crossing matching.

Hmm OK. Now let's think about the greedy differently.

Let me think about the problem as a DP where state is the current stack content... too big. Let's think about the structure of the optimum.

Alternative thinking: Think of the process in reverse. Reverse the operations: The last operation reversed... Hmm.

Let's think about the greedy: I'll hypothesize the correct greedy:

Maintain a stack. Process elements left to right. Maintain the current sum. At each element:
- Push A_i.
- Then, while the top element is negative AND there's a "future" way to delete it... 

Hmm, but deleting a negative top is always good? No wait: deleting the top removes it, and then we can never re-add it. But if the top is negative, removing it increases the sum. But the delete op consumes a slot that could otherwise... Since we have exactly N ops, using a delete op now for the negative top: the alternative use would be to append something and later delete. Hmm.

Let me think about it as: total ops = N. Suppose we decide the final kept set. Then the number of junk ops is N - m. Junk comes in pairs (append+delete) but also could there be "delete" ops that pop kept elements? No. So all delete ops pop junk appends.

So the question: which m is achievable and which set maximizes the sum.

Let me now think about validity condition for a given K and pairing. Let's simplify: think of the sequence as: kept appends at positions in K, and junk positions. For the sequence to be valid (height >= 0 at all prefixes), we need... 

Let's think about the following simple characterization of the answer via a different route: DP with "we can delete the top whenever we want, but the total count is constrained".

Hmm, here's an important realization: The final height h = m - #junk = m - (N - m)/2... let's compute: total appends a = m + |P|, total deletes d = |P|, a + d = N → m + 2|P| = N → |P| = (N-m)/2. Final height h = a - d = m. Wait, h = a - d = m + |P| - |P| = m. Yes, final height = m = |K|. Makes sense.

Now: validity: we need the run to stay >= 0. Given the freedom to arrange junk ops (they can be placed at various positions, but their positions are fixed by the choice of which positions are junk!), hmm, positions matter.

OK here's another thought. Let's think about the problem in terms of a simpler equivalent formulation that's easier to solve greedily.

Reformulation: Think of each position i. We process left to right. At position i, we either "commit" A_i to S (append), or we use position i to pop the top of S. But also we might use a position to append a junk element that will be popped later.

Wait, but appending a junk element that will be popped later: since it's popped later anyway and contributes nothing, and it's placed above the kept elements... Consider: if we append junk X at position i and pop it at position j, the net effect on the stack is nothing, but we "used" position i for an append. Alternatively at position i we could have done nothing... but we must do something. Alternatively, at position i we could pop the top of S (which removes a real element). Hmm, but the append-then-pop of junk is a way to "waste" a position i while preserving the stack, and the pop at position j.

Hmm, but here's the thing: an append at i and a pop at j where nothing else changes: the intermediate stack (during i..j) is higher, but that doesn't matter for validity? Actually validity requires height >= 0 which is easier with higher heights. So junk pairs are "wasted moves" that can be used to satisfy the count constraint... but wait, they cost 2 positions, and the total is N. If we have more positions than we need... Hmm, we need to use all N positions, but the number of ops doesn't constrain the final answer except through this parity/count thing.

Wait, so actually the real question is: which sets K are achievable? Let's think about it as: we go through positions; at each position we either append a real element (keeping it) or perform a delete (popping a real element) or perform a junk append (to be popped later) or... hmm, but every delete pops something.

Let me re-think: Let's define the process purely as: at each position, either "append" or "delete". The kept set = final stack content. Junk appends are appends that get deleted later.

So: a position is a delete-op iff it pops something. The popped element was appended at an earlier position, and that position is an append that is eventually popped.

So: positions are: kept appends (K), junk appends (P), and delete ops (which pop either P elements or... only P elements since K elements survive).

So each delete pops a P element. Thus |delete ops| = |P|. And these are at distinct positions with delete position > P position and non-crossing.

So: given K (kept positions), the complement C = positions not in K, with |C| = N - m, must be split into P and Delete with |P| = |Delete| = |C|/2, matched non-crossingly (each P matched to a later Delete), and the resulting sequence must be valid (heights >= 0).

Now: the height condition. Since we want validity, and K elements are pushed and never popped, the constraint essentially is that we never delete when the stack contains only K elements... i.e., we need enough P appends before deletes.

Hmm, so the question: which K are feasible? Let's think about the "profile". Let's think of a simpler sufficient construction: greedily.

Given the complexity, maybe the intended solution is simpler than I think. Let me look at the sample: [3,-1,-4,5,-9,2] answer 8 = 3+5. Kept {0,3}, m=2, N=6, |C| = 4, |P| = 2, |Delete| = 2. Valid.

Hmm, let me think about the greedy differently: maybe the answer relates to a simple rule. Let me think about small cases and find patterns.

Case N=1: answer A_1 (forced append).
Case N=2: 
- If A_1 >= 0: best is A_1 + max(A_2, 0)? No wait: with A_1 >= 0, options: append A_1, append A_2 → A_1 + A_2; append A_1, delete → 0. So best = max(A_1 + A_2, 0). Hmm but if A_2 is large positive, that's A_1+A_2. If A_2 negative, then 0 (delete). Wait, but we could also do: A_1 positive... yeah max(A_1+A_2, 0). But careful: if A_1 + A_2 > 0? Then keep both. Yes best = max(A_1+A_2, 0).
Hmm but what if A_1 < 0? Then options: append A_1, append A_2 → A_1 + A_2; append A_1, delete → 0. So best = max(A_1+A_2, 0) too. Wait, is deleting allowed after appending A_1? Yes, S is non-empty. So for N=2, answer = max(A_1 + A_2, 0).

Check sample 2: N=1, A=-1 → answer -1. OK.

Interesting: so with N=2 we can always get 0 (append then delete). So the empty sum 0 is achievable when N >= 2.

Case N=3: We can get 0? append A_1, delete, append A_2 → wait that leaves A_2 in the stack. Hmm: append A_1 (h=1), delete (h=0), append A_2 (h=1), delete (h=0), then position 3 must be an append or delete; S empty so append: e.g. append A_3 → sum A_3. Or from the sequence append A_1, delete, append A_2, delete, then we need one more op: append A_3. Hmm so to get 0 with N=3 we need... m must ≡ N mod 2 = 1 mod 2, so m is odd. m=0 impossible. So minimum m=1. So with N=3 we keep at least 1 element.

So parity matters: m ≡ N (mod 2).

Hmm interesting. So for odd N, we must keep an odd number of elements. For N=5, m ∈ {1,3,5}.

Hmm wait, is that right? Let's double check with sample 1: N=6, m=2 ✓ (even).

So the constraint m ≡ N mod 2 comes from N = m + 2|P|.

Now, is that the only constraint besides validity? Let's think about validity: with K fixed, can we always arrange? Suppose K = {N-1} (last element) and N is odd, m=1, |C| = N-1 even, |P| = (N-1)/2. We need to place junk pairs among the first N-1 positions plus position... The junk pairs must be non-crossing and delete after P. E.g., positions 1..N-1 (N-1 positions): we need |P| = |Delete| = (N-1)/2 with non-crossing matching. Pair them: positions (1,2), (3,4), ..., (N-2, N-1): each pair is append then delete. Non-crossing ✓. Validity: heights: 0,1,0,1,0,...,then append A_{N-1} at position N-1... wait position N-1 is used as a Delete in this pairing. Let me redo: positions 1..N-1, that's N-1 positions, and then position N is the kept append. Pairs: (1,2),(3,4),...,(N-2,N-1). All valid (heights 1,0 alternating starting from 0), then position N: append kept element. Height goes 0→1. Valid ✓. So K = {N-1} (last element) is always feasible when N-1 is even, i.e., N odd. Good, matches parity.

But if N is even and K = {N-1}, then m=1 is odd, infeasible by parity.

What about K = {0} for N=3: m=1, |C| = 2, |P|=|Delete|=1: e.g., P at position 1, Delete at position 2: sequence append A_0, append A_1, delete A_1, then position 3 must be append or delete: S = {A_0}, height 1, so delete: pops A_0! That would make K = {} which contradicts. So the delete at position 3 pops A_0. So K={0} is infeasible for N=3! Because after using up the junk pair at positions 1,2, the remaining position 3 has nothing to pop. So the constraint is more subtle: we need the deletes to have something to pop at the time.

Hmm right. So the arrangement matters. Let's reconsider: For N=3, [5,-1,-2]: possible final sums: 
- append 5, append -1, append -2: 2
- append 5, append -1, delete: 5
- append 5, delete, append -1, ... position 3: append → 5 + (-1) = 4? Wait: append 5 (h1), delete (h0), append -1 (h1), append -2 (h2) → sum 5-1-2=2. Or append 5, delete, append -1, delete → 0. Wait, position 4 doesn't exist. N=3: append 5, delete, append -1, then position 3 is the third op. Ops: op1 append 5, op2 delete, op3 append -1 → final S = {-1} sum -1. Hmm, I need exactly 3 ops.
So options with 3 ops: 
1. A,A,A: 5-1-2 = 2
2. A,A,D: 5
3. A,D,A: -1
4. D,...: invalid.
So max = 5. K = {0} feasible via A,A,D. Good — that's what I said with P at position 1, Delete at position 2, and then position 3... wait that's only 3 positions: 1=A_0 append, 2=A_1 append (P), 3=delete. So the junk pair occupies positions 2,3 and kept append at position 1. Right, I mis-assigned earlier. Fine.

So the feasibility condition depends on the arrangement. Let's define feasibility: given K, we need to assign each position in C as P or Delete such that a valid non-crossing matching exists AND at all prefixes height >= 0 where height = (# appends so far) - (# deletes so far) = (#K elements appended so far) + (#P so far) - (#Delete so far).

Note: height >= 0 automatically... hmm, #Delete so far could exceed #K so far + #P so far. E.g., K = {0} for N=3 with P at position 1 and Delete at position 2: height after pos 1: 1 (K) + 1 (P) - 0 = 2; after pos 2: 1 + 1 - 1 = 1; after pos 3 (Delete): 1 + 1 - 2 = 0. Valid but then the delete at position 2 pops... wait, which element does the delete pop? The stack is [A_0, A_1], top is A_1 (P), so it pops A_1 ✓. Then position 3 Delete pops A_0 ✗. So the matching is invalid — the delete at position 3 pops a K element. So we need: each delete pops a P element, i.e., the assignment must be consistent with stack behavior.

Given non-crossing matching where each P is matched to a later Delete: is it automatically stack-consistent? Let's see: P at 1, Delete at 3, and P at 2, Delete at ... hmm, in N=3 with K={0}, C = {1,2}, we need |P|=|Delete|=1, so one of positions 1,2 is P and the other is Delete. Options: P=1, Delete=2 → stack: after pos1: [K0, P1], pos2 delete pops P1 ✓, then... but wait, position 3 is K0's append. Hold on, I need to recount: K = {0} means position 0 (0-indexed) is a kept append, positions 1,2 are C. So ops: pos0: append A_0 (K). pos1: P or Delete. pos2: the other.
- pos1 = P (append A_1), pos2 = Delete: stack after pos1: [A_0, A_1]; pos2 deletes top = A_1 ✓. Final S = {A_0}, sum 5 ✓.
- pos1 = Delete: pops A_0 → K = {} contradiction. ✗.
OK so with P=1, Delete=2 it works.

So the condition is essentially: the matching must be non-crossing AND each Delete's matched P must be the top of the stack at that time, i.e., no K element is between... Since matching is non-crossing and stack-based: A Delete at position q matched to P at position p means all positions strictly between p and q are either inside the nesting (matched pairs) or... hmm, actually in a stack matching, if p is matched to q, then everything strictly between p and q is matched within itself. So the condition is exactly: non-crossing perfect matching between P and Delete where each Delete is after its P. And then the stack behavior automatically works out.

Wait, is that right? If the matching is non-crossing (nested or disjoint) and each pair (p, q) has p < q, then the whole thing is a valid bracket structure, and appends = K ∪ P, deletes = Delete. The stack process will match exactly according to this bracket matching. Yes: a well-formed bracket sequence (every close matches an open, non-crossing) — but here we also have the K appends interleaved which are unmatched. The stack process: at each delete, the top of the stack is the most recent unmatched append. With a non-crossing matching, the standard result: the stack matching coincides with the given non-crossing matching. Yes, this is the standard bracket-matching uniqueness. And validity: we need every prefix to have #appends >= #deletes. Since the matching is non-crossing and each delete is matched to an earlier append, the prefix condition holds automatically! Because in a bracket sequence where each close has a matching open before it (which is the definition of a valid "balanced" sequence up to the end)... Hmm: Let's verify: prefix count of opens minus closes at position t. Since matching is non-crossing and p<q for each pair, for the prefix ending at t, consider all deletes in prefix: each is matched to an open. If the open is in the prefix, fine. If the open is after the prefix — impossible since open < delete position ≤ t. So all deletes in the prefix have their opens in the prefix, and since matching is non-crossing, #opens in prefix >= #deletes in prefix. ✓.

So the condition is exactly: partition C into P and Delete (equal sizes), with a non-crossing matching where P positions are opens and Delete positions are closes.

Now: when does such a matching exist? Classic: think of C's elements in order; we need to assign +1/-1 to them (P = +1, Delete = -1) such that all prefixes are >= 0 and total = 0. That's exactly the ballot condition. And the matching is then automatic (non-crossing, from the balanced sequence of the C-subsequence... wait, is the induced matching non-crossing? In a balanced bracket sequence restricted to a subsequence, we get matching where open before close. Since the full matching on C (treating only C elements) is non-crossing as a bracket sequence, yes.)

Hmm, careful: the bracket matching of the C-subsequence alone: since the C subsequence forms a balanced bracket sequence, its matching is non-crossing and each close matched to an earlier open ✓. Then the full sequence's matching (with K's appends inserted) coincides with it. ✓

So: the feasibility condition for K: the complement C, labeled with +1 for P and -1 for Delete (equal numbers), forms a balanced sequence (all prefixes >= 0, total 0). This is possible iff |C| is even (i.e., m ≡ N mod 2) — since we can always do +,-,+,-,... So the ONLY condition is |C| even!

Wait, really? Any set K with |C| even is feasible? Let's double check with an example: N=3, A = [1,2,3], K = {1} (keep A_1 = 2), C = {0, 2}: assign +1/-1: position 0 must be... we need prefix >= 0 for the C subsequence: position 0 gets +1 (P) and position 2 gets -1 (Delete). Then sequence: pos0: append junk (A_0=1), pos1: append K (A_1 = 2), pos2: delete → pops A_1?? Stack after pos0: [junk], after pos1: [junk, 2], pos2 deletes top = 2 ✗. But per my claimed matching: the C subsequence is positions 0 (+), 2 (-): matched. But the actual stack matching would match position 2's delete with position 1's append (the top). So the matching is NOT the same as the C-subsequence matching, because the K element at position 1 is above.

Hmm! So my claim about stack matching coincidence is wrong. Let me redo: the standard result is that the stack process matches each close with the most recent unmatched open. In the sequence: open(0), open(1), close(2). The matching: close(2) matches open(1). But we wanted it to match open(0), leaving open(1) unmatched — but open(1) is a K element which must remain! Contradiction.

So the correct condition involves the interleaving with K. Let's redo the analysis: The delete pops the top of the stack. So a Delete at position q pops the most recent append that hasn't been popped. For it to be a P element, we need: the most recent unmatched append before q is a P element.

So the condition: Let's think of it as: the K elements partition the timeline. Consider the positions in order. Let's think about the stack: elements at heights 1..h. Hmm.

Reformulate: Let's think of the process: we have N ops. The kept elements are K. Condition: each delete pops a P element.

Think of it as: For a delete at position q, the element popped is the append at position p = the largest index < q not yet popped, which must be in P.

So: the pairing is: process left to right with a stack; K elements pushed stay; P elements pushed and popped.

So the condition: think of the sequence of positions. Let's define the "K-gap" structure. Let's think about what's needed: Let K = {k_1 < k_2 < ... < k_m}. Between/around them we have C elements. For the deletes to pop P elements (not K elements), each delete must occur "after" a P append and while no K element is above it... Since K elements are never popped, once a K element is appended, it's on the stack forever, and subsequent deletes pop the top which is either a later K element (bad) or a P element appended after that K element.

So: a Delete at position q is fine iff there's a P append at some position p with k < p < q... wait, p < q, and no K element in (p, q)? Actually the top of the stack at time q: it's the most recent append that is still on the stack. K elements after p would be above. So we need: the most recent append before q (still on stack) is P. The most recent append before q: if there's a K element between p and q, then the most recent append is that K element or a later P... So the condition: in the interval (last K position before q, q), the most recent append must be P. I.e., the last append before q (excluding deletes) must be a P position. Since every position is either a K append, P append, or delete. So: the last non-delete position before q must be in P.

So: condition: for each Delete at position q, the immediately preceding non-delete position (i.e., the previous append) must be a P.

So: Let's define the sequence of "append positions" (K ∪ P) in order: a_1 < a_2 < ... (all appends). Each delete pops the most recent append. So: for the whole thing to work, each delete must be immediately preceded (in the append order) by a P append that hasn't been popped.

So: think of the append list; a Delete at position q pops the last append before q that hasn't been popped yet. So the deletes and P appends pair up: this is exactly a stack matching where K appends are never matched. 

Equivalent formulation: consider the sequence of appends in order: type K or P. A delete that occurs after append index j (and pops the append at index j if it's still there). For it to pop a P, we need: at the time of the delete, the top of stack is P.

Let's simplify: think of the merged sequence of appends with their deletes. Hmm.

Let's define it concretely: Let the appends in order be at positions with types t_1, t_2, ..., t_{|appends|}. The deletes occur at specific positions. The stack matching: The stack always has: all K appends so far (in order), plus some suffix of P appends (the unpopped ones). A delete pops the last unpopped P (if any) or a K (bad) or fails (empty).

So the structure: Let's think of the append sequence as: we have K elements at fixed relative positions. Between consecutive K appends (and before the first, after the last), we have P appends and deletes.

Constraint: A delete can only pop P appends that come after the last K append so far... no wait, it pops the top of the stack which is the last unpopped append. Since K appends are never popped, if the top of stack is a K append, then the delete pops it (bad). The top of the stack is a K append when there are no unpopped P appends above the last K append.

So: after each K append at position k, all deletes that occur before the next K append k' must pop P appends that are between k and k'. So: in the segment (k, k'), we need: #deletes in that segment <= #P appends in that segment... but more precisely, the deletes in (k,k') must pop P appends from within (k,k') — actually they must pop P appends appended after k (since the K at k is the bottom-most un-popped... hmm, the P appends appended after k are above the K at k). Let's re-examine: stack before segment (k,k'): [stuff..., K_k]. Then within (k,k'): appends of P and deletes. Each delete pops the top: if there's an unpopped P from within the segment, pop it; else it would pop K_k. So the constraint: at every point in the segment, #deletes so far <= #P appends so far (within the segment). Similarly, before the first K append: all deletes must pop P appends from the initial segment (positions < k_1), so #deletes <= #P in that prefix. And after the last K append k_m: deletes must pop P appends in (k_m, N], so #deletes in that range <= #P in that range.

Also, at the very beginning (before k_1), if S is empty we must append — that's automatically handled: at the start, height 0, we must append (which we do: either a P or K append, or... a delete would be invalid). The condition #deletes <= #P ensures height >= 0 within segments... let's see: height at time t within segment after K_k: h = (number of K so far) + (#P in segment) - (#deletes in segment) >= number of K so far >= 1 if k has occurred. Hmm, but the deletes pop P elements so heights are consistent. Right, the condition "#deletes <= #P within each segment" ensures the height never drops below (number of K appends so far), which is >= 0. And before the first K, height = #P - #deletes >= 0 ✓.

Great, so the feasibility condition: Let K = {k_1 < ... < k_m}. Define segments: [1, k_1 - 1] (positions before first kept), (k_j, k_{j+1}) for j=1..m-1, and (k_m, N]. Within each segment, the positions are assigned to P or Delete such that at every prefix, #Delete <= #P. So |C_j| must be even for each segment? Since #Delete = #P within a segment... wait, is that required? Each P must be popped by some delete — yes, because a P element that's never popped would end up in the final S, contradicting K. So within each segment, #P = #Delete = |C_j|/2. And the prefix condition is satisfiable (alternate P, Delete, P, Delete, ...) as long as |C_j| is even.

Wait, but careful: the segments must each have even size, meaning |C_j| even for all j. That means: k_1 - 1 (positions 1..k_1-1, using 1-index: size k_1 - 1) even, and k_{j+1} - k_j - 1 even, and N - k_m even.

So: k_1 must be odd (k_1 - 1 even), k_{j+1} - k_j must be odd (gap size even means k_{j+1} - k_j - 1 even → k_{j+1} - k_j odd), and N - k_m even.

Interesting! So the kept positions must alternate in parity: k_1 odd, k_2 even, k_3 odd, ... and the last one k_m must satisfy N - k_m even → k_m ≡ N (mod 2).

So: kept positions alternate parity starting with odd. And the last kept position has parity ≡ N mod 2.

Hmm nice. So the problem reduces to: choose a subsequence of positions k_1 < k_2 < ... < k_m with alternating parity (odd, even, odd, even, ...) such that k_m ≡ N (mod 2), maximizing the sum of A at those positions. Hmm, and also m could be 0: then N must be even (k_m condition vacuous, but C = all positions, |C| = N even). Let's check: if m=0, then all positions are P/Delete, and they just form a balanced sequence: feasible iff N even. And the sum is 0.

Hmm wait, but with m=0 we need each "segment"... there are no segments; all N positions are C, need #P = #Delete = N/2 and prefix condition → N even ✓.

Let's verify with sample 1: N=6, A = [3,-1,-4,5,-9,2] (1-indexed: A_1=3, A_2=-1, A_3=-4, A_4=5, A_5=-9, A_6=2). Answer 8 = A_1 + A_4 = 3 + 5. Positions 1 (odd) and 4 (even) ✓ alternate parity ✓, and k_m = 4 ≡ N=6 mod 2 → 4 even ✓. 

Other option: positions 1, 4, 6? 4 and 6 are both even ✗. Positions 1,2,3,4? Parities odd,even,odd,even ✓, sum = 3-1-4+5 = 3 < 8. Positions 1,4: 8 ✓. Positions 1, 2, 5: 3-1-9 = -7. Positions 3,4: -4+5=1. So 8 is best ✓.

Let's verify sample 3 quickly? N=20, answer 369. Hard to verify by hand; let's trust and think about whether the answer computation is straightforward.

Hmm wait, but let me double check the parity claim with a simple example. N=2, A=[5,-1]: feasible K's: k_1 odd → k_1 = 1; k_m ≡ N=2 mod 2 → k_1 even. Contradiction unless m=0. So the only feasible K is empty with sum 0. But earlier I computed for N=2, [5,-1]: options: A,A → 4; A,D → 0. Max = 4? But wait, K = {1} means keeping A_1 = 5, which requires ops: append A_1, then position 2 is a delete → K = {1} with sum 5. Hmm, but per my condition, k_1 = 1 (odd ✓), and k_m = 1 must be ≡ N = 2 (mod 2) → 1 is odd, 2 is even ✗. So infeasible? But the sequence append A_1, delete is clearly valid with final S empty → sum 0. Ah, I see: with ops [append, delete], the kept set is empty (the appended element gets popped). K = {1} would mean the final stack contains A_1, which requires the delete to pop something else, but there's nothing else. Right! So K={1} is infeasible ✓. And sum 0 ✓ matches max(A_1+A_2, 0) = max(4, 0) = 4?? 

Hmm, wait. max over feasible K: K = {1,2}: k_1 = 1 odd ✓, k_2 = 2 even ✓ (alternating), k_m = 2 ≡ N=2 even ✓. Sum = 4. K = {} sum 0. So max = 4 ✓. Good, matches.

Another check: N=3, A=[5,-1,-2]. Feasible K: m=1: k_1 odd, k_1 ≡ 3 mod 2 → odd ✓. So k_1 ∈ {1, 3}: sums 5, -2. m=3: k=(1,2,3): parities odd,even,odd ✓, k_3 = 3 odd ≡ N ✓, sum = 2. m=2: k_1 odd, k_2 even, k_2 ≡ 3 mod 2 → even ✗. So infeasible. Max = 5 ✓ (matches our manual analysis: max was 5).

So the reduction: choose positions k_1 < k_2 < ... < k_m with parity alternating starting odd (k_1 odd, k_2 even, ...), k_m ≡ N mod 2, maximize sum. Also allow m=0 with sum 0 (requires N even).

Hmm, wait. Let's double check the alternating parity condition. k_1 odd, k_2 even, k_3 odd... So k_j ≡ j (mod 2)?? k_1 odd (1 mod 2), k_2 even, so k_j has parity = j mod 2... k_j is odd if j odd. And k_m ≡ N mod 2.

Hmm, let me sanity check with another example: N=3, A = [1, 1, 1]. Options: A,A,A = 3; A,A,D → K={1}: ops append,append,delete → pops A_2, final S = {A_1} sum 1 ✓ (consistent with K={1} feasible). A,D,A → S = {A_3} sum 1 (K = {3} ✓ feasible). So max = 3 ✓ (K = {1,2,3} feasible, sum 3).

Another: N=4, A = [10, -1, -1, -1]. Feasible K's: m=1: k_1 odd and k_1 ≡ 4 mod 2 = even ✗. m=2: k_1 odd, k_2 even, k_2 ≡ even ✓. So K pairs (1,2),(1,4),(3,4): sums 9, 9, -2. m=4: k=(1,2,3,4) ✓ sum 7. m=0: N even ✓ sum 0. Max = 9. Let's verify manually: can we get 9 (keep A_1 and A_2)? Ops: pos1 append 10, pos2 append -1, pos3 append -1, pos4 delete → pops the last appended = A_3 (pos 3) → S = {10, -1} sum 9 ✓. 

Now, the problem: maximize sum over such parity-alternating subsequences with the endpoint parity condition. This is a simple DP!

DP: process positions left to right. State: current parity requirement for the next kept position. Let dp[parity] = max sum of a valid "chain so far" where the last kept element has that parity... but we need the next kept to have the opposite parity, and the last one must have parity ≡ N mod 2.

Let's define: f[j][p] = maximum sum choosing positions from 1..j where the last chosen has parity p and parities alternate. Transition: f[j][p] = max(f[j-1][1-p] + A_j if A_j at position j has parity p, f[j-1][p]) and f[0]... base: allow empty chain with sum 0.

Then answer = max(0 if N even, f[N][N mod 2]).

Wait, but also we need m >= 1 cases: the last kept has parity ≡ N mod 2.

Hmm, but hold on. Let me double check the feasibility derivation once more, because the "each segment even" condition — I derived that within each segment #P = #Delete, requiring |C_j| even. Let me re-verify with a tricky example: N=4, K = {1, 2}. Segments: before k_1: positions [] (empty, size 0 even ✓). Between k_1=1 and k_2=2: positions [] empty ✓. After k_2=2: positions {3,4}, size 2 even ✓. So feasible: assign P=3, Delete=4: ops: append A_1 (K), append A_2 (K), append junk A_3 (P), delete (pops junk) → S = {A_1, A_2} sum 9 ✓ matches manual.

Another test: N=4, K = {1,3}: parities odd, odd ✗ not alternating → infeasible. Check manually: can we have S = {A_1, A_3}? We'd need 4 ops with positions 1 and 3 being kept appends, positions 2 and 4 being other ops. Position 2: either append (junk) or delete (pops A_1 - bad) → must be junk append. Position 4: delete → pops... stack: [A_1, A_2(junk), A_3] → pops A_3 ✗. So indeed infeasible ✓.

Great, the characterization seems right. Let me also double-check the case where a K element is popped... we assume K elements are never popped by definition.

Hmm, but one more check on my claim that each P must be popped. Suppose a P append is never popped — then it's in the final S, so it should be in K. Yes, by definition P = appends that are popped. Fine.

Now let's also handle: are there other constraints? What about the requirement "you cannot choose delete if S is empty" — handled by prefix conditions ✓.

So now the DP:

dp over i = 1..N. Let's define dp0 = best sum where the last chosen position is even, dp1 = best sum where last chosen is odd, and also "empty" state with sum 0 (no chosen). Actually the transition: we can start a chain at any position with odd parity. So define:

best_odd = max over chains ending with odd parity (including empty = 0? Let's keep separate: chain must be non-empty or empty).

Let me define:
- E = 0 (empty chain).
- O = max sum of chain ending at odd position (or -inf).
- V = max sum of chain ending at even position (or -inf).

Process position i from 1 to N:
- If i is odd: new O = max(O, E + A_i, O) [we can extend the empty chain or an existing even-ending chain? No! Alternating means after an odd position comes an even position. A chain ending at even can't be extended by an odd position... wait, k_{j+1} - k_j odd means parities alternate. So after even comes odd ✓. So O can be extended by... O ends at odd, next is even. So at odd position i: new candidates: start fresh (E + A_i) or extend a chain ending at even (V + A_i). So O_new = max(O, E + A_i, V + A_i) = max(O, V + A_i) since E = 0 ≤ V+A_i? No, V could be -inf. E = 0, so E + A_i = A_i. So O_new = max(O, A_i, V + A_i).
- If i is even: V_new = max(V, E + A_i? No — a chain can't start at an even position since k_1 must be odd. So V_new = max(V, O + A_i).

Then answer = max(0 if N even else -inf, and if N odd: O; if N even: V). Wait: answer = max over feasible K. If m = 0: allowed iff N even, sum 0. If m >= 1: last kept parity ≡ N mod 2. So:
- N even: answer = max(0, V_final) where V_final is best chain ending at even parity.
- N odd: answer = O_final (best chain ending at odd parity); m must be >= 1 (m=0 infeasible since N odd).

Hmm, careful: V_final after processing all positions. Since for N even, the last position is even, and V is updated at even positions ✓.

Wait, but there's subtlety: for N even, chain ending at even parity: any even parity chain is valid (as long as it starts odd and alternates) ✓.

Let's test sample 1: N=6, A = [3,-1,-4,5,-9,2] (1-indexed).
- i=1 (odd): O = max(-inf, 3, -inf) = 3. V = -inf.
- i=2 (even): V = max(-inf, O + A_2 = 3-1 = 2) = 2.
- i=3 (odd): O = max(3, A_3 = -4, V + A_3 = 2 - 4 = -2) = 3.
- i=4 (even): V = max(2, O + A_4 = 3 + 5 = 8) = 8.
- i=5 (odd): O = max(3, -9, V + A_5 = 8-9 = -1) = 3.
- i=6 (even): V = max(8, O + A_6 = 3 + 2 = 5) = 8.
Answer = max(0, 8) = 8 ✓.

Sample 2: N=1, A=[-1]: i=1 odd: O = -1. N odd → answer = O = -1 ✓.

Sample 3: N=20, A = [-14, 74, -48, 38, -51, 43, 5, 37, -39, -29, 80, -44, -55, 59, 17, 89, -37, -68, 38, -16]. Expected 369.

Let's compute. Positions 1..20 with values:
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

DP:
E=0, O=-inf, V=-inf.
i=1 (odd): O = max(-inf, -14, -inf) = -14.
i=2 (even): V = max(-inf, O+74 = 60) = 60.
i=3 (odd): O = max(-14, -48, V-48 = 12) = 12.
i=4 (even): V = max(60, O+38 = 50) = 60.
i=5 (odd): O = max(12, -51, V-51 = 9) = 12.
i=6 (even): V = max(60, O+43 = 55) = 60.
i=7 (odd): O = max(12, 5, V+5 = 65) = 65.
i=8 (even): V = max(60, O+37 = 102) = 102.
i=9 (odd): O = max(65, -39, V-39 = 63) = 65.
i=10 (even): V = max(102, O-29 = 36) = 102.
i=11 (odd): O = max(65, 80, V+80 = 182) = 182.
i=12 (even): V = max(102, O-44 = 138) = 138.
i=13 (odd): O = max(182, -55, V-55 = 83) = 182.
i=14 (even): V = max(138, O+59 = 241) = 241.
i=15 (odd): O = max(182, 17, V+17 = 258) = 258.
i=16 (even): V = max(241, O+89 = 347) = 347.
i=17 (odd): O = max(258, -37, V-37 = 310) = 310.
i=18 (even): V = max(347, O-68 = 242) = 347.
i=19 (odd): O = max(310, 38, V+38 = 385) = 385.
i=20 (even): V = max(347, O-16 = 369) = 369.
Answer = max(0, 369) = 369 ✓✓✓ 

So the solution matches sample 3. 

Now let me write the code:

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    NEG = float('-inf')
    E = 0
    O = NEG
    V = NEG
    for i in range(1, n+1):
        x = a[i-1]
        if i % 2 == 1:
            # odd position
            best = O
            if E + x > best: best = E + x
            if V != NEG and V + x > best: best = V + x
            O = best
        else:
            best = V
            if O != NEG and O + x > best: best = O + x
            V = best
    if n % 2 == 0:
        ans = max(0, V)
    else:
        ans = O
    print(ans)

main()
```

Careful with -inf arithmetic: -inf + int = -inf, fine in Python. So I can skip the NEG checks. float('-inf') + int works. But then printing a float if ans is -inf? ans could be -inf only if... for n odd, O is always set at i=1 (odd) to at least A_1 or E+A_1, so O >= A_1 > -inf. For n even, max(0, V) >= 0. Fine.

Actually, let me use a very negative integer instead of float to keep integers: NEG = -(10**18). Sums are at most 2e5 * 1e9 = 2e14, so -(10**18) is safe, and adding values won't cause issues if we don't add repeatedly to NEG (we do: V + x where V = NEG gives about -1e18 + something, then maybe used again... could accumulate but bounded by N*1e9 additions = 2e14, so still very negative, no overflow issue in Python). But to be safe, I'll just use float('-inf') or handle with checks. Let me use a large negative int and guard.

Let me simplify using -inf floats but cast final to int. Actually simpler: use NEG = -10**18 and just be careful; the values won't be selected as answers since answers are bounded.

Hmm, but a potential issue: if V = NEG and we compute V + x repeatedly, then later O = V + x could be like -1e18 + small, and then that gets propagated. It stays very negative, so never the max unless everything is negative. Hmm! Wait — that's a problem: what if all values are negative and the max requires... no. Let's think: O after i=1 is at least max(A_1, 0 + A_1) = A_1 (since E = 0 always). Actually E + A_1 = A_1 always available, so O >= A_1 after the first odd position. And V is only set from O + x, and O is always finite after position 1. So V is finite after position 2. So NEG only matters for the first couple of steps. Fine.

Let me write clean code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    NEG = float('-inf')
    O = NEG  # chain ending at odd position
    V = NEG  # chain ending at even position
    for i in range(n):
        x = int(a[i])
        pos = i + 1
        if pos & 1:
            O = max(O, x, V + x)
        else:
            V = max(V, O + x)
    if n % 2 == 0:
        print(max(0, V))
    else:
        print(int(O))

main()
```

Wait, `V + x` with V = -inf gives -inf ✓ (float). max of floats and ints works. Final print int(O) — O will be an int after first update (max returns one of the args; if O = -inf and x int and V+x = -inf, max returns x which is int ✓).

Actually careful: `max(O, x, V+x)` where all are -inf except x → returns x (int) ✓.

Hmm, but there's an issue: after i=1, O = int. At i=2, V = max(-inf, O+x) = int. Good.

Let me double check the derivation once more, particularly the segment parity condition, with a potential edge case: what if a K element is the last position and N - k_m = 0 → even ✓, and the parity condition k_m ≡ N mod 2 holds.

Also, one more consideration: could there be feasible configurations where a "delete" pops a K element? By definition of K (final stack content), no.

Also I assumed each position is either an append or a delete — yes, "exactly one of the following two operations".

One more check on the "each segment even" claim with an example where a segment has odd size and see if truly infeasible: N=3, K={2} (position 2, 1-indexed, parity even ✗ anyway). Let's take N=4, K={2}: k_1 = 2 must be odd ✗. Segments: before k_1: positions {1} size 1 odd → infeasible. Manual: ops at positions 1,3,4 are other ops. Position 1 must be append (S empty) → it's a P (junk, since not in K) or... it's not in K so it's an append that gets popped, or a delete (invalid since S empty). So position 1 = junk append. Position 2 = append A_2 (K). Position 3: append junk or delete (pops A_2 → bad) → junk append. Position 4: must be a delete (S = {A_2, junk, junk} → pops junk). Then final S = {A_2, junk} — but junk remains in S! Contradiction. So K={2} infeasible ✓ (with m=1, we'd need |C|=3 odd → infeasible ✓).

Great. Now also verify the DP handles the case where the best is to take m=0 for even N ✓.

Edge case N=1: answer A_1 ✓.

I'm fairly confident. Let me write the final solution.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    NEG = float('-inf')
    O = NEG
    V = NEG
    for i in range(1, n + 1):
        x = int(data[i])
        if i & 1:
            t = V + x
            if t > O: O = t
            if x > O: O = x
        else:
            t = O + x
            if t > V: V = t
    if n % 2 == 0:
        print(max(0, V))
    else:
        print(int(O))

main()
```

Note data[i] for i from 1 to n corresponds to A_i ✓ (data[0] = N).

Done.
</thinking>

## Analysis

Let me characterize which final sets `S` are reachable.

Every position is either an *append* or a *delete*. A delete pops the most recent unpopped append. Let `K` = final stack content (kept appends). The other positions are either:
- **P**: an append that is later popped (junk), or
- **D**: a delete operation.

Each delete must pop a junk append, so within the "gaps" of kept elements, `#P = #D`.

**Key structural fact:** after a kept element is appended it sits in the stack forever, so any delete occurring before the next kept append must pop a junk append placed *after* that kept element. Hence, for each gap between consecutive kept positions (and before the first / after the last), the gap must contain an equal number of junk-appends and deletes arranged so that prefixes stay valid — possible **iff the gap size is even**.

So `K = {k_1 < ... < k_m}` is feasible iff:
- `k_1 - 1` is even → `k_1` is odd,
- `k_{j+1} - k_j - 1` is even → parities **alternate**,
- `N - k_m` is even → `k_m ≡ N (mod 2)`,
- or `m = 0` (only possible when `N` is even, giving sum 0).

Verification on sample 1 (`N=6`): keeping positions 1 and 4 (odd, even, last even ≡ N) gives 3+5 = 8 ✓.

This reduces to a trivial DP over parity:
- `O` = best sum of a chain ending at an odd position, `V` = best chain ending at an even position.
- odd position `i`: `O = max(O, A_i, V + A_i)`; even position `i`: `V = max(V, O + A_i)`.
- answer: `max(0, V)` if `N` even, else `O`.

Check on sample 3 gives 369 ✓, sample 2 gives −1 ✓.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    if not data:
        return
    n = int(data[0])
    NEG = float('-inf')
    O = NEG  # best chain ending at an odd index
    V = NEG  # best chain ending at an even index
    for i in range(1, n + 1):
        x = int(data[i])
        if i & 1:
            t = V + x
            if t > O:
                O = t
            if x > O:
                O = x
        else:
            t = O + x
            if t > V:
                V = t
    if n % 2 == 0:
        print(max(0, V))
    else:
        print(int(O))

main()
```