<thinking>
The number of stones lost by alien i after N years: alien i gives away a stone at each event after it becomes adult... Let's think.

Events at year i (i=1..N): alien i becomes adult, every adult (aliens j < i, since j becomes adult at year j ≤ i-1... actually adults at that moment are those who became adult earlier, i.e., j < i) who has at least one stone gives one stone.

Number of gifts alien i gives: at each year t > i, alien i is an adult and if it has at least one stone, it gives one. So alien i gives 1 stone at each of years i+1,...,N where it has ≥1 stone.

Total losses for alien i: it loses until it reaches 0 (then can't give). Actually if it's at 0 at some point, it can never gain again (it only loses). So alien i loses min(A_i, N-i) stones... careful: it loses one each year until either A_i hits 0 or N-i events pass. So loss = min(A_i, N-i). Wait but does having 0 stop? Yes, once 0 stays 0 since it never gains. So B_i = A_i - min(A_i, N-i).

Check sample 1: N=4, A=5 0 9 3. B1 = 5 - min(5,3)=2 ✓. B2 = 0 - min(0,2)=0 ✓. B3=9-min(9,1)=8? But expected 10. Hmm.

So B3 = 10, gained. Right, aliens gain stones from gifts. So need more.

Let's count gifts received. Alien i receives stones at years t > i when alien t becomes adult, and alien i has ≥1 stone at that time.

Let's simulate reasoning: Let L_i = number of gifts alien i gives = number of years t>i where alien i has ≥1 stone. Since stones only decrease by gifts, alien i has ≥1 stone during years until depleted.

Let S_i = A_i - (number given before) ... Let's define: alien i has A_i initially, becomes adult at year i. Starting from year i, it gives one stone each year t = i+1, ..., up to N, as long as count > 0. So it gives g_i = min(A_i, N - i) stones total. Its final amount B_i = A_i - g_i + (gifts received).

Gifts received by alien i: sum over t from i+1 to N of [alien i has ≥1 stone at the moment of the gift] = number of years t in (i, N] during which alien i has ≥1 stone at that time.

Alien i has stones from start until it's depleted. It starts giving at year i+1. It gives g_i stones at years i+1, ..., i+g_i (if g_i < N-i, meaning A_i < N-i, then depleted after year i+A_i, having stones >0 during years up to i+A_i). Hmm, let's define carefully.

Alien i's stone count over time: at time just after becoming adult (year i, before receiving gifts? Order: alien i becomes adult, then all adults give gifts, including alien i itself? "every adult who has at least one stone gives exactly one stone to the alien who has just become an adult" — the alien who has just become an adult is now an adult. Does it give? Presumably not — it just became adult and receives. But does it count as adult for giving at that same event? In sample, let's compute.

Let's define count c_i(t) = stones of alien i at time t (t=0..N). Alien i gives at events t if it's an adult before event t (adults at event t are those with index < t, since they become adult at year index; at event t, alien t just became adult, so giving adults are those with index < t... but alien i with i<t is adult already at earlier event too).

Actually aliens with index < t became adult at year index < t, so they've been adults for events index..? Alien i becomes adult at year i, event at year i. Does alien i give at event i? At event i, it becomes adult and receives gifts. If it also gives, then it loses one. Let's test with sample: N=4, A=(5,0,9,3), result B=(2,0,10,5).

Alien 4: A=3, B=5, gained 2 = number of gifts it received: at events 2 and 3? Let's check: alien 3 has 9 stones (adult from year 3), alien 2 has 0 stones, alien 1 has 5 stones.

Event 1: alien 1 becomes adult. Adults before event: none (alien 1 is not yet). Actually aliens are minors initially, alien 1 becomes adult at year 1. No adults give. (1,0,9,3). Matches "After 1 year, (5,0,9,3)".

Event 2: alien 2 becomes adult. Adults: alien 1 (has 5 ≥ 1) gives 1. Alien 2 has 0 so doesn't give? Result (4,1,9,3): alien 1 = 4, alien 2 = 1. Yes alien 2 receives 1.

Event 3: adults: alien 1 (4 stones), alien 2 (1 stone). Alien 2 gives? Result (3,0,11,3): alien 2 goes 1→0, so alien 2 gives 1. Alien 3 receives 2 → 11. So the alien who just became adult doesn't give at that event, but existing adults give.

Event 4: adults 1,2,3. Alien 1 has 3, alien 2 has 0, alien 3 has 11. Alien 1 gives → 2, alien 3 gives → 10, alien 4 receives 2 → 5. Result (2,0,10,5) ✓.

So alien i gives at events t = i+1, ..., N (if it has ≥1 stone at each). And it may receive gifts at those events too.

So loss for alien i = min(A_i_at_that_time..., N-i) but with possible receipt... Hmm, receipt can occur at events t > i too, which could keep it above 0? No — once it reaches 0 at some event, it never receives again? Could it receive again? It receives gifts at event t if it has ≥1 stone at that moment. So once 0, it stays 0 forever. So stones are monotonically non-increasing, and it gives one at each event t=i+1..N while >0.

So: alien i gives at events until depleted. If A_i (at year i, before any gifts received from then on — but it may receive gifts at events i+1..., which could delay depletion!) Hmm, complicated: alien i receives gifts too, which may prolong.

Let's think of it differently: consider total. Let's define: at event t, number of adults with ≥1 stone = number of gifts given = number received by alien t.

Let's think about which aliens are non-zero over time. Let's just find final answer formula.

Alternative approach: think of process. Alien i has stones. Each year t > i it gives 1 if >0. It also receives.

Let's compute: Let f_i = final stones B_i.

Let's define for each alien, the timeline: it loses 1 per year from year i+1 onwards, but gains at events where it's non-zero.

Let's think: The number of gifts alien i receives at events t > i equals the number of events t in (i, N] at which alien i still has ≥1 stone just before event t.

Let g_i = number of losses = min over... Let's say alien i loses at events i+1, i+2, ..., as long as it has ≥1. Let k_i = number of events it loses. Then it gains k'_i = number of events in (i,N] where it has ≥1 just before.

Note: at event t, it has ≥1 just before iff it hasn't been depleted yet, i.e., t ≤ i + k_i (since it depletes after losing k_i stones at events i+1..i+k_i; it has ≥1 at event i+j for j ≤ k_i). Wait: at event i+1, has A_i ≥ 1? If yes, loses. It has ≥1 at event i+j iff j ≤ k_i. So number of events in (i,N] where it has ≥1 before is min(k_i, N-i). And k_i = min(k_i, ...)? Losses happen at events i+1..i+k_i all ≤ N. So k_i ≤ N-i, hence min(k_i, N-i) = k_i. So gains = k_i = losses!

Wait but the "just before" at event i+j: it has ≥1 iff it hasn't depleted, i.e., it has lost ≤ A_i... Hmm let's be careful. It gains at events where it has ≥1 just before, which coincides with events where it gives (since it's an adult and ≥1). But at event i+j where j ≤ ... hmm, it may receive a gift at the same event it gives, which prevents depletion earlier.

Let's re-derive: Let d = number of events at which alien i gives. It gives at event i+j (j=1,2,...,N-i) if it has ≥1 just before. It has ≥1 just before event i+j iff (A_i + total received at events i+1..i+j-1) - (number given at events i+1..i+j-1) ≥ 1.

Since it gives at event i+j too (if ≥1) and receives at event i+j (yes: it receives at event i+j iff it has ≥1 just before, which is the same condition!). Hmm, so it receives at event i+j exactly when it gives at event i+j. Interesting — so at each event where it gives, it also receives 1. So net zero at those events!

Wait, then it never depletes? Let's check with sample: alien 1 with 5 stones: events 2,3,4. At event 2 it gives (4 stones after) and receives 1 (alien 2 became adult, but alien 2 has 0, doesn't give). So alien 1 receives only when some other alien gives.

Ah I conflated: alien i receives at event t when alien t becomes adult and alien i gives — but the gifts received by alien i come from other aliens at events t > i. So alien i receives at event t only if alien i gave at event t? No! Alien i receives at event t when alien i becomes adult, i.e., t = i only. Hmm wait.

Re-read: "When someone becomes an adult on this planet, every adult who has at least one stone gives exactly one stone as a congratulatory gift to the alien who has just become an adult." So alien i receives only at event i (year i). After that, it only gives.

So alien i: receives at year i the number of adults with ≥1 stone at that time, i.e., number of aliens j < i with ≥1 stone just before event i. Then it loses min(stones, N-i) over years i+1..N.

So B_i = A_i + (gifts received at year i) - min(A_i + gifts, N-i).

Check sample: alien 3 at event 3: adults before: alien 1 (4 stones), alien 2 (0 stones). So receives 1 → 9+1 = 10. Then loses min(10, 4-3=1) = 1 → 9? But expected 10. Hmm.

Hmm. Sample: after 3 years: (3,0,11,3). Alien 1: 5 → after event 2: 4, after event 3: 3. So alien 1 gives at event 3 too. Alien 3: 9 → 11 at event 3, gaining 2 (from alien 1 and alien 2). So alien 2 with 1 stone gives at event 3.

Then after 4 years: (2,0,10,5): alien 3 loses 1 → 10, alien 4 gains 2. So alien 3 loses 1 at event 4. B_3 = 10 = 9 + 2 - 1. So min(11, 1) = 1, and 11 - 1 = 10. Right, I miscomputed: A_3 + gift = 11, lose min(11,1)=1 → 10 ✓.

Alien 1: A=5, receives 0 at event 1 (no adults), gives at events 2,3,4 → 5 - 3 = 2 ✓.

Alien 4: A=3, receives at event 4: adults with ≥1: alien 1 (3), alien 2 (0), alien 3 (11) → 2 gifts → 5 ✓.

Great. So we need for each i: G_i = number of j < i with C_j > 0 just before event i, where C_j = A_j - min(A_j, i-1-j)?? Let's compute: alien j (j < i) has lost 1 stone at each event t = j+1, ..., i-1, i.e., (i-1-j) losses, as long as it had stones. So C_j just before event i = max(A_j - (i-1-j), 0) — but careful: it depletes and stays 0, so C_j = max(A_j - (i-1-j), 0). Actually if A_j - (i-1-j) would go negative, it's capped at 0, which is max with 0. So C_j = max(A_j - (i-1-j), 0) = max(A_j + j - i + 1, 0).

Then G_i = #{j < i : A_j + j > i - 1} = #{j < i : A_j + j ≥ i}.

Then B_i = A_i + G_i - min(A_i + G_i, N - i).

Check sample 2: N=5, A = 4 6 7 2 5.
i=1: G_1=0. B_1 = 4 - min(4, 4) = 0 ✓.
i=2: G_2 = #{j=1: A_1+1 = 5 ≥ 2} = 1. total = 6+1 = 7. lose min(7, 3) = 3 → 4 ✓.
i=3: adults j=1: A+1=5 ≥ 3 yes; j=2: 6+2=8 ≥3 yes → G=2. total 7+2=9, lose min(9,2)=2 → 7 ✓.
i=4: j=1:5≥4 yes; j=2:8; j=3: 7+3=10 → G=3, total 2+3=5, lose min(5,1)=1 → 4 ✓.
i=5: j=1: 5≥5 yes; j=2:8; j=3:10; j=4: 2+4=6 ≥5 yes → G=4, total 5+4=9, lose min(9,0)=0 → 9 ✓.

Sample 3 check quickly for a couple: N=10, A = 2 9 1 2 0 4 6 7 1 5.
i=10: G = #{j≤9: A_j + j ≥ 10}: j=1:3 no; 2:11 yes;3:4 no;4:6 no;5:5 no;6:10 yes;7:13 yes;8:15 yes;9:10 yes → G=5. total 5+5=10, lose min(10,0)=0 → 10 ✓.
i=9: G=#{j≤8: A_j+j ≥ 9}: 1:3,2:11,3:4,4:6,5:5,6:10,7:13,8:15 → yes for 2,6,7,8 → G=4. total 1+4=5, lose min(5,1)=1 → 4 ✓.

Great. Now implement efficiently: count of j < i with A_j + j ≥ i. Use a BIT over values v = A_j + j, or a difference/counting approach: cnt[v] = number of j with A_j+j = v, and we need suffix sums up to N. Process i from 1 to N, maintain counts for j < i. Use Fenwick tree with size up to 10^6. N up to 5e5, values up to 1e6. Fenwick is O(N log N) ~ fine in Python (5e5 * 20 = 1e7 ops, might be ~5-10 s in Python... risky). Alternative: use a different approach.

Alternative: use numpy-based approach? Let's think: G_i = #{j<i: A_j + j ≥ i} = (i-1) - #{j<i: A_j + j < i} = (i-1) - #{j<i: A_j < i - j}.

Hmm, we could use a Fenwick tree implemented in Python but vectorized? Let's think of a smarter method.

Alternative approach: since each query is "count of indices j < i with v_j ≥ i", where v_j = A_j + j and query threshold i increases with i. Two-pointer style: We add elements as i increases and threshold increases. Use a BIT with suffix counting... Or use a "count array" with a pointer:

Maintain a multiset of v values. Since thresholds increase monotonically, but insertions also happen. Hmm, use a Fenwick tree — simplest.

Alternatively, use sqrt decomposition with numpy: maintain counts array over values 0..2N, and maintain suffix sums recomputed... Query is suffix sum from i to max. We can maintain array cnt of size M and a Fenwick. Let's just do Fenwick but with a trick: process with numpy blocks.

Actually simpler: Use a Fenwick tree implemented over reversed indices, with prefix sums. Let's estimate speed: Fenwick update+query each ~log2(1e6)=20 iterations of pure Python → 5e5 * 2 * 20 = 2e7 loop iterations → too slow in Python (~10-20s).

Better: offline approach. Note G_i = number of pairs. Alternative: think of it as counting, for each i, #{j < i : A_j + j ≥ i}.

We can compute using a different decomposition: Let's define array c where c[v] counts. We need prefix over j and suffix over v. This is a 2D dominance counting. Offline with sorting: process i in increasing order, insert v_j = A_j+j into a BIT indexed by v, query suffix count.

Alternative: Since the queries are thresholds i increasing and insertions in index order, we can use a "bucket" approach: maintain a boolean/count array over values; use blocks of size B. Insert: increment count in block, and block sums array. Query suffix sum from i: sum of full blocks after block of i plus partial. Complexity per op O(M/B + B). With M = 1e6, B = 1000: 1000+1000 = 2000 per op * 5e5 = 1e9 — too slow.

Better: use numpy for the query partial sums? Hmm.

Alternative smarter: reformulate. B_i = A_i + G_i - min(A_i+G_i, N-i). Hmm.

Alternative approach: simulate the process differently. Let's think about what the process looks like in terms of a simpler characterization.

Let's define for each alien j, its "survival": it has stones > 0 at time just before event i iff A_j + j ≥ i (derived). So define S_j = A_j + j (last time it's alive... actually it has >0 just before event i iff i ≤ A_j + j, and it can give at events up to min(N, A_j+j)... hmm).

G_i = #{j < i: j ≤ A_j + j} = #{j < i : j ≤ S_j}.

Hmm, this is counting "good" j with j < i where good means A_j ≥ 0... wait j ≤ A_j + j ⟺ A_j ≥ 0 which is always true! Wait: A_j + j ≥ i, and j < i. Let me recheck: condition is A_j + j ≥ i. For sample i=1: j must be < 1, none. For i=10 in sample 3, j=1: A_1+1 = 3 ≥ 10? No. So condition is A_j + j ≥ i, with j < i. Since A_j can be 0, j + 0 = j < i so no. Fine, condition isn't trivially true. OK.

So G_i = #{j < i : A_j ≥ i - j}, i.e., alien j had enough stones initially to still have some at time i-1... fine.

Now for efficiency: Let's use a Fenwick tree but vectorize using numpy? Or use a clever offline method:

Approach: For each i, we need count of j < i with A_j + j ≥ i. Equivalent to count of j in [1, i-1] with A_j ≥ i - j.

Alternative: note that A_j + j ≥ i means alien j is "alive" at time i-1. The set of alive aliens changes...

Another approach: divide and conquer / merge sort? That's also O(N log N).

Practical approach in Python: use Fenwick tree with size 2N+2 and hope it's fast enough? 5e5 * (20+20) loop iterations. In CPython, a simple Fenwick loop iteration is ~0.1-0.2 µs? Actually more like 0.15 µs per simple iteration including list indexing and while check. 2e7 iterations → ~3-5 seconds. Risky but maybe acceptable? AtCoder-like judge with time limits unknown here.

Alternative faster: use a "bit-parallel" approach with big integers? Counting suffix sums... hmm.

Let's think of a numpy-vectorized solution.

Observation: G_i = (i-1) - #{j < i : A_j < i - j}. Hmm.

Alternative: Let's think about it as: alien j gives gifts at events i where i ≤ A_j + j and j < i ≤ N. So alien j contributes 1 gift to each alien i in (j, min(N, A_j+j)]. So the gifts are interval additions! G_i = number of j such that i ∈ (j, min(N, A_j+j)].

That's a range-update point-query problem: for each j, add 1 to range [j+1, min(N, A_j+j)]. Use difference array! d[j+1] += 1, d[min(N,A_j+j)+1] -= 1, then prefix sum.

So G_i = prefix sum of difference array. That's O(N) with numpy.

So algorithm:
- Read N, A (0-indexed: A[0..N-1] corresponds to aliens 1..N).
- diff = zeros(N+2)
- For each alien j (1-indexed): lo = j+1, hi = min(N, A_j + j). If lo ≤ hi: diff[lo] += 1, diff[hi+1] -= 1.

Vectorize: create arrays j = arange(1, N+1), lo = j+1, hi = np.minimum(N, A + j). Then use np.bincount or np.add.at? Simpler: build diff via np.add.at on flat indices, or compute counts:

d = np.zeros(N+2, dtype=np.int64)
np.add.at is slow-ish but ok? Alternative: use bincount twice:
lo_arr = lo[lo <= hi], hi_arr = hi[lo<=hi]+1
d += np.bincount(lo_arr, minlength=N+2) - np.bincount(hi_arr, minlength=N+2)

Then G = np.cumsum(d[:N]) (indices 1..N).

Then T = A + G, B = T - np.minimum(T, N - i) where i = 1..N → N - i = N - j.

Output B.

Let's verify with sample 1: N=4, A=[5,0,9,3] (1-indexed: A_1=5,...).
j=1: lo=2, hi=min(4, 5+1=6)=4 → contributes to i=2,3,4.
j=2: lo=3, hi=min(4, 0+2=2)=2 → lo>hi, none.
j=3: lo=4, hi=min(4, 9+3=12)=4 → i=4.
j=4: lo=5 > N=4, none.
G = [0, 1, 1, 2].
T = [5, 1, 10, 5]. B_i = T - min(T, 4-i): i=1: 5 - min(5,3)=2 ✓; i=2: 1-min(1,2)=0 ✓; i=3: 10-min(10,1)=9? But expected 10!

Hmm. Expected B_3 = 10. T_3 = A_3 + G_3 = 9+1 = 10, lose min(10, N-i = 1) = 1 → 9. But expected 10. Contradiction with my earlier check!

Earlier I checked: alien 3 receives 2 at event 3 (from alien 1 with 4 stones and alien 2 with 1 stone), giving 11, then loses 1 → 10. I computed G_3 = 1 above using the condition A_j + j ≥ i: j=2: A_2 + 2 = 0 + 2 = 2 ≥ 3? No. But alien 2 had 1 stone at time just before event 3 (received from alien 1 at event 2). So alien 2's stone count at time i-1 isn't max(A_j - losses, 0) — it also receives!

Right. Alien 2 receives a gift at event 2, so it has 1 stone at event 3 and gives.

So the simple model is wrong. Need to account for gifts received.

OK so full simulation-ish needed. Let's think again.

Let's define C_j(t) = stones of alien j at time just before event t (t from 1..N), with C_j(t) = A_j for t ≤ j... Actually alien j receives at event j.

Let's define: alien j gives at events t = j+1, ..., N while it has ≥1 stone. It receives at event j: R_j = #{adults with ≥1 stone just before event j} = #{i < j : C_i(j) ≥ 1}.

So after event j, alien j has A_j + R_j.

Then it gives at events j+1, j+2, ... as long as it has ≥1.

So the question: which aliens have ≥1 stone at time just before event t?

Let's define D_j(t) = stones just before event t = A_j + [t ≥ j] R_j - #{gifts given at events j+1..t-1}.

Hmm. Let's think: aliens give gifts. Total gift count at event t = #{i < t: D_i(t) ≥ 1}.

Key insight: Let's think about how many stones each alien has at time t. Note gifts received happen at event j only, so after event j, alien j has A_j + R_j and thereafter decreases by 1 each year (as long as positive) — but R_j depends on earlier aliens' states.

Let's define P_j = A_j + R_j (stones right after event j). Then alien j is alive (≥1) at time just before event t (t > j) iff P_j ≥ t - j. And at event j itself, it's alive iff A_j ≥ 1 (well, for R_j counting: aliens i < j with ≥1 stone just before event j: D_i(j) = A_i - max(0, (j-1-i)) but capped at 0... since alien i only gives, before event j it has max(A_i - (j-1-i), 0) if i < j (it gives at events i+1..j-1, that's j-1-i events). Wait but does it give at event j? No, because at event j it just became adult; giving adults are those who became adult before, i.e., i < j, and they give at events i+1..? Hmm, alien i gives at events after i. At event j (j > i), does alien i give? Yes if it has ≥1. So before event j, alien i has given at events i+1, ..., j-1 → j-1-i stones. So D_i(j) = max(A_i - (j-1-i), 0).

So R_j = #{i < j : A_i - (j-1-i) ≥ 1} = #{i < j : A_i + i ≥ j} = #{i < j : A_i + i + 1 ≥ j}.

Hmm, that's a simpler condition, computable with the difference-array trick! Great — R_j only depends on initial A_i, since aliens i < j never receive after their event.

So: R_j = #{i ∈ [1, j-1] : A_i + i ≥ j} (since A_i - (j-1-i) ≥ 1 ⟺ A_i + i ≥ j).

Then P_j = A_j + R_j. Then final B_j = P_j - min(P_j, N - j).

Let's verify sample 1: A = [5,0,9,3], N=4.
R_1 = 0. P_1 = 5.
R_2 = #{i=1: 5+1=6 ≥ 2} = 1. P_2 = 0+1 = 1.
R_3 = #{i=1: 6≥3 yes; i=2: 0+2=2 ≥3 no} = 1. Hmm but we said alien 3 receives 2 (from aliens 1 and 2). Alien 2 has 1 stone just before event 3: D_2(3) = A_2 - (3-1-2) = 0 - 0 = 0. Hmm, alien 2 became adult at event 2, and event 3 is after; does alien 2 give at event 3? Yes if it has ≥1. D_2(3) = P_2 - (number of gifts given at event 2+1..2) hmm. Let me redo: alien 2 gave at event... it became adult at event 2, and gives at events 3, 4, ...? Wait, in sample after event 2: (4,1,9,3), after event 3: (3,0,11,3). Alien 2 gave at event 3 (1→0). So alien j gives starting at event j+1. So just before event j, alien i (i<j) has given at events i+1,...,j-1, i.e., j-1-i times. For i=2, j=3: 3-1-2 = 0 times. So D_2(3) should be 1, not 0. My formula max(A_i - (j-1-i), 0) = max(0 - 0, 0) = 0, which is wrong because alien 2 received a gift.

Right — alien i receives at event i, so for i < j, D_i(j) = A_i + R_i - max(0, number of gifts given by i at events i+1..j-1) = max(A_i + R_i - (j-1-i), 0).

So R_j = #{i < j : A_i + R_i - (j-1-i) ≥ 1} = #{i < j : A_i + R_i + i + 1 ≥ j}.

But R_i depends on R for smaller indices — sequential dependency. Still computable incrementally: process j from 1 to N; maintain a structure to count #{i < j : (A_i + R_i + i) ≥ j - 1}, i.e., value V_i = A_i + R_i + i, count of those with V_i ≥ j-1.

This is again the same 2D problem but now sequential (R computed online). Fenwick tree needed: O(N log N) in Python — could be slow but let's think about a smarter approach.

Alternative: note that R_j ≤ j-1 and typically... Hmm.

Let's think about structure: Once an alien i has P_i = A_i + R_i stones, it gives at events i+1..i+P_i (i.e., it's "alive" up to time i + P_i). Let's define e_i = i + P_i = i + A_i + R_i (last time it has ≥1 stone... it has ≥1 just before event i + P_i, gives then). So alien i contributes a gift to each event t ∈ [i+1, min(N, e_i)].

So R_j = #{i < j : e_i ≥ j} where e_i = i + A_i + R_i, i.e., R_j = number of "alive" aliens before j.

Since R_j is non-decreasing? Not necessarily... e_i grows as we go? Hmm.

Total number of gifts overall = sum R_j = sum over i of (min(N, e_i) - i) clipped at ≥0. Total gifts ≤ ... hmm, each R_j ≤ j-1 ≤ N-1, so sum could be O(N^2)? But sum of R_j = total gifts = sum over i of gifts given by alien i ≤ sum P_i ≤ sum A_i + total gifts... Hmm, total gifts G_total = sum_i R_i, and also = sum_i (number of gifts alien i gives). Each alien i gives at most min(P_i, N-i) gifts. P_i = A_i + R_i.

Hmm, note sum_i P_i = sum A_i + G_total, and G_total = sum of gifts given ≤ sum over i of min(P_i, N-i). So G_total ≤ sum A_i? No: sum_i min(P_i, N-i) ≤ sum_i P_i = sum A + G_total — no bound. Hmm, but actually total gifts given ≤ total number of events N times number of alive aliens.

Hmm, actually think: can R_j be large? R_j ≤ j-1. And each alien i contributes to at most min(N, e_i) - i events. If many aliens have large A, e.g., all A_i = 5e5 and N = 5e5, then e_i = i + A_i + R_i huge, so all aliens give at every event after theirs, so R_j = j-1, so P_j = A_j + j - 1, e_j ~ 2j. Then sum of gifts ~ N^2/2 = 1.25e11 gifts. That's fine numerically (Python ints), but the total number of "contributions" is O(N^2) — but we're counting with intervals, so it's fine as long as we can compute R_j efficiently.

So we need efficient computation of R_j online. Fenwick over values e_i, query count of e_i ≥ j. Values e_i ≤ i + A_i + R_i ≤ N + 5e5 + N ~ 1.5e6. Query threshold j-1... Let's define condition: alien i contributes to event j iff i < j ≤ min(N, e_i). So R_j = #{i : i < j ≤ e_i} (with e_i ≥ i always since A_i + R_i ≥ 0).

Since i < j and e_i ≥ j. Note e_i = i + A_i + R_i.

Approach with Fenwick: standard. But we could also note that thresholds j increase by 1 each step while new insertions occur. Hmm, can we do two-pointer? Insertions happen at i with value e_i which are not monotonic in general (e_i = i + A_i + R_i; i increases, A_i arbitrary, R_i arbitrary but bounded). Not monotonic.

But: maybe we can use a "bucket + suffix" approach with numpy? Let's consider a different tactic: block decomposition with amortized recomputation.

Alternative approach: use a Fenwick tree but implemented efficiently. Actually, here's an idea: since we need suffix counts with monotonically increasing query threshold j, we can maintain a counting array cnt of size M (values 1..M) and maintain a "pointer" for suffix sums? The issue: inserting elements with small values after we've passed the pointer requires recomputation. But: we could maintain suffix counts via a BIT anyway.

Hmm, let me reconsider: maybe there's a neat characterization of R_j that's simpler.

Let's think: R_j = #{i < j : e_i ≥ j} where e_i = i + A_i + R_i.

Claim: R_j is non-decreasing in j? If alien i contributes to event j, then e_i ≥ j; does it contribute to event j+1? Need e_i ≥ j+1. Not necessarily (if e_i = j exactly). So R_{j+1} could be less than R_j? Let's see: R_{j+1} = #{i ≤ j : e_i ≥ j+1}. R_j = #{i ≤ j-1 : e_i ≥ j}. Hmm.

Hmm, consider: alien i alive at event j means it has ≥1 stone before event j. Hmm.

Let's think about the total structure differently. Perhaps think in terms of "the k-th alien". Hmm.

Alternative: let's consider the sum over all events. Total gifts at event j = R_j. Also each alien i gives min(P_i, N - i) gifts...

Let's think about whether R is "almost" monotone. Let's just implement the Fenwick and check speed. Alternatively, implement a smarter approach: process in blocks with numpy.

Block approach: Process j in blocks of size B (say 1024). Within a block, we need R_j for j in block = (number of previously processed aliens i (i < block start) with e_i ≥ j) + (number of aliens within the block, i < j, with e_i ≥ j). The first part: we can compute counts of previously processed e_i values in a histogram over ranges, then for each j compute suffix count = number of previous e_i ≥ j. If we bucket previous values into buckets of size B, then for query j: count = (sum of full buckets ≥ j's bucket boundary) + partial count within bucket. Maintaining bucket sums array and recomputing suffix sums of buckets once per block: O(M/B) per block for suffix sums of buckets, O(B) per element for partial (linear scan over bucket contents — but bucket contents up to M/B... hmm, could be expensive).

Alternatively, sort. Hmm.

Alternative clean approach: offline with sorting/merging? R depends online though.

Let me think about the problem more cleverly.

Let's think about what the answer looks like. Let's think of aliens sorted... Let's consider the process: at event j, R_j aliens give. Total stones given at event j = R_j.

Alternative view: Let's define the "death time" of alien i as when it runs out: it has stones P_i after event i, gives from event i+1 onward, dies (reaches 0) just before event i + P_i + 1... Actually it has ≥1 before events i+1..i+P_i, so after giving at event i+P_i it has 0. So it's alive (has ≥1) before events i+1,...,i+P_i.

R_j = #{i < j : i + P_i ≥ j}.

So R_j = number of intervals [i+1, i+P_i] containing j, for i < j. Note intervals start at i+1 > i, so i < j automatically when j is in [i+1, i+P_i]. So R_j = #{i : i+1 ≤ j ≤ i + P_i} = number of intervals covering j.

So R_j = coverage count at position j of intervals [i+1, i+P_i]. And P_i = A_i + R_i.

Sequential: compute R in increasing j; each R_i is known before we define interval i (since i < j when used).

Hmm. Note: coverage counts. Let's think about how coverage evolves. Coverage at j = coverage at j-1 + (starts at j) - (ends before j)... Standard.

Idea: maintain a stack / use the fact that P_i ≥ A_i and... hmm.

Alternative: Let's bound R_i. R_i ≤ i - 1. And P_i = A_i + R_i ≤ A_i + i - 1. Also e_i = i + P_i ≤ 2i + A_i - 1.

Hmm, another thought: maybe R_j is non-decreasing! Let's test: Suppose aliens 1..j all have A=0. Then R_j = 0 for all j (alien 1 gives nothing, etc.). Non-decreasing trivially.

Counterexample attempt: alien i with A_i = 1: e_i = i + 1 + R_i. Let's take N=3, A = [0, 1, 1]. R_1 = 0, P_1 = 0, interval [2, 1] empty. R_2 = #{i: i+1 ≤ 2 ≤ i+P_i} = alien 1: interval [2,1] no. So R_2 = 0. P_2 = 1, interval [3, 3]. R_3 = alien 1: no; alien 2: 3 ∈ [3,3] yes → 1. So R = [0,0,1] non-decreasing here.

Try to find a decrease: R_j > R_{j+1} requires some alien with e_i = j contributing to j but not j+1, and no other aliens joining. E.g., alien 1 with A_1 = 1: R_1 = 0, P_1 = 1, interval [2,2]. R_2 = 1. R_3: alien 1 interval [2,2] doesn't cover 3. Alien 2: interval [3, 3+P_2]. R_2 = 1 → P_2 = A_2 + 1. If A_2 = 0, P_2 = 1, interval [3,3] covers 3 → R_3 = 1. Hmm equal.

Try: N=4, A = [1, 0, 0, 0]: R_1=0,P_1=1,interval[2,2]. R_2=1, P_2=1, interval [3,3]. R_3=1, P_3=1, interval [4,4]. R_4=1. Non-decreasing.

Hmm, what if alien 2 has A_2 = 0 and R_2 = 1 → P_2 = 1, covers only [3,3]; R_3 = 1. R_4: alien 3: A_3 = 0, R_3 = 1 → P_3 = 1 → interval [4,4] covers 4 → R_4 = 1.

For R to decrease we need a "gap": an alien with e_i = j (its last covering event) and the next aliens have A=0 and R small so their intervals start at i+1 > j... e.g., alien i covers only [i+1, i+P_i] and if P_i is small relative to... Let's construct: j = 3 covered by alien 1 with e_1 = 3 (A_1 = 1, R_1 = 0, P_1 = 1, interval [2,2]) — that doesn't cover 3. Let's be careful: e_i = i + P_i, interval [i+1, i+P_i].

We want coverage at 3 = 1 (from alien i with e_i = 3) but coverage at 4 = 0. Aliens covering 3: i with i+1 ≤ 3 ≤ i+P_i. Only alien 1 (P_1 = 2, i.e., A_1 = 2, e_1 = 3, interval [2,3]). Then coverage at 4 = #{i: i+1 ≤ 4 ≤ i+P_i}: alien 1: 4 > 3 no. Alien 2: A_2, R_2 = coverage at 2 = 1 (alien 1 covers 2) → P_2 = A_2 + 1, interval [3, 3+A_2]. If A_2 = 0, interval [3,3], doesn't cover 4. Alien 3: R_3 = coverage at 3 = 1 → P_3 = A_3 + 1; if A_3 = 0, interval [4,4] covers 4! → R_4 = 1. Hmm. So with A_3 = 0 it covers 4. So R_4 ≥ 1 = R_3.

To get R_4 = 0 we'd need alien 3 not to cover 4, but P_3 = A_3 + R_3 ≥ 1 if R_3 ≥ 1, so alien 3 always covers 4 when R_3 ≥ 1 (since interval [4, 3+P_3] includes 4 as P_3 ≥ 1).

Generally: if R_j ≥ 1, then some alien i < j covers j, meaning it has stones; then alien j: R_j ≥ 1 → P_j = A_j + R_j ≥ 1 → alien j covers j+1. And coverage at j+1 ≥ 1 from alien j. But could coverage at j+1 be less than coverage at j? Coverage at j = c; at j+1, the c aliens covering j: those with e_i > j still cover j+1, those with e_i = j drop off. Alien j itself covers j+1 (if R_j ≥ 1). So R_{j+1} ≥ R_j - (#aliens with e_i = j) + 1. Hmm, could have multiple aliens with e_i = j, e.g., 2 aliens ending at j, and alien j covering j+1 → R_{j+1} = R_j - 2 + 1 < R_j. Possible?

Let's construct: need two aliens i1 < i2 < j with e_{i1} = e_{i2} = j, and j... let's try. Let's think small: we need coverage to decrease.

Try A = [2, 0, 2, ...]. Let me simulate mentally with N=5, A = [2,0,0,0,0]:
R_1 = 0, P_1 = 2, interval [2,3].
R_2 = 1 (alien 1 covers 2). P_2 = 1, interval [3,3].
R_3 = 2 (aliens 1,2). P_3 = 2, interval [4,5].
R_4 = 2 (alien 1? interval [2,3] no; alien 3 covers 4 yes; alien 2 interval [3,3] no). So R_4 = 1. Decrease! R_3 = 2 → R_4 = 1. Yes!

Check with actual simulation: A = [2,0,0,0,0], N=5.
Start: (2,0,0,0,0).
Event 1: no adults give → (2,0,0,0,0).
Event 2: alien 1 (2 stones) gives → alien 2 gets 1: (1,1,0,0,0).
Event 3: adults 1 (1 stone), 2 (1 stone) → alien 3 gets 2, alien 1 → 0, alien 2 → 0: (0,0,2,0,0).
Event 4: adults 1 (0), 2 (0), 3 (2) → alien 4 gets 1; alien 3 → 1: (0,0,1,1,0).
Event 5: adults 1(0),2(0),3(1),4(1) → alien 5 gets 2; alien 3 → 0, alien 4 → 0: (0,0,0,0,2).
Final B = (0-... ) B_1 = 2 - min(2, 4) = 0; B_2 = 0 + 1 - min(1,3) = 0; B_3 = 2 - min(2,2) = 0; B_4 = 0+1-min(1,1) = 0; B_5 = 0 + 2 - min(2,0) = 2. Total = 2. Sum initial = 2 ✓ (stones conserved).

OK so R is not monotone. So need a general online counting structure.

Let's think about complexity constraints: N up to 5e5. Python. Fenwick with 2 ops per element × 20 levels = 2e7 basic operations. Might be ~10s in CPython. Hmm. Let's think of a faster method.

Idea: Use the coverage-count view with a different formulation. R_j = #{i : i+1 ≤ j ≤ i + P_i} where P_i = A_i + R_i.

Equivalently, R_j = #{i ≤ j-1 : R_i + A_i ≥ j - i}.

Alternative idea: Note that R_i ≤ i-1, so e_i = i + A_i + R_i ≤ 2i - 1 + A_i.

Hmm, think about "how far ahead" each alien's interval extends: length P_i ≤ A_i + i.

Let me think about a divide-and-conquer approach: Compute R for all j. Split into halves. Hmm, the dependency is global.

Another idea: use the structure — total "work" might be bounded. Consider maintaining an array cnt[v] = number of aliens i (processed) with e_i = v, and maintain a running coverage array via difference: when we process alien i, we add +1 at position i+1 and -1 at position e_i + 1 in a difference array. But e_i depends on R_i which is computed by prefix sums... If we maintain a difference array d where R_j = prefix_sum(d)[j], then updates are point updates and queries are prefix sums — that's a Fenwick again (O(log N) each).

Alternative: block decomposition on the index j. Process j in blocks of size B. Within a block, we need R_j = base_j (contribution from previously processed aliens, computed as prefix sum at block start plus in-block updates from previous aliens in the same block) ... hmm, aliens within the same block also contribute to events in the same block.

Let's design: blocks of size B. For block covering [L, R], maintain:
- diff array for contributions from aliens processed before L (i.e., point updates at i+1 and e_i+1). We need prefix sums within the block for R_j: R_j = R_L_base... Actually we can maintain a running total: let S = prefix sum of diff up to L-1 (computed once at block start, O(M/B)? or maintain incrementally).

Hmm, simpler: maintain a global difference array D of size M+2. At the start of each block, compute the prefix sum at L from... we'd need to recompute. Instead, maintain a running "sum" variable: after processing all aliens up to L-1, we can compute the cumulative sum up to L by summing D[L-1] contributions... Hmm, we can maintain a scalar "cur" = sum of D[1..j] updated incrementally as we go: when we process alien i we do D[i+1] += 1 (cur += 1 at position i+1) and D[e_i+1] -= 1 (cur changes only when we reach that position later). So maintain cur as running prefix: when processing index j, cur += D[j] (before using it). Then R_j = cur. This is O(1) per element!

So: D array (size M+2), cur running prefix sum, R_j = cur after adding D[j]. But then we also need to compute P_i = A_i + R_i and its interval end e_i = i + P_i, which requires adding -1 at position e_i + 1: D[e_i+1] -= 1. And +1 at i+1: D[i+1] += 1. Both O(1)!

Wait, that's it?! Because R_j is just the coverage count, and coverage can be maintained with a difference array with O(1) updates and O(1) prefix queries. The only catch: e_i might be > M (array bound) — cap at N (since events only up to N). And e_i + 1 ≤ N+1.

Wow, so this is O(N). Let me double check the logic: R_j = #{i < j : i + 1 ≤ j ≤ i + P_i}. Define diff array D[1..N+1]. For each alien i (in increasing order), when we know P_i = A_i + R_i, we add +1 to range [i+1, min(N, i+P_i)]: D[i+1] += 1, and if min(N, i+P_i) < N: D[min+1] -= 1. Then R_j = prefix sum D[1..j]. But order of operations: we need R_i computed before processing alien i, and R_i requires all aliens < i processed. Since we process in increasing i, when we get to alien i, all aliens 1..i-1 have been processed, and their contributions are recorded in D. But D[k] for k ≤ i includes contributions from aliens j < k, all processed (since j < k ≤ i means j < i, processed).

So algorithm:
```
D = [0]*(N+3)
cur = 0
B = [0]*(N+1)  # 1-indexed
for i in 1..N:
    cur += D[i]
    R = cur
    P = A[i] + R
    hi = min(N, i + P)
    # add +1 to [i+1, hi]
    if i+1 <= hi:
        D[i+1] += 1
        cur += 1  # careful: cur is prefix sum up to i, position i+1 is future
        if hi < N:
            D[hi+1] -= 1
    B[i] = P - min(P, N - i)
```
Careful: cur is the prefix sum through position i (i.e., R_i). When we do D[i+1] += 1, that affects prefix sums at positions ≥ i+1, not current cur. So cur stays R_i. Right, no need to modify cur. But wait: is R_i equal to prefix sum D[1..i]? Yes, coverage of alien i as a receiver: R_i = #{j < i : j+1 ≤ i ≤ j+P_j}. Exactly the coverage count at position i. ✓.

Then after processing alien i, its interval [i+1, hi] gets +1, recorded in D.

Then R_{i+1} = cur + D[i+1] where cur was R_i... no wait, we must be careful: cur = sum D[1..i]. R_{i+1} = sum D[1..i+1] = cur + D[i+1]. In the loop, at step i+1: cur += D[i+1] gives sum D[1..i+1] ✓ since all D updates up to now are recorded. But note D[i+1] may be updated later? Only aliens j with j+1 = i+1, i.e., j = i, which we just processed. Alien j updates D[j+1] and D[hi_j+1] where hi_j ≥ i+1... so D[i+1] can be updated when processing alien i only (for the start) — and could D[k] be updated after we've passed position k? Updates are at positions j+1 (j processed at step j, position j+1 > j, future ✓) and hi+1 where hi ≥ j+1 so hi+1 ≥ j+2 > j ✓ future. So all updates are strictly to future positions.

So the algorithm is O(N) with plain Python loop over 5e5 — fine (maybe 0.5s).

Let's verify with sample 1: N=4, A=[5,0,9,3] (1-indexed A[1]=5,...).
D all zeros, cur=0.
i=1: cur += D[1] = 0 → R=0. P = 5+0 = 5. hi = min(4, 1+5=6) = 4. i+1=2 ≤ 4 → D[2] += 1 → D[2]=1. hi=4=N so no negative. B[1] = 5 - min(5, 3) = 2 ✓.
i=2: cur += D[2]=1 → cur=1, R=1. P = 0+1 = 1. hi = min(4, 2+1=3)=3. D[3] += 1 → D[3]=1. hi=3 < 4 → D[4] -= 1 → D[4] = -1. B[2] = 1 - min(1, 2) = 0 ✓.
i=3: cur += D[3] = 1 → cur = 2, R=2. P = 9+2 = 11. hi = min(4, 14) = 4. D[4] += 1 → D[4] = 0. hi=4=N, no negative. B[3] = 11 - min(11, 1) = 10 ✓.
i=4: cur += D[4] = 0 → cur = 2, R=2. P = 3+2 = 5. hi = min(4, 8) = 4. i+1 = 5 > hi → no interval. B[4] = 5 - min(5, 0) = 5 ✓.

Output: 2 0 10 5 ✓.

Check sample 2: N=5, A = [4,6,7,2,5].
i=1: cur=0, R=0, P=4, hi=min(5,5)=5. D[2]+=1 (D2=1), hi=5=N no neg. B1 = 4-min(4,4)=0 ✓.
i=2: cur += D2=1 → 1, R=1, P=6+1=7, hi=min(5,9)=5. D[3]+=1 (D3=1). hi=5=N. B2 = 7 - min(7,3) = 4 ✓.
i=3: cur += D3=1 → 2, R=2, P=7+2=9, hi=min(5,12)=5. D[4]+=1. B3 = 9-min(9,2)=7 ✓.
i=4: cur += D4=1 → 3, R=3, P=2+3=5, hi=min(5,9)=5, D[5]+=1. B4 = 5 - min(5,1) = 4 ✓.
i=5: cur += D5=1 → 4, R=4, P=5+4=9, hi=min(5,14)=5, i+1=6>5 no. B5 = 9 - 0 = 9 ✓.

Great.

Sample 3: N=10, A=[2,9,1,2,0,4,6,7,1,5]. Let's trust; but let's quickly verify a couple.
i=1: cur=0,R=0,P=2,hi=min(10,3)=3. D[2]=1, D[4]-=1 → D4=-1. B1 = 2-min(2,9)=0 ✓.
i=2: cur += D2=1 → 1, R=1, P=9+1=10, hi=min(10,12)=10. D[3]+=1. B2 = 10 - min(10,8) = 2 ✓.
i=3: cur += D3=1 → 2, R=2, P=1+2=3, hi=min(10,6)=6. D[4]+=1 → D4=0; D[7]-=1 → D7=-1. B3 = 3 - min(3,7) = 0 ✓.
i=4: cur += D4=0 → 2, R=2, P=2+2=4, hi=min(10,8)=8. D[5]+=1; D[9]-=1. B4 = 4 - min(4,6) = 0 ✓.
i=5: cur += D5=1 → 3, R=3, P=0+3=3, hi=min(10,8)=8. D[6]+=1; D[9]-=1 → D9=-2. B5 = 3 - min(3,5) = 0 ✓.
i=6: cur += D6=1 → 4, R=4, P=4+4=8, hi=min(10,14)=10. D[7]+=1 → D7=0. B6 = 8 - min(8,4) = 4 ✓.
i=7: cur += D7=0 → 4, R=4, P=6+4=10, hi=10. D[8]+=1. B7 = 10 - min(10,3) = 7 ✓.
i=8: cur += D8=1 → 5, R=5, P=7+5=12, hi=10. D[9]+=1 → -1. B8 = 12 - min(12,2) = 10 ✓.
i=9: cur += D9=-1 → 4, R=4, P=1+4=5, hi=min(10,14)=10. D[10]+=1. B9 = 5 - min(5,1) = 4 ✓.
i=10: cur += D10=1 → 5, R=5, P=5+5=10, hi=10, i+1=11>10. B10 = 10 - 0 = 10 ✓.

All match.

Now write efficient Python:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    D = [0]*(n+3)
    out = []
    cur = 0
    for i in range(1, n+1):
        cur += D[i]
        p = A[i-1] + cur
        rem = n - i
        out.append(p - (p if p < rem else rem))
        hi = i + p
        if hi > n:
            hi = n
        if i + 1 <= hi:
            D[i+1] += 1
            if hi < n:
                D[hi+1] -= 1
    sys.stdout.write(' '.join(map(str, out)))
main()
```

Note: D array size n+3, indices up to n+1 ✓ (hi+1 ≤ n+1).

Careful: D[i] read before... fine.

Performance: loop 5e5 iterations with simple ops — should run in ~0.3-0.5 s. Good.

Edge: output format — space separated, maybe with trailing newline.

I'll use a local variable for D and A for speed.

Final code.
</thinking>

## Analysis

**Key observation:** An alien `i` only *receives* stones at the event of year `i` (when it becomes an adult), and afterwards it only *gives* stones — one per year from year `i+1` onward, as long as it has at least one stone (once it hits 0, it stays 0 forever).

So if `R_i` = number of gifts alien `i` receives at year `i`, then its amount right after becoming an adult is `P_i = A_i + R_i`, and it gives a stone at exactly the years `i+1, i+2, …, i+P_i` (capped at `N`).

Alien `j` gives a stone to alien `i` (for `i > j`) exactly when `i` lies in the interval `[j+1, min(N, j+P_j)]`. Therefore:

```
R_i = #{ j < i : i ∈ [j+1, j+P_j] }
```

i.e. `R_i` is simply the **coverage count** of position `i` by intervals defined by previously processed aliens.

Since intervals are defined left‑to‑right and each interval `[j+1, j+P_j]` starts strictly in the future, we can maintain a **difference array** `D` with a running prefix sum `cur`:

* at step `i`: `cur += D[i]` → this equals `R_i`
* `P_i = A_i + R_i`, interval end `hi = min(N, i + P_i)`
* if `i+1 ≤ hi`: `D[i+1] += 1`, and if `hi < N`: `D[hi+1] -= 1`
* final answer: `B_i = P_i - min(P_i, N - i)` (it loses one stone per remaining year until empty)

This is **O(N)** time.

Verified on all three samples (e.g. sample 1 gives `2 0 10 5`).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))
    D = [0] * (n + 3)
    out = [0] * n
    cur = 0
    for i in range(1, n + 1):
        cur += D[i]
        p = A[i - 1] + cur
        rem = n - i
        out[i - 1] = p - (p if p < rem else rem)
        hi = i + p
        if hi > n:
            hi = n
        if i + 1 <= hi:
            D[i + 1] += 1
            if hi < n:
                D[hi + 1] -= 1
    sys.stdout.write(' '.join(map(str, out)))

main()
```