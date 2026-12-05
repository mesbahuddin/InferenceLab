<thinking>
At time i (year i), alien i becomes adult. All adults (aliens j < i that are already adults, i.e., those who became adult before or at... careful) who have at least one stone give one stone to alien i.

Aliens 1..i-1 are adults (alien i just became adult). Actually "every adult who has at least one stone gives exactly one stone" — at the moment alien i becomes adult, aliens 1..i-1 are adults. Each with at least 1 stone gives 1 stone. So C_i += (number of j < i with C_j >= 1), and each such j loses 1.

Wait, but aliens 1..i-1 already became adults. Do they still have stones? Yes, per sample.

So process: simulate. Maintain a count of "has at least one stone" among adults. But the stone counts change; we need to handle efficiently.

Classic approach: Let's think. Alien i becomes adult at time i. Adults before time i: aliens 1..i-1. Each adult with >=1 stone gives 1.

Key insight: Let's define the number of adults with 0 stones. Let's simulate but track things smartly.

Alternative: think of it as: at time i, adult alien j (j<i) has some count. The giving process: all adults with >=1 lose 1.

Let's think about total: define S_i = number of adults with 0 stones just before time i (among 1..i-1). Hmm.

Let me think about a known solution: This is AtCoder ABC ... "Stones" problem. Let me think.

Actually let's think: at time i, alien i receives (i-1 - zeros) where zeros = number of adults among 1..i-1 with 0 stones. Then those zeros become 1 (they were 0, get... no wait, they had 0 so they don't give and don't receive). Adults with >=1 lose one stone; those with exactly 1 become 0.

So state: counts of adults. Tracking each individually is O(N) if we can compute quickly. But N up to 5e5, and each year we may need to update many aliens' counts (decrementing all adults with >=1). That's O(N^2) naively.

Let's find structure. Consider alien j. Its count changes: at time j it becomes adult with A_j plus received gifts. Then each year from time j+1 to N, it loses 1 for each year where some other alien becomes adult (i.e., each i from j+1 to N) and it has >= 1 stone at that moment.

Hmm, once an alien drops to 0 it stays 0 forever? Because to gain stones it must become adult, but it's already adult. So yes: an adult alien's stone count is non-increasing. Once it hits 0, it stays 0.

So alien j (as an adult, from time j onward) has count c_j(t) decreasing by 1 each year when some alien becomes adult and c_j >= 1.

At time j: c_j = A_j + (number of adults with >=1 stones among 1..j-1 just before time j) = A_j + (j-1 - z_{j-1}) where z_{j-1} = number of adults among 1..j-1 with 0 stones just before time j.

Then, between time j and time N, alien j loses one stone for each event i in (j, N] (alien i becoming adult) while its count >= 1. So final count = max stuff: if it receives g_j stones at time j, then it loses min(g_j, N-j) stones... but careful: it loses 1 per year for years j+1..N, total N-j years, but only while count >= 1. So final = max(g_j - (N-j), 0)? Yes: it loses 1 each year until it reaches 0. So final B_j = max(g_j - (N-j), 0) for j >= 1... but wait, for j = N, there are no more years, so B_N = g_N = A_N + gifts received.

Hmm, but the gift received at time j depends on z_{j-1}, which depends on how many adults hit 0 before.

So we need: define d_j = number of adults (among 1..j-1) with 0 stones just before time j. Then g_j = A_j + (j-1 - d_j).

An adult j becomes 0 after time j iff g_j <= N - j... precisely, it hits 0 at the first event where it's depleted: it becomes 0 after (N - j) - ... hmm, it becomes 0 at time j + g_j if g_j <= N - j (i.e., g_j stones lost over years j+1 ... j+g_j), else never becomes 0.

So we can track: at time j, aliens 1..j-1 — which have become 0 by just before time j? Alien k < j is 0 before time j iff k + g_k < j, i.e., g_k < j - k. Wait: alien k receives g_k at time k, then loses one at times k+1, ..., so at time k + m it has g_k - m. It's 0 at time t iff g_k - (t - k) <= 0 → t >= k + g_k. So alien k has 0 stones just before time j iff j >= k + g_k, i.e., j - k >= g_k.

So d_j = #{k < j : g_k <= j - k}.

Hmm, that's a count of pairs — we need efficient computation. Note g_k depends on d_k.

We can process j from 1 to N, computing g_j = A_j + (j-1 - d_j), where d_j needs to be known.

Let's define for each k, the "death time" t_k = k + g_k (first time it has 0 stones) if g_k <= N - k; else it never dies (t_k = infinity). Then d_j = #{k < j : t_k <= j}.

Hmm, we need to compute d_j for j = 1..N. Note that t_k = k + g_k >= k since g_k >= 0. And t_k >= k means... d_j counts k in [1, j-1] with k + g_k <= j.

Note also that g_k >= 0, so t_k >= k. But careful: if g_k = 0, then t_k = k, meaning it's already 0 at time k (before receiving? At time k it receives 0 gifts, has A_k = 0). So d_j counts it for all j > k. Fine.

We need efficient computation. Note the total sum: g_k <= A_k + (k-1) and sum of gifts... Hmm.

Observation: total number of "gifts" given: each event j gives (j-1-d_j) gifts. Sum could be O(N^2)?? Let's check: A_i = 0 for all, N large. Then at time 1: d_1 = 0, g_1 = 0. At time 2: adults = {1}, d_2 = #{k<2: t_k <= 2} = 1 (k=1, t_1=1<=2). So g_2 = 0 + (1 - 1) = 0. Everyone stays 0. Good, gifts small.

Another: A_i = 5e5 for all. Then each alien gets lots of gifts. Total gifts could be O(N^2)? E.g., N = 5e5, all A_i = 5e5. Alien 1: g_1 = 5e5, t_1 = 1 + 5e5. Aliens 2..: each gets up to k-1 gifts. Sum ~ N^2/2 = 1.25e11. So we can't iterate over gifts individually; we need formulas.

So we need d_j computed. d_j = #{k < j : g_k <= j - k}. Equivalently, let r_k = j - k... Hmm.

Alternative approach: track the number of adults with 0 stones as a counter, updated incrementally.

Let's think in terms of simulation with a counter z = number of adults with 0 stones. At time j: z_{j-1} = z. Gifts given = (j-1-z). Each adult with >=1 loses 1. Adults that had exactly 1 become 0: number of adults with exactly 1 stone... hmm, we don't know distribution easily.

Hmm, but maybe we can track the "death time" concept. Let's think: aliens die (reach 0) at time t_k = k + g_k (assuming g_k <= N-k). We process events in order of time. Since t_k > k, and events are at times j = 1..N, we can maintain a list of pending deaths: deaths scheduled at future times. But a death time depends on g_k which we know when processing k. So we can push t_k into a bucket and at time j, count how many deaths occur at time j (that transition to zero), i.e., maintain an array zero_at[t] += 1. Then z_j = z_{j-1} + (number of aliens that became 0 at time j)... wait, careful: an alien becomes 0 at time t_k = k+g_k, meaning at that time its count is 0. Hmm, actually at time k+g_k its count reaches 0. But "just before time j" the count is g_k - (j-1-k). It's 0 when j-1-k >= g_k, i.e., j >= k+g_k+1. Hmm, let me recheck.

At time k (after events at time k), alien k has g_k stones. At time k+1 (after events), if g_k >= 1 it gives one: g_k - 1. At time k+m: g_k - m (if it never hit 0). So just before time j, alien k has g_k - (j-1-k) stones. It has 0 iff j-1-k >= g_k, i.e., j >= k + g_k + 1.

Earlier I said d_j = #{k<j: t_k <= j} where t_k = k+g_k; correct condition is j >= k+g_k+1, i.e., t_k < j, i.e., t_k <= j-1. So d_j = #{k < j : k + g_k < j}.

OK so deaths at time t = k+g_k (the moment it becomes 0 is at time t if t > k, i.e., g_k >= 1; if g_k = 0 then at time k it's already 0). Then just before time t+1 it's 0.

So: process j from 1 to N:
- z = current number of adults (among 1..j-1) with 0 stones just before time j.
- g_j = A_j + (j-1-z).
- z_{after} = z + (number of adults k<j that become 0 at time j) — those with k + g_k == j.
- Also if g_j = 0, alien j is at 0 immediately, so it contributes to z at time j+1. So handle: add to zero_at[k + g_k] if k+g_k > k, i.e., g_k > 0; if g_k == 0, then it's already 0 at time k, so it should be counted at time k+1: zero_at[k+1] += 1. Actually that's the same as zero_at[k + max(g_k,1)]... Let's define death_at[k] = k + max(g_k, 1) = k+1 if g_k==0 else k+g_k. Then just before time j, alien k is 0 iff j >= death_at[k] + ... hmm let's just define: alien k contributes to z at time j iff j >= k + max(g_k,1) + 1? Let's redo:

If g_k = 0: alien k has 0 stones from time k onward. Just before time j (j > k): 0. So contributes when j >= k+1.
If g_k >= 1: 0 just before time j iff j >= k + g_k + 1.

So define death time D_k = k + max(g_k, 1). Contributes to z at time j iff j >= D_k + 1, i.e., D_k < j. So d_j = #{k<j : D_k <= j-1}. Hmm, since D_k <= j-1 and D_k >= k+1, k <= j-2 < j. Good.

So we maintain an array `zeroAt` of size N+2, where we add 1 at index D_k + 1 (the first time it's counted). Then z is running count: at time j, z += zeroAt[j] before computing g_j? Let's check: z just before time j = number of k<j with D_k <= j-1 = number of contributions with index <= j-1, so cumulative sum of zeroAt up to j-1. So process: at time j: z += zeroAt[j] (where zeroAt[i] holds count of k with D_k + 1 == i)... that gives cumulative through j, but we need through j-1. Let's define zeroAt[D_k + 1] += 1 meaning "alien k counted from time D_k+1 onward". Then z_just_before_time_j = sum_{i <= j-1} zeroAt[i]. So in the loop for j: before computing g_j, z += zeroAt[j-1]... but we push into zeroAt when processing k < j, and D_k + 1 >= k + 2 > j? No: D_k + 1 = k + max(g_k,1) + 1 could be <= j.

Simplify: at iteration j, first do z += zeroAt[j] where we set zeroAt[D_k] with D_k = k + max(g_k,1) + 1... Let me just define idx = k + max(g_k, 1) + 1 (first time counted). Then at iteration j: z += zeroAt[j] then g_j = A_j + (j-1-z), then push: zeroAt[k + max(g_k,1) + 1] += 1. Since k < j, idx = k + max(g_k,1)+1 >= k+2. Could idx be <= j? Yes, if g_k small and k much less than j. So we must have added to zeroAt[j'] for j' < j before... but we push when processing k, which happens at iteration k < j, so all pushes for k<j are done by the time we reach j. Good, as long as we push at iteration k to index idx which may be > k (future) or... idx >= k+2 > k, so always future. 

But careful: we push at iteration k the entry for alien k with index idx > k. And at iteration j, we add zeroAt[j] to z which includes pushes from k < j with idx == j, i.e., pushes done at iterations k <= j-2. All done. 

But also: what about aliens k >= j? They're not adults, so not counted. Right, we only push at iteration k, so all pushed entries correspond to k < j when we're at iteration j. Good.

Then final answer B_j = max(g_j - (N - j), 0). Wait, but need to double-check: after time j, alien j loses 1 per year for each event year i in j+1..N, that's N-j events, but only while count >= 1. So B_j = max(g_j - (N-j), 0). For j = N: N - j = 0, B_N = g_N. Correct.

Hmm wait, but is the number of events between time j and N equal to N - j? Events happen at times 1..N (alien i becomes adult at time i). Events after time j: times j+1..N → N - j events. Yes.

But careful about the order at each time: alien i becomes adult, and receives gifts from all adults with >=1 stone. Does alien i itself (now an adult) give? No, gifts are given to the alien who just became adult. And does the newly adult alien then... it's at time i; next event is time i+1. So it has g_i and gives one at time i+1 if >= 1. Fine.

Let me verify with sample 1: N=4, A = [5,0,9,3].

j=1: z=0. g_1 = 5 + 0 = 5. idx = 1 + max(5,1) + 1 = 7 > N, ignore (but array size). B_1 = max(5 - 3, 0) = 2. ✓ (expected 2)

j=2: z += zeroAt[2] = 0. g_2 = 0 + (1 - 0) = 1. Wait, d_2 = number of adults (alien 1) with 0 stones = 0 (alien 1 has 5). So g_2 = A_2 + (2-1-0) = 0 + 1 = 1. Then push idx = 2 + 1 + 1 = 4: zeroAt[4] += 1. B_2 = max(1 - 2, 0) = 0 ✓.

j=3: z += zeroAt[3] = 0. g_3 = 9 + (2 - 0) = 11. Check actual: at time 3, alien 1 has 5→ after time 2 it gave one so 4; alien 2 has 1 → gave 1 at time 3? Let's follow the sample: after 2 years (4,1,9,3): alien 1 gave 1 at time 2. After 3 years: (3,0,11,3): alien 1 gives again (3), alien 2 has 1 gives (0), alien 3 gets 2 → 11. Yes g_3 = 11. ✓. Push idx = 3 + 11 + 1 = 15. B_3 = max(11 - 1, 0) = 10 ✓.

j=4: z += zeroAt[4] = 1. g_4 = 3 + (3 - 1) = 5. Actual: at time 4, adults 1,2,3 with counts: alien1 = 11? Let's see: at time 3 (after): (3,0,11,3). At time 4: alien1 has 3 → gives → 2; alien2 has 0 → no; alien3 has 11 → gives → 10; alien 4 gets 2 → 5. ✓. B_4 = max(5 - 0, 0) = 5 ✓.

Great, matches.

Sample 2: N=5, A=[4,6,7,2,5]. Expected 0 4 7 4 9.

j=1: z=0, g_1 = 4 + 0 = 4. idx = 1+4+1 = 6. B_1 = max(4 - 4, 0) = 0 ✓.
j=2: z += zeroAt[2]=0. g_2 = 6 + 1 = 7. idx = 2+7+1=10. B_2 = max(7-3,0)=4 ✓.
j=3: z=0. g_3 = 7 + 2 = 9. idx = 3+9+1=13. B_3 = max(9-2,0) = 7 ✓.
j=4: z += zeroAt[4]=0. g_4 = 2 + 3 = 5. idx = 4+5+1=10. B_4 = max(5-1,0)=4 ✓.
j=5: z=0. g_5 = 5 + 4 = 9. B_5 = max(9-0,0) = 9 ✓.

Sample 3: N=10, A = [2,9,1,2,0,4,6,7,1,5]. Expected 0 2 0 0 0 4 7 10 4 10.

j=1: g_1 = 2. B_1 = max(2-9,0)=0 ✓. idx=1+2+1=4: zeroAt[4]+=1.
j=2: z += zeroAt[2] = 0. g_2 = 9+1 = 10. B_2 = max(10-8,0) = 2 ✓. idx = 2+10+1=13.
j=3: z += zeroAt[3]=0. g_3 = 1+2 = 3. B_3 = max(3-7,0)=0 ✓. idx = 3+3+1=7: zeroAt[7]+=1.
j=4: z += zeroAt[4] = 1. g_4 = 2 + (3-1) = 4. B_4 = max(4-6,0)=0 ✓. idx = 4+4+1=9.
j=5: z += zeroAt[5] = 0. g_5 = 0 + (4-1) = 3. B_5 = max(3-5,0)=0 ✓. idx = 5+0+1 = 6 (since max(g,1)=1) → zeroAt[6] += 1. Correct: alien 5 has 0 stones, so at time 6 onward it's counted as zero.
j=6: z += zeroAt[6] = 1. g_6 = 4 + (5-1) = 8. B_6 = max(8-4,0)=4 ✓. idx=6+8+1=15.
j=7: z += zeroAt[7] = 1. g_7 = 6 + (6-1) = 11. B_7 = max(11-3,0)=8. Hmm, expected 7.

Let me recheck. Expected output: 0 2 0 0 0 4 7 10 4 10. So B_7 = 7. Hmm, my computation gives 8. Let me recheck d_7.

Adults just before time 7: aliens 1..6. Which have 0 stones? Alien 1: g_1=2, at time 1 has 2, loses at times 2..6 → 5 events → 0 at time 3 (after 2 losses: time 2 → 1, time 3 → 0). So just before time 7 it's 0. ✓. Alien 3: g_3=3 at time 3, loses at times 4,5,6 → 0 at time 6. Just before time 7: 0 ✓. Alien 5: 0 ✓. Aliens 2, 4, 6: have stones? Alien 2: g_2=10 at time 2, loses at times 3,4,5,6 → 10-4 = 6. Alien 4: g_4=4 at time 4, loses at 5,6 → 2. Alien 6: g_6 = 8 at time 6, loses at... just before time 7, only events at time... hmm, "just before time 7" — the events at times 1..6 have occurred. Alien 6 became adult at time 6 and receives gifts at time 6, so just before time 7 it still has 8 (no event between). So adults with >=1: 2 (6), 4 (2), 6 (8) → 3 adults. So g_7 = A_7 + 3 = 6+3 = 9. But I computed g_7 = 6 + (6-1) = 6+5 = 11. So z should be 1... wait (j-1-z) = 6 - z, with z = number of zeros among adults 1..6. Zeros: aliens 1, 3, 5 → z = 3, so g_7 = 6 + 3 = 9. I had z = 1 only. So I missed some zeros in the bookkeeping.

Let me recheck: zeroAt contributions: alien 1: D = 1 + max(2,1) + 1 = 4 → contributes to z from time 4. Correct: alien 1 has 0 just before time 4? At time 1 it has 2, time 2 → 1, time 3 → 0. Just before time 4: 0 ✓. So at j=4, z should become 1, and stay 1 for j=5,6,7. My loop adds zeroAt[j] only at index j — but z needs to accumulate all indices <= j-1, and I only add index j at iteration j. Since I add zeroAt[j] at iteration j, that's cumulative correctly IF all pushes have index >= ... hmm, wait. I push zeroAt[idx] with idx > k. At iteration j I add zeroAt[j]. Since pushes happen at iteration k < j, and I add zeroAt[j] at iteration j — but was zeroAt[j] set before iteration j? Yes if pushed at k <= j-2. Hmm, but then z accumulates zeroAt[j] at iteration j, and zeroAt[j-1] at iteration j-1, etc. So z at iteration j = sum_{i<=j} zeroAt[i]? But I need sum_{i <= j-1}.

Hmm, at iteration j: z += zeroAt[j] happens BEFORE computing g_j, but pushes at iteration k<j are all done. But zeroAt[j] might also be pushed at iteration j itself... no, pushes at iteration j happen after computing g_j, with idx = j + max(g_j,1)+1 >= j+2. So the add at iteration j doesn't include itself. But wait — at iteration j I add zeroAt[j], which includes contributions pushed at iterations < j with idx == j. Those are contributions where D_k + 1 = j, i.e., first counted at time j — meaning alien k has 0 just before time j. ✓. So z after `z += zeroAt[j]` at iteration j = sum_{i<=j} zeroAt[i] = number of k with D_k + 1 <= j = number of adults counted... 

Hmm, but I need number of zeros just before time j = #{k < j : 0 just before time j} = #{k: D_k + 1 <= j} — yes that's exactly sum_{i <= j} zeroAt[i]! Because D_k + 1 <= j means alien k (k < j) has 0 just before time j. So z is correct as cumulative sum through j.

Then in sample 3: at j=4, z = zeroAt[4] = 1 ✓ (alien 1). At j=5: z += zeroAt[5] = 0, z stays 1. At j=6: zeroAt[6] = 1 (alien 5) → z = 2. At j=7: zeroAt[7] = 1 (alien 3) → z = 3. Ah, I made an error earlier: I wrote z=1 at j=7 but should be cumulative 1+0+1+1 = 3. Right — z is cumulative, my manual trace was wrong. So g_7 = 6 + (6-3) = 9. B_7 = max(9 - 3, 0) = 6. Still not 7. Hmm.

Let me recompute more carefully. Let me just simulate the sample directly.

N=10, A = [2,9,1,2,0,4,6,7,1,5] (indices 1..10).

Time 0: C = [2,9,1,2,0,4,6,7,1,5].

Time 1: alien 1 becomes adult. Adults before: none. g_1 = 2. C after: [2,9,1,2,0,4,6,7,1,5].

Time 2: alien 2 becomes adult. Adults with >=1: alien 1 (2 stones) → gives 1. So C1=1, C2 = 9+1 = 10. C = [1,10,1,2,0,4,6,7,1,5].

Time 3: alien 3 becomes adult. Adults with >=1: alien 1 (1), alien 2 (10) → 2 gifts. C1=0, C2=9, C3 = 1+2 = 3. C = [0,9,3,2,0,4,6,7,1,5].

Time 4: alien 4 becomes adult. Adults with >=1: alien 2 (9), alien 3 (3) → alien 1 is 0. 2 gifts. C2=8, C3=2, C4 = 2+2 = 4. C = [0,8,2,4,0,4,6,7,1,5].

Time 5: alien 5 becomes adult. Adults with >=1: 2 (8), 3 (2), 4 (4) → 3 gifts. C2=7, C3=1, C4=3, C5 = 0+3 = 3. C = [0,7,1,3,3,4,6,7,1,5].

Time 6: alien 6 becomes adult. Adults with >=1: all of 1..5? C1=0, C2=7, C3=1, C4=3, C5=3 → 4 gifts. C2=6, C3=0, C4=2, C5=2, C6 = 4+4 = 8. C = [0,6,0,2,2,8,6,7,1,5].

Time 7: alien 7 becomes adult. Adults with >=1: C2=6, C4=2, C5=2, C6=8 → 4 gifts (C1=0, C3=0). C2=5, C4=1, C5=1, C6=7, C7 = 6+4 = 10. C = [0,5,0,1,1,7,10,7,1,5].

Time 8: alien 8 becomes adult. Adults with >=1: C2=5, C4=1, C5=1, C6=7, C7=10 → 5 gifts. C2=4, C4=0, C5=0, C6=6, C7=9, C8 = 7+5 = 12. C = [0,4,0,0,0,6,9,12,1,5].

Time 9: alien 9 becomes adult. Adults with >=1: C2=4, C6=6, C7=9, C8=12 → 4 gifts. C2=3, C6=5, C7=8, C8=11, C9 = 1+4 = 5. C = [0,3,0,0,0,5,8,11,5,5].

Time 10: alien 10 becomes adult. Adults with >=1: C2=3, C6=5, C7=8, C8=11, C9=5 → 5 gifts. C2=2, C6=4, C7=7, C8=10, C9=4, C10 = 5+5 = 10. C = [0,2,0,0,0,4,7,10,4,10].

Expected: 0 2 0 0 0 4 7 10 4 10 ✓.

So B_7 = 7, meaning alien 7's count went 10 → ... loses at times 8,9,10 → 3 losses → 7. So g_7 = 10, and N - j = 3, so B_7 = 10 - 3 = 7. But I computed g_7 = 9. So my z computation gave 3 but actual was 4 (adults with >=1 = 4 out of 6 adults → zeros = 2: aliens 1 and 3).

Ah, I made an error with alien 5: at time 5, alien 5 receives 3 gifts (g_5 = 3), not 0. Let me recheck: at time 5, adults with >=1: alien 2 (8), alien 3 (2), alien 4 (4). Alien 1 is 0. So 3 gifts to alien 5. So g_5 = A_5 + 3 = 0 + 3 = 3. But my formula: g_5 = A_5 + (j-1-z) = 0 + (4 - z). At j=5, z should be 1 (only alien 1 is zero among adults 1..4). 4 - 1 = 3 ✓. So g_5 = 3, and D_5 = 5 + max(3,1) + 1 = 9. So alien 5 counted as zero from time 9 onward, not 6. My earlier manual trace incorrectly computed g_5 = 3 → then I wrote idx = 5+0+1 = 6 mistakenly using g_5 = 0. Let me redo the full trace with the algorithm:

A = [2,9,1,2,0,4,6,7,1,5], N=10.

j=1: z = 0. g_1 = 2 + 0 = 2. idx = 1+2+1 = 4. zeroAt[4]=1. B_1 = max(2-9,0)=0 ✓
j=2: z += zeroAt[2]=0 → 0. g_2 = 9 + (1-0) = 10. idx = 2+10+1 = 13. B_2 = max(10-8,0)=2 ✓
j=3: z += zeroAt[3]=0 → 0. g_3 = 1 + 2 = 3. idx = 3+3+1=7. B_3 = max(3-7,0)=0 ✓
j=4: z += zeroAt[4]=1 → 1. g_4 = 2 + (3-1) = 4 ✓ (actual 4). idx = 4+4+1 = 9. B_4 = max(4-6,0)=0 ✓
j=5: z += zeroAt[5]=0 → 1. g_5 = 0 + (4-1) = 3 ✓. idx = 5+3+1 = 9. B_5 = max(3-5,0)=0 ✓
j=6: z += zeroAt[6]=0 → 1. g_6 = 4 + (5-1) = 8 ✓. idx = 6+8+1=15. B_6 = max(8-4,0)=4 ✓
j=7: z += zeroAt[7]=1 → 2. g_7 = 6 + (6-2) = 10 ✓. idx = 7+10+1=18. B_7 = max(10-3,0)=7 ✓
j=8: z += zeroAt[8]=0 → 2. g_8 = 7 + (7-2) = 12 ✓. idx=8+12+1=21. B_8 = max(12-2,0)=10 ✓
j=9: z += zeroAt[9] = zeroAt[4]... no: zeroAt[9] = 1 (alien 4, idx 9) + 1 (alien 5, idx 9) = 2 → z = 4. g_9 = 1 + (8-4) = 5 ✓. B_9 = max(5-1,0)=4 ✓
j=10: z += zeroAt[10]=0 → 4. g_10 = 5 + (9-4) = 10 ✓. B_10 = 10 ✓.

All match. 

Edge: idx may exceed N+2; we should size array as N+3 and clamp/skip pushes with idx > N.

Implementation with N up to 5e5: Python loop is fine (5e5 iterations). Read fast with sys.stdin.buffer.

Code:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    zeroAt = [0] * (n + 3)
    out = []
    z = 0
    for j in range(1, n+1):
        z += zeroAt[j]
        g = int(A[j-1]) + (j - 1 - z)
        idx = j + (g if g > 1 else 1) + 1
        if idx <= n + 1:
            zeroAt[idx] += 1
        b = g - (n - j)
        out.append(b if b > 0 else 0)
    sys.stdout.write(' '.join(map(str, out)))
main()
```

Wait: `int(A[j-1])` — A elements are bytes; converting is fine. Better: `A = list(map(int, data[1:1+n]))`.

Note: g could exceed array bounds only in idx; fine.

Careful: z index range: zeroAt has size n+3, index j up to n, pushes idx up to n+1 allowed. Good.

Also potential subtlety: is it true that once an adult hits 0 it stays 0? Yes, adults never receive stones again.

Also, must confirm the "adult who has at least one stone" includes aliens who just became adult previously at time i and immediately... At time i, alien i becomes adult; then all adults (1..i-1) with >=1 give. The set of adults includes aliens who became adults earlier. Yes.

Also consider whether an alien that becomes adult at time i and immediately gives at time... no, it gives starting next time it's asked (time i+1 onwards, when it's an adult). Actually at time i+1, adult aliens are 1..i, including alien i. Yes, our model handles it: alien i loses one at times i+1, ....

Let me also double check the D_k / zero counting semantics once more with the derived condition: alien k (adult from time k) has 0 stones just before time j (j > k) iff g_k - (j - 1 - k) <= 0 iff j >= k + g_k + 1. And our idx = k + max(g_k,1) + 1. If g_k >= 1: idx = k+g_k+1 ✓. If g_k = 0: 0 stones from time k, so just before time j (j >= k+1): 0. idx = k+2 would be wrong: it should be k+1. Hmm! Let's check with sample: alien 5 in sample 3 had g_5 = 3 so not applicable. Let's construct: A = [0, 5], N = 2. Alien 1: A=0, g_1 = 0. Then at time 2, adults: alien 1 has 0 → gives nothing. g_2 = 5 + 1 = 6. So B = [max(0-1,0)=0, 6]. With my formula, idx for alien 1 = 1 + 1 + 1 = 3 > n+1 = 3? n+1 = 3, so idx=3 <= 3, zeroAt[3] += 1, but we only loop j up to n=2, so never counted. Fine here since only 1 alien before. But consider A = [0, 0, 5], N=3: g_1 = 0. alien 1 has 0 stones. At time 2: adults with >=1: none → g_2 = 0. At time 3: adults 1,2 both 0 → g_3 = 5. With idx formula: alien 1: idx = 1+1+1 = 3 → counted at time 3, giving z=1 at j=3 → g_3 = 5 + (2-1) = 6. Wrong! Correct: z at j=3 should be 2 (aliens 1 and 2 both zero), g_3 = 5 + (2-2) = 5.

Hmm, so with g_1 = 0, alien 1 has 0 from time 1, so just before time 2 it's 0 → should be counted from time k+1 = 2, not k+2. So idx should be k + max(g_k, 1) when... let's redo: alien k contributes to z at time j iff (g_k = 0 and j >= k+1) or (g_k >= 1 and j >= k + g_k + 1). 

If g_k = 0: k + g_k + 1 = k+1 ✓ — so actually the formula idx = k + g_k + 1 works for g_k = 0 too! k + 0 + 1 = k+1. Great, so idx = k + g_k + 1 in both cases. Let me re-derive: alien k has 0 just before time j iff j - 1 - k >= g_k (since count = g_k - (j-1-k) clamped at 0) — with g_k = 0, count = 0 always, and condition j-1-k >= 0 → j >= k+1 ✓. So idx = k + g_k + 1 universally.

Great, so simplify: idx = j + g + 1.

Let me re-verify sample 3 with idx = j + g + 1:
j=1: g=2, idx=4 ✓ (same as before since g>=1). All the same since g>0 mostly. j=5: g=3, idx=9 ✓. Fine.

So the earlier issue was only my manual mistake. Good.

Final code:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    zeroAt = [0] * (n + 2)
    res = []
    z = 0
    for j in range(1, n + 1):
        z += zeroAt[j]
        g = A[j-1] + j - 1 - z
        idx = j + g + 1
        if idx <= n + 1:
            zeroAt[idx] += 1
        b = g - n + j
        res.append(b if b > 0 else 0)
    sys.stdout.write(' '.join(map(str, res)))
main()
```

Array size n+2 gives indices 0..n+1 ✓.

Performance: 5e5 iterations with simple ops — fine.

Could speed up but it's fine.

Let me also sanity check A_i values up to 5e5 and gifts up to N — total g up to ~1e6, idx up to ~1.5e6 but we clamp pushes to <= n+1, which is fine since entries beyond n+1 never matter (z only read up to index n... well, index n only). Actually entries at index n+1 also never matter but harmless.

Done.
</thinking>

## Approach

**Key observations:**

1. An alien only receives stones at the moment it becomes an adult (time $i$ for alien $i$). After that, it only loses stones. So **once an adult has 0 stones, it stays 0 forever**.

2. Let $g_j$ = stones alien $j$ has right after time $j$. Then:
$$g_j = A_j + (\text{number of adults } 1..j-1 \text{ with} \ge 1 \text{ stones just before time } j) = A_j + (j-1-z_{j-1})$$
where $z_{j-1}$ = number of adults with 0 stones.

3. After time $j$, alien $j$ loses exactly one stone per year at times $j+1,\dots,N$ (that's $N-j$ events), stopping at 0. So the final answer is
$$B_j = \max(g_j - (N-j),\, 0)$$

4. Alien $k$ has 0 stones just before time $j$ iff $g_k - (j-1-k) \le 0$, i.e. $j \ge k + g_k + 1$. So each alien $k$ "joins the zero count" exactly once, at time $k+g_k+1$.

Thus I keep a running counter `z` and an array `zeroAt[idx]` counting how many aliens first become zero at time `idx`. At iteration $j$: add `zeroAt[j]` to `z`, compute $g_j$, schedule its future zero-time, and output $\max(g_j-(N-j),0)$. This is $O(N)$.

**Verification on sample 3** ($N=10$, $A=[2,9,1,2,0,4,6,7,1,5]$): $g = [2,10,3,4,3,8,10,12,5,10]$, zeros tracked at times 4, 7, 9 → giving $B = [0,2,0,0,0,4,7,10,4,10]$ ✓

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))
    zeroAt = [0] * (n + 2)
    res = []
    z = 0
    for j in range(1, n + 1):
        z += zeroAt[j]                 # adults with 0 stones just before time j
        g = A[j - 1] + j - 1 - z      # stones alien j gets at time j
        idx = j + g + 1               # first time alien j owns 0 stones
        if idx <= n + 1:
            zeroAt[idx] += 1
        b = g - (n - j)
        res.append(b if b > 0 else 0)
    sys.stdout.write(' '.join(map(str, res)))

main()
```