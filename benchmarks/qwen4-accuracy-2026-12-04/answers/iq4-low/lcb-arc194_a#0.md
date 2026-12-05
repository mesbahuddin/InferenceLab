<thinking>
Greedy: maintain stack; for each A_i, if A_i > current sum (sum after appending = S + A_i), append; else pop. Actually standard: push always, then while sum > ... hmm.

Classic solution: keep stack, sum. For each a: if a > sum (sum of stack)? No. Standard approach: maintain stack. If a > 0, push. Else, if stack non-empty and top > a, pop, then push a? Actually the optimal: greedily, for negative a, if last element of S is greater than a, delete it, then append a.

Let's think: known AtCoder problem (ABC 209? "Not Just Sum"?). Actually it's ABC 202? Let me think: solution — use stack, for each a: if a < 0 and stack non-empty and stack[-1] > a: pop. Then push a, update sum. Wait but need to consider multiple pops? Popping more than one: if stack has [-5, -10] and a = -1... popping -10 gives -5 then a=-1 appended: sum change. Hmm, greedy: only pop once when top > a? Let's reason.

Claim: it's never beneficial to pop more than one element when appending a. Suppose stack ... top t, below t'. Append a. Option: push a → sum ...+t+a. Option: pop t then push a → sum ...+t'+a. If t' > t, then better to pop both? Popping t and t' gives ...+ (below t') + a. But is that valid? We can pop t, then pop t', then push a. That removes more. Compare: greedy single pop is optimal when t>a and t'<=t? Hmm.

Actually consider the invariant: keep the stack non-increasing? Let's think differently: The result equals... Standard editorial (ABC 209 D? no). Let me think about problem: this is ABC 205? Let me just reason about greedy correctness.

Alternative formulation: each element kept forms a "matching" where element i kept, then some deletes happen. Actually operation sequence: the final stack content. Consider the process: at any time, stack is a prefix sequence determined by operations. Deleting element A_j means the last element at that time is j.

Let's think: The final stack consists of indices i_1 < i_2 < ... < i_k, and the elements after i_k ... Actually we must account: for each kept index i_j, after it, there must be deletions to remove everything appended after it until... Hmm.

Simpler: think of it as: choose a subsequence of indices to keep. Condition: for the kept indices, let positions. Suppose we keep set K = {i_1<...<i_k}. We need: after i_j is pushed, we push subsequent things and pop them. In particular, between i_j and i_{j+1}, the elements i_{j+1}..? Actually all appended elements after i_j and before i_{j+1} must be popped, but they're popped before i_{j+1} is pushed, fine, that's always doable. But after the last kept index i_k, all elements appended after must be popped, except... i_k itself remains at top, so all elements after i_k must be popped, requiring that each pop removes an element; we have exactly N - i_k operations after i_k, of which one is the push of i_k... So the number of appends after i_k = pops after i_k... Let's count: total appends = k + (number of appends that are later popped). Total pops = number of elements not kept. So it's a constraint: number of non-kept elements after i_k must be popped, which is automatic — each pop requires S non-empty, and after popping all non-kept after i_k, S still has i_k. So it's fine? Also for elements between i_j and i_{j+1}: they must be popped, and pops happen; when we pop, top must be non-empty which it is.

Hmm but there's a subtlety: a non-kept element could be popped, but the ordering: an element at position p not in K must be popped at some time after being pushed. Any non-kept element can be popped right before the next kept element push, or right after. But careful: an element between i_j and i_{j+1} that is not kept — fine. Elements after i_k not kept — fine, pop them all.

But there's an issue: what if no element is kept and S must be non-empty for the first pop? If k = 0, then S must be empty at the end, but the first operation must be a push (S empty), so first pop only after a push. Actually with k=0, all N elements are pushed and all N popped: first push, then pop, then push, then pop... possible only if N is even. If N odd, impossible to have empty S? Wait N=1 with -1: must append, answer -1. With N=2: push, pop → sum 0, or push, push → sum a1+a2. So parity matters.

Hmm, but actually more generally: the constraint is: for each non-kept element, at the time of its pop, S must be non-empty. The problematic case is only when we pop while S is empty, which happens if... Let's model: process operations greedily. If we fix the kept set, feasibility: we push elements in order; we pop non-kept elements. The stack is empty only before first push and after complete. If k >= 1, the first kept element is pushed first (no pop before it, since S empty). So k>=1 is always feasible? Let's check: for each i not in K, we pop it at the earliest possible moment after it's pushed... Actually we can pop a non-kept element immediately after pushing it (if S non-empty — S contains at least the earlier kept elements, or nothing if no kept element yet). If i is before the first kept element and not kept, pop immediately: S is empty → not allowed. So elements before the first kept element must be... wait we push them, then pop; but S must be non-empty at pop time. If S is empty (nothing kept yet), we can't pop. So we must keep something before? Hmm, elements before i_1: push them all; each needs to be popped. The first of these can't be popped (S empty). So we need to not pop it → it must be kept, contradiction. Unless... Hmm, wait — but the kept element i_1 is pushed at its time; elements before it are pushed before. If there's any element before i_1, then when we pop it, stack has... it's the first pop after pushes of earlier elements. Let's take example: N=2, A = [5, -1]. Options: keep set K={2}? That means push 5, pop 5 — but S empty at that time? Order: i=1 push 5, i=2 pop 5. So the popped element is index 1, not 2. Hmm, I mixed up: the pop happens after the push. So element index 1 gets popped at step 2. So element 1 must be popped at step 2 → S non-empty yes.

Let me re-model: K = kept indices (indices that remain in final stack). Non-kept index j is popped at some time > j. For non-kept j, at pop time, stack must be non-empty. The earliest time S becomes non-empty is after the first push (step 1 always is push since S empty). So: any non-kept element with index 1 — can it be popped at step 2? Yes if S non-empty, which it is (contains element 1 itself, plus possibly). Wait but if element 1 is pushed at step 1, it's in S, so at step 2 S is non-empty. So element 1 can always be popped at step 2. Then at step 3, S is empty again, so element pushed at step 3 must be kept... Hmm, this suggests a parity-like constraint.

Let's reconsider: think of the operations as a bracket-matching. Consider the sequence of operations: push (for kept) or pop. Actually each index i is assigned an operation: push A_i, or "pop" (which removes the top). Total pops = number of non-kept = N - k. And S non-empty constraint.

Standard interpretation: it's like a stack where the i-th operation is either push or pop; pops remove the top element. If operation at step i is "pop", then some earlier pushed element is removed. The final content is determined.

Hmm, so the kept elements aren't simply a chosen subsequence independent of assignment; the "pop" at step i removes the most recent surviving element.

Let's just think greedily. Known solution for this problem (it's ABC ... "Sum of Length"? no). Let me search memory: AtCoder ABC 214? Hmm. "For each i, you perform exactly one of: append A_i, or delete last element. Print maximum possible sum." I recall this is AtCoder ABC 209 or a "Typical" problem. The greedy solution: maintain a stack; for each A_i, if the stack is non-empty and A_i is less than the last element of the stack... hmm, or compare sum.

Let me think about the known solution: I believe the answer: keep a stack; sum. For each a: if a > 0 → push. Else → if stack non-empty and top > a? Pop the top and then push a? Actually let's test with sample 1: 3 -1 -4 5 -9 2. Answer 8 = 3+5.

Greedy: push 3 (sum 3). a=-1: negative; top=3 > -1 → pop 3? then sum 0, then push -1 → sum -1. That gives worse. Alternative: keep -1 appended? Then S = (3,-1) sum 2, then a=-4: top=-1 > -4 → pop -1 (sum 3), push -4 → S=(3,-4) sum -1. Hmm.

Better greedy: push a if sum + a > sum - top... i.e., push if a > -top? For a=-1, top=3: push if -1 > -3 → true, push → sum 2. Then a=-4, top=-1: push if -4 > 1 → false, so pop then push: pop -1 → sum 3, push -4 → sum -1, S=(3,-4). Then a=5: push → sum 4, S=(3,-4,5). Then a=-9, top=5: push if -9 > -5 false → pop 5 (sum -1), push -9 → S=(3,-4,-9) sum -10. That's bad. Answer expected 8.

Hmm, so greedy of "one step" isn't enough. Let's reconsider: the known solution to this problem — I recall it involves DP or a monotonic stack idea where you decide greedily at each step: if a_i > 0 push; if a_i < 0, compare with current sum: if current sum... Actually think: the answer for sample 1 is 8 = 3 + 5, achieved by: push 3, push -1, pop (-1), push 5, push -9, pop (-9). Interesting: element -1 is popped at step 3, but the popped element is -1 which was pushed at step 2. Element -9 pushed at step 5 popped at step 6.

So a negative element pushed can be popped later. The structure: pairs (push negative, then pop later).

Key insight: think of it as: for each i, if we choose pop, then that pop removes the last element of S. Alternatively, consider the following: the final S content sum = sum over kept elements. Let's think of DP over "current sum" — too big.

Alternative known solution: Let's think about it as follows. The problem is equivalent to: we process items; state is stack. Claim: there's an optimal solution where the stack is... hmm.

Let me think about a different characterization. Consider operations as a sequence of pushes and pops. Note that pop at step i removes the element pushed most recently that hasn't been popped. Equivalent formulation: Let's define for each i an operation o_i ∈ {P, D}. This is exactly a bracket-like structure but pushes happen at every index too (each index either pushes or pops — not both). So it's like a matching where D at position i matches with the most recent unmatched P.

Actually, note: each index i is either a push or a pop. So we're partitioning indices into push-indices and pop-indices, |pop| ≤ |push|? Not necessarily: pops require non-empty stack, so at any prefix, #pops ≤ #pushes. Also, matching: standard stack matching where each pop matches the most recent unmatched push. And the constraint is on prefixes: #pops in prefix ≤ #pushes in prefix. Wait, but is that exactly the constraint? Yes: the stack is non-empty at a pop iff there's an unmatched push before it, which holds iff in the prefix, #pushes > #pops.

Hmm, but careful: the stack after all ops consists of unmatched pushes, which correspond to the kept elements! But which pushes are unmatched? Standard stack matching: a push is matched if it's popped later. In the sequence, a push at position p is popped when a pop occurs with the stack's top being it. That's exactly the standard matching (like brackets): pushes = '(' and pops = ')'. Then unmatched pushes are exactly the final stack content. Yes!

So problem: choose a sequence of '(' and ')' of length N with prefix condition #')' ≤ #'(' at every prefix, maximizing the sum of A over unmatched '(' positions.

Now maximize sum over unmatched positions. Equivalent: minimize the loss (sum over matched positions), i.e., we want matched positions to have very negative values (or large negatives). Hmm, matched positions are those that get paired.

Let's reformulate: Let M = set of matched positions (paired), U = unmatched. Sum over U = total - sum over M. We want to minimize sum over M. Constraints on M: M must be a valid "balanced-ish" structure: the matching pairs are determined. Given a set of positions designated matched/unmatched with the prefix condition... Actually any choice of a valid bracket sequence determines the matching, and matched positions must be able to pair up: matched positions form a subsequence which is a balanced sequence? Hmm: the matched positions, read in order, form a sequence where the matching is nested/non-crossing. Actually the matched subsequence of a valid bracket sequence (with prefix condition #) ≤ #( at each prefix but final may have excess '(' ) is: the matched positions form a sequence where at every prefix #( ≥ #) and total # of '(' = # of ')' (balanced, since all matched). Wait, in the subsequence of matched positions restricted to matching pairs, the bracket sequence is balanced (equal counts) and satisfies prefix condition #( ≥ #) — yes, because it's a valid bracket sequence (matching pairs). Hmm, is the matched subsequence necessarily balanced at prefix level? The matched subsequence is a subsequence of a balanced-ish sequence where all '(' are matched. Since every matched '(' has a matching ')', the matched subsequence has equal numbers, and prefix condition holds (since prefix condition holds in the original). Yes.

Conversely, any balanced bracket subsequence assignment is realizable: given positions designated with '(' matched or ')' matched forming a valid balanced subsequence, we can make the rest unmatched, and the prefix condition holds. Let's verify: we need overall prefix condition #')' ≤ #'(' for all prefixes in the full sequence. Adding unmatched '(' only helps. The matched part satisfies prefix condition. So yes, feasible.

So: choose a subset of positions to be "matched", forming a valid balanced bracket sequence structure (i.e., we assign some positions as '(' type matched and others as ')' type matched, with matched set forming a balanced sequence in order, meaning: choose a set of pairs, each pair (i<j) with i as '(' and j as ')', nested or crossing — any non-crossing? Since matching is stack-based, pairs are non-crossing). But actually, we don't need the pairs to be consistent with the actual matching determined by other positions... Since unmatched positions can be designated as '(' or ')' arbitrarily? No — unmatched positions: we choose their operation. If it's a push, it's an unmatched '('; there's no other choice (a push either gets popped or not). So the unmatched positions each contribute: if designated push, it's unmatched.

So essentially: choose a set of pairs (i, j), i < j, non-crossing (they can be nested; crossing not allowed since stack matching is non-crossing — but does crossing matter for feasibility? Let's think: we want the set of matched positions to be as bad as possible (very negative sums) — we want to choose which positions get matched to minimize sum. The pairs (i,j) with i matched as '(' and j matched as ')'.

Hmm, but do we need non-crossing? Consider positions i<j<k<l with pairs (i,k) and (j,l) crossing. If we want to designate i as '(' matched, k as ')' matched, j as '(' matched, l as ')' matched — in a stack matching, when j is pushed and later k is popped, the top is j, so k would be matched with j, not i. So crossing isn't realizable. So pairs must be non-crossing (nested or disjoint).

But here's the thing: is non-crossing a real restriction on which sets we can match? Consider we want to match positions {i, j, k, l} all matched (4 positions), with 2 pairs. We need to split into two pairs each with earlier as '(' and later as ')'. Any split works as long as each pair has earlier='(' and later=')'. And nested/disjoint is automatic for pairs formed from 4 positions if we pair (i,k),(j,l) crossing — not allowed. But we could pair (i,j),(k,l) disjoint — allowed. So for a set of even size m, we can always pair them as consecutive disjoint pairs? Pair p1<p2<...<pm; pair (p1,p2),(p3,p4),... disjoint. Each pair has earlier='(' and later=')'. Valid and feasible. But we also need the prefix condition: at each prefix, #( ≥ #). In the matched subsequence, if all pairs are disjoint (i,j) pairs, prefix condition: after p1 '(' count 1, then p2 ')' count 0 — fine. Yes, always fine.

Wait, but the matched subsequence must satisfy the prefix condition overall. If we choose matched set of size m (even) and pair consecutively, the bracket sequence is "()()()..." which satisfies the condition. 

But hold on: the prefix condition also must hold for the FULL sequence including unmatched positions. Unmatched positions: if we make them all pushes, then the full prefix count is fine. But careful: an unmatched position that is a push placed between pairs — in a stack matching, would that push get matched? Let's see: positions: p1 '(' matched with p2 ')'. If there's a push at position q with p1 < q < p2, then at p2's pop, the top is q, so q gets matched instead. That's a problem! But we can just choose q's operation as a pop, or arrange differently. Hmm. So the realizability needs care.

Let's reconsider: the constraint is precisely: choose o_i ∈ {push, pop} with prefix condition; matched = all positions involved in pairs; unmatched = pushes that never get popped... wait, unmatched positions include only pushes? A pop is always matched (it removes something). So matched positions = all pops + the pushes they match. Unmatched = pushes never popped.

So: the number of pops = number matched pushes. Let's re-derive: total positions N. Let U = set of unmatched pushes. The rest N - |U| positions consist of matched pushes and pops, equal counts.

Given a target set U of unmatched pushes: the rest R (in order) must be arranged as a valid sequence where matched pushes and pops alternate appropriately with prefix condition, and all matched. The matching is determined by the stack. Given R = sequence of ops, all positions matched means every push is eventually popped. Since each pop must have non-empty stack: prefix condition and final stack empty for the R subsequence. But careful: unmatched pushes before... hmm, the unmatched pushes interleaved might become the top when a pop occurs, causing it to be matched instead. So we need: for each pop at position j in R, the top of stack (considering all pushes including unmatched ones and unmatched pops... all ops) must be a matched push.

Hmm, so an unmatched push that occurs after a matched push and before a pop would steal the pop. So an unmatched push q must not lie between a matched push and its matching pop. Since unmatched pushes can be nested or outside... In the standard bracket structure: matched pairs form nested structure; an unmatched push inside a matched pair would become matched.

OK this is getting complex but let's use it to derive the greedy/DP. Let's simplify: I recall the actual intended solution. Let me search memory: This is AtCoder ABC 209 problem? Hmm, "ABC 209 E"? No. Maybe it's from ABC 233? Let me think about a simpler characterization.

Alternative approach: Let's think about the maximum sum directly via a different DP. Note the final stack content: sum of kept elements. Let's think about the structure of an optimal solution.

Let's think about small cases and find the pattern.

Observation: A positive element pushed is never harmful? Not necessarily: pushing a positive is always fine — but then later pops... Pops are only used to remove negatives (or elements). Hmm, but a pop at step i is forced? No, we choose. Actually each step we choose push or pop. We never need to pop a positive element? If we pop a positive element, we could instead have not pushed... but the operation at that step is a pop instead of a push. Hmm.

Let's think: we can view: for each step i we either push A_i, or pop. Claim: There's an optimal solution where we only pop negative elements? Suppose a pop removes element with value v > 0 at step i. Alternative: change step i to... we can't push A_i (that step is a pop). Hmm, but we could have changed the decision earlier: at the step where v was pushed, we could have popped instead... but stack might have been empty.

Let me think about the greedy known solution: I now recall this problem: AtCoder ABC 226? Let me just think from scratch about the solution algorithm.

Reformulation: We choose a sequence of ops. Let's think about the final stack from the bottom. Equivalently, think backwards.

Let's define f(i, s) — no.

Let's think about it as: we want to select the kept set (final stack) with max sum. Let's characterize feasible kept sets.

Let k = number of kept elements (final stack size). Positions in the final stack (bottom to top) are indices j_1 < j_2 < ... < j_k.

Constraint analysis: consider the process. At the moment just before pushing j_1... j_1 is pushed at step j_1. Everything before is popped or... Everything before j_1: pushed and popped, except we need stack empty when j_1 is pushed? No! The final stack contains j_1 at bottom, so at the time j_1 is pushed, the stack must be empty (since j_1 is the bottom-most of the final stack, and nothing below it survives). So all steps before j_1 are matched pairs, requiring steps 1..j_1-1 form a balanced sequence, so j_1 - 1 must be even and feasible (e.g., "()()..." works).

Between j_t and j_{t+1}: after j_t pushed, the stack has ... j_t on top. Then steps until j_{t+1}: some pushes and pops, ending with stack top = j_t just before j_{t+1} push. So the ops between j_t and j_{t+1} must, in aggregate, pop everything pushed in that interval (relative to j_t's level). The number of pops in that interval must equal number of pushes in the interval, and prefix condition: #pops ≤ #pushes + ... hmm, need stack never to go below j_t: #pops in any prefix ≤ #pushes in any prefix of that interval? Not exactly: the stack top must remain ≥ j_t, meaning we can't pop j_t, so pops ≤ pushes within the interval at every prefix. So the interval (j_t, j_{t+1}) exclusive... Let interval I = steps in (j_t, j_{t+1}), length L = j_{t+1} - j_t - 1. Condition: ops in I form a balanced sequence (equal pushes and pops) with prefix condition #pops ≤ #pushes at each prefix. This requires L even. Wait, equal counts → L even. Hmm, but is it required? At the time j_{t+1} is pushed, the top must be j_t. So all elements pushed after j_t (during I) must have been popped: #pops in I ≥ #pushes in I; and pops can't exceed pushes+... they can't pop j_t so #pops ≤ #pushes. Hence equal, L even. Similarly for the last segment after j_k: all steps after j_k must pop everything: #pops ≥ #pushes and prefix constraint... After j_k, steps are pushes/pops; at the end the stack top is j_k. So #pops in the suffix ≥ #pushes in the suffix, and prefix constraint that stack never drops below j_k: #pops ≤ #pushes at every prefix. Hmm, at the end: total pops ≥ total pushes... but each prefix has pops ≤ pushes. At the end pops ≥ pushes, combined with prefix condition → total pops = total pushes, and it's balanced. So N - j_k must be even too.

So the conditions: j_1 - 1 even, j_{t+1} - j_t - 1 even for all t, N - j_k even. That means all gaps have the same parity: j_1 odd (j_1 - 1 even → j_1 odd), and each subsequent gap even → j_t all odd indices! And N - j_k even → N ≡ j_k ≡ ... N - j_k even means N and j_k have the same parity → N odd (since j_k odd).

Hmm, that can't be right. Sample 1: N=6 (even), answer kept indices 1 (value 3) and 4 (value 5). Indices 1 and 4: gap 4-1-1 = 2 even, N - j_k = 6 - 4 = 2 even, j_1 - 1 = 0 even. So j_1 = 1 odd, j_k = 4 even. Contradiction with my claim that all j_t are odd.

Let me recheck: between j_1=1 and j_2=4: steps 2,3: push -1, pop -1. That's balanced. Yes L=2 even. Between j_2=4 and end: steps 5,6: push -9, pop. Balanced, length 2. So N - j_k = 2, and j_k = 4. N=6. Hmm so with j_k = 4, N - j_k = 2 even. j_1 = 1, j_2 = 4: parity changes. So my deduction "each subsequent gap even → j_t all odd" — gap 4-1-1=2 even, so j_2 = j_1 + 3 = 4. j_1 + (gap+1) = 1 + 3 = 4. Oh I see, gap+1 can be odd. So gaps must be even means j_{t+1} - j_t = even+1 = odd. So parities alternate. Right, my mistake. So condition: gaps (j_{t+1} - j_t) are odd, j_1 is odd, N - j_k is even.

Wait, but also we need the intermediate segments to be feasible: any segment of even length can be arranged as "push, pop, push, pop..."? But the pushed values matter? No! The ops are chosen freely, and the kept values are the kept indices' values. But wait — the pops remove elements; which values get removed doesn't matter for the final sum since only kept values count. But we need: the pops must remove exactly the non-kept elements. Yes, that's what we set.

But hmm — there's a subtlety: in the segment between j_t and j_{t+1}, if L=0 (consecutive kept indices), that's fine (gap = 1, odd).

Also we need j_1 odd: j_1 - 1 even.

And after j_k: N - j_k even.

Let's double check the last segment: after j_k, ops must pop everything pushed. Segment length L2 = N - j_k. #pushes + #pops = L2, #pops ≥ #pushes (all pushes after j_k get popped) and prefix condition #pops ≤ #pushes (can't pop j_k). Combining at the whole segment: #pops ≥ #pushes and at the end... The prefix condition applied to the entire segment gives #pops ≤ #pushes. So equal → L2 even. ✓.

So feasible kept sets: indices j_1 < ... < j_k with j_1 odd, consecutive differences odd (so parities alternate), and N - j_k even (so j_k ≡ N mod 2).

Check consistency: j_1 odd, each step adds an odd number → j_t ≡ t mod 2... j_t parity = odd parity flips each step: j_t ≡ 1 + (t-1) ≡ t (mod 2) → j_t ≡ t mod 2. And we need j_k ≡ N mod 2 → k ≡ N mod 2. So k ≡ N (mod 2)! Interesting: the number of kept elements has the same parity as N.

Hmm wait, but that's derived assuming kept set determines everything. But also sample 2: N=1, keep index 1 (odd ✓), k=1 ≡ N=1 ✓. Sum -1 ✓.

Sample 1: N=6, k=2 (even ✓), j_1=1, j_2=4, difference 3 odd ✓, j_k=4 ≡ 0, N=6 ≡ 0 ✓. Sum 3+5=8 ✓.

Hmm, but wait: is this characterization complete? Let me double check with a tricky example: N=2, A = [5, -1]. Possible kept sets: k must be even (k ≡ N mod 2 = 0), so k ∈ {0, 2}. k=2: j_1=1 (odd ✓), j_2=2, difference 1 odd ✓, j_k=2 ≡ N=2 mod 2 ✓. Sum = 4. k=0: empty, sum 0. So max = 4. Check: push 5, push -1 → 4 ✓. Good.

N=2, A=[5, -10]: k=2 → sum -5; k=0 → sum 0 (push, pop). Max 0. ✓.

N=3, A = [1, 2, 3]: k must be odd: k=3 (indices 1,2,3, diffs 1,1) sum 6; k=1: j_1 odd, j_1 ≡ N=3 mod 2 → j_1 odd ✓, j_1 ∈ {1,3}: j_1=3 → sum 3. So max 6 ✓.

Another: N=3, A=[-1, 100, -1]. k odd: k=3: sum 98. k=1: j_1 ∈ {1,3}: max(−1, −1) = −1. So max 98. Check: push -1 (sum -1), push 100, push -1 → 98. Yes.

Hmm, but what about the intermediate: is any set of indices with those parity conditions realizable? The intermediate segments have even length and can be arranged as push/pop pairs — but wait, there's a constraint I derived only about counts, but let me double check the realization: in segment between j_t and j_{t+1} of even length L=2m, do "push, pop" m times. Fine. In segment before j_1 of even length: "push, pop" repeated. After j_k: same. So yes feasible.

Hmm, but hold on. Is there an additional subtlety: the pop operation at a step removes the top element — which is fine as long as the stack is non-empty. In segment (j_t, j_{t+1}), we push then pop → stack returns to j_t on top. Fine.

So the answer: choose indices j_1 < j_2 < ... < j_k, k ≡ N mod 2, j_1 odd, consecutive diffs odd, maximizing sum of A_{j_t}. Note the indices are then determined by parities: j_1 odd, j_2 even, j_3 odd, ... j_t ≡ t mod 2, and j_k ≡ N mod 2 automatically given k ≡ N mod 2.

Wait, so essentially: the kept sequence alternates parity: odd, even, odd, even, ... The condition is just k ≡ N (mod 2) with k pairs and j_1 odd... but actually j_1 odd is required and diffs odd.

Hmm, so now we need max sum over such alternating-parity increasing subsequences with k ≡ N mod 2.

Hmm, but is that right? Let me sanity check with a brute force mentally on a small example... Let's do N=3, A=[10, -100, 10]. Possible: k odd. k=3: sum 10-100+10 = -80. k=1: j_1 odd and j_1 ≡ 3 ≡ 1 mod 2 → j_1 ∈ {1, 3} → max 10. So answer 10. Check by hand: push 10 (S=(10)), pop (S empty), push 10 (S=(10)) → sum 10 ✓. Can we do better? Push 10, push -100, pop → S=(10), sum 10. Max 10. ✓.

N=4, A = [10, -100, -100, 10]: k even: k=4: 10-100-100+10 = -180; k=2: pairs (odd, even): j_1 ∈{1,3}, j_2 ∈ {2,4}, j_1<j_2: (1,2): 10-100=-90; (1,4): 10+10=20; (3,4): -100+10=-90. So max 20. Check: push 10, push -100, pop, push -100, pop, push 10 → S=(10)... wait that keeps only 10, k=1 but parity says k must be even. Hmm! Let's re-examine: N=4, ops: push 10 (i=1), push -100 (i=2), pop (i=3) removes -100, push 10 (i=4). Final S = (10) → k=1, but I claimed k ≡ N mod 2 = 0. Contradiction! Let me recheck the derivation.

Ops: i=1 push (j_1 = 1 kept), i=2 push, i=3 pop, i=4 push (kept). Kept indices: 1 and 4. Difference 4-1 = 3, odd ✓. k=2. Sum = 10 + 10 = 20. Oh wait, I said final S = (10) but actually both 10s are kept: S = (10, 10) sum 20. Right — index 4 also keeps 10. So sum 20 ✓ matches.

Good. So k=2 here.

Now the problem reduces to: maximize sum of A over an increasing sequence of indices with alternating parity starting at odd, with count ≡ N mod 2.

Hmm, this is a DP: dp[i][parity][count parity]... Let's define: we pick indices; state: last index, next index must have different parity, and we need total count parity = N mod 2. Note count parity is determined by the last index parity: j_t ≡ t mod 2, so t ≡ j_t mod 2. So count parity = j_k parity = required N mod 2. So the condition k ≡ N mod 2 is equivalent to j_k ≡ N mod 2. And j_1 odd. And alternating parity.

So: maximize sum over increasing sequences with alternating parity, first index odd, last index ≡ N mod 2.

DP: f[i][p] = max sum of an alternating sequence ending at index i where index i has parity p (p = i mod 2, so determined by i)... Hmm, since parity alternates and is determined by position parity, the state is just: last index i, and we need next index of different parity, and final must have parity N mod 2.

Let g[i] = max sum of alternating increasing sequence ending exactly at i. Then g[i] = A_i + max(0, max over j < i with j ≢ i mod 2 of g[j]). Hmm, but also the first index must be odd, and the last index parity must be N mod 2.

So: define G[i] = max sum of a valid alternating sequence ending at i with all indices ≥ 1 and first index odd. Then answer = max over i with i ≡ N mod 2 of G[i]. Also k could be 0 (empty stack, sum 0) if... k=0 requires N even and 0 ≡ N mod 2 ✓. So if N even, answer ≥ 0.

Hmm wait, but if N is even, is k=0 always feasible? Yes (push/pop alternating). And the answer would be at least 0.

But hold on, is the answer necessarily achieved by a nonempty...? If N is odd, k must be odd ≥ 1, so at least one element kept.

Hmm, wait. Let me double check the claim with a potential counterexample via brute force reasoning. Let me brute force small cases mentally... Actually, let me reconsider whether the derived conditions are exactly right, particularly the requirement that between j_t and j_{t+1} the ops form a balanced sequence. Consider the ops between j_t and j_{t+1}: at the moment j_{t+1} is pushed, the stack top must be j_t (since j_{t+1} is directly above j_t in the final stack — wait, is that true? The final stack is j_1 at bottom ... j_k at top. j_{t+1} is directly above j_t. When j_{t+1} is pushed, it goes on top of the then-current stack, whose top must be j_t. Yes since nothing above j_t in the final stack existed before j_{t+1}... Correct.)

OK so conditions hold. Now let me double check the DP with sample 3:
N=20, A = [-14, 74, -48, 38, -51, 43, 5, 37, -39, -29, 80, -44, -55, 59, 17, 89, -37, -68, 38, -16], answer 369.

Let's compute the max alternating-parity subsequence. Indices 1..20. We want increasing indices with alternating parity, starting odd, ending at parity ≡ N=20 even → even index.

Values by index (1-based):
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

We want max sum with alternating parity starting at odd index. Positive values at odd indices: 15 (17), 19 (38). Even indices positives: 2 (74), 4 (38), 6 (43), 8 (37), 11 (80) — wait 11 is odd. Let me list odd indices: 1(-14),3(-48),5(-51),7(5),9(-39),11(80),13(-55),15(17),17(-37),19(38). Even: 2(74),4(38),6(43),8(37),10(-29),12(-44),14(59),16(89),18(-68),20(-16).

Alternating starting odd, ending even: sequence odd < even, odd < even < odd < even...

Max: pick 11(80), then 14(59), then 16(89)? 11 odd, 14 even, 16 even — no, 14 and 16 both even, not alternating. Let's think: 11 (odd, 80), 14 (even, 59), then next must be odd >14: 15 (17), then even >15: 16 (89) → sum 80+59+17+89 = 245. Then continue: odd >16: 17(-37), even 18(-68), odd 19(38), even 20(-16). Adding 19 gives 245+38 = 283 (ending at 19 odd — but we need to end even). Add 19 then 20: 283-16 = 267 < 283... but must end even: 19 odd then 20 even → ending even: 283 - 16 = 267. Hmm, that's less. Let's find 369.

Let's search better: maybe start at 7(5)? Let's consider the best: choose alternating subsequence with max sum. Let's compute DP.

Let me define for each index i, best[i] = max sum ending at i (starting at odd). Then answer = max best[i] for even i (and 0 if N even — N=20 even, so also empty = 0).

best[1] = -14 (odd start).
For even i: best[i] = A_i + max(0, max over odd j<i best[j]) — wait, must the sequence ending at i include i as the last with the previous odd? Yes: best[i] = A_i + max(0, max_{odd j < i} best[j]).
For odd i > 1: best[i] = A_i + max(0, max_{even j < i} best[j]).
best[1] = -14.
best[2] = 74 + max(0, best[1]=-14) = 74 + 0 = 74.
best[3] = -48 + max(0, best[2]=74) = 26.
best[4] = 38 + max(0, best[1], best[3]=26) = 38+26 = 64.
best[5] = -51 + max(0, 74, 64) = -51+74 = 23.
best[6] = 43 + max(0, max odd best so far: -14, 26, 23 → 26) = 43+26 = 69.
best[7] = 5 + max(0, best[2]=74, best[4]=64, best[6]=69 → 74) = 79.
best[8] = 37 + max(0, max odd best: -14,26,23,79 → 79) = 116.
best[9] = -39 + max(0, 116) = 77.
best[10] = -29 + max(0, 79) = 50. (odd bests: -14,26,23,79,77 → 79)
best[11] = 80 + max(0, 116) = 196.
best[12] = -44 + max(0, max odd best: 196) = 152.
best[13] = -55 + max(0, max even best: 152) = 97.
best[14] = 59 + max(0, max odd best: 196) = 255.
best[15] = 17 + max(0, 255) = 272.
best[16] = 89 + max(0, max odd best: 272) = 361.
best[17] = -37 + max(0, 361) = 324.
best[18] = -68 + max(0, max odd: 324) = 256.
best[19] = 38 + max(0, 361) = 399.
best[20] = -16 + max(0, max odd best: 399) = 383.

Answer = max over even i of best[i] = max(74, 64, 69, 116, 50, 152, 255, 361, 256, 383, 0) = 383. But expected 369! So my characterization is wrong, or my DP/parity reasoning is off.

Hmm. Expected answer 369. Let me reconsider.

369 = ? Let's see: maybe 361 + 8? Or 399 - 30? Let's reconsider the feasibility conditions.

Hmm, maybe I mis-derived. Let me re-derive the condition between j_t and j_{t+1} more carefully — maybe the ops there don't need to be balanced but need something else? Let's re-examine with a concrete potential counterexample.

Wait, maybe I should reconsider: maybe the final stack's elements aren't necessarily pushed in the way I think — the final stack is what it is; j_1 < j_2 < ... < j_k are the indices in bottom-to-top order. Since stack order is push order, indices are increasing ✓.

Condition: when j_{t+1} is pushed, the top must be j_t. Yes.

So between j_t and j_{t+1}, all pushes after j_t must be popped before j_{t+1} push. Number of pops ≥ number of pushes in the open interval (j_t, j_{t+1}), and #pops ≤ #pushes (never pop j_t) → equal → even length. Hmm, that seems right.

Wait, but there's a subtlety: could a pop occur that pops j_t and then... no, j_t must survive.

Hmm, unless j_t is pushed, popped, and pushed again? No, each index has exactly one operation.

So the parity conditions seem right: gaps odd, j_1 odd, N - j_k even. Let me verify with sample 3: expected 369. Let's find an alternating sequence summing to 369 that satisfies constraints... My DP found 383 which exceeds the expected answer, so something's wrong. Let me recompute the DP: maybe I made an arithmetic error, or the constraints are stricter.

Actually wait. Let me recheck: is j_1 required to be odd? The ops before j_1: at the time j_1 is pushed, the stack must be empty (j_1 at bottom of final stack). All ops before j_1 are pushes and pops, and the stack must be empty at the end of that prefix. Stack empty means #pops = #pushes in that prefix → j_1 - 1 even → j_1 odd ✓.

Hmm, so let me recompute the DP for sample 3 carefully. Actually let me double check the values.

A = [-14, 74, -48, 38, -51, 43, 5, 37, -39, -29, 80, -44, -55, 59, 17, 89, -37, -68, 38, -16]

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

Sum of all = let's compute: -14+74=60; 60-48=12; 12+38=50; 50-51=-1; -1+43=42; 42+5=47; 47+37=84; 84-39=45; 45-29=16; 16+80=96; 96-44=52; 52-55=-3; -3+59=56; 56+17=73; 73+89=162; 162-37=125; 125-68=57; 57+38=95; 95-16=79. Total 79.

Expected 369. Hmm, 369 = ? Let's think: maybe sum of positive values at certain positions. Positive values: 74 (2), 38 (4), 43 (6), 5 (7), 37 (8), 80 (11), 59 (14), 17 (15), 89 (16), 38 (19). Sum of all positives = 74+38+43+5+37+80+59+17+89+38 = let's compute: 74+38=112; +43=155; +5=160; +37=197; +80=277; +59=336; +17=353; +89=442; +38=480. So 480. Expected 369 = 480 - 111. Hmm.

My DP's best: 383 at index 20. Let's trace: best[20] = -16 + best[19]=399 → 383. best[19] = 38 + best[16]=361 → 399. best[16] = 89 + best[15] = 272 → 361. best[15] = 17 + best[14] = 255 → 272. best[14] = 59 + best[11] = 196 → 255. best[11] = 80 + best[8] = 116 → 196. best[8] = 37 + best[7] = 79 → 116. best[7] = 5 + best[2] = 74 → 79. best[2] = 74.

So sequence: 2 (74), 7 (5), 8 (37), 11 (80), 14 (59), 15 (17), 16 (89), 19 (38), 20 (-16). But wait — parities: 2 even, then 7 odd, 8 even, 11 odd, 14 even, 15 odd, 16 even, 19 odd, 20 even. But the sequence must START at an odd index! I set best[2] = 74 with max(0, best[1]) which incorrectly allows starting at even index 2. Right! The first index must be odd. My DP allowed starting at any index.

So correct DP: best[i] for odd i: best[i] = A_i + max(0, max over even j<i best[j]) for i > 1, and best[1] = A_1. For even i: best[i] = A_i + max(0, max over odd j<i best[j]).

Let's redo:
best[1] = -14.
best[2] = 74 + max(0, best[1] = -14) = 74.
best[3] = -48 + max(0, 74) = 26.
best[4] = 38 + max(0, best[1], best[3] = 26) = 64.
best[5] = -51 + max(0, best[2], best[4] = 74) = 23.
best[6] = 43 + max(0, max odd best: -14, 26, 23 → 26) = 69.
best[7] = 5 + max(0, 74, 64, 69 → 74) = 79.
best[8] = 37 + max(0, max odd: -14,26,23,79 → 79) = 116.
best[9] = -39 + max(0, 116) = 77.
best[10] = -29 + max(0, max odd: 79, 77 → 79) = 50.
best[11] = 80 + max(0, 116) = 196.
best[12] = -44 + max(0, max odd: 196) = 152.
best[13] = -55 + max(0, 152) = 97.
best[14] = 59 + max(0, max odd: 196) = 255.
best[15] = 17 + max(0, 255) = 272.
best[16] = 89 + max(0, max odd: 272) = 361.
best[17] = -37 + max(0, 361) = 324.
best[18] = -68 + max(0, max odd: 324) = 256.
best[19] = 38 + max(0, 361) = 399.
best[20] = -16 + max(0, max odd: 399) = 383.

Same as before, but now index 2's best is invalid as a start? No wait: best[2] = 74 requires a preceding odd index or being the start. The start must be odd. So best[2] should be -inf unless there's an odd j<2 with... best[1] = -14, so best[2] = 74 + (-14)?? Hmm no: best[2] = A_2 + max over valid predecessors: predecessor must be odd index j<2, i.e., j=1, and best[1] = -14 (must be included since if we end at 2 the sequence is 1,2 — we can't "skip" index 1; the sequence ending at 2 either is just [2] (invalid, since first index must be odd) or [1,2]).

So the DP as I wrote (with max(0, ...)) is wrong for even i: for even i, we must include an odd predecessor (can't start at even i). Let me redo:

Define best[i] = max sum of alternating valid sequence (start odd, alternating) ending at i.
best[1] = A_1 = -14.
best[2] = A_2 + best[1] = 74 - 14 = 60. (must have odd predecessor)
best[3] = A_3 + max(0, max_{even j<3} best[j]) = -48 + max(0, 60) = 12.
best[4] = 38 + max(0, best[1]=-14, best[3]=12) → wait for even i, must include an odd predecessor: best[4] = 38 + max(best[1], best[3]) = 38 + max(-14, 12) = 50.
best[5] = -51 + max(0, max_{even j<5} best[j] = 60, 50 → 60) = 9.
best[6] = 43 + max(best[1], best[3], best[5]) = 43 + max(-14, 12, 9) = 55.
best[7] = 5 + max(0, best[2]=60, best[4]=50, best[6]=55 → 60) = 65.
best[8] = 37 + max(best[1], best[3], best[5], best[7]) = 37 + max(-14,12,9,65) = 102.
best[9] = -39 + max(0, 102) = 63.
best[10] = -29 + max(best odd so far: -14,12,9,65,63 → 65) = 36.
best[11] = 80 + max(0, best evens: 102, 36 → 102) = 182.
best[12] = -44 + max(odds: 182) = 138.
best[13] = -55 + max(0, evens: 138) = 83.
best[14] = 59 + max(odds: 182) = 241.
best[15] = 17 + max(0, 241) = 258.
best[16] = 89 + max(odds: 258) = 347.
best[17] = -37 + max(0, 347) = 310.
best[18] = -68 + max(odds: 310) = 242.
best[19] = 38 + max(0, 347) = 385.
best[20] = -16 + max(odds: 385) = 369. ✓ 

Answer = max over even i (since N=20 even, last index must be even) = max(60, 50, 55, 102, 36, 138, 241, 347, 242, 369, and 0 for empty) = 369 ✓ 

So the characterization is correct: alternating parity, start odd, end ≡ N mod 2, k ≡ N mod 2 (equivalently).

Hmm wait, but I should double check the "k ≡ N mod 2" more carefully, and also whether there might be additional constraints I'm missing that this DP would violate... but sample 3 matched exactly (369), and sample 1: let's verify with DP.

Sample 1: N=6, A = [3, -1, -4, 5, -9, 2]. Last index must be even (N=6 even), start odd.
best[1] = 3.
best[2] = -1 + best[1] = 2.
best[3] = -4 + max(0, best[2]=2) = -2.
best[4] = 5 + max(best[1]=3, best[3]=-2) = 8.
best[5] = -9 + max(0, max evens: 2, 8 → 8) = -1.
best[6] = 2 + max(odds: 3, -2, -1 → 3) = 5.
Answer = max over even indices and 0 (empty): max(2, 8, 5, 0) = 8 ✓ matches sample 1.

Sample 2: N=1, A=[-1]. N odd → last index odd. best[1] = -1. Answer = -1 ✓.

The DP works. Now let me double check the derivation once more for the case where the answer might allow ending at odd index when N is odd... yes handled.

Hmm, wait. But I should double-check the feasibility claim in a tricky situation: what if k must be ≥1 but all gaps... e.g., N=2, keep only index 1? Then N - j_k = 2-1 = 1 odd → infeasible. Indeed: push A_1, then step 2 must be push or pop; if pop, S empty, k=0; if push, k=2. So k=1 infeasible ✓. And my condition k ≡ N mod 2 captures that.

Now let's also double check with brute force in my head on a small case: N=3, A = [100, -1, -1]. Conditions: k odd. Options: k=1: j_1 odd, j_1 ≡ N=3 mod 2 → odd: j_1 ∈ {1,3}: best = 100. k=3: 100-1-1=98. So answer 100. Check: push 100, pop, push -1 → S=(-1) sum -1. Hmm, that gives -1. Push 100, push -1, pop → S = (100) sum 100 ✓ (k=1 with j_1=1... wait, j_k = 1 here and N=3, N - j_k = 2 even ✓, k=1 odd ✓, j_1 = 1 odd ✓). Sum 100 ✓. Good.

Now the DP formulation: We need max over valid sequences. Simplify:

Let E = max over odd j ≤ i of best[j], O = max over even j ≤ i of best[j], with -inf for non-existent, and for even i we can't start, for odd i we can start (max with 0 as "sequence starts here").

Implementation:
best_odd = -inf, best_even = -inf.
For i from 1 to N (1-indexed):
  if i odd:
     prev = best_even (max over even indices before i)
     val = A[i] + max(0 if prev is -inf else prev ... ) → val = A_i + max(0, prev) where prev = -inf means only A_i (start). Careful: max(0, -inf) = 0 fine.
     best_odd = max(best_odd, val)
  else:
     prev = best_odd
     val = A_i + prev (prev must not be -inf; if i == 2, prev = best[1] exists). For i even, there's always an odd index before (i-1 ≥ 1 odd), so best_odd ≠ -inf.
     best_even = max(best_even, val)
Answer = best_even if N even else best_odd.

Wait, for N even, also consider the empty stack (k=0) → 0. Since k=0 requires N even ✓. So answer = max(best_even, 0).

Hmm, but careful: for N even, is the empty stack always allowed? Yes, alternating push/pop. And 0 as an option.

Actually hold on: for N even, could best_even be less than 0 always? Then answer 0.

Let me also double check: for N odd, k odd ≥ 1, so answer = best_odd (must be non-empty). ✓.

Let me now verify the theory once more with an independent brute-force check on a few small random cases mentally... risky. Let me instead do a more rigorous argument for the feasibility direction: given indices j_1<...<j_k with j_1 odd, consecutive gaps odd, N - j_k even, we construct ops: before j_1: pairs (push, pop) — that's (j_1 - 1)/2 pairs ✓ since j_1-1 even. Between j_t and j_{t+1}: gap-1 steps, gap odd → gap-1 even → (gap-1)/2 pairs of (push,pop) ✓. After j_k: (N - j_k)/2 pairs ✓. All valid: each pair pushes some element (which is not kept) then pops it. Stack never empty at pop since the pushed element is on top. ✓. And kept elements are j_1..j_k ✓.

Necessity: shown above ✓ (j_1 odd, gaps odd, N-j_k even).

Great, the characterization is solid. But wait — one more check on necessity: I assumed that the ops in the interval (j_t, j_{t+1}) must have equal pushes and pops. Also, we need each op to be push or pop — yes. ✓

Now also double check: is it possible for the final stack to have elements in an order not corresponding to increasing indices? No, stack = push order.

Now, hmm, but hold on. Let me reconsider the necessity argument for the last segment once more: after j_k, the stack top must be j_k at the end. So all elements pushed after j_k must be popped. But could a pop pop j_k and then... no, j_k survives. But also: pops in the suffix — at the end, stack = (..., j_k). So the number of pops = number of pushes in the suffix + (nothing else). Because final stack equals the stack right after j_k's push (which is: stack contains j_1..j_k, top j_k). Actually the stack after j_k is pushed has size k. At the end it must have size k too, and the pops in suffix must be matched with pushes in suffix (since stack can't drop below k... hmm, actually stack could drop below k if j_k were popped, but it isn't). So yes #pops = #pushes → even length ✓.

So the algorithm is O(N). Let's code it.

import sys
def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    NEG = float('-inf')
    best_odd = NEG  # for odd indices (1-based)
    best_even = NEG
    for i in range(1, n+1):
        v = a[i-1]
        if i % 2 == 1:
            prev = best_even
            val = v + (prev if prev > 0 else 0)  # careful with -inf
            if val > best_odd: best_odd = val
        else:
            val = v + best_odd
            if val > best_even: best_even = val
    if n % 2 == 0:
        print(max(best_even, 0))
    else:
        print(best_odd)

Careful with -inf comparisons: prev could be NEG (float). v + (prev if prev > 0 else 0) — if prev is NEG (negative inf), prev > 0 is False → use 0 ✓. Good. But to avoid float, use a sentinel like -10**18.

Let's use NEG = -(10**18). Then for odd i: prev = best_even; if prev <= -10**17 treat as 0: val = v + max(prev, 0) works fine since prev negative huge → max gives 0 ✓. For even i: val = v + best_odd; best_odd is always set for i ≥ 2 (index i-1 ≥ 1 odd) ✓.

Edge: N=1: odd, print best_odd = a[0] ✓.

Let me double check the max(prev,0) with NEG: NEG = -10^18, v up to 1e9 → fine, no overflow issues in Python.

Also for even i, using best_odd which might be NEG if... i=2 → best_odd set at i=1 ✓.

Let me also sanity-check a brute-force test mentally for N=2 with A=[-5,-3]: n even → answer = max(best_even, 0). best_even = A_2 + best[1] = -3 + -5 = -8. max(-8, 0) = 0 ✓ (push, pop → empty, sum 0). Good.

N=4, A = [-5,-3,-2,-1]: best[1]=-5, best[2]=-3-5=-8, best[3]=-2+max(0,-8)= -2, best[4]=-1+max(-5,-2)= -3. answer = max(-3, 0) = 0 ✓ (push,pop,push,pop).

Let me also verify one more nontrivial case by brute force: N=3, A=[-1, -2, 10]. n odd → best_odd. best[1] = -1. best[2] = -2 + (-1) = -3. best[3] = 10 + max(0, best[2]=-3) = 10. Answer 10. Check by hand: push -1, push -2, pop → S=(-1); then push 10 → S = (-1, 10) sum 9. Or: push -1, pop, push 10 → S=(10) sum 10 ✓. Or push -1, push -2, ... we need step3 = push 10 → sum 7, or pop → S=(-1) sum -1. So max 10 ✓.

Another: N=4, A=[-1,10,10,-1]: n even. best[1] = -1; best[2] = 10 - 1 = 9; best[3] = 10 + max(0, 9) = 19; best[4] = -1 + max(best[1]=-1, best[3]=19) = 18. answer = max(18, 0) = 18. Check: keep indices 1,3,4? No—must alternate parity and end even: [1,3,4]? 3 and 4 consecutive — gaps: 3-1=2 even ✗. Our answer 18 corresponds to sequence ending at 4: best[3]=19 (which is 3 + ... let's trace: best[3] = 10 + best[2]=9 → sequence [1,2,3]: -1+10+10=19 ✓ indices 1,2,3 alternating ✓ gaps 1,1 ✓), then [1,2,3,4]: 18 ✓ gaps 1,1,1, N - 4 = 0 even ✓. Sum = -1+10+10-1 = 18 ✓. Could we do better? Keep {1,2,3,4} = 18. Keep {2,3,4}? start must be odd. Keep {1,4}? gap 3 odd ✓, j_1=1 odd ✓, N-j_k = 0 even ✓ → sum -2. Keep {3,4}: start odd 3 ✓, gap 1 ✓ → 10-1=9. Keep {1,3,4}? gap 2 even ✗. So 18 is max ✓.

Great. Now write the code.

Final code:

import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    NEG = -(1 << 62)
    best_odd = NEG
    best_even = NEG
    for i in range(n):
        v = a[i]
        pos = i + 1
        if pos & 1:
            prev = best_even if best_even > 0 else 0
            val = v + prev
            if val > best_odd:
                best_odd = val
        else:
            val = v + best_odd
            if val > best_even:
                best_even = val
    if n % 2 == 0:
        ans = max(best_even, 0)
    else:
        ans = best_odd
    print(ans)

main()

Wait: for odd pos, prev = best_even if best_even > 0 else 0 — best_even might be NEG → 0 ✓.

Double-check even case: best_odd always set when processing an even position (since position i-1 ≥1 is odd and was processed) ✓.

Done.
</thinking>

## Analysis

Think of each step as either a **push** or a **pop** (a pop removes the top element). The final stack holds some elements, pushed at indices $j_1 < j_2 < \dots < j_k$.

**Necessary and sufficient conditions for a kept set:**

- When $j_1$ is pushed the stack must be empty ⇒ steps before $j_1$ are a balanced push/pop sequence ⇒ $j_1-1$ is even ⇒ **$j_1$ is odd**.
- When $j_{t+1}$ is pushed, the top must be $j_t$ ⇒ between them every pushed element is popped, and $j_t$ is never popped ⇒ equal pushes/pops ⇒ **gap $j_{t+1}-j_t$ is odd**.
- After $j_k$ everything pushed must be popped and $j_k$ never popped ⇒ **$N-j_k$ is even**.

(Conversely any such set is realizable: use "push,pop" pairs in each even-length gap.)

So the parities alternate: odd, even, odd, …, and $j_k \equiv N \pmod 2$.

**DP:** let `best_odd` / `best_even` be the best sum of a valid alternating sequence ending at the last processed odd/even index.

- odd position $i$: `best_odd = max(best_odd, A_i + max(0, best_even))` (may start here)
- even position $i$: `best_even = max(best_even, A_i + best_odd)` (must have an odd predecessor, which always exists)

Answer: `best_even` if $N$ even (also the empty stack, i.e. 0, is allowed then), otherwise `best_odd`.

Verified against all three samples (369 for sample 3, 8 for sample 1, −1 for sample 2).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))

    NEG = -(1 << 62)
    best_odd = NEG
    best_even = NEG

    for i in range(n):
        v = a[i]
        pos = i + 1
        if pos & 1:
            prev = best_even if best_even > 0 else 0
            val = v + prev
            if val > best_odd:
                best_odd = val
        else:
            val = v + best_odd
            if val > best_even:
                best_even = val

    if n % 2 == 0:
        ans = best_even if best_even > 0 else 0
    else:
        ans = best_odd

    sys.stdout.write(str(ans) + "\n")

main()
```