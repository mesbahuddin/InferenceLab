<thinking>
Classic stack problem: greedily, when pushing, if there's a previous element with smaller value, pop it. Then at the end, sum all remaining elements.

Wait, is that correct? Standard solution: use a stack, when new element A_i, while stack not empty and top < A_i, pop (deleting them) then push A_i. This maximizes sum? Let's think.

Actually the known solution: maintain stack; when appending a_i, pop while stack top < a_i, then push. This greedy is optimal because keeping a smaller element on the bottom of a larger one is never better — if the smaller element stays, it can only... Hmm, let's think more carefully.

The final set of remaining elements is a subsequence-like structure. Claim: the answer equals the greedy result. The greedy: keep stack in strictly decreasing order. When we push a_i, all elements smaller than a_i above it get deleted, which increases the sum by (a_i - sum of deleted ones)... Actually it removes negative-ish contributions.

Standard argument: Suppose in an optimal solution, at some point element x is below element y with x < y, and both remain at the end. Then removing x increases the sum by |x| > 0... but can we remove x? x is under y, so we'd need to delete y too. Hmm, but deleting both x and y and re-appending y... The operations: we can only delete from the end. So order matters.

Let me think about the standard AtCoder problem. This is ABC ... "Max Sum of Sequence"? Actually let me recall: AtCoder ABC 253? Hmm. Let me think: it's ABC "Sum of lengths"? Let me just reason.

Consider the stack after processing all elements greedily — strictly decreasing from bottom to top. Claim optimal.

Proof sketch: Any achievable final state S is determined by which indices are appended and remain. There's a constraint structure. Consider an optimal final stack S = (b_1, ..., b_k). Greedy stack has same size? Hmm.

Alternative known solution: The final stack elements, going from bottom: it's known that the greedy is: maintain a decreasing stack. Answer = sum of stack. Let me verify with sample 1: 3 -1 -4 5 -9 2.
- push 3: [3]
- push -1: top 3 > -1, so push: [3,-1]
- push -4: [3,-1,-4]
- push 5: pop -4, pop -1, pop 3 (all < 5), stack empty, push 5: [5]
- push -9: [5,-9]
- push 2: pop -9, push 2: [5,2]. Sum = 7. But answer is 8!

Hmm, greedy gives 7 but expected 8. So the greedy of "pop while top < a_i" is wrong here. Because deleting elements removes potential... wait but in greedy, popping -4, -1, 3 and pushing 5 gives [5], sum 5. Then [5,-9] then pop -9 push 2 → [5,2] sum 7. Optimal is [3,5] sum 8. So the last push of 2 shouldn't pop -9? Actually optimal: append 3, -1, delete -1, append 5, append -9, delete -9 → [3,5] = 8.

So the greedy needs correction. Hmm. So we need a different approach: the constraint is the stack structure. Let's think about which final stacks are achievable.

This is AtCoder ABC 258? Let me think about the actual problem. Actually I recall this problem: ABC 268? Hmm. Let me think about DP.

Think of it as: the sequence of operations. The final stack consists of certain indices i_1 < i_2 < ... < i_k that are appended and never deleted. The constraint: each element in the final stack must be "protected" — an element appended at position i_j must be deleted after any element that comes after it and before it... Let's formalize.

Think of the matched brackets: append = open, delete = close. Stack discipline. An element appended at index i remains at the end iff its matching close never occurs.

Let's think about the condition for a subset of indices to be "survivors". Suppose survivors are at indices i_1 < ... < i_k. Between i_j and i_{j+1}, all other appended elements must be deleted. That's fine as long as they're above i_j — yes they are. So any appended element after i_j and before i_{j+1} can be pushed and popped. That's fine.

But after i_k, we can append more elements and delete them, fine. And between i_j and i_{j+1}: after i_j is pushed, we push elements and pop them back to the state after i_j, then push i_{j+1}. Fine. So any subset works?? Wait, but the last element: N=1, A=-1: we must append, so S = [-1], sum -1. That's consistent.

Hmm, so with any subset achievable, answer would be: sum of all positive... no wait. Let's check: sample 1: choose survivors {3, 5} → 8. Could we do better? Any subset sum max: 3+5+2 = 10? Is that achievable? Elements 3 (i=1), 5 (i=4), 2 (i=6). Between i=1 and i=4: we have -1 (i=2), -4 (i=3): push -1, push -4, delete -4, delete -1. Then push 5, then -9 push and delete, then push 2. Stack = [3,5,2] sum 10. But expected answer is 8! So not any subset is achievable.

Ah, the constraint: you must perform exactly one operation for each i. So if we choose append at i, we must append A_i. We cannot choose to skip. So for each i, either append A_i (and it enters the stack), or delete top.

So: every index is either a push (with its value entering stack) or a pop. So the total number of pushes = ... and the final stack size = pushes - pops = 2k - N... wait pushes + pops = N, and final size = pushes - pops. So final size = 2*pushes - N, which has the same parity as N. Also pushes ≥ pops at every prefix (stack nonneg) — well, pops can only happen when stack non-empty.

So we need: choose a subset of indices to push, complement pop, such that at every prefix #push ≥ #pop, and final stack = sum of pushed values that remain.

Hmm, the remaining ones: an element pushed at i remains iff no later pop matches it. Since pops are matched to the most recent unmatched push.

Let's reconsider: with N=6 and pushing 1,4,6 (3 pushes) and pops at 2,3,5 (3 pops): total pops = 3 > pushes at prefix? prefix: push(1)=1, pop at 2 (stack has 1) ok, pop at 3 (stack has 3) ok, push at 4, pop at 5, push at 6. Final stack size = 3-3 = 0. Right, so I mis-assigned: pushes are 1,4,6 = 3, pops are 2,3,5 = 3, so all 3 pushed get popped. In my earlier description, after i=1 push 3, then i=2 push -1, i=3 delete... I made an error.

OK so now, structure: We need to select a set of push indices. The elements that survive to the end are the last (final size) unmatched ones. Given the push/pop pattern, the final stack consists of the last m pushes in some order... Specifically, the final stack contains the pushes that were never popped, which are the "last" ones in the matching sense.

Let me think about DP. Let's define state = current stack depth? That's O(N^2) at least... but with values.

Alternative known approach: I recall this problem now — AtCoder ABC 253? Hmm, let me think: "ABC 258 E"? Let me think about a clean solution.

Let's think differently. Total sum of pushes minus sum of deleted values... Hmm.

Let me think about the structure: Suppose the final stack size is m. Then pushes = (N+m)/2, pops = (N-m)/2.

Observation: The final answer — think of the greedy from a different angle: the stack, we want the final stack to contain large values.

Let me think about which sets can be the final stack. Claim: a set of indices {i_1 < ... < i_m} is the final stack iff:
1. Between consecutive survivors, all elements are popped, meaning the number of elements strictly between i_j and i_{j+1} ... Each element between i_j and i_{j+1} is pushed and popped (a matched pair uses 2 indices) — but they must be matched. Also, all indices between i_j and i_{j+1}: those not in {i_j, i_{j+1}} are... hmm, they could be either pushed and popped, or popped matched to something earlier? No — anything popped between i_j and i_{j+1} must match a push after i_j (since stack was cleared of things below? no, i_j is still there). Actually between i_j and i_{j+1}, the stack depth is exactly 1 (containing b_j) — no wait, it could be deeper if elements are pushed and not yet popped. But all elements pushed between i_j and i_{j+1} other than i_{j+1} itself must eventually be popped, and their matching pop must also be between i_j and i_{j+1} (since after i_{j+1} is pushed, the stack contains them below). So yes: in the interval (i_j, i_{j+1}) exclusive, every index is a push matched with a pop, both inside that interval. Hence the number of indices strictly between i_j and i_{j+1} is even. So i_{j+1} - i_j is odd.

2. Similarly for the beginning: indices 1..i_1 - 1 must all be pushed-popped pairs (since stack is empty before i_1, each element pushed before must be popped before i_1... because they'd be below i_1 otherwise). Wait, could an element pushed before i_1 remain below? No, i_1 is the bottom-most survivor. So all of 1..i_1-1 form matched pairs: i_1 - 1 must be even, i.e., i_1 is odd.

3. After i_m: all indices i_m+1..N are pushed and popped, so N - i_m must be even, i.e., i_m ≡ N (mod 2).

Also, within those pairs, any arrangement works: push, pop, push, pop... Actually we need each push matched with a later pop, all inside the interval — any pairing where a push is followed by a pop before the next push works: push,pop,push,pop,... So yes, any interval of even length can be filled as alternating push/pop.

Wait but also we need the whole thing valid: total. So conditions: i_1 odd, N - i_m even, and all gaps odd. Since i_1 odd and each gap odd, i_m parity = odd + odd*(m-1) = parity of m. And N - i_m even means i_m ≡ N mod 2. So m ≡ N (mod 2).

Hmm wait, let me double check with sample 1: N=6. Survivors {3,5} indices 1 and 4. i_1=1 odd ✓. Gap 4-1=3 odd ✓. N - i_m = 6-4 = 2 even ✓. m=2, N=6, both even ✓. Sum 3+5=8.

Can we get {1,4,6} (3,5,2)? i_1=1 odd ✓, gap 3 odd ✓, gap 6-4=2 even ✗. So not allowed. Good.

{1,4}: 8. {1}: 3? i_m=1, N-i_m=5 odd ✗. Hmm, so with only index 1 surviving: pushes = (6+1)/2 which isn't integer... m must have same parity as N=6, so m even. So m=1 not allowed anyway.

Max: Let's find best: choose subset with those conditions. E.g., {1,4} = 8, {3? } Let's brute force: indices 1..6 with values 3,-1,-4,5,-9,2. Conditions: i_1 odd, gaps odd, i_m ≡ N ≡ 0 mod 2, m even.

Options m=2: i_1 odd, i_2 = i_1 + odd → i_2 even ✓ (automatically), and i_2 ≤ 6. Pairs: (1,4): 3+5=8; (1,6): 3+2=5; (3,4)? i_1=3 odd, i_2=4: -4+5=1; (3,6): -4+2=-2; (1,2)? gap 1 odd: 3 + (-1) = 2; (5,6): -9+2=-7; (3,4) etc. Best 8.
m=4: i_1 odd, all gaps odd: e.g., (1,2,3,4): 3-1-4+5=3; (1,4,5,6): 3+5-9+2=1; (1,2,5,6): 3-1-9+2=-5; (3,4,5,6): -4+5-9+2=-6; (1,4,5,6)=1. Best m=4 = 3.
m=6: all: 3-1-4+5-9+2 = -4.
So max = 8 ✓.

Great, so now the problem: choose indices i_1 < i_2 < ... < i_m with i_1 odd, i_{j+1} - i_j odd, N - i_m even, maximizing sum of A_{i_j}. Note the constraints imply i_1 odd, i_m ≡ N mod 2, m ≡ N mod 2, all gaps odd.

Let's transform: define positions. Since all gaps are odd, the parity alternates: i_1 odd, i_2 even, i_3 odd, ... i_j has parity of j (i_1 odd = parity 1). So i_j ≡ j mod 2. And i_m ≡ N mod 2 → m ≡ N mod 2 ✓ automatically consistent.

Now consider transformation: map odd index j (1-indexed) to odd position 2t-1... Let's define: for odd index 2t-1, it's the t-th odd number. For even index 2t, t-th even number.

Let's define a new array where we pick, from each "pair" of consecutive indices? Hmm. Alternative: think of it as choosing a subset such that positions alternate parity. Let's think of DP over indices with state = chosen or not... but the gap constraint "odd" means consecutive chosen indices have different parity, and chosen indices at odd positions and even positions.

Let me define b_j = A_{i_j}. Since i_j ≡ j (mod 2), we can reindex: Let's define for the chosen sequence, position parity alternates. Let's map each index p to a "slot": if p is odd, p = 2s-1 (s = (p+1)/2); if p even, p = 2s (s = p/2). Then chosen indices: i_1 odd → slot s_1 in odd-family; i_2 even → slot s_2 in even-family, with i_2 > i_1 → 2 s_2 > 2 s_1 - 1 → s_2 ≥ s_1. Hmm, gaps odd means i_2 - i_1 odd, which is automatic given parities differ. So the condition is just: chosen indices alternate parity, starting with odd, ending with parity ≡ N mod 2.

So: choose indices alternately in odd/even positions. So we can think of it as: we choose a set of odd positions o_1 < o_2 < ... and even positions e_1 < e_2 < ... alternating.

Hmm, let's re-parametrize: Let's pair up positions (1,2), (3,4), (5,6), ... If chosen indices alternate parity, then within each pair at most... hmm, not exactly, since we could choose both 1 and 2 (odd then even) or 2 and 3, etc.

Let's do DP: process indices left to right, state: whether the last chosen index is odd or even (or none chosen yet, requiring next to be odd). Then DP with N states × 2 — but we need to maximize sum which is trivially additive. DP: dp[p][s] = max sum of chosen indices ≤ p where the last chosen index (if any) has parity s and ... but we also need to know... Actually the constraint only involves consecutive chosen indices' parity. So DP is easy: dp_even[p] = max sum with last chosen index = p (p even) or dp_odd[p]. But O(N) states with transitions to all previous of opposite parity → O(N^2). Need optimization.

dp_odd[p] = A_p + max(sum over: 0 (start) or dp_even[q] for q < p). Since q < p and q even, we want max over even q < p of dp_even[q], which is a prefix max. Similarly dp_even[p] = A_p + max(0-ish... must have an odd before) max over odd q<p of dp_odd[q], prefix max. So it's O(N) with running prefix maxima. Then answer = max over p with p ≡ N mod 2 (and p ≥ ... ) of dp_odd[p] / dp_even[p] as appropriate, and also considering the empty selection? If N... the final stack can't be empty since final size = pushes - pops and parity: m ≡ N mod 2. If N is odd, m must be odd, so m ≥ 1. If N is even, m could be 0? m=0 means all indices are pops — but you can't pop from empty stack, so impossible for N ≥ 1. Actually final size m ≥ 1 always (since the first operation must be a push, and that element... hmm, could the first element be popped later? Yes, e.g., push 1, pop 2, push 3, pop 4: stack empty at end, N=4, m=0. Wait m must have parity of N: N=4 even, m=0 even ✓. Let's check conditions: with m=0, is that valid? Sequence: push A1, pop, push A3, pop. Valid as long as stack never negative ✓. Final sum = 0. Hmm! So for even N, m=0 is possible with sum 0.

Wait, but in sample 1, N=6 and answer 8 > 0, fine. But consider N=2 with A = [-5, -3]: options: push -5, pop → sum 0. Or push -5, push -3 → sum -8. So answer 0. Let's double check with the constraints: m=0, sum 0. So we need to include 0 as a candidate for even N.

Hmm, but wait — does the problem guarantee something? Let's check: "Delete the last element of S. You cannot choose this operation if S is empty." For N=2, A = [-5,-3]: push A1=-5 (S=[-5]), then delete (S empty). Sum = 0. Yes, valid. So answer 0 for even N.

So we should include the option of empty final stack (only possible when N even, sum 0).

Let's double check the DP conditions more carefully with the case m=0: it means all pairs (1,2),(3,4),... push then pop. Fine.

Now let me reconsider whether my characterization of achievable final stacks is fully correct. I claimed:

- All indices before i_1 are push/pop pairs (so i_1 - 1 even, i_1 odd). ✓ because anything pushed before i_1 must be popped before i_1 (else it'd be below i_1 and remain, since only pops above can occur... wait, can an element pushed before i_1 be popped after i_1? No — stack discipline: the element pushed at index q < i_1, if still in the stack when i_1 is pushed, is below i_1, so it can only be popped after i_1 is popped. Since i_1 survives, q survives too. Contradiction with i_1 being bottom-most survivor.) ✓.

- Between i_j and i_{j+1}: stack has exactly the elements b_1..b_j plus possibly some transient ones. Any element pushed in this interval and not popped in this interval would still be in the stack when i_{j+1} is pushed, hence below i_{j+1} and would survive → contradiction (it'd be a survivor between b_j and b_{j+1}). So all pushed elements in the interval are popped within the interval; hence the count of indices strictly between is even (each push matched with a pop inside). ✓ And also we need the count in interval even — but also each push must be matched with a pop after it: with the interval being all push/pop and never having unmatched... Since stack depth returns to j at each boundary, in the interval we have pushes = pops (in count of indices: pushes = pops = (#indices in interval)/2). Also need feasibility: we can arrange as push,pop,push,pop,... which is valid. ✓

- After i_m: similarly, all elements pushed must be popped (else they'd survive above b_m). So the number of indices after i_m is even → N - i_m even. ✓

- The values assigned: each survivor i_j gets A_{i_j}. And all conditions on indices. And feasibility: we can always realize the arrangement: prefix of pairs push/pop, then push b_1, then between survivors alternate push/pop, then push b_{j+1}, etc. ✓

So answer = max(0 if N even else -inf, max over valid selections).

Now, does the parity condition fully capture it? i_1 odd, gaps odd → parities alternate starting odd. Given any set of indices with alternating parity starting at odd, gaps automatically odd ✓. And i_m parity = m mod 2, need N - i_m even → i_m ≡ N mod 2 → m ≡ N mod 2. But if we choose a set with alternating parity starting odd, i_m parity = parity of m. So condition: i_m ≡ N (mod 2). Hmm, but if I choose a set of indices with alternating parity, then the constraint i_m ≡ N mod 2 must be imposed. E.g., N=6, choose {1,4}: i_m=4, N - 4 = 2 even ✓. Choose {1}: i_m = 1, 6-1=5 odd ✗ (also m=1 vs N=6 parity mismatch ✓ consistent).

So DP: I'll define f[p] = max sum of a selection ending at index p (p is the last chosen index), where selection alternates parity starting with odd. Then answer = max over p with p ≡ N (mod 2) of f[p], plus 0 if N even.

But note: the alternating condition means f[p] defined for p where transitions come from opposite parity. Let's compute:

f[p] = A_p + max(0, max{f[q] : q < p, q ≢ p mod 2}).

Since q must be of opposite parity and < p. Let M_odd = max over odd q < p of f[q], M_even similarly. Then:
f[p] = A_p + max(0, M_opposite(p)).

We also need the constraint on i_1: i_1 odd, handled by "max(0, ...)" only allowed for odd p (start). For even p, we must have a preceding odd q. Hmm, but wait: max(0, ...) with 0 meaning start — only valid if p is odd. For even p, we need M_odd defined (some odd q < p exists). Since p ≥ 2, there's always q=1 available (f[1] = A_1 + 0 possibly negative, but it exists). So fine.

Then answer = max over p with p ≡ N mod 2 of f[p], and if N even, also 0 (m=0).

Wait, but hold on: for N odd, is there also possibility... m must be odd so m ≥ 1, so we must pick at least one. Fine.

Let's verify sample 1: N=6, A = [3,-1,-4,5,-9,2].
f[1] = 3 (start). M_odd = 3.
f[2] = -1 + max(f[q] for odd q<2) = -1 + 3 = 2. M_even = 2.
f[3] = -4 + max(0, M_even=2) = -4+2 = -2. M_odd = max(3, -2) = 3.
f[4] = 5 + max(0, M_odd = 3) = 8. M_even = max(2, 8) = 8.
f[5] = -9 + max(0, M_even=8) = -1. M_odd = max(3,-1)=3.
f[6] = 2 + max(0, M_odd=3) = 5. M_even = 8.
Answer = max over p ≡ 6 mod 2 (even p): f[2]=2, f[4]=8, f[6]=5 → 8; plus 0 → 8 ✓.

Sample 2: N=1, A=[-1]. f[1] = -1. p ≡ 1 mod 2 → answer -1 ✓ (N odd, no 0 option) ✓.

Sample 3: N=20, A = -14 74 -48 38 -51 43 5 37 -39 -29 80 -44 -55 59 17 89 -37 -68 38 -16. Expected 369.

Let me compute. Indices 1..20:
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

Compute f:
f1 = -14. M_odd = -14.
f2 = 74 + M_odd(-14) = 60. M_even = 60.
f3 = -48 + max(0, 60) = 12. M_odd = max(-14, 12) = 12.
f4 = 38 + max(0, 12) = 50. M_even = 60.
f5 = -51 + max(0, 60) = 9. M_odd = 12.
f6 = 43 + max(0, 12) = 55. M_even = 60.
f7 = 5 + max(0,60) = 65. M_odd = 65.
f8 = 37 + max(0, 65) = 102. M_even = 102.
f9 = -39 + max(0, 102) = 63. M_odd = 65.
f10 = -29 + max(0,65) = 36. M_even = 102.
f11 = 80 + max(0, 102) = 182. M_odd = 182.
f12 = -44 + max(0,182) = 138. M_even = 138.
f13 = -55 + max(0,138) = 83. M_odd = 182.
f14 = 59 + max(0,182) = 241. M_even = 241.
f15 = 17 + max(0,241) = 258. M_odd = 258.
f16 = 89 + max(0,258) = 347. M_even = 347.
f17 = -37 + max(0,347) = 310. M_odd = 310.
f18 = -68 + max(0,310) = 242. M_even = 347.
f19 = 38 + max(0,347) = 385. M_odd = 385.
f20 = -16 + max(0,385) = 369. M_even = 369.

Answer: N=20 even, max over even p: f20 = 369, and 0 → 369 ✓.

So the solution works. Let me double-check with a small brute force mentally on N=2, A=[5,-3]:
f1 = 5, M_odd=5. f2 = -3+5 = 2. Answer = max(f2=2, 0) = 2. Check by hand: push 5, pop → 0; push 5, push -3 → 2. Max = 2 ✓.

N=3, A=[1,2,3]: conditions: i_1 odd, gaps odd, i_3 ≡ 3 mod 2 odd, m odd. m=1: i_1 ∈ {1,3} (odd, and need... m=1: i_1 must satisfy N - i_1 even → 3 - i_1 even → i_1 odd ✓; also i_1 odd ✓). So i_1 = 3 gives 3, i_1=1 gives 1. m=3: {1,2,3} sum 6. So answer 6. DP: f1 = 1, M_odd = 1; f2 = 2 + 1 = 3, M_even = 3; f3 = 3 + max(0, 3) = 6. Answer: p ≡ 3 mod 2 → odd p: f1=1, f3=6 → 6 ✓.

Great.

Hmm wait, but I should double-check the interval condition once more: between i_j and i_{j+1}, I claimed the number of indices strictly between must be even. But actually, is it required that the pushes in that interval pair up with pops inside? Yes. So (#pushes) = (#pops) in the interval, and #pushes + #pops = length of interval → even ✓.

Also for the prefix before i_1: length i_1 - 1 even ✓. Suffix after i_m: N - i_m even ✓.

Great, so total: i_1 - 1 + sum gaps + N - i_m = N - (i_m - i_1 + 1) ... whatever, consistent.

So implementation: read N, list A. Compute f iteratively with running prefix maxima over odd and even indices.

Careful implementation:

```python
import sys
def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    NEG = float('-inf')
    mo = NEG  # max f[q] for odd q processed so far
    me = NEG  # max f[q] for even q processed so far
    ans = 0 if n % 2 == 0 else None
    for i in range(1, n+1):
        v = a[i-1]
        if i % 2 == 1:
            base = 0 if mo == NEG else mo  # start allowed (odd index)
            # careful: also could take me? No: predecessor must be opposite parity (even), or start.
            # Wait! For odd i, predecessor must be even. base = max(0 (start), me)
            ...
```

Hold on, I need to redo: for index p, the predecessor q must have opposite parity (q even if p odd). Starting (no predecessor) is allowed only for odd p (since i_1 must be odd).

So:
- if p odd: f[p] = A_p + max(0, me) where me = max f[q] over even q < p (NEG if none). If me is NEG (i.e., p=1), f = A_p.
- if p even: f[p] = A_p + mo where mo = max f[q] over odd q < p. For p=2, mo = f[1] exists.

Then update: if p odd, mo = max(mo, f[p]); else me = max(me, f[p]).

Answer: max over p ≡ n mod 2 of f[p], and 0 if n even.

Wait, but there's subtlety: for even p, we require a predecessor odd q. Since p ≥ 2, q=1 exists always. But is f[1] always defined? Yes f[1] = A_1. Good.

Hmm, but also: should we allow, for even p, "start"? No, because i_1 must be odd. But what about a selection of size 1 with an even index? Not allowed (i_1 odd).

Let me also double check: could there be a valid configuration where m=0 for odd N? m ≡ N mod 2 → no. And indeed pushes = (N+m)/2 must be integer.

Let me re-verify the DP result for sample 3 — I did above and got 369 ✓.

Let me write code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1+n]
    NEG = -1 << 62
    mo = NEG
    me = NEG
    best_odd = NEG
    best_even = NEG
    for i in range(n):
        v = int(a[i])
        p = i + 1
        if p & 1:
            base = 0 if me == NEG else me
            f = v + base
            if f > best_odd: best_odd = f
            if f > mo: mo = f
        else:
            f = v + mo   # mo always defined for p>=2
            if f > best_even: best_even = f
            if f > me: me = f
    if n & 1:
        print(best_odd)
    else:
        print(max(best_even, 0))

main()
```

Wait: for even p, mo must be defined: mo is f of some odd index < p, and since p ≥ 2, index 1 was processed → mo defined ✓.

Hmm, but careful: for even p, base = mo but should we also consider me? No, predecessor must be opposite parity.

Let me sanity check with N=2, A=[5,-3]: p=1: f=5, best_odd=5, mo=5. p=2: f = -3+5 = 2, best_even=2, me=2. Answer = max(2,0)=2 ✓.

N=1, A=[-1]: p=1: f=-1, best_odd=-1. Answer: n odd → best_odd = -1 ✓.

N=3, A=[1,2,3]: p1: f=1, mo=1, best_odd=1. p2: f=2+1=3, me=3, best_even=3. p3: base = me = 3 → f=6, best_odd=6. Answer 6 ✓.

Another check: N=4, A=[-5,-3,-2,-1]. Conditions: i_1 odd (1 or 3), gaps odd, i_m even (N=4). Options m=2: (1,2): -8; (1,4): -6; (3,4): -3; (1,2) etc. m=4: (1,2,3,4): -11. m=0: 0. So answer 0. DP: p1: f=-5, mo=-5. p2: f=-3-5=-8, me=-8. p3: base=me=-8 → f=-2-8=-10, mo=max(-5,-10)=-5. p4: f=-1+(-5)=-6, me=max(-8,-6)=-6, best_even=-6. Answer max(-6, 0) = 0 ✓.

Good. Edge: what about the possibility that the best selection could be non-contiguous in a way requiring the parity of start... All covered.

Hmm, let me reconsider one more time whether the achievable-set characterization is complete, particularly regarding whether within an interval of even length between survivors we can always do push/pop alternation — yes: for the interval of even length L, do push then pop repeatedly. Valid since stack has depth ≥ j ≥ 1 after the survivor... well actually depth is j at start of interval; pushing brings depth j+1 then popping back. Fine even if j = 0? j ≥ 1 since there's a survivor below (b_1 pushed before the interval). Actually for the prefix interval (before i_1), depth is 0, push then pop → depth 0 ✓.

So answer confirmed.

One more consideration: reading input where A may span multiple lines — using read().split() handles it.

Final code.
</thinking>

## Analysis

Let me think about which elements can survive in the final stack.

The operations form a matched bracket structure: "append" = open, "delete" = close. Suppose the survivors (final stack) are indices $i_1 < i_2 < \dots < i_m$.

**Constraints:**
1. Everything before $i_1$: any element pushed there and not popped would stay *below* $i_1$ and thus also survive — contradiction. So indices $1..i_1-1$ are all matched push/pop pairs ⟹ $i_1$ is **odd**.
2. Between $i_j$ and $i_{j+1}$: everything pushed there must be popped there (otherwise it stays below $i_{j+1}$ and survives) ⟹ the gap length $i_{j+1}-i_j$ is **odd**.
3. After $i_m$: same argument ⟹ $N - i_m$ is **even**.

Conversely, any index set satisfying these conditions is realizable: in each even-length block just alternate push/pop, push each survivor in turn.

So: $i_1$ odd, all gaps odd (parities alternate odd/even/odd/…), and $i_m \equiv N \pmod 2$. Also $m=0$ (all indices are push/pop pairs) is possible only when $N$ is even, giving sum 0.

**DP:** Let $f[p]$ = max sum of a valid selection whose last chosen index is $p$. The predecessor must have opposite parity (or the selection starts at an odd index):
- $p$ odd: $f[p] = A_p + \max(0, \max\{f[q]: q<p,\ q \text{ even}\})$
- $p$ even: $f[p] = A_p + \max\{f[q]: q<p,\ q \text{ odd}\}$

Maintain running prefix maxima over odd and even indices → $O(N)$.

Answer: max of $f[p]$ over $p \equiv N \pmod 2$, plus 0 if $N$ is even.

**Verification on sample 3** gives $f[20]=369$ ✓, sample 1 gives 8 ✓, sample 2 gives −1 ✓.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    a = data[1:1 + n]
    NEG = -(1 << 62)
    mo = NEG  # best f over odd indices so far
    me = NEG  # best f over even indices so far
    best_odd = NEG
    best_even = NEG
    for i in range(n):
        v = int(a[i])
        p = i + 1
        if p & 1:
            base = 0 if me == NEG else me  # may start here (odd index), or follow an even index
            f = v + base
            if f > best_odd:
                best_odd = f
            if f > mo:
                mo = f
        else:
            f = v + mo  # mo always defined since p >= 2
            if f > best_even:
                best_even = f
            if f > me:
                me = f
    if n & 1:
        print(best_odd)
    else:
        print(best_even if best_even > 0 else 0)

main()
```