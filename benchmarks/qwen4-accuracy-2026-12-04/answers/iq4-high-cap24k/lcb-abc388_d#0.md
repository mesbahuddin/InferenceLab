<thinking>
We need to simulate efficiently.

Classic problem: At time i (i years later), alien i becomes an adult. At that moment, every adult with at least 1 stone gives one stone to alien i. Adults at that time are aliens 1..i-1 (those who became adults before). Note alien i is not yet an adult.

So the number of gifts alien i receives = number of adults among 1..i-1 with at least one stone at that time.

Key insight: The number of stones given... Known trick: track the number of adults with ≥1 stone. Actually the standard solution: simulate with a count of "adults having at least 1 stone" — call it `cnt`. Each year i: alien i receives cnt stones (if there are cnt such adults... wait, but each gives exactly one stone, and the number of stones they have may be more than 1, so they don't lose status... unless they had exactly 1 stone, then they become 0).

Hmm, but also giving a stone might reduce an adult's stones from 1 to 0, removing them from the count.

Let's think. Let S_i be the number of adults with at least one stone at time i (just before alien i becomes adult, adults are 1..i-1). When alien i becomes adult, they receive S_i stones. Then adults 1..i-1 each lose 1 stone. So those who had exactly 1 stone now have 0.

We need to track this. Let's think about the total: Let T_i = sum of stones of adults 1..i-1 at time i. After the gift, T decreases by S_i.

Hmm, let's think about the dynamics. Actually a well-known solution: Note that after adult i gives away stones, adults' stone counts... Let's think about whether adults ever gain stones later. Adults 1..i-1 never gain stones after time i (only aliens becoming adults gain stones, and they gain when becoming adult). Wait — adult i receives stones at time i, then later never receives any more stones. Right, stones are only received at the moment of becoming adult. So each alien's stone count only changes at the times when gifts happen.

So after time i, the stone counts of adults 1..i are fixed except they decrease by 1 at each subsequent gift event.

Let me define: at time j (j from 1 to N), gift event: all adults with ≥1 stone give 1 stone. Adults at time j are 1..j-1.

Let c_j = C_j(after event) = A_j + (number of adults with ≥1 stone at time j).

Then for alien i, final count after N years = A_i + (stones received at time i) - (number of gift events after time i, restricted to those where they had ≥1 stone at that moment).

Since after time i, the count only decreases, alien i with C_i stones at time i will lose 1 at each event among times i+1..N where their count is ≥1 before the event. Their count before event j (j>i) is C_i - (number of previous events between i and j where they gave) = C_i - (j - i - 1) if they always had ≥1... Actually they give at every event until their count reaches 0. So the number of events they give at = min(C_i, N - i) where C_i is their count after time i and events happen at times i+1, ..., N. Wait careful: after time i, alien i has C_i stones. At event time i+1, if C_i ≥ 1 they give 1 → C_i - 1. Etc. So they give min(C_i, N-i) times. So final B_i = C_i - min(C_i, N-i).

Hmm, but that requires knowing C_i, which requires knowing the number of adults with ≥1 stone at each time.

Now, the number of adults with ≥1 stone: Let's think. At time j, adults are 1..j-1. Their counts before the event at time j: for adult k < j, count = C_k - (j - k - 1) if positive... Let's verify: adult k received stones and had C_k after time k. Then events at times k+1, ..., j-1 are those where they gave. They give at all events while count ≥ 1. So count before event at time j = max(0, C_k - (j - k - 1)).

Hmm but wait, this is a chain: C_k depends on the count of adults with ≥1 stone at time k, which depends on counts of others... Let's think.

Let f_j = number of k in [1, j-1] with max(0, C_k - (j-k-1)) ≥ 1, i.e., C_k ≥ j - k, i.e., C_k + k ≥ j.

So f_j = #{k < j : C_k + k ≥ j}.

And C_j = A_j + f_j (for j ≤ N; also we need j from 1..N). Note C_1 = A_1 + 0 = A_1 since no adults before.

Then define d_k = C_k + k. Condition: k < j and d_k ≥ j.

So we can compute C_j incrementally: process j = 1..N. Maintain a data structure of d_k values for k < j. f_j = count of k<j with d_k ≥ j.

Since j increases, and d_k = A_k + 2k (since C_k = A_k + f_k, d_k = A_k + f_k + k). Hmm, we need counting.

Simplest: use a Fenwick tree / BIT over values of d. d_k ranges up to A_k + f_k + k ≤ 5e5 + 5e5 + 5e5 = 1.5e6. Actually f_k ≤ k-1 so d_k ≤ A_k + 2k-1 ≤ 5e5 + 1e6 = 1.5e6.

We need: at step j, count of k<j with d_k ≥ j. Then C_j = A_j + that count, d_j = C_j + j.

With a BIT of size ~1.6e6, that's fine: N=5e5 operations, each O(log). Should be OK in Python but maybe slow. Let's think of alternative.

Alternative observation: f_j is nondecreasing? Hmm. Let's think: is f_{j+1} related to f_j? The set {k<j: d_k ≥ j} vs {k<j+1: d_k ≥ j+1}. The k=j added has d_j = C_j + j ≥ j+1 iff C_j ≥ 1. Others: those with d_k ≥ j+1 vs d_k ≥ j: those with d_k = j drop out.

So f_{j+1} = f_j - #{k<j: d_k = j} + [C_j ≥ 1].

Not obviously monotone.

Hmm, alternative approach: think about known editorial for this problem. This is AtCoder ABC ... "Stones" ... Let me recall: ARC 116? Actually it's AGC/ABC problem "Gifts for Curry"? Hmm. Let me think: "On a certain planet, there are N aliens, all of whom are minors" — this is AtCoder ABC 253? Hmm, let me think. Actually I recall ABC 262? Let me just think about a simpler characterization.

Let's think about the dynamics more carefully with the "adults having at least one stone" concept.

At time j, adults 1..j-1. Let's think about how many have ≥1 stone. Each adult k with count c_k = max(0, d_k - j) where d_k = C_k + k... wait earlier: count before event at time j = max(0, C_k - (j-k-1)) = max(0, d_k - j - ... let me recompute: C_k - (j - k - 1) = C_k + k + 1 - j = d_k + 1 - j. So ≥ 1 iff d_k ≥ j. Yes.

Hmm OK. Let's think about the total number of stones. Hmm.

Another thought: maybe there's a simpler invariant. Let's simulate sample 1: A = [5,0,9,3].

j=1: f_1 = 0, C_1 = 5, d_1 = 6.
j=2: f_2 = #{k<2: d_k ≥ 2} = {d_1=6 ≥2} → 1. C_2 = 0+1 = 1, d_2 = 3.
j=3: f_3 = #{k<3: d_k ≥ 3} = d_1=6 ✓, d_2=3 ✓ → 2. C_3 = 9+2 = 11, d_3 = 14.
j=4: f_4 = #{k<4: d_k ≥ 4} = d_1=6 ✓, d_2=3 ✗, d_3=14 ✓ → 2. C_4 = 3+2 = 5, d_4=9.

Matches expected C: (5,1,11,3→5)? Expected after 4 years: (2,0,10,5). C values just after event: at time 2: (4,1,9,3)? Hmm, my C_2 = 1 matches (alien 2 has 1 stone). C_3 = 11 matches. C_4 = 5 matches. Then final: B_i = C_i - min(C_i, N-i): B_1 = 5 - min(5,3) = 2 ✓. B_2 = 1 - min(1,2) = 0 ✓. B_3 = 11 - min(11,1) = 10 ✓. B_4 = 5 - 0 = 5 ✓. 

Sample 2: A = [4,6,7,2,5], N=5.
j=1: C_1 = 4, d_1 = 5.
j=2: f = #{d_1 ≥2} = 1 → C_2 = 7, d_2 = 9.
j=3: f = #{5≥3, 9≥3} = 2 → C_3 = 9, d_3 = 12.
j=4: f = #{5≥4 ✓, 9≥4 ✓, 12≥4 ✓} = 3 → C_4 = 2+3 = 5, d_4 = 9.
j=5: f = #{5≥5 ✓, 9≥5 ✓, 12 ≥5 ✓, 9≥5 ✓} = 4 → C_5 = 5+4 = 9, d_5 = 14.
B: B_1 = 4 - min(4,4) = 0 ✓. B_2 = 7 - min(7,3) = 4 ✓. B_3 = 9 - min(9,2)=7 ✓. B_4 = 5 - min(5,1) = 4 ✓. B_5 = 9 - 0 = 9 ✓.

Great, the algorithm works. Now implement efficiently.

We need f_j = #{k < j : d_k ≥ j}. Equivalent: count of d_k values ≥ j among first j-1.

Approach: use a Fenwick tree indexed by d value (max ~1.5e6+). For each j: query suffix count from j to MAX, then insert d_j.

Fenwick with counts: we can compute count of d_k ≥ j = total_inserted - count of d_k ≤ j-1.

N = 5e5, Fenwick ops O(log 1.5e6) ≈ 21 steps, 2 ops per iteration → ~2e7 Python operations. That's maybe 10-20 seconds in Python. Too slow possibly.

Better approach: Let's think of a smarter characterization.

Observation: Let's think about how f_j evolves. We have f_{j+1} = f_j - #{k<j: d_k = j} + [C_j ≥ 1].

Hmm, alternatively think about it in terms of "number of adults with ≥1 stone". Let m_j = number of adults (among 1..j-1) with ≥1 stone just before event at time j. When event j happens, all m_j adults give 1 stone. Those with exactly 1 stone drop to 0.

Alternatively, think of total: T_j = sum of adult counts before event j. Then after event, T decreases by m_j.

Hmm, let's think about the structure: d_k = C_k + k where C_k = A_k + f_k. d_k = A_k + k + f_k.

Hmm, note that f_k is the count of k' < k with d_{k'} ≥ k. 

Alternative: think of a different formulation. Let's define the process in terms of "how many stones does alien j receive". Hmm.

Another idea: Let's think about "loss". Alien k after receiving C_k stones: it gives stones at events k+1... until empty. Hmm.

Let's think about a simpler pattern. Consider the quantity g_j = f_j (number of donors at time j). Claim: f_j might be related to... Let's compute sample 3: A = [2,9,1,2,0,4,6,7,1,5], N=10.

j=1: C_1=2, d_1=3. f_1=0.
j=2: f = #{3≥2}=1 → C_2=9+1=10, d_2=12.
j=3: f = #{3≥3 ✓, 12≥3 ✓} = 2 → C_3 = 1+2 = 3, d_3=6.
j=4: f = #{3≥4 ✗, 12≥4 ✓, 6≥4 ✓} = 2 → C_4 = 2+2 = 4, d_4 = 8.
j=5: f = #{3≥5 ✗,12 ✓,6 ✓,8 ✓} = 3 → C_5 = 0+3 = 3, d_5 = 8.
j=6: f = #{d_k ≥6: 3✗,12✓,6✓,8✓,8✓} = 4 → C_6 = 4+4 = 8, d_6 = 14.
j=7: f = #{≥7: 12✓,8✓,8✓,14✓} = 4 (3✗,6✗) → C_7 = 6+4 = 10, d_7 = 17.
j=8: f = #{≥8: 12,8,8,14,17 all ✓} = 5 → C_8 = 7+5 = 12, d_8 = 20.
j=9: f = #{≥9: 12✓,14✓,17✓,20✓} = 4 (3,6,8,8 ✗) → C_9 = 1+4 = 5, d_9 = 14.
j=10: f = #{≥10: 12✓,14✓,17✓,20✓,14✓} = 5 → C_10 = 5+5 = 10, d_10 = 20.

B_i = C_i - min(C_i, N-i): B_1 = 2-min(2,9)=0 ✓. B_2 = 10-min(10,8)=2 ✓. B_3=3-min(3,7)=0 ✓. B_4=4-min(4,6)=0 ✓. B_5=3-min(3,5)=0 ✓. B_6=8-min(8,4)=4 ✓. B_7=10-min(10,3)=7 ✓. B_8=12-min(12,2)=10 ✓. B_9=5-min(5,1)=4 ✓. B_10=10 ✓. 

Now, implement f_j efficiently. Since d_k ≥ j, and j increases by 1 each step, we can maintain:

Let's maintain counts via an array cnt[v] = number of inserted d values equal to v, plus we need suffix sums. Alternatively, maintain "number of k < j with d_k ≥ j" directly by decrementing.

Idea: maintain a counter `f` = #{k < j : d_k ≥ j}. When moving from j to j+1: f += (new element d_j ≥ j+1 ? 1 : 0) - (# of k<j with d_k == j).

Wait careful ordering: f_j = #{k<j: d_k ≥ j}. To get f_{j+1} = #{k ≤ j: d_k ≥ j+1} = #{k<j: d_k ≥ j+1} + [d_j ≥ j+1].

#{k<j: d_k ≥ j+1} = f_j - #{k<j: d_k == j}.

So f_{j+1} = f_j - e_j + [d_j ≥ j+1], where e_j = #{k < j : d_k == j}.

To track e_j: we need counts of d values. Maintain a dict/array cnt of d values seen. Then e_j = cnt[j] at the time (number of k<j with d_k == j). But we need cnt array of size up to 1.5e6+1. That's fine memory-wise (list of ints of size 1.6e6 → ~12MB as Python list of small ints... Actually a list of 1.6e6 ints: pointers 8 bytes each = 12.8MB plus small int objects cached (values 0..256 cached), so mostly fine. Could use array module or bytearray? counts can exceed 255? cnt[j] counts distinct k's with same d value; up to 5e5, so need more than a byte. Use array('i').

Actually, we can simplify: since d_k = A_k + k + f_k, and f_k ≥ 0... hmm.

Alternatively note: values d_k that equal j — we only need to look up cnt[j] for the current j, and we insert d_j. So we need a dict or array. Array of size ~1.6e6 with array('i') is 6.4MB, fine.

But actually, do we even need cnt? We need e_j = #{k<j: d_k == j}. Since d_k = C_k + k ≥ k+1 > k... and we need d_k = j with k < j. Hmm, we can just use a dict, but dict operations are also O(1) with hashing — fine, but memory for 5e5 entries dict is OK.

Hmm wait, but is this correct? Let's double check with sample 1:
j=1: f=0. C_1 = 5, d_1 = 6. Then e_1 = #{k<1: d_k == 1} = 0. d_1 ≥ 2 → yes. f_2 = 0 - 0 + 1 = 1 ✓.
j=2: C_2 = 1, d_2 = 3. e_2 = #{k<2: d_k == 2} = 0. d_2 = 3 ≥ 3 → yes. f_3 = 1 + 1 = 2 ✓.
j=3: C_3 = 11, d_3 = 14. e_3 = #{k<3: d_k == 3} = 0. f_4 = 2 + 1 = 3? But we computed f_4 = 2. Hmm, discrepancy!

Wait: d_2 = 3, and we need #{k<4: d_k == 4} for e_4... Let me redo. f_4 = f_3 - e_3 + [d_3 ≥ 4] where e_3 = #{k<3: d_k == 3} = 0 (d_1=6, d_2=3 — wait d_2 = 3 = 3, so e_3 = 1!). Hmm, e_3 = #{k<3: d_k == 3} = #{k=1: d_1=6} + #{k=2: d_2=3} = 1. So f_4 = 2 - 1 + 1 = 2 ✓. I mis-stated; need to be careful: at step j, after computing C_j, d_j is added. The query for e_j uses only k < j (before adding d_j). So order: at step j, f is already f_j (for current j, computed as f_{j} from previous update which used elements < j... let's re-derive carefully.

Maintain f as current value of f_j = #{k<j: d_k ≥ j}, and cnt array containing d_k for k < j.

Step j:
- f is correct for j (initialize f_1 = 0).
- C_j = A_j + f.
- Compute d_j = C_j + j.
- Then update for next step: e = cnt[j] (number of k<j with d_k == j) — must be computed BEFORE inserting d_j? d_j = C_j + j ≥ j (since C_j ≥ 0), and d_j == j only if C_j == 0. Hmm, if C_j = 0 then d_j = j, and it would count in cnt[j], which is wrong for e_{j+1} since e_{j+1} = #{k ≤ j: d_k == j+1}. So d_j = j isn't counted at j+1 anyway (we look for value j+1). But inserting d_j = j into cnt makes cnt[j] = 1 which is never used again (we only query cnt[j] at step j, and at step j we query before insertion). Hmm, but careful: at step j we query cnt[j]; we need it to contain only k<j. If at previous step j-1 we inserted d_{j-1} = j-1 which is not j. So fine as long as we query before inserting.

So:
for j in 1..N:
  C = A[j] + f
  d = C + j
  e = cnt[j]  (number of k<j with d_k == j)  [before inserting d]
  # prepare for j+1: f_next = f - e + (1 if d >= j+1 else 0)
  f = f - e + (1 if d > j else 0)
  cnt[d] += 1
  store C

Wait but there's a subtlety: d > j means d ≥ j+1. And when d == j (C == 0), contributes 0 to next f (correct: d_k ≥ j+1 requires d_k > j). Also inserting cnt[d] where d could be j... that's fine as noted. But hold on: what if d == j and later at step j' = d... no, j' = j already passed. Fine.

Hmm, but actually careful: cnt[j] at step j — the values inserted are d_1..d_{j-1}. Correct.

Let's verify with sample 1 again:
j=1: f=0, C=5, d=6. e = cnt[1] = 0. f = 0 - 0 + (6>1 → 1) = 1. cnt[6] = 1.
j=2: f=1, C = 0+1 = 1, d = 3. e = cnt[2] = 0. f = 1 - 0 + (3>2 → 1) = 2. cnt[3] = 1.
j=3: f=2, C = 9+2 = 11, d = 14. e = cnt[3] = 1. f = 2 - 1 + 1 = 2. cnt[14]=1.
j=4: f=2, C = 3+2 = 5, d = 9. e = cnt[4] = 0. f = 2 - 0 + 1 = 3 (unused). cnt[9]=1.
C = [5,1,11,5]. ✓.

Great.

Sample 2: A=[4,6,7,2,5].
j=1: f=0, C=4, d=5. e=cnt[1]=0. f=0-0+1=1. cnt[5]=1.
j=2: f=1, C=7, d=9. e=cnt[2]=0. f=1+1=2. cnt[9]=1.
j=3: f=2, C=9, d=12. e=cnt[3]=0. f=3. cnt[12]=1.
j=4: f=3, C=2+3=5, d=9. e=cnt[4]=0. f=3 - 0 + (9>4→1) = 4. cnt[9]=2.
j=5: f=4, C=5+4=9. ✓ Matches earlier computation.

Great.

Sample 3 check quickly: earlier I computed f: j=1:0, j=2:1, j=3:2, j=4:2, j=5:3, j=6:4, j=7:4, j=8:5, j=9:4, j=10:5.

Simulate the algorithm:
A = [2,9,1,2,0,4,6,7,1,5], f=0, cnt empty.
j=1: C=2, d=3. e=cnt[1]=0. d>1 → f=1. cnt[3]=1.
j=2: f=1, C=9+1=10, d=12. e=cnt[2]=0. f=1+1=2. cnt[12]=1.
j=3: f=2, C=1+2=3, d=6. e=cnt[3]=1. d=6>3 → f=2-1+1=2. cnt[6]=1.
j=4: f=2, C=2+2=4, d=8. e=cnt[4]=0. f=2+1=3. cnt[8]=1.
j=5: f=3, C=0+3=3, d=8. e=cnt[5]=0. f=3+1=4. cnt[8]=2.
j=6: f=4, C=4+4=8, d=14. e=cnt[6]=1. d>6 → f=4-1+1=4. cnt[14]=1.
j=7: f=4, C=6+4=10, d=17. e=cnt[7]=0. f=5. cnt[17]=1.
j=8: f=5, C=7+5=12, d=20. e=cnt[8]=2. f=5-2+1=4. cnt[20]=1.
j=9: f=4, C=1+4=5, d=14. e=cnt[9]=0. d>9 → f=5. cnt[14]=2.
j=10: f=5, C=5+5=10, d=20. ✓ matches.

Great.

Now the final answer: B_i = C_i - min(C_i, N-i).

Note for i = N: min(C_N, 0) = 0 → B_N = C_N. Correct.

Wait, one more consideration: at time N (the last event), alien N becomes adult and receives f_N stones. After that, no more events. Correct.

Also, does the alien who becomes an adult at time i count as adult for events after i? Yes, "every adult who has at least one stone gives exactly one stone". Adults are those 1..j-1 at event j (alien j became adult at year j; the event happens "when someone becomes an adult on this planet, every adult who has at least one stone gives..."). Does the newly-adult alien give too? In the sample: after 2 years, C = (4,1,9,3). At year 2, alien 2 becomes adult; adult 1 had 5 stones → gives 1 → 4, alien 2 gets 1. So only the pre-existing adults give. Alien 2 is not counted at the moment. But could alien 2 give at the same event? No. And in our model, alien 2's C_2 = 1 after event, and then at event 3 it would give. Let's check: after 3 years, C = (3, 0, 11, 3): alien 1 gave (4→3), alien 2 had 1 gave (1→0), alien 3 got 2 → 11. Yes matches, and alien 2's contribution counted. Good.

Also note: does the adult give only if it has ≥1 stone — yes, and if it has exactly 1, it becomes 0 and no longer gives later. Our model handles that via max(0, ...).

Now efficiency: N = 5e5, simple loop with list operations. The loop is O(N) with small constant. cnt array size: max d = A_max + f + j ≤ 5e5 + (5e5-1) + 5e5 ≈ 1.5e6. Let's allocate size = 1_500_002 or compute max needed: d_j = A_j + j + f_j ≤ A_j + 2j - 1 ≤ 5e5 + 2*5e5 - 1 = 1.5e6 - 1. So size 1_500_001. Use array('i', [0])*... Actually we could use a plain Python list of zeros: [0]*1500001 — that's 12MB of pointers, fine. Or use array module for less memory but slower access? A list is faster for indexing. Let's use a list.

Actually, we could avoid the cnt array entirely with a smarter observation? Let's think: e_j = #{k<j : d_k == j}, i.e., number of aliens whose C_k + k = j. Hmm, could there be at most one such? No, sample 3 has e_8 = 2.

Alternatively, we could reformulate: f_j = #{k<j: C_k + k ≥ j}. Using a Fenwick or counting sort. The dict/array approach with incremental updates is O(N) total which is great.

Let's write it:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    maxd = 0
    # compute max d bound
    # simple: max A + 2n
    size = 0
    for x in A:
        v = int(x)
        if v > maxd: maxd = v
    size = maxd + 2*n + 2
    cnt = [0]*(size+2)
    res = []
    f = 0
    for j in range(1, n+1):
        a = int(A[j-1])
        c = a + f
        d = c + j
        e = cnt[j]
        if d > j:
            f = f - e + 1
        else:
            f = f - e
        cnt[d] += 1
        rem = c if c < n - j else n - j
        res.append(c - rem)
    sys.stdout.write(' '.join(map(str, res)))

main()
```

Wait: cnt[d] where d ≤ maxd + 2n. Let's bound: c = a + f ≤ a + (j-1). d = c + j ≤ a + 2j - 1 ≤ maxd + 2n - 1. Size = maxd + 2n + 1 suffices. OK.

Hmm, but careful: cnt[d] might exceed size if... no it's bounded.

Performance: the loop with int() conversions. Better to convert A to ints upfront using map(int, data[1:1+n]). That's fast.

Also, avoid indexing A[j-1] — use enumerate over the list starting at 1.

Let me write optimized:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    maxa = max(A) if A else 0
    size = maxa + 2*n + 2
    cnt = [0]*(size+1)
    out = []
    f = 0
    j = 1
    for a in A:
        c = a + f
        d = c + j
        f = f - cnt[j] + (1 if d > j else 0)
        cnt[d] += 1
        r = n - j
        if c < r:
            out.append(0)
        else:
            out.append(c - r)
        j += 1
    sys.stdout.write(' '.join(map(str, out)))

main()
```

Note: c - min(c, r) = max(0, c - r). So out.append(c - r if c > r else 0).

Memory: cnt list of up to 1.5e6 ints = ~12MB pointers + small ints cached. Fine.

Edge: N=1: A=[x], f=0, c=x, d=x+1, e=cnt[1]=0, f=1 (unused). output: c - min(c,0) = c. Correct — alien 1 with x stones, no adult to give. Actually wait, at year 1, alien 1 becomes adult, and all adults with ≥1 stone give... there are no adults. So B_1 = A_1. ✓.

Let me double check the correctness of the formula B_i = C_i - min(C_i, N-i) once more. After event i, alien i has C_i. Events happen at times i+1, i+2, ..., N (i.e., N - i events). At each event j > i, alien i gives 1 stone if it has ≥1. Its count is C_i minus number of events it already gave at. It gives at every event while count ≥ 1. So it gives exactly min(C_i, N-i) times, ending with max(0, C_i - (N-i)). ✓.

But wait — is it true that alien i's count before event j (j > i) equals C_i - (number of events in [i+1, j-1])? Yes, because it gives at each of those events if it has ≥ 1 stone, and it only loses stones at those events. Correct.

One more subtlety: could an alien receive stones after becoming adult? "When someone becomes an adult, every adult who has at least one stone gives one stone to the alien who has just become an adult." So only the newly adult alien receives. Correct.

Let me also double check the derived count formula for adult k at event j: count before event = max(0, C_k - (j - k - 1)). This assumes k gave at all events between k+1 and j-1 while having ≥ 1. Yes.

And f_j = #{k<j : C_k - (j-k-1) ≥ 1} = #{k<j : C_k + k + 1 ≥ j + 1}... C_k - j + k + 1 ≥ 1 ⟺ C_k + k ≥ j ⟺ d_k ≥ j. ✓.

Alright. Also note that C_j = A_j + f_j — the alien j receives one stone from each adult with ≥1 stone. ✓.

Final code. Let me also consider reading input where the second line might be split across lines — using split() on whole input handles it.

Output format: space-separated. Fine.

I'll add trailing newline.

Performance: loop 5e5 iterations with list index ops — roughly 0.5s. Fine.

One concern: cnt list of size maxa + 2n + 2 where maxa up to 5e5 and n up to 5e5 → 1.5e6 elements list of zeros: creating [0]*1500002 is fast.

Done.
</thinking>

## Approach

**Key observation:** An alien only *receives* stones at the exact moment it becomes an adult (year `i`), after which its stones only *decrease* (one per subsequent gift event, until it hits 0).

So let `C_i` = stones alien `i` has right after event `i`. Then:
- **Final answer:** `B_i = C_i - min(C_i, N - i) = max(0, C_i - (N-i))` (it gives away 1 stone at every later event while it has ≥ 1).

**Computing `C_i`:** Just before event `j`, adult `k < j` holds `max(0, C_k - (j-k-1))` stones. It donates iff that is ≥ 1, i.e. iff
```
d_k := C_k + k ≥ j
```
Hence `C_j = A_j + f_j`, where `f_j = #{k < j : d_k ≥ j}`.

To get `f_j` in O(1) amortized per step, note:
```
f_{j+1} = f_j - #{k < j : d_k == j} + [d_j > j]
```
So maintain a counter array `cnt[v]` = how many already-processed aliens have `d_k == v`. At step `j` read `cnt[j]` **before** inserting `d_j`. This gives an O(N) algorithm.

Verification on sample 1 (`5 0 9 3`): C = (5,1,11,5) → B = (2,0,10,5) ✓.
Sample 3 (`2 9 1 2 0 4 6 7 1 5`): C = (2,10,3,4,3,8,10,12,5,10) → B = (0,2,0,0,0,4,7,10,4,10) ✓.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))
    if n == 0:
        return
    maxa = max(A)
    size = maxa + 2 * n + 2
    cnt = [0] * (size + 1)
    out = []
    f = 0
    j = 1
    for a in A:
        c = a + f                 # stones alien j has right after event j
        d = c + j
        # update f for next step: remove those with d_k == j, add current if d_j > j
        if d > j:
            f = f - cnt[j] + 1
        else:
            f = f - cnt[j]
        cnt[d] += 1
        r = n - j
        out.append(c - r if c > r else 0)
        j += 1
    sys.stdout.write(' '.join(map(str, out)) + '\n')

main()
```