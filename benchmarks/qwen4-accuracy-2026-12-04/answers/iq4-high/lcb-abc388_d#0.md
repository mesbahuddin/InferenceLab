<thinking>
We need to simulate N years. At year i (i from 1 to N), alien i becomes adult. Every adult (aliens j < i) who has at least one stone gives exactly one stone to alien i.

So at step i: the number of adults with at least one stone among aliens 1..i-1. Note aliens 1..i-1 each give 1 stone, so they lose 1 each (only those with at least 1).

We need efficient simulation. N up to 5*10^5. A naive approach: count number of adults with >= 1 stone. Let's think.

Let's think about it: after year i-1, aliens 1..i-1 are adults. Each of them gives a stone... Let k = number of adults among 1..i-1 having C_j >= 1. Then alien i gains k, and each of those k aliens loses 1.

Naive O(N^2) is too slow for 5e5. We need something smarter.

Observation: An adult j has C_j >= 1 at time i. Note that after receiving at time j, adult j... Let's think: the value of C_j changes over time. Let's think about which adults become 0.

Key insight: once an adult's stone count drops to 0, it can only increase by... never? Because it only gains stones when a new alien becomes adult, and it gives one stone then too. Actually at time t > j, adult j gives 1 stone to alien t and gains 1 stone from adults before t giving. Wait, at time t, all adults with >=1 stone give 1 stone each, including adult j. Adult j gains 1 from each adult before t that has >=1 stone. So adult j gains (number of adults before t with >=1) and gives 1.

Hmm, so adult j can increase.

Let's think about the total. Let's define f(t) = number of adults with >= 1 stone at the time just before alien t becomes adult (i.e., after processing time t-1). Then alien t gains f(t) stones, and f(t) adults each lose 1 stone.

Hmm. Let's think: adults are those with index < t. Consider the set S_t of adults with C>=1.

Let me think differently. Note the answer: B_i = A_i + (number of adults that gave to i) - (number of times i gave away).

i gives away stones at times t > i where C_i >= 1 at time just before t. So B_i = A_i + (stones received from each adult before i, counted) - (number of donations given).

Hmm, let's just try to simulate with a clever data structure.

Alternative: think of it in terms of a "prefix sum" trick. Let's simulate: we maintain a Fenwick/BIT for counting number of adults with >=1? Each step t: we need to know k = # of adults (index < t) with C>=1, then decrement those k (the ones with C>=1, which is a specific set — but decrementing arbitrary ones is hard).

Hmm, but note: when we decrement the set S (those with C>=1 among adults), all of them go from >=1 to >=0. Those with C=1 go to 0. Then alien t gets k stones.

Let me think about the structure more concretely with a small simulation to find a pattern.

Let's think: Let's track for each alien whether it's "zero" or not. Claim: For aliens j < t, C_j >= 1 at time t... Hmm.

Let me think about the sequence: at time t, adult j (j<t) gives 1 if C_j>=1. Number giving = k_t. Then those k_t adults lose 1.

Total stones is conserved except... no, total is conserved: stones move from adults to the new adult. Total sum constant.

Hmm, let's think about a different formulation. Let's define D_t = C_t at the end (after time N) — actually final answer B_i.

Let me think about the process in reverse or find invariant.

Alternative approach: Let's define x_i = B_i (final). Consider the "gift" events. Alien i receives at time t>i one stone for each adult before t with >=1 stone at that moment. So B_i = A_i - g_i + r_i where g_i = number of times alien i gave (times when i was an adult with >=1 stone at that moment), r_i = number of times adults < i gave to i... wait no, alien i receives at time i only (when it becomes adult, it receives gifts from all adults). Then afterwards alien i is adult and gives away but doesn't receive.

Wait, re-read: "When someone becomes an adult on this planet, every adult who has at least one stone gives exactly one stone as a congratulatory gift to the alien who has just become an adult." So alien i receives gifts only at time i (when it becomes adult). At that moment, adults are aliens 1..i-1 (adults become adult at time j = their index; alien j becomes adult exactly j years later, so at time j). So adults at time i (just before i becomes adult, i.e., after processing time i-1) are 1..i-1. Hmm, careful: at time i-1, alien i-1 becomes adult and receives gifts. So aliens 1..i-1 are adults after time i-1. Yes.

So B_i = A_i + k_i - g_i, where k_i = number of adults j<i with C_j >= 1 just before time i, and g_i = number of times t > i where C_i >= 1 just before time t.

Note k_i = A_i + (number of times i received before... ) hmm, C_i just before time i is A_i (it never changed). So k_i counts among adults j<i whether C_j (at time just before i) >= 1.

Hmm, so B_i = A_i + k_i - g_i, and k_i - ... note C_i just before time i is A_i, so i gives at time t>i iff C_i >=1 then.

Hmm, this is getting complex. Let's think about a direct simulation with efficient bookkeeping.

Let me consider the state: array C of size N. Process t = 2..N (t=1: no adults, so alien 1 gets nothing). At each step t, k_t = #{j < t : C_j >= 1}, subtract 1 from those j, add k_t to C_t.

Naive is O(N * k) which is too slow.

Idea: process in blocks? Or note that many adults become zero and then... Let's think about the structure of C over time.

Let me simulate manually a bit: Start A = (5,0,9,3), N=4.

t=2: adults = {1}, C_1=5>=1, k=1. C_1=4, C_2=0+1=1. State (4,1,9,3).
t=3: adults = {1,2}: C_1=4>=1, C_2=1>=1 → k=2. C_1=3, C_2=0, C_3=9+2=11. State (3,0,11,3).
t=4: adults {1,2,3}: C_1=3, C_2=0, C_3=11 → k=2. C_1=2, C_3=10, C_4=3+2=5. State (2,0,10,5). Matches.

Observation: it seems like many adults have big counts and give repeatedly. Hmm.

Let's think about the "give" pattern: an adult j gives at times t > j when C_j >= 1. Since it gains 1 per giving adult each time... Suppose all adults j<t have >=1 stones. Then k_t = t-1, everyone loses 1 and alien t gains t-1. Hmm.

Think about the total sum being conserved: sum B = sum A.

Let me think about a smarter characterization. Let's define for each t: k_t = number of adults with >=1 just before time t. Then B_i = A_i + k_i - g_i.

Alternatively think of it as a flow: each adult j with >=1 gives away stones over time.

Hmm, let's think about the case where all A_i >= 1 initially. Then at t=2: k=1, C_1 = A_1 - 1, C_2 = A_2+1. t=3: adults 1,2 both >=1 (if A_1 >= 2). k=2. So in general if all adults have >=1, k_t = t-1, each adult loses 1 each year, alien t gets t-1.

The complication is zeros. Once an alien reaches 0, it becomes 0 unless it gains. It gains only when it's the new adult (at its own becoming time) — after that, it's adult and gains nothing ever again. So an adult with 0 stones stays 0 forever! Because gains only happen at the moment of becoming adult.

Yes! That's a key insight. So once an alien is an adult and has 0 stones, it stays at 0 forever. So the set of "zero adults" only grows.

So: for each t, k_t = (t-1) - z_t, where z_t = number of adults j<t that are zero just before time t. And zero adults: an adult j becomes 0 only by giving away its last stone, and then stays 0.

So we need to track z_t. Let's define the state as a count: at each time t, we decrement all nonzero adults (count k_t = (t-1) - z_t), and alien t gets k_t stones.

Alien t has C_t = k_t = (t-1) - z_t after time t. Then it becomes an adult. Is it zero? If (t-1) - z_t = 0, i.e., all adults before t are zero.

Hmm, so z_{t+1} = z_t + [k_t == 0] + (number of adults that drop from 1 to 0 at time t).

The number of adults dropping from 1 to 0 at time t: adults j<t with C_j == 1 just before time t.

Hmm, that's harder. Let's think about which adults have small counts.

Let's think: adult j's count over time: c_j(t). It increases only at t=j. Then it decreases by 1 each year t>j while positive (as long as k_t >= 1, and it gives 1). Wait — adult j gives 1 each year as long as it has >= 1 stone. So the count decreases by exactly 1 each year while positive! And if it hits 0, it stays 0.

So c_j(t) = max(0, A_j - (t - j)) for t >= j! Because it receives nothing after time j and loses 1 per year while positive.

Wait, but that's only true if it always gives when it has >= 1. Yes: every adult with >=1 gives exactly 1 stone at each becoming-adult event. And adults receive nothing after becoming adult. So indeed:

c_j(t) for t >= j: c_j(j) = A_j + k_j, and c_j(t) = max(0, c_j(j) - (t - j)).

So k_t = #{j < t : c_j(t) >= 1} = #{j < t : A_j + k_j - (t - j) >= 1} = #{j < t : k_j + (j - t) + A_j >= 1} i.e. k_j - (t-j-1) + A_j >= 1 → k_j + A_j + j - t >= 1.

So define d_j = k_j + A_j + j. Then condition: d_j >= t, i.e., d_j - t >= 0... wait: k_j + A_j + j - t >= 1 ⟺ d_j >= t + 1 ⟺ d_j > t.

So k_t = #{j < t : d_j > t} where d_j = A_j + j + k_j.

And k_1 = 0 (no adults). Then d_j = A_j + j + k_j computed incrementally.

So the algorithm: for t from 1 to N: k_t = number of j < t with A_j + j + k_j > t. Compute k_t, then B_t = A_t + k_t (final answer? Let's check: B_i = c_i(N) = max(0, A_i + k_i - (N - i)) = max(0, d_i - N)... let's check: A_i + k_i - N + i = d_i - N. Hmm so B_i = max(0, d_i - N).

Wait let's verify: B_i = A_i + k_i - (number of giving events after i) = A_i + k_i - (N - i) if positive throughout, else max(0, ...). Since c_i(t) = max(0, c_i(i) - (t-i)), yes B_i = max(0, A_i + k_i - (N-i)) = max(0, d_i - N).

Check sample 1: N=4, A=(5,0,9,3).
t=1: k_1=0. d_1 = 5+1+0 = 6. B_1 = max(0, 6-4) = 2. ✓ (expected 2)
t=2: k_2 = #{j<2: d_j > 2} = #{d_1=6 > 2} = 1. d_2 = 0+2+1 = 3. B_2 = max(0,3-4)=0 ✓.
t=3: k_3 = #{j<3: d_j > 3} = d_1=6>3 yes, d_2=3>3 no → k=1? But expected k_3 = 2 (C_1=4, C_2=1 both >=1). Hmm.

Let me recheck. c_2(3): alien 2 got 1 stone at time 2, then at time 3 gives it → 0. Condition: c_j(t) >= 1 for t=3: A_2 + k_2 - (3-2) = 0 + 1 - 1 = 0. So it should not count. But I computed earlier that at t=3, adults {1,2} both have >=1 in state (4,1,9,3) → k=2.

Ah, I need to be careful: "just before time t" — at time 3, alien 2 has 1 stone (state after time 2 is (4,1,9,3)), so alien 2 gives at time 3, becoming 0. So c_j(t) = A_j + k_j - (t - j) counts the stones BEFORE giving at time t? Let's redefine: state after processing time t. c_j(j) = A_j + k_j. After processing times j+1..t, c_j(t) = c_j(j) - (t-j) if stays positive. At time t+1, alien j gives if its current count >= 1, i.e., c_j(t) >= 1.

So k_{t+1} = #{j <= t : c_j(t) >= 1} = #{j <= t: A_j + k_j - (t - j) >= 1}.

So k_t = #{j < t : A_j + k_j - (t-1-j) >= 1} = #{j < t : A_j + k_j + j + 1 >= t} = #{j<t : d_j + 1 >= t} = #{j<t: d_j >= t-1}.

Check sample: t=3: d_1 = 6 >= 2 yes; d_2 = 3 >= 2 yes → k_3 = 2 ✓. 

t=4: k_4 = #{j<4 : d_j >= 3} : d_1=6 yes, d_2=3 yes, d_3 = 9+3+k_3 = 9+3+2 = 14 >= 3 yes → k_4 = 3. Expected: at time 4, adults {1,2,3} have C = (3,0,11) → only 1 and 3 have >=1, so k=2. Hmm, mismatch.

d_2 = 3 >= 3, but actual c_2(3) = 0+1 - (3-2) = 0. So condition A_j + k_j - (t-1-j) >= 1 with j=2, t=4: 0 + 1 - (3-1) = 1-2 = -1 < 1. Let me recompute d_2: d_j = A_j + k_j + j = 0+1+2 = 3. Condition: d_j >= t-1 = 3. But direct computation gives A_j+k_j+j - (t-1) = 3 - 3 = 0 >= 1? No: A_j + k_j - (t-1-j) >= 1 ⟺ (A_j + k_j + j) - (t-1) >= 1 ⟺ d_j >= t. So k_t = #{j<t: d_j >= t}.

Recheck t=3: d_1=6>=3 yes, d_2=3>=3 yes → k_3 = 2 ✓. t=2: k_2 = #{j<2: d_j >= 2} = d_1=6>=2 → 1 ✓. t=4: d_1=6>=4 yes, d_2=3>=4 no, d_3=14>=4 yes → k_4=2 ✓. 

And B_i = max(0, A_i + k_i - (N - i)) = max(0, d_i - N). Check: B_1 = max(0, 6-4)=2 ✓, B_2 = max(0,3-4)=0 ✓, B_3 = max(0, 14-4)=10 ✓, B_4 = A_4 + k_4 = 3+2 = 5, d_4 = 3+4+2=9, max(0,9-4)=5 ✓.

Great. Now we need to compute k_t = #{j < t : d_j >= t} efficiently, where d_j depends on k_j which is computed at time j (increasing t). Note d_j is known once k_j is computed (at step j), so it's an online problem but with a monotone threshold.

Since k_t is the count of j < t with d_j >= t. Note as t increases, threshold increases. Hmm, but we insert new d_j each step.

Note: k_t <= t-1. Also, k_t is... let's think about the total work. Approach: maintain a max-heap? We want count of j<t with d_j >= t. Alternatively maintain a count array cnt[v] = number of inserted d_j equal to v, and a pointer? Since threshold t increases monotonically, we could maintain the number of d_j >= t. But insertions add d_j which may be >= t or not. d_j = A_j + j + k_j <= 5e5 + j + (j-1). Hmm, d_j can be large.

Let's think: maintain a Fenwick tree over values of d (values up to ~1.5e6+), with counts. Then k_t = suffix count of values >= t among inserted (j < t). That's O(N log M) — fine for 5e5 in Python? Fenwick with 5e5 operations, ~20 steps each, 1e7 operations in Python — might be ~10 seconds. Hmm, risky.

Better: use a simpler approach. Note that we can maintain cnt array of size max value + 1, and maintain "total inserted" and "number below threshold". Hmm.

Alternative: Let's think about a smarter observation. Note d_j = A_j + j + k_j and k_t counts j<t with d_j >= t. Also note that once d_j < t (alien j has zeroed out), it stays out forever. Since threshold increases, the "included" set shrinks over time while new elements are added.

Alternative: think about it as: k_t = number of j<t with A_j + j + k_j >= t.

Hmm, maybe there's an O(N) or O(N log) simple trick. Let's think about a different approach: process with a stack/bucket approach.

Actually here's an idea: maintain a bucket array cnt over values 1..MAXV where cnt[v] = number of active j with d_j = v (active means not yet "expired"? no...). Since threshold moves right monotonically, we can maintain a pointer p = current threshold t, and maintain a variable "good" = number of j<t with d_j >= t. When t increments by 1, we need to subtract those with d_j == t-1 (they expire) and add newly inserted j with d_j >= t. Newly inserted j = t-1 with d_{t-1}; is d_{t-1} >= t? Check. And subtract cnt[t-1] (those with d_j = t-1 which now fail since need >= t).

Wait careful: at step t, k_t = #{j < t : d_j >= t}. Let's maintain G_t = #{j < t : d_j >= t}. Then:
G_{t+1} = #{j < t+1 : d_j >= t+1} = #{j<t: d_j >= t+1} + [d_t >= t+1] = G_t - #{j<t : d_j == t} + [d_t >= t+1].

So we need cnt of active j with d_j == t. Let's maintain cnt array indexed by d value: when we compute k_t (or d_t), we add cnt[d_t] += 1. And each step, subtract cnt[t] from G (removing those with d_j == t, which no longer qualify since we need d_j >= t+1). Hmm, but we must ensure those counted in cnt[t] are also counted in G (yes, since they're j < t+1 with d_j = t <= ... wait, need d_j >= j+1 for them to be in G? Let's check: G_t includes j<t with d_j >= t. j is inserted at time j, so at time t > j. If d_j == t then j < t so it's in G_t. Fine. And when we move to t+1, we remove cnt[t]. Since cnt entries for value t are added only for j <= t-1... hmm, when computing d_t at step t, we add cnt[d_t] += 1, and d_t = A_t + t + k_t >= t (since A_t, k_t >= 0), so d_t >= t. If d_t == t (i.e., A_t = 0 and k_t = 0), we add cnt[t] += 1 at step t. Then G_t already computed... Let's carefully order operations.

Let me define the loop:

G = 0 (count of active j with d_j >= current threshold), cnt = array of zeros.

For t = 1..N:
  # At this point, G should equal #{j < t : d_j >= t}
  if t >= 2: we need to have removed those with d_j == t-1 when moving from t-1 to t.
  
Let me restructure: maintain G_t and cnt after processing step t (including inserting d_t).

Step:
- On entry to iteration t (t >= 2), we first update G from G_{t-1} to G_t: G_t = G_{t-1} - cnt[t-1] + (contribution of j = t-1 with d_{t-1} >= t). Hmm, but cnt[t-1] must not include d_{t-1} itself... Actually d_{t-1} is inserted at step t-1, and at step t, if d_{t-1} >= t it stays counted in G_t. And it's in cnt[d_{t-1}]. If d_{t-1} == t-1... wait can d_{t-1} == t? d_{t-1} = A + (t-1) + k >= t-1. So d_{t-1} >= t-1. If d_{t-1} == t-1, then at step t it's removed via cnt[t-1] -= and G -= cnt[t-1]... but careful ordering: we remove cnt[t-1] entries from G, which includes possibly d_{t-1} if d_{t-1} == t-1. That's correct since it wouldn't qualify for G_t anyway (need >= t).

So algorithm:

G = 0; cnt = [0]*(maxval+2)
for t in 1..N:
    if t >= 2:
        # remove entries with d == t-1
        G -= cnt[t-1]
        cnt[t-1] = 0
    # now G = #{j < t : d_j >= t}
    k = G
    d = A[t] + t + k
    if d > MAXV: ... (bound)
    if d >= t:  # it qualifies for future thresholds
        # add to cnt; but if d == t? it qualifies now for G_{t+1}? d >= t+1 needed. So only add to cnt, and don't change G.
        cnt[d] += 1
    B[t] = max(0, d - N)
    # also, if d >= t... hmm we need G_{t+1} = G_t - cnt[t] + [d_t >= t+1]
    
Let me just verify the transition formula: G_{t+1} = #{j <= t : d_j >= t+1} = #{j <= t-1: d_j >= t+1} + [d_t >= t+1] = (G_t - #{j<t: d_j == t}) + [d_t >= t+1] = G_t - cnt_t^{before insertion} + [d_t >= t+1].

Note cnt[t] at the time before inserting d_t. In the loop, at iteration t+1, we do G -= cnt[t] then cnt[t]=0. At that moment, has d_t been inserted into cnt[t]? Yes, at step t we did cnt[d_t] += 1 which might be cnt[t] if d_t == t. Then G -= cnt[t] includes subtracting 1 for d_t itself (if d_t == t). Then we add [d_t >= t+1] which is false when d_t == t. So consistent: d_t == t contributes 0 net. Good. And if d_t == t+1: we inserted cnt[t+1] += 1, then at step t+1 we subtract cnt[t] which doesn't include it, and add [d_t >= t+1] = 1. Good, G_{t+1} includes d_t. Then at step t+2, we subtract cnt[t+1] which includes d_t → removed. Correct.

But careful about the ordering in the loop at iteration t+1: we subtract cnt[t] which includes possibly d_{t} but also earlier entries with d == t. But wait, could an earlier entry j < t have d_j == t and not be counted in G_t? G_t = #{j<t: d_j >= t}. If d_j == t, then yes it's counted. Fine.

Also entries j with d_j > t that were inserted... all consistent.

So this gives O(N) time with array operations. 

Memory: cnt array of size max d + 2. max d = A_max + N + k_max <= 5e5 + 5e5 + 5e5 = 1.5e6. So cnt of size 1.5e6+2 — fine.

Actually, we can cap: d_j only matters while d_j >= t for t <= N. So values d > N are... they're always qualifying for all future t (since threshold <= N). So we could clamp d at N+1 and just track count. Actually simpler: clamp: if d > N, then we don't need cnt for it beyond tracking it counts in G forever. Let's simplify: define dc = min(d, N+1). Then cnt array size N+2. Entries at value N+1 never removed (since removal loop goes t=1..N, removing cnt[t-1] for t up to N → removes cnt[N-1]... hmm let me re-check: removal happens for values 1..N-1 (t from 2 to N removes cnt[t-1]). Values >= N never removed. Since threshold max is N (at t=N we need d >= N), values >= N always qualify. So clamping to N+1 works. Actually values exactly N: they qualify at t=N but are they removed at t=N? The loop at t=N removes cnt[N-1]. So cnt[N] entries stay and count toward G_N — correct since d_j = N >= N qualifies. Then G_N is used for k_N. Good. So we can clamp values >= N to N (all equivalent since they all qualify for thresholds <= N). Actually careful: we need to distinguish d == N (removed if threshold exceeds N, but threshold never exceeds N in use) — so clamping to N is fine. Let's clamp: if d > N: d = N. Hmm, but B_t = max(0, d - N) requires the original d. So compute B first, then clamp for cnt.

Let me set: MAX = N + 2 array size.

Let's write code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = data[1:1+n]
    # convert
    A = list(map(int, A))
    cnt = [0] * (n + 2)
    out = []
    G = 0
    for t in range(1, n + 1):
        if t >= 2:
            v = cnt[t-1]
            if v:
                G -= v
                cnt[t-1] = 0
        k = G
        a = A[t-1]
        d = a + t + k
        # B
        b = d - n
        out.append(b if b > 0 else 0)
        # insert
        if d >= t:  # d >= t always true since a>=0, k>=0
            idx = d if d <= n else n
            cnt[idx] += 1
    sys.stdout.write(' '.join(map(str, out)))

main()
```

Wait, there's an issue: d = a + t + k >= t always, so always insert. And when d == n, cnt[n] += 1 but n index; array size n+2 so ok, and never removed (removal only for indices t-1 up to n-1). Good.

Hmm, but wait: does G ever become wrong because of the clamping? Entries clamped to n represent d >= n, which qualify for all thresholds up to n. They stay counted forever. Correct.

Also careful: entries with d < t but inserted... we only insert j = t at step t and d_t >= t, so all inserted are qualifying at insertion time for threshold t. But G is defined as #{j<t : d_j >= t}. When we insert d_t at step t, we do NOT update G (correct, since G_t counts j<t). Then at step t+1: G_{t+1} = G_t - cnt[t] + [d_t >= t+1]. Good.

Let me verify with sample 1: n=4, A=[5,0,9,3]. cnt = [0]*6.
t=1: no removal. k=0. d = 5+1+0 = 6. b = 6-4 = 2 → out 2. idx = min? d=6 > n=4 → idx = 4. cnt[4] = 1.
t=2: remove cnt[1]=0. k=0? But G should be 1! Hmm. Problem: at t=2, G_2 = #{j<2: d_j >= 2} = d_1 = 6 >= 2 → should be 1. But I clamped d_1 to 4, and G was never updated when d_1 inserted.

I made an error: when inserting d_t, we must update G if d_t >= t+1, since G_{t+1} includes it. Let me redo the transitions properly by maintaining G_t as we go:

At iteration t: G = G_t = #{j < t : d_j >= t}. Then compute k = G_t, d_t, then compute G_{t+1} = G_t - cnt_t + [d_t >= t+1] where cnt_t = #{j < t : d_j == t} (before inserting d_t; but d_t == t case: if d_t == t then [d_t >= t+1] is false, and cnt[t] before insertion doesn't include d_t; then we insert d_t into cnt[t] and at step t+1 we'd remove cnt[t] which includes it → G decreases by 1 for it, but it should not be in G_{t+1}... it's not, and then G_{t+2} would subtract it again → double subtraction → G goes negative!).

Careful. Let me handle it cleanly: don't insert d_t into cnt if it doesn't affect future (d_t <= t, i.e., d_t == t since d_t >= t). Actually if d_t == t, then it qualifies only for threshold t (j=t counted at t'=t? no — G_t counts j<t, so j=t is counted in G_{t+1} = #{j<=t: d_j >= t+1}; d_t = t < t+1 so never counted). So if d_t == t, just skip inserting (or insert into a "dead" bucket). Simplest: only insert if d_t >= t+1, i.e., d_t > t.

Then transitions: at step t, after computing G_t and d_t:
G_{t+1} = (G_t - cnt[t]) + (1 if d_t > t else 0) — but cnt[t] here counts j<t with d_j == t. Then also we insert d_t into cnt[d_t] if d_t > t (clamped to some value <= n... but if d_t > n clamp to n).

Hmm wait, but if we subtract cnt[t] at step t and also need cnt[t] not to be subtracted twice at step t+1. Since at step t we set cnt[t] = 0 after subtracting, at step t+1 we subtract cnt[t+1]. Good.

But careful: at step t we subtract cnt[t] where cnt[t] might have entries inserted earlier with d_j == t (j < t). Those are in G_t and should be removed for G_{t+1}. ✓.

Also entries with clamped value n: they are in G forever, never removed. But we also need them counted in G at every step: they're added to G at insertion time (step j+1 via the "+1 if d_j > j" rule) and never removed. ✓.

Let's restructure the loop:

G = 0, cnt = [0]*(n+2)
for t in 1..n:
    # G = G_t = #{j < t : d_j >= t}
    k = G
    a = A[t-1]
    d = a + t + k
    b = d - n; out.append(max(b,0))
    # advance to t+1
    G -= cnt[t] if t <= n else 0   # cnt index t valid if t <= n; array size n+2 so cnt[n] fine, cnt[n+1] fine
    cnt[t] = 0
    if d > t:
        idx = d if d <= n else n
        cnt[idx] += 1
        G += 1
    # now G = G_{t+1}

Wait but we need cnt array indexed up to n and also we index cnt[t] for t up to n → fine.

Hmm, but the removal `G -= cnt[t]` at step t: this removes entries with value exactly t. But entries with clamped value n where n... if t == n we remove cnt[n] which includes clamped entries! That's wrong because clamped entries represent d >= n which qualify for all thresholds <= n. But do we need G after step n? No! G_n is the last one used. The removal at step n is for computing G_{n+1}, which is never used. So it's fine — it just makes G negative or wrong but unused. Similarly cnt[n+1] never accessed except we set cnt[t]=0 for t up to n. Fine.

Actually careful: the removal at step t happens before computing anything at step t+1 except at t = n it's the last. Let's just structure so that G at the start of iteration t is correct for t <= n. Since removal happens at end of iteration t-1 (for step t) — let me re-examine my loop: at iteration t, I first use G (which was set at end of iteration t-1 to G_t). Good.

Let's trace sample 1: n=4, A=[5,0,9,3]. cnt size 6. G=0.
t=1: k=0, d=5+1+0=6, b=6-4=2 ✓. G -= cnt[1]=0 → G=0; cnt[1]=0; d=6 > 1 → idx = min? d=6 > n=4 → idx=4; cnt[4]+=1 → cnt[4]=1; G += 1 → G=1. (G = G_2 = #{j<2: d_j>=2} = 1 ✓)
t=2: k=1 ✓ (expected k_2=1). d = 0+2+1 = 3. b = 3-4 = -1 → 0 ✓. G -= cnt[2]=0 → 1; d=3>2 → idx = 3 (3<=4) → cnt[3]=1; G += 1 → 2. G_3 = #{j<3: d_j >= 3} = d_1=6, d_2=3 → 2 ✓.
t=3: k=2 ✓. d = 9+3+2 = 14. b = 14-4=10 ✓. G -= cnt[3]=1 → 1; cnt[3]=0; d=14 > 3 → idx = 4 (clamped) → cnt[4]=2; G += 1 → 2. G_4 = #{j<4: d_j >= 4}: d_1=6 ✓, d_2=3 ✗, d_3=14 ✓ → 2 ✓.
t=4: k=2 ✓. d = 3+4+2 = 9. b = 9-4 = 5 ✓. 

Output: 2 0 10 5 ✓.

Let's verify sample 2: n=5, A=[4,6,7,2,5]. Expected 0 4 7 4 9.
cnt size 7, G=0.
t=1: k=0, d=4+1+0=5. b=5-5=0 ✓. G -= cnt[1]=0; d=5>1 → idx=5 (5<=5) → cnt[5]=1; G=1.
t=2: k=1. d=6+2+1=9. b=9-5=4 ✓. G -= cnt[2]=0 → 1; d=9>2 → idx=5 → cnt[5]=2; G=2.
t=3: k=2. d=7+3+2=12. b=12-5=7 ✓. G -= cnt[3]=0 → 2; d=12>3 → idx=5 → cnt[5]=3; G=3.
t=4: k=3. d=2+4+3=9. b=9-5=4 ✓. G -= cnt[4]=0 → 3; d=9>4 → idx=5 → cnt[5]=4; G=4.
t=5: k=4. d=5+5+4=14. b=14-5=9 ✓.
Output: 0 4 7 4 9 ✓.

Sample 3: n=10, A=[2,9,1,2,0,4,6,7,1,5]. Expected 0 2 0 0 0 4 7 10 4 10.
cnt size 12, G=0.
t=1: k=0, d=2+1+0=3. b=3-10 <0 → 0 ✓. G -= cnt[1]=0; d=3>1 → cnt[3]=1; G=1.
t=2: k=1. d=9+2+1=12. b=2 ✓. G -= cnt[2]=0 → 1; cnt[12]? d=12 > n=10 → idx=10 → cnt[10]=1; G=2.
t=3: k=2. d=1+3+2=6. b=6-10<0 → 0 ✓. G -= cnt[3]=1 → 1; cnt[3]=0; d=6>3 → cnt[6]=1; G=2. G_4 = #{j<4: d_j>=4}: d_1=3 ✗, d_2=12 ✓, d_3=6 ✓ → 2 ✓.
t=4: k=2. d=2+4+2=8. b<0 → 0 ✓. G -= cnt[4]=0 → 2; cnt[8]=1; G=3. G_5 = #{d_1..d_4 >= 5} = 12,6,8 → 3 ✓.
t=5: k=3. d=0+5+3=8. b<0 → 0 ✓. G -= cnt[5]=0 → 3; cnt[8]=2; G=4. G_6 = #{d_1..d_5 >= 6} = 12,6,8,8 → 4 ✓.
t=6: k=4. d=4+6+4=14. b=4 ✓. G -= cnt[6]=1 → 3; cnt[14→idx=10] → cnt[10]=2; G=4. G_7 = #{d_1..d_6 >= 7} = 12,8,8,14 → 4 ✓.
t=7: k=4. d=6+7+4=17. b=7 ✓. G -= cnt[7]=0 → 4; cnt[10]=3; G=5. G_8 = #{d_1..d_7>=8} = 12,8,8,14,17 → 5 ✓.
t=8: k=5. d=7+8+5=20. b=10 ✓. G -= cnt[8]=2 → 3; cnt[10]=4; G=4. G_9 = #{d_1..d_8 >= 9} = 12,14,17,20 → 4 ✓.
t=9: k=4. d=1+9+4=14. b=4 ✓. G -= cnt[9]=0 → 4; cnt[10]=5; G=5. G_10 = #{d_1..d_9 >= 10} = 12,14,17,20,14 → 5 ✓.
t=10: k=5. d=5+10+5=20. b=10 ✓.
Output: 0 2 0 0 0 4 7 10 4 10 ✓.

All three samples pass. 

Now, performance: N = 5e5, pure Python loop with simple ops: ~5e5 iterations, each with maybe 10-15 operations → maybe 0.5-1.5 seconds. Acceptable probably. Let's optimize a bit: avoid attribute lookups, use local variables.

Let me write it efficiently:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    cnt = [0] * (n + 2)
    out = [0] * n
    G = 0
    idx = 1
    for t in range(1, n + 1):
        k = G
        d = int(data[idx]) + t + k
        idx += 1
        b = d - n
        out[t-1] = b if b > 0 else 0
        G -= cnt[t]
        cnt[t] = 0
        if d > t:
            j = d if d <= n else n
            cnt[j] += 1
            G += 1
    sys.stdout.write(' '.join(map(str, out)))

main()
```

Hmm, careful with `G -= cnt[t]` when t could be... t ranges 1..n, cnt size n+2 → ok.

Wait, one issue: when d > t is false (d == t), we skip incrementing G, but we already did G -= cnt[t] and cnt[t] = 0. Correct.

Also note: d == t case: then this alien is dead forever (contributes nothing). Fine.

Edge case n=1: no gifts, B_1 = A_1. d = A_1 + 1 + 0, b = A_1 + 1 - 1 = A_1 ✓.

One more consideration: is my derivation that adults lose exactly 1 per year correct even for the alien that just became adult at time t? At time t, alien t becomes adult and receives gifts; it doesn't give at time t (it gives starting at time t+1). In my formula c_j(t) = max(0, A_j + k_j - (t-j)) for t >= j: at t = j, c_j = A_j + k_j ✓ (just became adult with received gift). At t = j+1, it gives 1: A_j + k_j - 1 ✓.

And k_t = #{j < t : c_j(t-1) >= 1} = #{j <= t-1: max(0, A_j+k_j - (t-1-j)) >= 1} = #{j <= t-1 : A_j + k_j - (t-1-j) >= 1}.

Yes matches. Good.

Hmm, but one subtlety: does an alien who becomes adult at time j with 0 stones... it receives gifts k_j at time j, so c_j(j) = A_j + k_j which is >= 1 iff k_j >= 1 or A_j >= 1. If both are 0, it's a zero adult forever. Consistent with formula.

Another subtlety: what if k_j = 0 because there are no adults (j=1)? Then k_1 = 0, correct.

Now the output format: "Print B_1, ..., B_N separated by spaces." I'll add newline at end.

Performance optimization: converting data with map(int, ...) at once might be faster than int() inside the loop. Let's do:

nums = list(map(int, sys.stdin.buffer.read().split()))
n = nums[0]
A = nums[1:1+n]

Then loop over zip(range(1,n+1), A) maybe. Let's write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    cnt = [0] * (n + 2)
    out = []
    ap = out.append
    G = 0
    t = 0
    for a in A:
        t += 1
        d = a + t + G
        b = d - n
        ap(b if b > 0 else 0)
        G -= cnt[t]
        cnt[t] = 0
        if d > t:
            cnt[d if d <= n else n] += 1
            G += 1
    sys.stdout.write(' '.join(map(str, out)) + '\n')

main()
```

This is clean. Memory: out list of 5e5 ints, fine.

Potential issue: cnt values could be large but that's fine.

Let me double-check the G -= cnt[t] correctness once more with a scenario where an alien dies. E.g., n=2, A=[0,0]. 
t=1: k=0, d=0+1+0=1, b=1-2<0 → 0. G -= cnt[1]=0 → 0. d=1 > t=1? No → skip. G = 0.
t=2: k=0. d = 0+2+0 = 2. b = 0 ✓. Output "0 0". Correct: alien 2 becomes adult, no adults with stones → gets 0.

Another: n=3, A=[0,1,0].
t=1: k=0, d=1, b=1-3<0→0. d>t → cnt[1]=1, G=1.
t=2: k=1. d=1+2+1=4. b=1 ✓ (alien 2: A=1, receives 1 from alien 1 → 2, then at time 3 gives 1 → 1). Output 1. Then G -= cnt[2]=0 → 1; d=4 > 2 → idx=min(4,3)=3 → cnt[3]=1; G=2. G_3 = #{j<3: d_j>=3}: d_1=1 ✗, d_2=4 ✓ → should be 1, not 2!

Problem! I inserted d_1 = 1 into cnt[1] and incremented G to 1, but d_1 = 1 which is not >= 2, so it should not count in G_2.

Ah, I see the bug: the condition should be d_j >= t+1 for inclusion in G_{t+1}, not d_j > j. Let me recheck. G_{t+1} = #{j <= t : d_j >= t+1}. So when inserting d_t at step t, it counts in G_{t+1} iff d_t >= t+1, i.e., d_t > t. In my trace, d_1 = 1, t=1, d_1 > t? 1 > 1 is False. So I should NOT increment G. But my code said `if d > t: ... G += 1` with d=1, t=1 → 1 > 1 false → skip. Let me re-trace.

Oh I mis-traced above. Let's redo: n=3, A=[0,1,0].
t=1: G=0, k=0, d = 0+1+0 = 1, b = 1-3 <0 → 0. G -= cnt[1] = 0 → G=0; cnt[1]=0. d=1 > t=1? No. So G stays 0. ✓ (G_2 = #{j<2: d_j >= 2} = d_1=1 → 0 ✓)
t=2: G=0, k=0. d = 1+2+0 = 3. b = 0 ✓ (alien 2 has 1 stone, gives it at time 3 → 0 ✓). G -= cnt[2]=0 → 0; d=3>2 → idx = 3 → cnt[3]=1; G=1. G_3 = #{j<3: d_j >= 3} = d_1=1 ✗, d_2=3 ✓ → 1 ✓.
t=3: k=1 ✓ (alien 2 has 1 stone at time 2's end... let's verify by direct simulation: initial (0,1,0). t=2: adults = {1}, C_1=0 → no gift. So k_2 = 0 ✓, state unchanged. t=3: adults {1,2}: C_2 = 1 >= 1 → k_3 = 1, C_2 = 0, C_3 = 0+1 = 1. Final: (0,0,1). My output: B_1=0, B_2=0, B_3 = d_3 - n = (0+3+1) - 3 = 1 ✓.)

Great, my earlier mis-trace was the error. The code is correct.

Let me re-verify sample 1 with the corrected understanding — I did that already and it matched (there d_1 = 6 > 1 so G incremented).

Let me now also double check a case where removal matters: an alien whose d_j equals exactly the threshold and is removed.

Test: n=5, A=[1,0,0,0,0]. 
Direct simulation: (1,0,0,0,0). t=2: adult {1} has 1 → gives → C_1=0, C_2=1. State (0,1,0,0,0). t=3: adults {1,2}: C_2=1 → gives → C_2=0, C_3=1. (0,0,1,0,0). t=4: C_3=1 → C_3=0, C_4=1. t=5: C_4=1 → C_4=0, C_5=1. Final (0,0,0,0,1).

My algorithm: cnt size 7, G=0.
t=1: k=0, d=1+1+0=2, b=2-5<0→0. G -= cnt[1]=0; d=2>1 → cnt[2]=1; G=1.
t=2: k=1 ✓. d = 0+2+1 = 3. b<0→0. G -= cnt[2]=1 → 0; cnt[2]=0; d=3>2 → cnt[3]=1; G=1. (G_3 = #{j<3: d_j>=3}: d_1=2 ✗, d_2=3 ✓ → 1 ✓)
t=3: k=1 ✓. d=0+3+1=4. G -= cnt[3]=1 → 0; d=4>3 → cnt[4]=1; G=1.
t=4: k=1 ✓. d=0+4+1=5. b=0. G -= cnt[4]=1 → 0; d=5>4 → cnt[5]=1; G=1.
t=5: k=1 ✓. d=0+5+1=6. b=1 ✓.
Output: 0 0 0 0 1 ✓.

The algorithm works.

Now write final code with fast IO.

One more thought on performance: `' '.join(map(str, out))` for 5e5 numbers is fine.

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    cnt = [0] * (n + 2)
    out = [0] * n
    G = 0
    t = 0
    i = 1
    for i in range(1, n + 1):
        a = int(data[i])
        G_local = G
        d = a + i + G_local
        b = d - n
        out[i-1] = b if b > 0 else 0
        G -= cnt[i]
        cnt[i] = 0
        if d > i:
            cnt[d if d <= n else n] += 1
            G += 1
    sys.stdout.write(' '.join(map(str, out)))
```

Actually converting all to int at once: `A = data[1:n+1]` then `list(map(int, A))` — that's typically faster than per-element int() in a loop. Let's do that.

Final:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1+n]))
    cnt = [0] * (n + 2)
    out = []
    G = 0
    t = 0
    for a in A:
        t += 1
        d = a + t + G
        b = d - n
        out.append(b if b > 0 else 0)
        G -= cnt[t]
        cnt[t] = 0
        if d > t:
            cnt[d if d <= n else n] += 1
            G += 1
    sys.stdout.write(' '.join(map(str, out)) + '\n')

main()
```

This should be efficient. Done.
</thinking>

## Analysis

**Key insight:** An alien only ever *receives* stones at the moment it becomes an adult (year `j` for alien `j`). After that, it is an adult and simply gives away exactly 1 stone every year as long as it has at least 1 stone.

So if `k_j` is the number of stones alien `j` received when it became an adult, then at time `t ≥ j`:

$$c_j(t) = \max(0,\; A_j + k_j - (t-j))$$

Alien `t` receives gifts from every adult `j < t` that currently (at end of year `t-1`) has ≥1 stone:

$$k_t = \#\{\,j < t : A_j + k_j - (t-1-j) \ge 1\,\} = \#\{\,j < t : d_j \ge t\,\},\quad d_j := A_j + j + k_j$$

Final answer: `B_i = max(0, A_i + k_i - (N-i)) = max(0, d_i - N)`.

Now `d_j` is known right when `k_j` is computed (at step `j`), and the threshold `t` increases monotonically. Maintaining `G_t = #{j < t : d_j ≥ t}`:

- Going from `G_t` to `G_{t+1}`: subtract everyone with `d_j == t` (they expire), then add alien `t` itself if `d_t > t`.
- Keep a bucket array `cnt[v]` = number of pending aliens with `d_j = v`; values `> N` can be clamped to `N` (they never expire and always count).

This gives an **O(N)** algorithm.

Verification on sample 1 (`n=4, A=[5,0,9,3]`): `d=[6,3,14,9]`, `k=[0,1,2,2]`, `B=[2,0,10,5]` ✓ (samples 2 and 3 also match).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0])
    A = list(map(int, data[1:1 + n]))
    cnt = [0] * (n + 2)
    out = []
    ap = out.append
    G = 0          # G = #{ j < t : d_j >= t }
    t = 0
    for a in A:
        t += 1
        d = a + t + G          # d_t = A_t + t + k_t  (k_t = G)
        b = d - n              # B_t = max(0, d_t - N)
        ap(b if b > 0 else 0)
        # advance threshold to t+1
        G -= cnt[t]
        cnt[t] = 0
        if d > t:
            cnt[d if d <= n else n] += 1
            G += 1
    sys.stdout.write(' '.join(map(str, out)) + '\n')

main()
```