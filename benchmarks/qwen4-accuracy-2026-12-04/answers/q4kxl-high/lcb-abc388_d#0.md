<thinking>
At time i (1..N), alien i becomes adult. Every adult (aliens 1..i-1, who became adults at times 1..i-1... wait, at time i, alien i becomes adult; adults at that moment are aliens 1..i-1) who has at least one stone gives one stone.

So number of adults who have at least one stone = count of j < i with C_j > 0. Each gives one stone to alien i. So C_i += (number of adults before i with positive stones), and C_j -= 1 for each such adult.

Note: after giving, C_j could become 0.

Simulate: keep count of adults with positive stones. Let's simulate step by step for i = 1..N:
- At year i, alien i becomes adult. Adults are those j < i (aliens 1..i-1) who became adults earlier. Number of adults with positive stones = k. C_i += k. Then for each of those k adults, subtract 1. And C_i might become 0 or stay positive — if C_i > 0 after adding, then it's an adult with positive stones now (contributes to future k).

Maintaining the count: we need to know how many adults become zero. Approach: track for each adult j, the current count C_j. When k adults give, we subtract 1 from k adults — which ones? Any k of them; but which matters for future. Hmm. Actually the count of adults with positive stones: k adults each lose 1. The set chosen... it says "every adult who has at least one stone gives exactly one stone". All such adults give, so all k adults give one stone each! Right — every adult who has at least one stone gives one stone. So all k adults lose 1.

So C_i += k, then all k adults with C_j > 0 lose 1 each.

So we need to track values. Maintain list of adult values; when k = number of positives among adults, we decrement each of them by 1 and recompute new count of positives. That could be O(N^2) naively.

Better: observe structure. Adults are aliens 1..i-1, and after some operations... Let's think: at each step, all positive adults decrement by 1. So the differences between adult values stay the same until a new positive adult appears.

Let's think of it as: maintain a list of adult values. Each step, all positive ones decrement by 1. So zeros stay zeros, positives decrement. Once a value hits 0, it stays 0 (since it's only decremented when positive; if 0 it stays).

So effectively: track values as offset. Let's think: at step i, k = number of adults with value > 0. New adult i gets value k, and if k > 0, becomes positive adult.

Key insight: all adults' values decrement together each step. So relative ordering: at any point, the adults with positive values are the ones whose value > 0. Since all positive values decrement by 1 each step simultaneously, a value v>0 becomes 0 after v steps. Hmm, but a new positive adult may enter with value k.

Let's maintain: list of adult values in terms of "how many more steps until zero" for positive ones. Actually simpler: maintain count k of positive adults, and for each adult store "time until it hits zero" but they all decrement at the same rate, so we can store remaining = value. Hmm.

Alternative approach: think about it differently. Since all positives decrement by 1 each step, the multiset of positive values is: at each step, min over... Let's think of it as: adults with value 0 are "dead" forever. Positive adults decrement.

Let's simulate using a counter: maintain array of adult values as a list `vals` (adults 1..i-1). Each step, we need to decrement all positive ones by 1 and count positives. Trick: keep a global offset. Store for each adult an "adjusted value" a_j such that actual value = a_j - offset. When offset increases by 1 (each step), all values decrease by 1. But dead adults (value 0) shouldn't go negative — they stay 0, meaning their actual value is 0 while a_j - offset could be negative. That's fine: actual value = max(0, a_j - offset). But once dead, they stay dead — and indeed max(0, ...) keeps them at 0 forever since offset only increases. 

So: keep list of adjusted values `adj` for adults, and offset = number of steps that have occurred since... Let's set: at step i (when alien i becomes adult), we first increment offset by 1 (representing the year passing? Actually the decrements happen at the moment of the ceremony).

Let's carefully define timeline. At year t = 1, ..., N: alien t becomes adult; before gift-giving, all adults (1..t-1) with positive stones give one stone. Alien t receives k = count of positives. Then all those give.

Actually wait — at year t, do the aliens 1..t-1 who haven't... alien t becomes adult exactly t years later, so at time t, alien t becomes adult. The gift-giving: "When someone becomes an adult, every adult who has at least one stone gives exactly one stone to the alien who has just become an adult." So at time t, aliens 1..t-1 are adults; each with ≥1 stone gives one.

But does that mean the adults that gave are aliens 1..t-1 only, or do aliens who become adults later... At time t, aliens t+1..N are still minors. Yes.

Check sample 1: N=4, A = 5 0 9 3.
t=1: alien 1 becomes adult, no adults before. k=0. C1=5.
t=2: adults = {1} with value 5 >0, k=1. C2 = 0+1 = 1. Then C1 = 4, C2 = 1.
t=3: adults 1 (4), 2 (1) both positive, k=2. C3 = 9+2 = 11. C1=3, C2=0, C3=11.
t=4: adults: 1(3) positive, 2(0), 3(11) positive → k=2. C4 = 3+2 = 5. C1=2, C2=0, C3=10, C4=5. → 2 0 10 5. ✓

Great.

Now efficient simulation: maintain `offset` and adjusted values. At time t: 
- k = number of adults j < t with adj_j > offset.
- new value of alien t = A_t + k. Adjusted value adj_t = A_t + k + offset... wait we need actual value = adj_t - offset_current where offset at that time. Let's define offset = t (number of ceremony steps that have decremented adults). Hmm let's define carefully.

Let me define: after processing step t (the ceremony at time t), the values of adults 1..t are actual values. Let's define offset_t = t. Store adj_j for j ≤ t such that actual_j = adj_j - t.

At step t: 
1. Compute k = #{j < t : adj_j - t > 0} = #{j < t : adj_j > t}.
2. Adult t gets A_t + k stones, and becomes an adult. But note: the decrement happens at the same step t, applied to adults 1..t-1 only (alien t just became adult, does it give? No, it receives). Actually alien t becomes adult at time t; the giving adults are those who are adults already, i.e., 1..t-1. So alien t does not give at time t. So actual_t = A_t + k. Then set adj_t = A_t + k + t so that adj_t - t = A_t + k. ✓.

Then for t+1 step, adults 1..t are decremented... wait but at step t+1 the adults 1..t each give one stone, so their values become value - 1. With our formula at step t+1: actual_j = adj_j - (t+1) = (old adj_j - t) - 1. ✓. And alien t+1 gets adj_{t+1} = A_{t+1} + k_{t+1} + (t+1).

So we need to count, at each step t, the number of j < t with adj_j > t. Equivalently, count of positives with actual value = adj_j - t > 0.

Since actual values = adj_j - t, and positives decrease by 1 each step... We need an efficient count. 

Observation: values only decrease. Number of positives k changes. Note that actual values: the multiset. Let's think about which adults are dead. adj_j - t ≤ 0 means adj_j ≤ t.

We can maintain a counting structure: cnt[v] = number of adults with adj value = v. Then k = number of adults with adj_j > t. As t increases by 1, k decreases by cnt[t+... hmm. Actually we can maintain k as: total adults minus #{j : adj_j ≤ t}. Since t increases by 1 each step, #{j: adj_j ≤ t} = prefix sum up to t. adj_j values: adj_j = A_j + k + t which can be large (up to 5e5 + N + N ~ 1.5e6). Hmm, but we can maintain a "dead" count: dead_t = number of adults with adj_j ≤ t. As t increments, we add all newly-dead adults with adj_j = t.

So maintain array cnt indexed by adj value (up to ~1.5e6+), a pointer p starting at 1 (t from 1 to N), and dead count. At step t: first, move pointer: while p < t? Let's do: before computing k at step t, we need dead = #{j<t: adj_j ≤ t}. We add adj values equal to t as pointer advances.

Process:
- dead = 0, cnt array (size max), pointer p = 0 (values ≤ p are counted dead... let's define: for current t, we want to add all adults with adj_j ≤ t not yet added).
- For t from 1 to N:
  - while p < t: p += 1; dead += cnt[p]  (values equal to p become ≤ t now)
  - total adults so far = t-1 (aliens 1..t-1)
  - k = (t-1) - dead
  - new value = A_t + k; adj_t = A_t + k + t; cnt[adj_t] += 1
  - record answer A_t + k.

Wait, but careful: dead counts adults with adj_j ≤ t among j < t. But also we must ensure that when we add adj_t at step t, it's added to cnt with adj_t > t (since new value = A_t + k ≥ 0, adj_t = value + t ≥ t; if value = 0 then adj_t = t, and it should be counted as dead immediately at future steps... at step t+1, p advances to t+1, so it adds cnt[t+1], not cnt[t]. Hmm, problem: an adult with actual value 0 at step t: adj_t = t. At step t+1, we need it counted as dead (actual = adj - (t+1) = -1 → dead). But our pointer only adds cnt[p] for p going up to t+1, missing p = t if p was already past t. Let's ensure p starts at 0 and advances to t at step t, so cnt[t] is added at step t. But adj_t is added during step t after the pointer advanced. So it'd be missed.

Fix: at step t, after computing adj_t, if adj_t ≤ t (i.e., value 0), then it's already dead — but it will never be counted since p ≤ t now. Handle: instead track dead differently: track alive count.

Alternative: maintain `alive` = number of adults (among 1..t-1) that are positive. At step t, before ceremony: k = alive (adults 1..t-1 with positive). We need to update alive as t increases: adults that die at step t (transition from step t-1 to t) are those with adj_j = t (value hits 0). Hmm same issue.

Let's restructure: Let's just track "dead" count with a different approach: at step t, we want k = number of j < t with actual_j(t) > 0 where actual_j(t) = adj_j - t.

Maintain cnt array and a pointer p, and dead count meaning #{j < current: adj_j ≤ p}. Process:

for t in 1..N:
  # advance pointer to t-1? Let's set: we want dead = #{j < t : adj_j ≤ t}.
  # Advance p from its current value to t, adding cnt values.
  while p < t: p += 1; dead += cnt[p]  ... but cnt[p] may get updated later (at step p itself, adj_p computed). Order matters: at step t, we add aliens 1..t-1 to cnt (all done in previous steps), then advance pointer to t. But alien p added at step p has adj_p ≥ p; if adj_p == p (value 0), and p < t, then when pointer advances to... hmm, if p equals the step at which it was added, the pointer already passed p. Let's set pointer starting at 0 and at step t advance from p to t-1 (adding cnt[1..t-1]) then we need to also handle values ≤ t: advance to t as well, but alien t hasn't been added yet at that point (we add alien t after). So do:

for t in 1..N:
   while p < t: p+=1; dead += cnt[p]   # now dead = #{j<t: adj_j ≤ t} but cnt for j<t all set already. Good, and adj_p added at step p < t so cnt is complete for values ≤ t.
   k = (t-1) - dead
   v = A_t + k
   ans[t] = v
   if v == 0: dead += 1   # this adult is dead (actual value 0 at time t) — but wait, dead counts among j<t. Hmm, adult t is now an adult with value 0, so it will contribute dead at future steps. But then at step t+1, when we compute dead as #{j<t+1: adj_j ≤ t+1}, our incremental dead must include it. Since adj_t = t (v=0) ≤ t+1, and pointer already passed t, we must add it manually. So: if v == 0: dead += 1.
   Also if v > 0: cnt[adj_t] += 1 where adj_t = v + t.

Hmm, but careful about double counting: for adults with v = 0, we set adj = t and don't add to cnt; and we increment dead. For adults with v > 0, adj = v + t > t, add to cnt; it will be counted dead when pointer reaches v+t (if v+t ≤ N) — but pointer max is N. If v+t > N, then it never becomes dead within the loop, fine (it stays alive).

Wait, but the pointer goes only up to N (t up to N). Adults with adj value > N remain alive forever in the count — correct, since their actual value stays positive? actual = adj - t, with t ≤ N < adj, so positive. ✓

Also need: dead could exceed... let's verify: k = (t-1) - dead should be non-negative. Let's verify with sample 1: N=4, A=[5,0,9,3] (1-indexed A1=5,A2=0,A3=9,A4=3).

cnt array size ~ N + maxA + N + 2.

t=1: p=0→1: dead += cnt[1]=0. dead=0. k = 0 - 0 = 0. v = 5. ans[1]=5. cnt[5+1=6] += 1.
t=2: p=1→2: dead += cnt[2]=0. dead=0. k = 1 - 0 = 1. v = A2 + 1 = 0+1 = 1. ans[2]=1. cnt[1+2=3] += 1.
t=3: p=2→3: dead += cnt[3] = 1 → dead=1. k = 2 - 1 = 1. Hmm but expected k=2 at t=3 (adults 1 with 4 and 2 with 1, both positive). Let's check: adult 1: adj=6, actual at t=3 = 6-3 = 3 ✓ positive. Adult 2: adj=3, actual at t=3 = 3-3 = 0. Hmm but expected actual value of alien 2 at t=3 is 0? Let's recheck sample: After 2 years: (4,1,9,3). After 3 years: (3,0,11,3). Yes alien 2 has 0 at time 3. Wait but at t=3 the ceremony gives 2 stones to alien 3 in the sample description ("C_3 = 11" from 9, so +2). Hmm, at time 3, adults are 1 and 2 with values 4 and 1 — both positive → k=2, C3 = 9+2 = 11, then C1=3, C2=0. Yes k=2.

My simulation gave k=1 at t=3 because I marked adult 2 as dead prematurely. The issue: adj_2 = 3 means actual = 3 - t. At t=2, actual = 1 ✓ (positive). At t=3, actual = 0. So dead at time 3 means it doesn't give at time 3. But at time 3 it gives! Wait at time 3, alien 2 has 1 stone and gives it (C2 goes from 1 to 0). So the decrement happens at time 3, and after that it's 0. So the value at time t before the ceremony: adult j gives if its value (at time t, before ceremony) > 0. Value before ceremony at time t = ? Let's recompute.

Let's define V_j(t) = value of alien j right after time-t ceremony (for j ≤ t). Initially (time 0): V_j(0) = A_j.

At time t: adults 1..t-1 with value V_j(t-1) > 0 each give 1. So V_j(t) = V_j(t-1) - 1 if V_j(t-1) > 0 (for j ≤ t-1), else 0. And V_t(t) = A_t + k where k = #{j<t : V_j(t-1) > 0}.

So the count k uses values from time t-1, i.e., after the previous ceremony (or initial). So:

k(t) = #{j < t : V_j(t-1) > 0}.

Define adj_j such that V_j(t) = adj_j - t? Let's check: adult j with V_j(t-1) > 0 → V_j(t) = V_j(t-1) - 1. With formula V_j(t) = adj_j - t: V_j(t-1) = adj_j - (t-1), V_j(t) = adj_j - t = V_j(t-1) - 1 ✓ as long as V_j(t-1) > 0, i.e., adj_j - t + 1 > 0, i.e., adj_j ≥ t. If V_j(t-1) = 0, i.e., adj_j = t-1, then V_j(t) should be 0 = adj_j - t + 1 = 0... hmm adj_j - t = -1 ≠ 0. So formula works with max(0, adj_j - t) where adj_j - t could go negative. Actually dead adults: V_j(t) = 0 while adj_j - t < 0. So use max.

Now k(t) = #{j < t : V_j(t-1) > 0} = #{j<t : adj_j - (t-1) > 0} = #{j < t : adj_j > t - 1} = #{j<t: adj_j ≥ t}.

So at step t: k = (t-1) - #{j < t : adj_j ≤ t-1}. So the pointer should advance to t-1, and dead = #{j<t: adj_j ≤ t-1}.

Let's redo: V_t(t) = A_t + k, and we want adj_t = V_t(t) + t.

Check sample 1:
t=1: dead = #{j<1: adj_j ≤ 0} = 0. k = 0. V_1(1) = 5. adj_1 = 6.
t=2: dead = #{j<2 : adj_j ≤ 1} = 0 (adj_1 = 6). k = 1 - 0 = 1 ✓. V_2(2) = 0 + 1 = 1. adj_2 = 1 + 2 = 3.
t=3: dead = #{j<3: adj_j ≤ 2} = 0. k = 2 ✓. V_3(3) = 9 + 2 = 11. adj_3 = 11 + 3 = 14.
t=4: dead = #{j<4: adj_j ≤ 3} = 1 (adj_2 = 3) ✓. k = 3 - 1 = 2 ✓. V_4(4) = 3 + 2 = 5 ✓.

Now, the final answer after N years: B_j = V_j(N) = A_j - (number of times it gave). Hmm. Actually we need the answer after N years, which is after all N ceremonies.

At the end, for adult j, V_j(N) = max(0, adj_j - N). Because at each ceremony after j became adult... let's check: adult j became adult at time j, value V_j(j) = adj_j - j. Then ceremonies at times j+1, ..., N: at each, if value > 0 it decrements. So V_j(N) = adj_j - j - #{ceremonies at times t in [j+1, N] where value before > 0}. Since values decrement by 1 while positive, the count of decrements = min(N - j, adj_j - j) (decrements until reaching 0). So V_j(N) = max(0, adj_j - N). 

Check sample 1: B_1 = max(0, 6-4) = 2 ✓. B_2 = max(0, 3-4) = 0 ✓. B_3 = max(0, 14-4) = 10 ✓. B_4 = adj_4 = 5 + 4 = 9 → max(0, 9-4) = 5 ✓.

Great. So the algorithm:

ans[j] = max(0, adj_j - N).

Implementation with cnt array of size up to (N + maxA + N) ~ 1.5e6 + 2. Use a list.

But careful: dead counting via pointer: at step t, dead = #{j < t : adj_j ≤ t-1}. We maintain pointer p starting at 0 and dead = #{adj values ≤ p among added adults}. At step t, we advance p to t-1: while p < t-1: p+=1; dead += cnt[p]. Since all adults 1..t-1 have been added to cnt already, and adj_j ≤ t-1 ≤ p eventually counted. But we must handle adults added with adj_j = v where the pointer has already passed v — impossible since adj_j ≥ j+... let's check: adj_j = V_j(j) + j ≥ j > ... hmm, adj_j = value + j. For adult j added at step j, adj_j = v + j ≥ j. Pointer at step j+1 goes to j (t-1 = j). If adj_j = j (v = 0), then pointer at step j+1 advances to j and adds cnt[j] which includes adj_j = j ✓. Good — because we advance to t-1 = j, and adult j was added at step j. So the pointer advance covers adj_j = j.

Wait: at step t = j+1, we advance p from j-1 to j: while p < t-1 = j: p becomes j, dead += cnt[j]. Yes ✓. And adult j was added to cnt at step j. Good.

But what if adj_j > N? Then it's never counted as dead — correct since it stays positive.

Also, what about adults with adj_j ≤ N but the ceremony... at step t where t-1 ≥ adj_j, it's counted dead. Fine.

Hmm, but also careful: what if adj_j ≤ 0? adj_j = v + j ≥ 1 since j ≥ 1. So indices ≥ 1. cnt array index 0 unused.

Total complexity O(N + maxA). 

Let me double check with sample 2: N=5, A = [4,6,7,2,5].

t=1: dead=0 (p=0, t-1=0, no advance). k=0. v=4. adj_1 = 4+1 = 5. cnt[5]=1.
t=2: advance p to 1: cnt[1]=0. dead=0. k = 1. v = 6+1 = 7. adj_2 = 7+2 = 9. cnt[9]=1.
t=3: advance p to 2: dead=0. k=2. v = 7+2 = 9. adj_3 = 9+3 = 12. cnt[12]=1.
t=4: advance p to 3: dead=0. k=3. v = 2+3 = 5. adj_4 = 5+4 = 9. cnt[9]=2.
t=5: advance p to 4: dead=0. k=4. v = 5+4 = 9. adj_5 = 9+5 = 14. cnt[14]=1.

Answers: B_j = max(0, adj_j - 5): B1 = max(0,0)=0 ✓. B2 = max(0,4)=4 ✓. B3 = 12-5=7 ✓. B4 = 9-5=4 ✓. B5 = 14-5=9 ✓. Matches "0 4 7 4 9".

Sample 3: N=10, A = [2,9,1,2,0,4,6,7,1,5]. Expected: 0 2 0 0 0 4 7 10 4 10.

t=1: k=0, v=2, adj_1=3. cnt[3]=1.
t=2: p→1: dead=0. k=1. v=9+1=10. adj_2=12. cnt[12]=1.
t=3: p→2: dead=0. k=2. v=1+2=3. adj_3=6. cnt[6]=1.
t=4: p→3: dead += cnt[3]=1 → dead=1. k = 3-1 = 2. v = 2+2 = 4. adj_4 = 8. cnt[8]=1.
t=5: p→4: dead=1. k = 4-1 = 3. v = 0+3 = 3. adj_5 = 8. cnt[8]=2.
t=6: p→5: dead=1. k=5-1=4. v=4+4=8. adj_6=14. cnt[14]=1.
t=7: p→6: dead += cnt[6]=1 → dead=2. k=6-2=4. v=6+4=10. adj_7=17.
t=8: p→7: dead=2. k=7-2=5. v=7+5=12. adj_8=20.
t=9: p→8: dead += cnt[8]=2 → dead=4. k=8-4=4. v=1+4=5. adj_9=14. cnt[14]=2.
t=10: p→9: dead=4. k=9-4=5. v=5+5=10. adj_10=20.

Answers max(0, adj-10): B1 = max(0,3-10)=0 ✓. B2=12-10=2 ✓. B3=0 ✓ (6-10<0). B4=8-10<0→0 ✓. B5=0 ✓. B6=14-10=4 ✓. B7=17-10=7 ✓. B8=20-10=10 ✓. B9=14-10=4 ✓. B10=20-10=10 ✓. 

Now implement efficiently for N up to 5e5. Use sys.stdin. The while loop advancing pointer is O(N) total. The main loop in Python for 5e5 iterations is fine.

Let's write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    maxadj = n + 500005 + 5
    cnt = [0]*(maxadj+2)
    adj = [0]*(n+1)
    p = 0
    dead = 0
    out = [0]*n
    for t in range(1, n+1):
        lim = t - 1
        while p < lim:
            p += 1
            dead += cnt[p]
        k = (t - 1) - dead
        v = int(A[t-1]) + k
        a = v + t
        adj[t] = a
        cnt[a] += 1
        out[t-1] = a - n if a > n else 0
    sys.stdout.write(' '.join(map(str, out)))

main()
```

Max adj value: v can be up to A_max + N? k ≤ N-1, A ≤ 5e5, t ≤ 5e5 → adj ≤ 5e5 + 5e5 + 5e5 = 1.5e6. So size 1.5e6 + 10.

Note the inner while loop total is O(n) overall, fine.

To speed up, avoid int(A[t-1]) conversion in loop — better: A = list(map(int, data[1:1+n])) — 5e5 ints, fine.

Let me finalize.

Edge: output format: separated by spaces. Add newline.

Final code.
</thinking>

## Analysis

Let $V_j(t)$ be the value of alien $j$ right after the ceremony at time $t$.

- At time $t$: aliens $1..t-1$ are adults; those with positive value each give one stone. So
  $k(t) = \#\{j<t : V_j(t-1) > 0\}$, alien $t$ gets $A_t + k(t)$, and each positive adult loses 1.

Key observation: while an adult is positive, its value decreases by exactly 1 each step. So store an "adjusted" value $adj_j$ with $V_j(t) = \max(0, adj_j - t)$, where $adj_j = V_j(j) + j = (A_j + k(j)) + j$.

Then
$$k(t) = \#\{j<t : adj_j \ge t\} = (t-1) - \#\{j<t : adj_j \le t-1\}$$

The number of "dead" adults (those with $adj_j \le t-1$) can be maintained incrementally with a bucket count `cnt[v]` and a pointer that advances by 1 each step — total $O(N + \max adj)$.

Finally, since an adult $j$ loses one stone per year until it hits 0: $B_j = \max(0, adj_j - N)$.

Verified against all three samples (e.g. sample 1: $adj = (6,3,14,9)$, $N=4 \Rightarrow 2\ 0\ 10\ 5$).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))

    # maximum possible adjusted value: A_i + k + t <= 5e5 + 5e5 + 5e5
    size = 1500000 + 10
    cnt = [0] * (size + 2)

    p = 0       # pointer: dead adults are those with adj <= p
    dead = 0    # number of dead adults among aliens 1..t-1
    out = [0] * n

    for t in range(1, n + 1):
        lim = t - 1
        while p < lim:
            p += 1
            dead += cnt[p]
        k = (t - 1) - dead
        v = A[t - 1] + k
        a = v + t
        cnt[a] += 1
        out[t - 1] = a - n if a > n else 0

    sys.stdout.write(' '.join(map(str, out)) + '\n')

main()
```