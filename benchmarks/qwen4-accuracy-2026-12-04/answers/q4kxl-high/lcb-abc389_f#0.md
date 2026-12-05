<thinking>
We need to compute for each starting X, the final rating after N contests.

Classic approach: process contests in reverse. Define f_i(x) = final rating after participating in contests i..N starting with rating x. f_{N+1}(x) = x. f_i(x) = f_{i+1}(x + [L_i <= x <= R_i]).

Key insight: the mapping is monotone non-decreasing, and f_i(x) - x is... hmm. Actually the standard trick: the function g(x) = f(x) - x is non-increasing in x? Let's think. If x < y, then... Claim: the function h(x) = f(x) - x is non-increasing. Proof sketch: consider the process; since intervals are applied in order and rating increases by at most 1 each step, the difference between two starting values evolves: if x < y, then after each step the difference is either preserved (both in or both out) or decreases by 1 (x in, y out... wait x in, y out means x < L and y > R... then difference decreases by 1). Hmm, careful: if x is in interval and y is not, then y > R (since x<y and y < L impossible... actually y >= x, if y < L_i then x < L_i too so both out). So y > R_i >= L_i... y not in means y > R. x in means x >= L. Difference y - x decreases by 1 in this case (x increases, y stays). If y in and x not: x < L and y > R impossible since R >= L so x < L <= R < y, but then... x < L, y in [L,R] means y >= L > x, that's possible: x < L <= y <= R. Then y increases and x doesn't, difference stays. Hmm wait if x < L_i, x doesn't increase. So difference stays same. And x not in, y in can't decrease. So difference is non-increasing: d_{after} <= d_{before}. Actually difference never increases: cases: both in → diff same; both out → same; x in, y out → diff decreases by 1; x out, y in → same; wait x out y in with x > R impossible since x<y. So yes, difference never increases. Also difference never decreases below... it stays >= 0? Since x<y always? x increases by at most 1 and y increases by at most 1, and if both same status, diff preserved. If x in y out, y-x >= 1 before, after it becomes y-x-1 >= 0. So still x <= y. So f is non-decreasing and f(x)-f(y) <= x-y for x>y... i.e., f(x+1) >= f(x)... and h(x) = f(x) - x is non-increasing.

Standard solution: process intervals in reverse order, maintaining a "difference" array. Let me recall the known technique: Define answer array ans[x] for x in [1, MAX]. Process contests from last to first. We want ans[x] = ... Start with ans[x] = x (identity). Process contest i from N down to 1: new f(x) = f_old(x + in_i(x)) where in_i(x) = [L<=x<=R]. Hmm, we need to update the array: ans_new[x] = ans_old[x] for x outside... = ans_old[x + (L<=x<=R)].

Alternative known approach: process forward with a counter and a "delta" trick.

Let's think: Since h(x) = f(x) - x is non-increasing, and h(x) is a step function. Consider computing with a difference array approach where we add +1 to intervals in reverse... Hmm.

Let me think of another known solution: For each contest, the effect. Let's define processing in reverse: cur[x] = final rating starting from x after contests i..N. Initially cur[x] = x. When adding contest i (processing i from N to 1): new_cur[x] = cur[x + (L_i <= x <= R_i)].

That's a shift operation on a subarray: for x in [L_i, R_i], new_cur[x] = cur[x+1]; for x outside, unchanged. This is like: take the array cur, and for indices in [L,R], replace value with value at index+1. That's O(n) per query — too slow.

But we can use the monotone structure: cur(x) - x is non-increasing in x. Hmm.

Alternative approach: think forward. Let cnt(x) = number of contests satisfied. Hard because rating changes.

Known editorial approach (AtCoder ABC ... "Rating Change"?). Actually this problem is ABC 353 or similar... Let me think: "Takahashi plans to participate in N AtCoder contests" with queries — I recall this is ABC 337? Hmm. Let me think about the intended solution.

Idea: Process contests in reverse order. Maintain array D where we track "how much does x increase". Let's define the reverse composition more cleverly.

Think of it as: f = f_1 ∘ f_2 ∘ ... ∘ f_N? No: final = f_1 applied... Let's define: start with x, apply contest 1 then ... then N. So final = T_N(...T_1(x)...) where T_i(x) = x + [L_i<=x<=R_i].

Compose backwards: g = T_1, then g = T_2 ∘ g, etc. Each g is monotone non-decreasing with g(x+1)-g(x) ∈ {0,1} (Lipschitz). Actually since T_i is monotone with steps 0/1 and increments... T_i(x) - T_i(x-1) = [L<=x<=R] - [L<=x-1<=R] ∈ {-1,0,1}. Composition of functions with 0/1 steps... The final f: f(x+1) - f(x) ∈ {0, 1}? Since f non-decreasing and f(x+1)-f(x) <= (x+1)-x = 1 from the non-increasing h property. Yes! So f(x+1)-f(x) ∈ {0,1}, meaning f is determined by a subset structure.

Key structural fact: h(x) = f(x) - x is non-increasing. Also h(x) ranges 0..N.

Approach with difference arrays: Let's think about what happens to the "step positions". Represent f by the set S of x where f(x) - f(x-1) = 1... hmm, complicated.

Alternative approach: Since h is non-increasing with values in [0, N], and h is defined on [1, 5e5+something]. Let's compute h by processing contests in reverse using a different trick:

Let me define the reverse process differently. Consider computing, for a fixed starting rating x, the trajectory. Note that trajectories from different starting points: x and x+1 differ by amount that only decreases.

Alternative: think of "merge" process. Consider the map F. We can compute F for all x using a union-find / interval merging approach? Hmm.

Let me think about the standard editorial. I believe this is ABC 353 E? No... Let's search memory: "Takahashi plans to participate in N AtCoder contests. In the i-th contest, if his rating is between L_i and R_i (inclusive), his rating increases by 1." with queries — This is ABC 353? Or maybe it's from ABC 341? Hmm.

Let me just design a solution.

Observation: F(x) - x = number of contests i where L_i <= x_{i} <= R_i where x_i is the rating before contest i.

Approach: Note F(x+1) >= F(x), and F(x+1) - (x+1) <= F(x) - x. So if F(x+1) = F(x) for some x, then for all y >= x, F(y) = F(x)?? Let's check: h non-increasing means h(y) <= h(x) for y >= x. And F(y) >= F(x). Hmm, F(y) - y <= F(x) - x and F(y) >= F(x) → F(y) - y >= F(x) - y >= F(x) - x. So equality throughout: F(y) = F(x) for all y >= x? Wait: F(y) - y >= F(x) - y since F(y) >= F(x). And F(x) - y >= F(x) - x when y <= x. Hmm for y > x that's the wrong direction. Let me redo: we have F(y) - y <= F(x) - x, i.e., F(y) <= F(x) + (y - x). And F(y) >= F(x). That doesn't force equality.

But we also know F(y) - F(x) <= y - x. Hmm. Let's test with a small example: contests [1,1] and [2,2]. x=1: contest 1: 1 in [1,1] → 2; contest 2: 2 in [2,2] → 3. F(1)=3. x=2: contest1: 2 not in [1,1]; contest2: 2 in → 3. F(2) = 3. So h(1) = 2, h(2)=1. Then x=3: contest1 no, contest2 no → F(3)=3, h=0. So F constant on [2,3]. OK.

Another: contests [1,1],[1,1]. F(1): 1→2→3. F(2): 2→2→2 = 2. h(1)=2, h(2)=0.

So F can jump.

Let's think about computing F with a smarter method. Since f(x+1)-f(x) ∈ {0,1}, we can think of F as determined by... For each x, F(x) = x + h(x) where h non-increasing. Equivalent: consider the "inverse": For value v, ... hmm.

Think about it as a flow / particle system: Think of intervals on the number line; each contest takes the "particles" in [L,R] and moves them right by 1. Particles at positions x. The process: all particles in [L_i, R_i] shift right by 1. Two particles can never cross (they maintain order, and can collide but not pass). Actually can they collide? Particle at x and x+1: if both in [L,R], both move → gap 1. If x in, x+1 out (so x+1 > R, i.e., R = x), then x → x+1, x+1 stays: gap 0, collision at same position. Then both merge. Once merged (same position), they move together forever.

So the process: particles merge and shift. Merging is like union-find! We process contests in order 1..N, and for contest i, all particles with positions in [L_i, R_i] shift right by 1. Positions only increase, up to at most 5e5 + N ≈ 7e5.

Since particles preserve order and merge, the set of positions is: a union of "blocks"? Hmm, but shifting isn't a merge of blocks per se. Let's think: particles at positions p_1 < p_2 < ... shifting subset [L,R] right by 1. After shifting, particles at positions in [L+1, R+1]. Particles originally at L-1 (if not in interval... they aren't since L-1 < L) stay. Particles at R+1... stay. Hmm, if there's a particle at R (moved to R+1) and a particle at R+1 already there, they merge.

Actually, note that after the shift, the particles in [L, R] move to [L+1, R+1], and particles in [L+1, R] were already there (unless they were moved? No—they were in [L+1,R] ⊂ [L,R] so they also moved to [L+2, R+1]). So after the shift, the positions in [L+1, R] come from positions [L, R-1] which are all in the interval, i.e., also moved. Hmm, this is basically a "shift segment right by 1" operation on the sorted list of particles, which is like: the multiset of positions in [L+1, R+1] is same as before in [L, R] plus possibly a particle from R+1.

This is complex. Let's think of the reverse approach with the monotonic structure.

Alternative known technique: Since we need to answer Q queries with each query taking O(N) naive, total 3e5*2e5 = too much. Need O((N+Q) log) or O(MAX + N + Q).

Idea: process queries grouped by value? All X in [1, 5e5]. So we need F on all of [1, 5e5] — that's at most 5e5+1 values. So we need to compute F for all x in O(MAX + N) or O((MAX+N) log).

Let's think about the reverse computation with the structure that cur(x) - x is non-increasing.

Processing contest i from N down to 1: new_cur[x] = cur[x + 1_{[L_i, R_i]}(x)].

Let's define the array A of length M (M = 5e5 + 2 maybe) where A[x] = cur(x) - x, non-increasing, values in [0, N].

new_cur[x] - x = cur[x + in] - x = (A[x+in] + x + in) - x = A[x + in] + in.

So new A[x] = A[x + in_i(x)] + in_i(x), where in_i(x) = 1 if L<=x<=R else 0.

So: for x outside [L,R]: A_new[x] = A_old[x]. For x in [L,R]: A_new[x] = A_old[x+1] + 1.

Interesting. So the operation on A: for x in [L, R], set A[x] = A_old[x+1] + 1.

Since A is non-increasing, let's see the structure. Let's think of A as a sequence of "levels": A takes values 0,1,2,...,N with level sets being contiguous intervals (since non-increasing). Let's define the boundaries: level k occupies [b_k, b_{k+1} - 1] where b_0 = 1 ... hmm, A values range from A_min (at high x, probably 0) to A_max at low x.

Let's define the "breakpoints": positions where A drops. Since A non-increasing, define set of distinct positions p_1 < p_2 < ... < p_m where A[p_j] > A[p_{j+1}].

Operation: for x in [L, R]: A_new[x] = A_old[x+1] + 1. This is: take the subarray [L+1, R+1] of A, shift it left by one index, add 1, and put it in positions [L, R].

Since A is non-increasing, the shifted array is non-increasing too. Then A_new: on [1, L-1] old values, on [L, R] the shifted values +1, on [R+1, ...] old values.

Is A_new still non-increasing? We need A[L-1] >= A[L+1] + 1: yes since A non-increasing and... hmm we need A[L-1] >= A[L+1]+1, which is not guaranteed (e.g., A constant: A[L-1] = A[L+1]). But we know A comes from an actual F, and there's a stronger property. Hmm, let's check: A(x) = h(x) = F(x) - x. Property: For all x, ... hmm. Let's think about which A arrays arise.

Actually let's reconsider: maybe A_new might violate monotonicity but then it wouldn't correspond... no, it must correspond since the math is exact. Let me verify: A_new[x] = A_old[x+in] + in as derived. For x = L-1: A_new[L-1] = A_old[L-1]. For x = L: A_new[L] = A_old[L+1] + 1. We need A_old[L-1] >= A_old[L+1] + 1.

Hmm, consider a case where this fails. Take contest with L=3,R=5 (single contest). Then F(x) = x + 1_{3<=x<=5}. h(2) = 0, h(3) = 1, h(6) = 0. So A: [.,0,0,1,1,1,0,0,...]. Now process this contest in the reverse algorithm with A_old being identity h = 0 everywhere: A_new[L-1] = A[2] = 0, A_new[3] = A[4]+1 = 1. 0 >= 1 is false! So A_new is NOT monotone. Contradiction?

Wait, let me recheck the derivation. cur(x) for the reverse process after processing contest i is f_i(x) = final after contests i..N. Initially (after processing all N contests, i.e., cur = f_{N+1} = identity), A[x] = 0 for all x. Then processing contest N: f_N(x) = f_{N+1}(x + in_N(x)) = x + in_N(x). So A_new[x] = A_old[x+in] + in = 0 + in. So A_new[x] = 1 for x in [L,R], 0 else. That's fine and monotone... 

I made an error: I wrote "A_new[x] = A_old[x+in_i(x)] + in_i(x)" — but for x outside [L,R], in=0 so A_new[x] = A_old[x]. For x inside, A_new[x] = A_old[x+1] + 1. In the example, contest L=3,R=5 applied to A_old all zeros: A_new[3] = A_old[4]+1 = 1, A_new[2] = A_old[2] = 0. So A_new[2]=0 < A_new[3]=1. Indeed not monotone. But that's fine — h(x) for the function f(x) = x + 1_{3<=x<=5} is not monotone! Let's check: h(2)=0, h(3)=1, h(5)=1, h(6)=0. Indeed h is not non-increasing: 0 → 1 is an increase.

Hmm! So my claim that h is non-increasing is wrong? Let's re-derive. x and y = x+1. If x < L and y in [L, R] (i.e., y = L): x doesn't move, y moves. So difference y - x increases. Oops, I earlier said "x out, y in with x < L" — right, that increases the gap. So h can increase by 1 at each step. Let's reconsider: difference d = y - x. Changes: both in: d same. both out: same. x in, y out (y > R): d decreases by 1. x out (x < L), y in: d increases by 1. So d can increase by at most 1 per step and decrease by at most 1 per step. So f is still 1-Lipschitz-ish: f(x+1) - f(x) ∈ {0, 1}? f(x+1)-f(x) = 1 + Δd where Δd ∈ {-1, 0, 1}, so f(x+1)-f(x) ∈ {0,1,2}. Hmm, so it can be 2. E.g., f(x) = x + 1_{3<=x<=5}: f(2) = 2, f(3) = 4. Difference 2. Right.

Hmm, so f can grow faster. But f is monotone non-decreasing (since d never decreases below... d >= 1 initially, decreases by at most 1 each step so stays >= 0, meaning f(x) <= f(x+1)). Yes f is monotone non-decreasing.

OK so what structure can we exploit? f is monotone non-decreasing, and f(x+1)-f(x) <= 2? Let's see max: hmm, over many contests could the gap grow? f(x+1)-f(x) = d_final. d changes by ±1 or 0 each step, starting at 1. So d_final <= 1 + N. That's a weak bound but f monotone.

Hmm. Let's think about the problem differently.

Known approach for this problem: I recall a solution using the idea: process contests in reverse, maintaining a "count" array where we add to intervals... Let me think again.

Alternative: think forward with the observation that once two "trajectories" have the same rating, they stay together. And trajectories: starting from X, the sequence of ratings. Hmm.

Let me think about the intended solution. Constraints: N up to 2e5, Q up to 3e5, values up to 5e5. So O(MAX log + N log) is fine. Even O(MAX * something small) fine but O(MAX * N) not.

Idea: Let's compute F for all x in [1, M] using a divide-and-conquer / doubling approach? F is a composition of N monotone-ish maps. Composing them: each map is T_i. Composition of many maps is hard in general.

Alternative idea: think of the reverse process where we track, for each x, the value F(x), but exploit that we only need F at query points, and process queries offline.

Hmm, let's think about a different characterization: F(x) = x + (number of contests i such that the rating before contest i is in [L_i, R_i]).

Think of it as: the trajectory is determined. Note the rating only increases.

Hmm, key insight attempt: Consider the function F. Claim: F(x+1) <= F(x) + 1? Let's test: contest [3,5]: F(2)=2, F(3)=4 > 3. So no.

Another idea: The problem resembles "AtCoder ABC 373 ?" Hmm.

Let me think about an offline algorithm with sorting.

Alternative approach: think about the "particle merging" formulation again but reversed.

Forward particle view: we have particles at positions 1..M (all positions, i.e., we track all M possible starting ratings). Each contest shifts particles in [L_i, R_i] right by 1. Particles are distinguishable by starting position; particle at position p ends at F(p). Particles preserve weak order: if p < q then F(p) <= F(q) (since d >= 0 always as shown). Also, particle at position p ends at F(p) and F(p) - p = number of contests it was in.

Now here's a thought: process contests in reverse. In reverse, contest i: particles at positions in [L_i+1, R_i+1] came from [L_i, R_i]... In reverse we "unshift": for each particle at position q in [L_i+1, R_i+1], decide whether it came from q-1 or stayed at q. Ambiguity. Hmm.

Let's think about the reverse process differently: we want to compute for each starting position x, the final position. Equivalently, we do a simulation where we know: at each reverse step, the set of positions.

OK here's another thought. Let's define the reverse process on the value domain: Let's define for each x, g(x) = F(x). We compute g by processing contests in reverse: g_0(x) = x; g_i(x) = g_{i-1}(x + 1_{L_i<=x<=R_i}).

Now, represent g_i implicitly. Note that g_i is monotone non-decreasing. Represent g_i by an array. The operation "for x in [L,R]: g(x) := g(x+1)" — this is a right-shift-and-assign, which for arrays can be done as... it's like a cyclic-free operation: it replaces the block [L, R] with the block [L+1, R+1].

Hmm, but we're building up from identity: g_0 = identity. Then g_1 shifts [L_1,R_1]. Then g_2 uses g_1... 

Let's think about what g looks like: g(x) = x + c(x) where c(x) = number of contests satisfied. Hmm.

New idea: think in terms of the "inverse image" / counting. For a monotone non-decreasing step function... Let's think of the difference structure: define D_i(x) = g_i(x) - g_i(x-1) ∈ {0, 1, 2}? Let's see how D evolves under the operation.

Operation: for x in [L,R]: g_new(x) = g_old(x+1).

D_new(x) = g_new(x) - g_new(x-1).

Case x <= L-1: g_new(x) = g_old(x), g_new(x-1) = g_old(x-1) → D_new = D_old(x).
Case x = L: D_new(L) = g_old(L+1) - g_old(L-1) = D_old(L+1) + D_old(L).
Case L < x <= R: D_new(x) = g_old(x+1) - g_old(x) = D_old(x+1).
Case x = R+1: D_new(R+1) = g_old(R+1) - g_new(R) = g_old(R+1) - g_old(R+1) = 0.
Case x > R+1: D_new(x) = D_old(x).

Hmm, this is a local update on D but D_new(L) = D_old(L) + D_old(L+1) — sums, which can blow up.

Hmm, this is getting complicated. Let's search memory harder for the problem. "AtCoder contests, rating increases by 1 if between L_i and R_i" — I believe this is ABC 353 F? Hmm. Or perhaps it's from ABC "AHC"? The phrase "Takahashi plans to participate in N AtCoder contests" and queries with initial rating — maybe ABC 366? 

Actually I think this might be ABC 348 or "ABC 371 E"? Let me instead think about the solution from scratch with a good algorithm.

Think about it as a flow of "increments". Let's think about the total: F(x) = x + c(x). Since c is the count of satisfied contests along the trajectory.

Alternative approach: sqrt decomposition? No.

Let's think about monotone structure more: F is monotone non-decreasing. Moreover, I claim F(x) >= x always and F(x+1) >= F(x). Also maybe F(x+1) <= F(x) + 2? From the example: F(2)=2, F(3)=4 → difference 2. Can it be more? Contests: [3,5] applied twice? F(2)=2, contest1: 3 → 4, contest2: 4 in [3,5] → 5. F(3) = 3→4→5 = 5. So F(3)-F(2) = 3. And F(4) = 4→4(contest1: 4 in [3,5]) →5→6 = 6. F(5) = 5→6→6 = 6? Let's compute: x=5, contest1: 5 in [3,5] → 6; contest2: 6 not in [3,5] → 6. So F(5)=6, F(4)=6, F(3)=5, F(2)=2. Differences: F(3)-F(2)=3. So differences can be up to N+1 in theory. So F is quite arbitrary monotone-ish.

Hmm OK. Let's think about the problem as computing the trajectory for all starting values efficiently. Total work: maybe use the structure that "many trajectories merge".

Think forward: maintain a partition of [1, M] into groups where all x in a group have the same current rating (merged). Initially M groups (each singleton). For each contest [L, R]: all particles with current rating in [L, R] get rating +1. But groups are defined by position, and current rating varies within a group? No — if particles merge (same rating), they stay same rating forever, but different particles at the same rating position are in the same group... Actually if two particles have the same current rating, they behave identically from then on. So we can group by current rating.

Process: maintain a mapping from "current rating value" to the set of starting positions... but actually we need to track: for each current rating r, which starting positions have that rating. Since particles preserve order and merge, the set of starting positions with a given current rating is a contiguous interval! Because order is preserved (weakly): if p < q then F_t(p) <= F_t(q) at all times. So the positions with a given rating form a contiguous interval. 

So we maintain a set of intervals partitioning [1, M] by current rating, and ratings are non-decreasing left to right. Each contest [L,R]: find all intervals whose rating is in [L, R], and merge them into one interval with rating+1.

Since ratings are non-decreasing across intervals (from left to right), the intervals with rating in [L,R] form a contiguous range of intervals! So we can use a linked-list / union structure. Each contest merges a contiguous range of intervals into one. Total number of merges over all contests <= M-1 (each merge reduces interval count by at least... hmm, well merging k intervals into one reduces count by k-1; total reduction bounded by M-1). But the work per contest is proportional to the number of intervals merged plus O(1)? We need to find the range of intervals with rating in [L, R]: since ratings non-decreasing, we can find the first interval with rating >= L and the first with rating > R using binary search over a sorted structure... but the structure changes.

Alternatively, use a different approach: maintain a "pointer" array over rating values. Let's think: Let cnt[r] = number of positions currently at rating r? And we need to know which intervals... 

Hmm, let's think about implementing the merging process with a linked list over intervals keyed by rating, plus a way to query.

Simplify: Let's define an array over rating values r ∈ [1, M+N]: For each contest, we need the set of positions with current rating in [L, R]. Equivalent: after the contest, all positions with rating in [L,R] have rating+1 and are merged together.

Data structure: We can maintain, for each rating value r, a "group id" and a linked list. Hmm.

Alternative implementation using a Fenwick/segment tree over ratings? Let's think: the positions are always partitioned into contiguous intervals by current rating. Let's maintain a sorted list (by rating) of the interval boundaries: pairs (start_position, rating). Since positions and ratings both non-decreasing, this list is sorted in both. A contest: merge all entries with rating in [L, R] into one entry with rating R+1? No, rating+1 = L+1... = (old rating)+1 which differs per interval. Hmm — intervals with different ratings in [L,R] all get +1, so they still have different ratings! They don't merge!

Oh wait, I need to re-examine. Particles at the same position (same rating) merge. Particles at different ratings don't merge. But can they later become equal? Yes: particle at rating 3 and particle at rating 4 — after contest [4,5], the one at 4 goes to 5, and the one at 3 stays at 3 unless a contest [3,x] moves it. Hmm, they can merge only when a contest moves the lower one up to meet the higher one: e.g., ratings 3 and 4, contest [3,3]: 3→4, now both at 4. Then merged.

So merging happens when after the shift, two adjacent groups have the same rating. That is: after processing contest [L,R], groups with ratings L..R get incremented; a group with rating L-1 (unchanged) might now equal the group that had rating L. Also group with rating R+1 (unchanged) might equal the group that had rating R (now R+1).

So the structure: maintain list of groups (contiguous position intervals, each with a rating), non-decreasing in both position and rating. Adjacent groups may have equal ratings (they're "merged" in the sense that they'll behave identically; we could keep them separate but that's fine, or merge them).

Processing contest [L,R]: for all groups with rating in [L,R] (a contiguous range since ratings non-decreasing), increment rating by 1. Then merge adjacent groups with equal ratings (only relevant at boundaries: between rating R and R+1 groups, and between L-1 and L groups; but also within? No—within, differences are preserved... wait, groups with ratings L and L+1 both become L+1 and L+2, still different. So only boundary adjacencies can create ties.)

Wait, but can groups with equal ratings be non-adjacent? Ratings are non-decreasing along the list, so equal-rating groups are contiguous in the list. Fine.

So the algorithm: maintain a linked list of groups, plus a mapping from rating → group. For each contest, find the range of groups with rating in [L, R], increment all their ratings... that's O(range) which could be large.

Hmm, but note: if many groups have ratings in [L,R], we increment them all. That's expensive. But: think about total work — hmm.

Better: note that if two adjacent groups have the same rating we merge them, so #groups with distinct ratings. Total groups <= M. But incrementing a range of groups is O(k) for k groups.

Hmm. But wait — is there a smarter view? Let's think of it as: we only care about the final F(p) for each starting position p. Groups only shrink over time. Merging is cheap. The issue is finding, for each contest, the range of groups with rating in [L,R] and incrementing them.

Alternative: instead of maintaining groups by rating, note the ratings are non-decreasing along the list, so let's maintain the list sorted by position with associated ratings, and maintain a Fenwick-like structure over ratings to locate the range... but we still need to increment each group's rating.

Hmm, but here's a trick: instead of incrementing ratings individually, we can use a different representation: since we're processing contests in order, and each contest increments a contiguous range of groups by 1... We can use a "lazy" segment tree over the group list? But groups get deleted/merged.

Let me think about amortized complexity: Let's think about the potential = number of groups. Each contest either does nothing, or... Hmm, incrementing a range of k groups doesn't reduce the group count. So no amortization there. Example: many contests with the same range but no merging → O(N * M) worst case? Hmm, but if two adjacent groups both have rating in [L,R] and both get incremented, they stay different. So no merging. So we could have M groups and N contests each covering all groups → O(N*M) = 2e5 * 5e5, way too slow.

Need a better structure. Let's use a "segment tree beats"-like or "range add lazy" over the group sequence... but the group sequence changes (merges). Alternatively, think in terms of a balanced BST with lazy add, and merge operations. Complex in Python.

Let's step back and think about the mathematical structure more, maybe there's a neat O((M+N) log) or O(M+N) solution.

Hmm, thinking about reverse processing with a clever representation. Let's reconsider: reverse process A[x] update: for x in [L,R]: A_new[x] = A_old[x+1] + 1. 

Let's think about representing A as a set of "level boundaries". Actually here's an idea: think about the inverse function. Let's define, for the final function F, the quantity: for each x, F(x) = final rating. Consider the multiset of final ratings... 

Alternative approach via "sweep with counting": Think about the final rating as x + (number of contests hit). 

Hmm, let's think about the following classical technique for this type: define B[x] = number of contests i with L_i <= x <= R_i (static count). Then a lower bound / approximation. Not exact.

Let me look at this from the "trajectory" perspective again but think about how to compute F for all x in O(M + N) or O((M+N) log M).

Observation: The forward process with groups. Let's think about the structure differently: Let's define the function S_t(r) = number of starting positions whose current rating is <= r at time t. Hmm, or the inverse: Let's define the sorted list of positions... 

Since order is preserved and merging is the only "collapse", consider the inverse map: at time t, define G_t(y) = the starting position mapping... hmm.

Let's define it via counting function: C_t(r) = |{p : F_t(p) <= r}| — the number of particles at rating <= r. Since particles preserve order, the particles at rating <= r are exactly the first C_t(r) positions. 

Update for a contest [L, R]: particles with rating in [L,R] move to rating+1. So new count function: C'(r) = C(r) - [particles at rating r] ... let's define P(r) = number of particles at exactly rating r = C(r) - C(r-1). Then after contest: C'(r) = C(r) - P(r)·1_{L<=r<=R} + P(r-1)·1_{L<=r-1<=R}. I.e., C'(r) = C(r) - [L<=r<=R]·(C(r)-C(r-1)) + [L<=r-1<=R]·(C(r-1)-C(r-2)).

Hmm, that's a local update on the difference array of C but only on 3 indices! Let's see: Let D(r) = C(r) - C(r-1) = P(r). Then:
- For r in [L+1, R+1]: contribution moves.
Let's just think: particles at ratings L..R move to L+1..R+1. So new P: P'(r) = P(r) + P(r-1) - [P(r) and L<=r<=R]. So:
P'(r) = P(r) for r outside [L, R+1].
P'(L) = P(L+1) (particles at L moved away, unless L = R+1 impossible).
Wait: P'(L) = P(L)·[not moved] + P(L-1)·[moved, but L-1 not in [L,R]] + particles moved into L: from L-1, but L-1 not in [L,R]. So P'(L) = 0 + P(L-1)·0 + P(L-1)·0 = ... hmm let me redo.

P'(r) = P(r) - [L<=r<=R]P(r) + [L<=r-1<=R]P(r-1).
For r < L: P'(r) = P(r).
For r = L: P'(L) = P(L) - P(L) + P(L-1)·[L<=L-1<=R]=0 → 0. Good (all particles at L moved to L+1).
For L < r <= R: P'(r) = 0 + P(r-1).
For r = R+1: P'(R+1) = P(R) + P(R)·... wait [L <= R+1 <= R] false, so P'(R+1) = 0 + P(R)·[L<=R<=R] = P(R). Good.
For r > R+1: P'(r) = P(r).

So in terms of P array: it's a left shift within [L, R+1], and P(L) becomes 0. Nice: P[L..R+1] = old P[L+1..R+1] ++ [?]. Precisely, new P at index r = old P at index r-1 for r in [L+1, R+1], and new P[L] = 0.

Wait but that's just the shift of the entire P array left by 1 in the range, with a zero inserted at L. Hmm, but hold on: this doesn't match the "merge" intuition. Let's double check with example: contests [3,5] twice, M large. Initially particle at each position p (rating p). P(r) = 1 for all r (one particle at each rating). After contest [3,5]: P'(r) = P(r-1) for r in [4,6], P'(3) = 0. So P'(3) = 0, P'(4)=P(3)=1, P'(5)=P(4)=1, P'(6)=P(5)=1, P'(7)=P(7)=1. So all still 1 except position 3 has 0 and 6 got +... wait total count must be preserved: sum P' = sum P. Original: P(r)=1 for all r. New: P'(3)=0, and P'(r)=1 for r in [4,7] (from shift), and P'(r)=1 for r < 3 and r > 6. So sum preserved? Original sum over [1,10] = 10. New: 1,1,0,1,1,1,1,1,1,1 = 10. ✓. And indeed particle 3 moved to 4 (so 4 has particles from 3 and 4 = 2 particles!). But P'(4) = 1, not 2. Contradiction!

Let me recheck: before contest, particle at 3 (rating 3) and particle at 4 (rating 4). After contest [3,5], particle from 3 → 4, particle from 4 → 5. So new P(4) = 1 (just the one from 3), P(5) = 1 (from 4), P(6) = 1 (from 5), P(3) = 0. Right! It's consistent — I mis-thought. The particles don't merge, they just shift. Total count preserved. Good, so P is just shifted.

So this gives us a way to represent the state as the array P over ratings, and each contest is a "shift" operation on a range — O(range) naive. Same problem.

But wait — C(r) = prefix sums of P. Let's think in terms of C: C'(r) = C(r) - ... Let's derive: C'(r) = sum_{s<=r} P'(s) = sum_{s<r or s=r...}. For r < L: C'(r) = C(r). For r >= L: C'(r) = C(L-1) + sum_{s=L+1}^{r+1} P(s) = C(L-1) + C(r+1) - C(L) = C(r+1) - P(L). Hmm, for r in [L, R]... let's be careful with the range [L, R+1] shift.

For L <= r <= R: C'(r) = C(L-1) + [sum_{s=L+1}^{r+1} P(s)] = C(L-1) + C(r+1) - C(L) = C(r+1) - P(L).
For r = R+1: C'(R+1) = C(L-1) + sum_{s=L+1}^{R+1} P(s) = C(L-1) + C(R+1) - C(L). And C(R+1) should include P(R+1) as unmoved... Let's recompute: For r >= R+1: C'(r) = C(r) since all indices > R+1 unchanged and index R+1: P'(R+1) = P(R) (moved in), and no P moved out of R+1. So C'(R+1) = C(R) + P'(R+1) = C(R) + P(R) = C(R) + C(R) - C(R-1)... hmm, that's not matching. Let me recompute more carefully.

Total count in [1, r] after: particles that were in [1,r] originally and stayed, plus particles from [R+1... no. Particles move right only. Particles ending at rating <= r: those with original rating <= r that were not moved out (i.e., original rating not in [L,R]), plus those moved in from rating r-1 if r-1 in [L,R].

C'(r) = C(r) - (number with original rating in [L, min(r,R)]) + (number with original rating r-1 in [L,R] and moved to r).

For r <= R: C'(r) = C(r) - (C(min(r,R)) - C(L-1)) + [if r-1 >= L] (C(r-1)-C(r-2)) = C(r) - C(r) + C(L-1) + P(r-1) = C(L-1) + P(r-1) for r-1 >= L, i.e., r >= L+1. And C'(L) = C(L) - P(L) + 0 = C(L) - P(L) = C(L-1). Consistent with formula "C(L-1) + P(L-1)"? No: for r=L, there's no incoming. So C'(L) = C(L-1). And for L+1 <= r <= R: C'(r) = C(L-1) + P(r-1). Also note C(r+1) - P(L)... let's check: is C(L-1) + P(r-1) = C(r+1) - P(L)? Not generally. So my earlier derivation was wrong. Let's just trust this one.

For r = R+1: C'(R+1) = C(R+1) - (C(R) - C(L-1)) + P(R) = C(R+1) - C(R) + C(L-1) + P(R) = P(R+1) + C(L-1) + P(R).
For r > R+1: C'(r) = C(r).

OK so the C array update: for r in [L, R]: C'(r) = C(L-1) + P(r-1) where P(r-1) = C(r-1)-C(r-2) — this is a "shift" again.

Hmm, so all these are shifts. Fundamentally we're doing a shift on an array of size up to M per query — too slow. Unless we use a data structure for "range shift with zero insertion" which is essentially a rope/link-cut... In terms of the group representation: the P array shift corresponds to... hmm.

OK let me think about yet another angle. Maybe there's a neat trick specific to this problem.

Trick idea: Think about the reverse process from the final rating back? Given final rating y for query X, find initial? Hmm.

Let's think about the structure of F: F is monotone non-decreasing. F(x) - x = number of contests hit. Hmm.

Let's think about a key lemma: Suppose for two starting ratings x < y we have F(x) = F(y)... they merge.

Hmm, let me look at this from the perspective of "the answer as a function is a sum of interval indicators"? Let's think about small cases: contests processed in order. F(x) = x + Σ_i [L_i <= x_i <= R_i].

Alternative idea: Divide and conquer on the rating axis (CDQ divide and conquer)! This is a classic technique: f(x) = f_2(f_1(x)) where we want to compute the composition. CDQ: split the domain of ratings into halves: LOW = [1, mid], HIGH = [mid+1, M]. A contest interval [L,R] either lies entirely in LOW, entirely in HIGH, or spans. Hmm, the issue: intervals that span cross the boundary, and their effect on the composition can't be split cleanly.

Hmm. But maybe: process contest by contest, using a segment tree over the value domain with lazy "shift"? The operation g(x) := g(x+1) for x in [L,R] applied to the composed function... 

Let's think about the problem in terms of the group/partition simulation but implemented efficiently.

The simulation state: list of groups (contiguous position intervals with a common current rating), sorted by position; ratings non-decreasing. Contest [L,R]: all groups with rating in [L,R] get +1.

Reformulate: since ratings are non-decreasing along the list, consider the list of groups. Let's index groups 1..k by position order. Their ratings r_1 <= r_2 <= ... <= r_k. A contest [L,R] increments r_j for those in [L,R] — a contiguous range of j. 

Key insight: how many distinct ratings can there be? Up to M. Hmm.

But here's the thing: the number of groups only decreases over time (merges) — increments don't change the count. Hmm.

But actually, wait. Let's reconsider: after a contest, adjacent groups might merge. Let's think about whether the "increment a contiguous range" operation can be avoided by thinking of it as: the boundary between groups.

Alternative idea: Represent the state as a monotone staircase and use a "sqrt decomposition" or "segment tree with range add and merging". Hmm.

Let me think about the total complexity differently: maybe we don't need to simulate group-by-group; maybe we can compute the final answer function F via a clever recursion.

Think about the reverse: define for the last contest... Hmm.

New idea: Let's think about the problem as computing, for each x, F(x). Note F(x) >= x. Consider processing contests in reverse and maintaining a data structure over "final rating" values: Let's think of the inverse problem: We want to compute the map from start to end. In reverse, we want to know: given the final rating y, what's the "rating before contest i"? 

Let's define the reverse-composed function H_i(y) = the rating just before contest i, given that we end at y... no, that's not well-defined backwards.

Hmm, alternatively think of the "inverse image": For the final function F, consider the counting function N(r) = #{p : F(p) <= r}. Then answer for query x is the smallest r with N(r) >= ... hmm, since F monotone: F(p) <= r iff p <= max{q : F(q) <= r}... Let's define G(r) = the largest starting position p with F(p) <= r (or 0 if none). Then F(p) <= r iff p <= G(r). Then answer for query p: smallest r such that G(r) >= p. Since F(p) = min{r : G(r) >= p}.

Now can we compute G more easily? G(r) relates to the forward process: hmm.

Let's revisit: maybe there's a simpler characterization of the whole process. Let's think about what F looks like: F is monotone. Let me compute F for a few random examples to find structure... 

Actually, let me reconsider the problem. Maybe the intended solution is O((N + M) log) using the following observation:

Observation: Process contests in reverse. Maintain array A[x] = "how much more the trajectory from x gains". Hmm we tried.

Let's think about the reverse process on the C (counting) function. C(r) = # particles with rating <= r. Note C is non-decreasing from 0 to M (all particles). Wait, initially C(r) = #{p <= r} = min(r, M) with positions 1..M. Final: C_final(r) = #{p : F(p) <= r}.

Contest [L,R] update (from before):
- For r < L: C'(r) = C(r).
- For L <= r <= R: C'(r) = C(L-1) + P(r-1) where P(r-1) = C(r-1) - C(r-2) for r >= L+1, and C'(L) = C(L-1).
  So C'(r) = C(L-1) + C(r-1) - C(r-2) for L+1 <= r <= R.
- For r = R+1: C'(R+1) = C(L-1) + P(R) + P(R+1) = C(L-1) + C(R) - C(R-1) + C(R+1) - C(R) = C(L-1) - C(R-1) + C(R+1). Hmm wait let me recompute: C'(R+1) = C(R+1) - (C(R)-C(L-1)) + P(R) = C(R+1) - C(R) + C(L-1) + (C(R)-C(R-1)) = C(R+1) - C(R-1) + C(L-1). Hmm, but also should equal C(R) + P'(R+1) where P'(R+1) = P(R) + P(R+1) = C(R+1)-C(R-1). So C'(R+1) = C(R) + C(R+1) - C(R-1). Hmm, these two disagree?! Let me recompute. 

C'(R+1) via first formula: C(R+1) - (number moved out of [1,R+1]) + (number moved in). Moved out: original ratings in [L,R] (all of which are <= R+1, so all moved) → C(R) - C(L-1) leave the range [1,R+1]. Moved in: from rating R, which is in [L,R] → they move to R+1, staying within. But those are already counted in "C(R+1)" as being in range... I'm double counting. Let's redo: particles in [1, R+1] after the contest = particles that were in [1,R+1] and didn't leave (i.e., not moved from [L,R] to [L+1,R+1] — but those all stay within [1,R+1] since R+1 <= R+1) + particles that were at R+2... no wait, particles move right, so particles can only enter [1,R+1] from... nothing enters from the right. Hmm, so actually all particles that were in [1,R+1] remain in [1,R+1]! Because movement is by +1 to the right, and a particle at rating R+1 in [1,R+1]... is it moved? R+1 ∈ [L,R]? No. So a particle at R+1 stays. Particles at [L,R] move to [L+1,R+1] ⊂ [1,R+1]. So C'(R+1) = C(R+1). Right! I made an error before.

Let me redo the whole thing. C'(r) = # particles ending at rating <= r.
Particles ending at rating <= r: 
(a) particles at original rating s <= r that are not moved, OR moved from s' with s' + 1 <= r.
A particle at original rating s ends at s if s ∉ [L,R], else s+1.
So end rating = s + [L<=s<=R]. Condition: s + [L<=s<=R] <= r.
- If s < L: s <= r.
- If L <= s <= R: s+1 <= r.
- If s > R: s <= r (not moved) → but s > R and s <= r.

So C'(r) = #{s <= r : s < L} + #{s : L <= s <= R, s <= r-1} + #{s > R : s <= r}.

For r < L: C'(r) = #{s<=r, s<L} = C(r) (since all s <= r < L). ✓.
For L <= r <= R: C'(r) = (L-1) + #{L <= s <= r-1} + 0 = C(L-1) + (C(r-1) - C(L-1)) = C(r-1). Oh nice! So C'(r) = C(r-1) for r in [L, R].
For r = R+1: C'(R+1) = C(L-1) + #{L<=s<=R} + #{s = R+1} = C(L-1) + (C(R)-C(L-1)) + (C(R+1)-C(R)) = C(R+1). ✓ consistent with the "no change beyond" idea.
For r > R+1: C'(r) = C(r). ✓

So the update is beautifully simple: **C'(r) = C(r-1) for r ∈ [L, R], and C'(r) = C(r) otherwise.**

That means the counting function C gets its segment [L, R] replaced by the shifted values from [L-1, R-1]. And C is non-decreasing, so this preserves monotonicity. 

So in terms of the group simulation: this makes sense — the "profile" of counts shifts.

Now, what does this mean for the final answer? We start with C_0(r) = min(r, M) for r in [0, M] (C(0)=0, C(r)=r for r>=... well C(r) = #{p in [1,M]: p <= r} = min(r, M)). And we want, for a query p, the smallest r such that C(r) >= p (that gives F(p) = min{r : C(r) >= p}).

Hmm, actually careful: F(p) = min{r : C_final(r) >= p}? Since C(r) = #{p' : F(p') <= r} and F monotone: F(p) <= r iff p <= G(r). C_final(r) >= p iff G(r) >= p. So yes F(p) = min{r : C_final(r) >= p}. 

Now, the operations: C[r] = C[r-1] for r in [L,R]. In terms of the difference array D(r) = C(r) - C(r-1): D'(r) = C'(r) - C'(r-1). For r in [L+1, R]: D'(r) = C(r-1) - C(r-2) = D(r-1). For r = L: D'(L) = C(L-1) - C'(L-1) = C(L-1) - C(L-1) = 0. For r = R+1: D'(R+1) = C'(R+1) - C'(R) = C(R+1) - C(R-1) = D(R+1) + D(R). For r > R+1 or r < L: unchanged.

So D is: zero at L, shifted-left in [L+1, R], and D(R+1) += D(R) (and D(R) becomes D(R-1)). Total sum preserved ✓.

Hmm, this is again a range shift. But now, importantly, C is bounded: 0 <= C(r) <= M. And D(r) = C(r)-C(r-1) >= 0.

Hmm, what's the structure? The C array is a non-decreasing step function from 0 to M over r ∈ [0, M'] where M' = M + N maybe. Actually the ratings can go up to M + N (5e5 + 2e5 = 7e5). Let's set the domain to [0, MAX] with MAX = 5e5 + 2e5 + 10 = 700010.

Initially C(r) = min(r, M) for r in [0, MAX] — where M = 5e5 (positions 1..5e5).

Now the operation replaces C[L..R] with the previous C[L-1..R-1].

Hmm, note that the final answer requires F(p) for p in 1..5e5, i.e., the inverse of C.

The operation on C is a "range copy shifted". Can we do it efficiently with some clever structure? Think of C as a monotone lattice path / staircase. Hmm.

Alternative: think of the C array as a set of "particles": C(r) = number of particles at positions <= r. The operation shifts the particles in the rating range [L,R] to [L+1,R+1]. Wait, that's exactly the forward particle simulation: particles (positions in the rating axis) at values in [L,R] move right by 1. Hmm, but earlier we had the particles being the starting positions and their current ratings; C(r) = # particles with current rating <= r. And the operation: particles with current rating in [L,R] get rating+1. Let's verify with C'(r) = C(r-1) for r in [L,R]: C'(r) = #{particles with new rating <= r} = #{particles with old rating in [L,R] and old rating+1 <= r} + #{particles with old rating not in [L,R] and old rating <= r}. Hmm, that's not obviously C(r-1). Let me test with a concrete example.

Example: M=5 (particles at 1..5), contest [3,5]. Then particles 3,4,5 → 4,5,6. New C: C(0)=0, C(1)=1,C(2)=2,C(3)=2,C(4)=4,C(5)=5,C(6)=5. Old C: C(r)=r for r<=5, C(6)=C(7)=5. New per formula: C'(r) = C(r-1) for r in [3,5]: C'(3)=C(2)=2 ✓, C'(4)=C(3)=3 ✗ (should be 4).

Hmm! Discrepancy. Let me recheck my derivation. Oh I see the issue: my derivation of C' assumed the mapping "s → s + [L<=s<=R]" but forgot that the original particle ratings might not be all distinct — that's fine, but the issue is that C'(r) counts particles by their NEW rating; I computed #{s: new rating of particle originally at s is <= r}. Let me redo:

C'(r) = #{s ∈ [1,M] : s + [L<=s<=R] <= r}.

For the example: M=5, L=3, R=5, r=4: s values: s=1: 1<=4 ✓; s=2: 2<=4 ✓; s=3: 3+1=4<=4 ✓; s=4: 4+1=5 >4 ✗; s=5: 6>4 ✗. So C'(4) = 3. But direct simulation said C'(4) = 4?

Direct simulation: particles at ratings 1,2,3,4,5. Contest [3,5]: those with rating in [3,5] (particles 3,4,5) get +1 → ratings 4,5,6. So new ratings: 1,2,4,5,6. C'(4) = #{ratings <= 4} = {1,2,4} = 3. Yes! 3. I made an arithmetic error before (I said 4). OK so the formula is right: C'(4) = C(3) = 3 ✓. 

So the derivation holds: C'(r) = C(r-1) for r ∈ [L,R]; C'(r)=C(r) otherwise. Let me double check for r=5: C'(5) = C(4) = 4. Direct: new ratings 1,2,4,5,6 → #{<=5} = 4 ✓. And r=6: C'(6) = C(6) = 5 ✓ (formula says unchanged for r > R=5). 

So the update is: **C[L..R] ← C[L-1..R-1]** (a shifted copy), everything else unchanged. Since C is non-decreasing and C(L-1) <= C(L) etc., the result is still non-decreasing? Let's verify monotonicity: C'(L-1) = C(L-1), C'(L) = C(L-1) ✓ (<=). Within [L,R]: C'(r) = C(r-1) non-decreasing ✓. C'(R+1) = C(R+1) >= C(R) = C'(R) ✓. Great.

Now: how to do these updates efficiently? Each update is a range-copy-with-shift. Total M up to 7e5, N up to 2e5 queries. Naive: O(N * M) = 1.4e11 — too slow.

Hmm. But maybe there's more structure. Let's think about D = difference array. Actually, let's think about what C looks like: it's non-decreasing from C(0)=0 to C(MAX)=M. The updates shift a segment.

Idea: think of the "steps" of C. C is determined by the positions r where C increases. Equivalently, C(r) = Σ_{j} 1... Hmm, C(r) = # of particles at rating <= r. Let's think of the multiset of particle ratings: P(r) = # particles at rating exactly r. The update shifts P in range [L, R] to [L+1, R+1]: P'(L) = 0... wait, no: P'(r) for r in [L+1, R+1] = P(r-1), and P'(L)=0? But that's wrong: P'(L) should be... particles at rating L move to L+1, so P'(L) = 0 and P'(L+1) = P(L) ✓. Yes. So P is shifted left in the array indexing within [L, R+1] — i.e., the values P[L..R] move to P[L+1..R+1].

Hmm, so P is like a deque operation... but on a sub-range.

Hmm OK. So the problem reduces to: maintain array P (or C) over [0, MAX], with operations "shift range [L,R] by +1", and finally answer queries: F(p) = min{r : C(r) >= p}.

Total particles M = 5e5. Hmm.

Since the shift is "move all particles in [L,R] to the right by 1", and particles never cross, the sorted order of particle positions is preserved. The multiset of positions: we can think of the k-th smallest particle position for each k. Since order is preserved, the k-th particle in the initial config (position k) ends at position F(k). So the sorted list of final positions, sorted by initial index, is exactly F(1), F(2), ..., F(M). And F is monotone.

The operation "move particles in [L,R] right by 1" applied to a sorted list: it's like: find the prefix of particles with position < L (call them a particles), then all particles from index a+1 to b (where b = # particles with position <= R) get +1.

Hmm, so in terms of sorted positions: we add 1 to a contiguous range of the sorted list [a+1..b]. And a, b are determined by binary search on the sorted list. But the sorted list changes...

Wait — but here's the thing: the sorted order is preserved, so the list of sorted positions is exactly F_t(1) <= F_t(2) <= ... <= F_t(M) at time t. And the operation is: add 1 to entries with index in [a+1, b] where a = #{positions < L} and b = #{positions <= R}.

Hmm, this is a "range increment on a sorted array, where the range is defined by value" — a classic problem! And since the array stays sorted... but the range boundaries change as the array changes. Hmm.

Wait, actually, is there a simpler characterization? Note that entries with value in [L, R] are exactly indices [a+1, b] (since sorted). So: "increment all entries whose value is in [L,R]" in a sorted array. Since the array is sorted, this is a contiguous range of indices, and incrementing keeps it sorted (values in [L+1, R+1], and neighbors: the entry before index a+1 has value < L, so <= L-1 < L+1 ✓ sorted; entry after b has value > R, so >= R+1 >= R+1 ✓ sorted). So the array remains sorted.

So the problem: sorted array A[1..M], operations: add 1 to all elements in value range [L,R] (contiguous index range). Queries: final A[k]. Hmm, but we need to find the index range fast, and update fast.

Classic approach: segment tree on values with "count of elements with value in [L,R]"? But we need to actually add 1 to elements, not just count.

Hmm, think of it as: maintain the array of positions. Hmm.

Alternative: think of the C function again: C(r) = # particles with value <= r. The operation C[L..R] ← C[L-1..R-1]. In terms of the difference array D: D(L) = 0, D(r) = D(r-1) for r in [L+1, R+1]... wait let's redo with D: 

P(r) = # particles at value r. Update: P'(r) = P(r-1) for r ∈ [L+1, R+1], P'(L) = 0, else unchanged.

So in terms of the array P over the value axis: shift right the subarray [L..R] by one position.

Now here's a thought: total number of particles is M = 5e5, and the value axis is up to 7e5. If we think of the "occupied positions" as a set... hmm, multiple particles can be at the same position.

Hmm, let me think about the structure of the final C. Since C is non-decreasing and C(0)=0, C(MAX)=M. The answer F(p) = min{r: C(r) >= p}.

Alternatively, F is determined by the sequence of "breakpoints". Hmm.

Let me think about the problem from the perspective of an efficient algorithm: maybe use a "segment tree on the value axis" where each node stores something mergeable, and the operation "shift range right by 1" can be done lazily? Hmm, shifting isn't a typical lazy operation.

Alternative: think about the inverse function. Let's define the sorted list of final positions F(1..M). Note F(k) - k = number of times the k-th element got incremented. Hmm.

Wait. Let's revisit. There might be a much simpler insight. Let's think about the problem again:

"if his rating is between L_i and R_i (inclusive), his rating increases by 1."

Hmm, what if we think about it in terms of: F(x) = x + (number of contests i such that L_i <= x_{i-1} <= R_i).

Let me think about a potential simpler characterization of the answer function. Let's compute F for the samples and see.

Sample 1: contests: [1,5],[1,3],[3,6],[2,4],[4,7]. Query 3 → 6, query 2 → 6, query 5 → 8.

Hmm let's compute F(x) for x=1..8 by hand:
x=1: c1: 1∈[1,5]→2; c2: 2∈[1,3]→3; c3: 3∈[3,6]→4; c4: 4∈[2,4]→5; c5: 5∈[4,7]→6. F(1)=6.
x=2: c1:→3; c2: 3∈[1,3]→4; c3: 4∈[3,6]→5; c4: 5∉[2,4]; c5: 5∈[4,7]→6. F(2)=6.
x=3: c1:→4; c2: 4∉[1,3]; c3: 4∈[3,6]→5; c4: 5∉[2,4]; c5: →6. F(3)=6.
x=4: c1:→5; c2: no; c3: 5∈[3,6]→6; c4: no; c5: 6∈[4,7]→7. F(4)=7.
x=5: c1:→6; c2 no; c3: 6∈[3,6]→7; c4 no; c5: 7∈[4,7]→8. F(5)=8.

So F: 1→6, 2→6, 3→6, 4→7, 5→8. Interesting.

Now, the key question remains: efficient algorithm.

Let me think about the C-array operation again: C[L..R] ← C[L-1..R-1]. This is like a "prefix-shift" on a monotone array. 

Observation: Since C is a counting function of particles on a line, and particles only move right by 1 within ranges... 

Think about it as a "chip-firing"/"sorting network"? Hmm.

Another idea: use the fact that C(r) <= M and C is non-decreasing. So C has at most M "distinct values". Represent C by its "level sets": for each value v in [0, M], the interval of r where C(r) = v. These are M+1 intervals partitioning [0, MAX]. Define B(v) = min{r : C(r) = v} (the first r at level v). Then B is non-decreasing in v, B(0) = 0... And note that B(v) = F(v)+... hmm: C(r) >= v iff r >= F(v)... Let's see: C(r) = #{p: F(p) <= r}. C(r) >= v iff at least v particles have F <= r iff F(v) <= r (since F monotone). So B(v) = min{r : C(r) >= v} = F(v). So B = F! Of course. Circular.

OK so we need a genuinely different idea.

Let me think about the reverse process (from the last contest backwards) on the P/C arrays. Reverse: contest [L,R] applied in reverse: particles at ratings in [L+1, R+1] came from [L, R]... ambiguous. But using the C-function representation: reverse operation would be C[r] for r in [L,R] ← C[r+1]? Let's see: forward: C'(r) = C(r-1) for r ∈ [L,R]; C'(r) = C(r) else. So C'(L) = C(L-1), and C'(r) = C(r-1) for L+1<=r<=R. Given C', can we recover C? C(r) = C'(r+1) for r ∈ [L-1, R-1], and C(r) = C'(r) for r < L-1 and r > R. So the reverse op is C[L-1..R-1] ← C'[L..R]. Same kind of shift.

Hmm.

OK here's another thought. Let's think about the problem size: N=2e5, M=5e5. Maybe there's an O(M α) or O((M+N) log) approach using the following observation:

Since all particles move right, and the operation is a range shift... Let's think about the "merge" structure: define groups of particles that always move together. Two particles at positions p and q (p<q, adjacent in the sorted order) will always have the same rating after some point? No...

Hmm, wait. Let's revisit: The forward simulation with "groups of particles that always have the same rating". Two particles with the same rating always move together forever (they're always both in or both out of any interval). So they merge and stay merged. Number of groups decreases over time. Number of distinct ratings... 

The operation per contest: "increment all groups with rating in [L,R]". Instead of doing it group by group, note that groups with the same rating form a contiguous block. So the state can be described by the list of distinct ratings present and their counts. Hmm.

Key: The operation increments a contiguous range of "rating values" [L,R] (all particles whose rating is in that range). And groups merge when their ratings become adjacent-and-collide... 

Actually here's a cleaner way to think: The state is just the multiset of ratings (particle positions). The operation: add 1 to all values in [L,R]. Since values are a multiset on a line with total M values, and we add 1 to a contiguous range of values...

Let's think about the sorted array A of M values. Operation: A[i] += 1 for all i in [a+1, b] where a = #{A < L}, b = #{A <= R}. We need this fast. Since A is sorted, and the increment preserves sortedness.

Think of it as: the array A is determined by its difference structure: D[i] = A[i] - A[i-1] >= 0, and A[i] = A[0] + Σ D. Hmm, the operation adds 1 to a suffix-range... Let's define in terms of the "counting function" C(r) = #{i : A[i] <= r}: we showed C[L..R] ← C[L-1..R-1].

Alternatively think of the "gap" representation: A[i] - i is non-decreasing? Since A sorted, A[i+1] - A[i] >= 0, so A[i] - i is non-increasing. Hmm.

Let's define G(i) = A[i] - i (non-increasing, >= 0 for A >= 1... whatever). The operation: A[i] += 1 for i in [a+1, b]. So G[i] += 1 on that range. Hmm.

Alternatively, consider the "inverse" view: for each value v, the number of particles at value v. We shift a range.

I think the fundamental difficulty: N range-shift operations on an array of size M.

But wait! Maybe there's a trick: the shift range [L, R] in the C array — after all operations, the answer only needs C at the end. And each query answer F(p) = min{r : C(r) >= p}. Since we need all F(p) for p=1..5e5 (well, for the queried p's), maybe we can compute the final C via a clever "batch" method.

Hmm, here's an idea: **the operations are "shift right by 1 on range [L,R]"**, which in the P representation means moving values. Let's think about a "time-reversed" or "offline divide and conquer" approach:

Think of each particle's trajectory: it moves right by 1 at various times. Total movement = Σ (F(p) - p) which could be up to N*M = huge. So no.

Hmm, but maybe the total number of "distinct move events" is bounded: at each contest, all particles in [L,R] move — that's a lot of particles.

OK, think about the structure of the answer differently. Let's think about what determines F. 

Insight attempt: consider the "merged groups". Two particles merge (become equal) iff at some point they're at adjacent positions and a contest moves the left one into the right one's position. Once merged, they stay together. Also, importantly, once two particles are merged, F(p) = F(q).

Claim: F(p) = F(p+1) for many p. In the example above: F(1)=F(2)=F(3)=6, F(4)=7, F(5)=8. So particles 1,2,3 merged.

Hmm, in general, the number of distinct final values could still be large (e.g., N contests [x, x] for different x... e.g., contests with L=R: contest [x,x] moves the particle at x to x+1).

Let's think about the case L_i = R_i for all i: then the operation is "the particle at value L moves to L+1". Then C: C[L] ← C[L-1], only at a single index. Then D[L] = 0, D[L+1] += D[L]. This is like a "push" operation.

Hmm, that's a specific case. In general, ranges.

Let me think about the problem from the perspective of "small to large" or "potential function". 

Alternative: Let's consider the reverse process and think about which "inverse image" structure. In reverse: C[L-1..R-1] ← C[L..R]. Hmm.

Wait, maybe think about the problem as a whole differently: The final C function. Let's think about how C evolves and find invariants. 

C(0) = 0 always. C(MAX) = M always. C is non-decreasing. Each operation: C[L..R] ← C[L-1..R-1] means: C_new(L) = C_old(L-1) <= C_old(L) — so C is non-increasing at point L (weakly decreases). And within [L+1,R] values are copied (monotonicity preserved). And C_new(R+1) = C_old(R+1) >= C_old(R) = C_new(R). So the operation only "decreases" C at index L and increases... hmm, let's see: which indices change? For r in [L, R-1]: C_new(r) = C_old(r-1) <= C_old(r). For r = R: C_new(R) = C_old(R-1) <= C_old(R). So all indices in [L, R] weakly decrease. And indices outside are unchanged. So C only decreases pointwise over time! And C is bounded below by 0 and non-decreasing.

Total decrease: Σ_r (C_old(r) - C_new(r)) can be large (up to M*N in principle?). Hmm, but each decrease is bounded by... The total potential Σ_r C(r) decreases. Hmm, but how much per operation? Up to M per operation (if the whole array shifts). So no good bound.

Hmm, but wait: C(r) = # particles with rating <= r. Σ_r C(r) = Σ_particles (MAX - rating) = M*MAX - Σ ratings. Each contest increases the sum of ratings by the number of moved particles. Total increase bounded by N*M. Not helpful.

Let me think about the actual intended solution. Let me reconsider the problem statement: it's from AtCoder. Let me guess: ABC 366? The constraints N ≤ 2e5, Q ≤ 3e5, values ≤ 5e5 suggest something like O((N+Q) log) or O(M + N log).

Hmm wait. Maybe I should think about the problem in terms of "for each query, simulate but with memoization"? Different starting points converge (merge). Hmm, worst case no merging.

Let's think about the group simulation again but with an efficient data structure:

State: sorted list of distinct ratings present, with counts. Operation: add 1 to all particles with rating in [L,R].

Represent as a balanced BST / segment tree over the value axis [0, MAX] where each leaf is a value with a count, and we support: "add 1 to all values in [L,R]" (i.e., shift the counts in that range right by one) and "find all leaves with count > 0" at the end, plus the mapping.

A segment tree where each node stores the count array for its range... shifting a range means merging shifted arrays. With small-to-large merging? Total complexity?

Alternative idea: **Use the "reverse" simulation from the end**: Hmm.

Let's think about the problem in terms of the answer function F directly with a divide and conquer over value ranges:

Define solve(lo, hi, list_of_contests)? Hmm.

Let's think about the following: Let's define the process restricted to the value range [a, b]. Hmm.

New idea: think about the "prefix" structure. Let's define for the C function: since C is non-decreasing from 0 to M over [0, MAX], define the inverse: F(p) = min{r: C(r) >= p}. 

We could compute F incrementally: maintain F array for all p ∈ [1, M], i.e., F(p) = current "rating" of particle p. Initially F(p) = p. Operation (contest [L,R]): for all p with current rating in [L, R], F(p) += 1. Since F is monotone non-decreasing in p, the set of such p is a contiguous range of indices [p1, p2]! So: **F[p1..p2] += 1** where p1 = first index with F >= L, p2 = last index with F <= R.

So we need: a monotone non-decreasing array F over indices 1..M with values in [1, MAX], supporting:
1. Range add on an index range [p1, p2].
2. Finding p1, p2 via the values.

This is exactly the classic "segment tree beats"-ish or "monotone stack + lazy" structure. Hmm.

But actually, since F is monotone, and we do range-add on index ranges... Let's think of the "difference" array: D(p) = F(p) - F(p-1) >= 0. Range add on [p1,p2]: D(p1) += 1, D(p2+1) -= 1. But then D(p2+1) could be... hmm, F(p2+1) = R+1 >= ... it's fine, D stays >= 0? D(p2+1) = F(p2+1)-F(p2) which after the add is (F(p2+1)) - (F(p2)+1) which was F(p2+1)-F(p2)-1 >= 0 - 1. Could be -1 if F(p2+1) = F(p2)... but wait p2 is the LAST index with F <= R, so F(p2+1) > R >= F(p2), so F(p2+1) >= F(p2)+1, so after the add D(p2+1) >= 0 ✓.

So in terms of the D array (which equals P, the count of particles per value! Indeed D(p) = F(p)-F(p-1) = number of particles at value F(p)... hmm, not exactly). Anyway, we need to find p1 and p2 quickly.

Finding p1 = min{p : F(p) >= L} and p2 = max{p : F(p) <= R} requires searching the monotone array F. With a segment tree with lazy add over indices and "min/max" in nodes, we can binary search: since F is monotone, we can find p1 by binary search over the index range using point queries F(p) — but point queries with lazy adds are O(log M) each, and binary search adds another log → O(log²) per contest, times N=2e5 → 2e5 * 19 * 19 ≈ 7e7 — too slow in Python.

Hmm, but in Python we need something much faster, like O(M α) total or vectorized numpy operations.

Let's think about a smarter approach.

Reconsider: The operation is C[L..R] ← C[L-1..R-1]. With numpy, we could do this in O(M) per contest with numpy array operations — that's 2e5 * 5e5 = 1e11 element ops. No.

Hmm. We need something smarter.

Let's think about the structure more. Since C only decreases over time and is monotone... 

Let's think about the "merged groups" idea more concretely with an amortized argument:

Groups: maximal sets of indices with the same F value. Actually, let's define groups over the value axis: for each value v, cnt[v] = number of particles at value v. Operation: move all particles in [L,R] to +1: new cnt[v] = cnt[v] for v ∉ [L,R] ∪ {L+1..R+1}; cnt[L] = 0... precisely: for v in [L+1, R+1]: cnt'[v] = cnt[v-1]; cnt'[L] = 0.

The number of "occupied values" (cnt > 0) can be up to M.

Hmm, hmm. Let's think about the problem from the answer's perspective: we need F(p) for each queried p. 

Idea: **Offline with divide and conquer on the answer?** Hmm.

Alternative idea: Note that all contests with the same [L,R] can be merged? No, they're not idempotent.

Hmm, let's look at the structure of the operations: "C[L..R] ← C[L-1..R-1]". Equivalent: "for r in [L-1, R-1]: C[r] ← C[r+1]" (then C[R] stays as it was? no). Let's be careful: C_new[r] = C_old[r+1] for r ∈ [L-1, R-1], and C_new[r] = C_old[r] for r ∉ [L-1, R-1]. Check: C_new[L] = C_old[L-1] ✓ (r = L ∈ [L-1,R-1] → C_new[L] = C_old[L+1-...]) hmm, C_new[r] = C_old[r+1] for r ∈ [L-1, R-1] gives C_new[L-1] = C_old[L], but we need C_new[L-1] = C_old[L-1]. ✗. So no, the correct statement is: C_new[r] = C_old[r-1] for r ∈ [L,R], else C_old[r].

OK so let me think about implementing this with a different representation: a "linked list of runs". C is a non-decreasing step function; represent it by its breakpoints: a list of (value, first index). Hmm, but the operation shifts a whole segment.

Hmm, think about the operation as: for the range [L, R], the C values are replaced by those from [L-1, R-1]. Since C is non-decreasing, C[L-1] <= C[L] <= ... <= C[R-1] and we're shifting them right. The effect: C_new[L] = C[L-1], and for r in [L+1, R]: C_new[r] = C[r-1].

Consider the run-length encoding of C: C is a sequence of maximal constant runs. The operation copies a shifted window. Hmm, this is like a "string" operation (like a rope with range shift). Could be done with a balanced BST / rope with lazy shifts? The range [L,R] content is replaced by content of [L-1,R-1] (a copy, not a move). Copies can't be done lazily with ropes.

OK, radical idea: maybe there's a neat mathematical characterization of the final F that avoids simulation.

Let's think about F(p) = p + (number of contests hit). Let's think about the trajectory of particle p: it hits contest i iff its rating before contest i ∈ [L_i, R_i].

Hmm, think about "the rating at time i as a function of the starting rating". Hmm.

Let me look at this from a different angle: maybe the intended solution is O((N + M) log) with a clever "stack" processing. Let me think about the C array operation again: C[L..R] ← C[L-1..R-1].

Hmm, what if we think about it as: define the "inverse" function C^{-1}(p) = min{r : C(r) >= p} = F(p). The operation on C corresponds to what on F? Earlier I derived: F[p1..p2] += 1 where p1 = first index with F(p) >= L and p2 = last index with F(p) <= R.

Let's double-check with the sample: contests [1,5],[1,3],[3,6],[2,4],[4,7], M = 5 (particles 1..5).
Initially F = [1,2,3,4,5].
Contest [1,5]: p1 = first p with F(p)>=1 → 1; p2 = last p with F(p) <= 5 → 5. So F[1..5] += 1 → [2,3,4,5,6]. ✓ (matches: F(1)=2 after contest 1, etc.)
Contest [1,3]: p1 = first p with F(p) >= 1 → 1; p2 = last p with F(p) <= 3 → index 2 (F(2)=3). F[1..2] += 1 → [3,4,4,5,6].
Contest [3,6]: p1 = first p with F >= 3 → 1; p2 = last p with F <= 6 → 5. F[1..5] += 1 → [4,5,5,6,7].
Contest [2,4]: p1 = first p with F >= 2 → 1; p2 = last with F <= 4 → 3. F[1..3] += 1 → [5,6,6,6,7].
Contest [4,7]: p1 = first p with F >= 4 → 1; p2 = last with F <= 7 → 5. F[1..5] += 1 → [6,7,7,7,8].

But the true F was [6,6,6,7,8]. ✗! Discrepancy at index 2: 7 vs 6.

Hmm! So my "range add on F" is wrong. Where's the error? Because F must remain monotone non-decreasing, but the range add preserves monotonicity... let's see: after contest 2, F = [3,4,4,5,6]. But the true value after contest 2 for particle 1: start 1: c1 → 2, c2: 2 ∈[1,3] → 3. So F_2(1) = 3 ✓. Particle 2: c1 → 3, c2: 3 ∈ [1,3] → 4. F_2(2) = 4 ✓. Particle 3: c1 → 4, c2: 4 ∉ [1,3] → 4 ✓. Particle 4: c1 → 5, no → 5 ✓. Particle 5: → 6 ✓. So F_2 = [3,4,4,5,6] ✓. 

Continue: contest 3 = [3,6]: p1 = first index with F >= 3 → 1. p2 = last index with F <= 6 → 5. So all indices [1,5] get +1: F_3 = [4,5,5,6,7]. Check: particle 2: rating 4 after c2, c3: 4 ∈ [3,6] → 5 ✓. Particle 3: 4 → 5 ✓. So F_3 = [4,5,5,6,7]. True: particle 3 start 3: c1→4, c2: no, c3: 4∈[3,6]→5 ✓.

Contest 4 = [2,4]: p1 = first index with F(p) >= 2 → 1. p2 = last index with F(p) <= 4 → index 1 (F_3(1) = 4 <= 4; F_3(2) = 5 > 4). So p2 = 1! I made an error before (I said index 3, but that was for the wrong array). So F[1] += 1 → [5,5,5,6,7]. Check: particle 1: after c3 rating 4, c4: 4 ∈ [2,4] → 5 ✓; particle 2: 5 ∉ [2,4] → 5 ✓.

Contest 5 = [4,7]: p1 = 1 (F(1)=5>=4), p2 = 5 (all <= 7). F[1..5] += 1 → [6,6,6,7,8] ✓✓✓. 

So the algorithm is correct: **F[p1..p2] += 1** where p1 = min{p : F(p) >= L}, p2 = max{p : F(p) <= R} (and if no such p exists — i.e., all F(p) > R or all F(p) < L — then nothing happens; note p1 > p2 in that case, meaning empty range).

So now the problem is: maintain a monotone non-decreasing array F[1..M] (M = 5e5), initially F(p) = p, supporting:
- Query: p1 = lower_bound for value L, p2 = upper_bound for value R.
- Range add 1 on [p1, p2].

Total N operations. Then answer queries F(p).

Now, how to do this efficiently? The key: since F is monotone and initially identity, and range adds... Let's think in terms of the inverse: G(v) = min{p : F(p) >= v} (the "lower inverse"). Hmm, that's the same as p1 for L = v. So we need to find, for a value v, the smallest index p with F(p) >= v.

Alternatively think in terms of the counting function C: C(r) = #{p : F(p) <= r}. Then p1 = the smallest p with F(p) >= L. Since F monotone, p1 = C(L-1) + 1. And p2 = C(R) (the largest p with F(p) <= R). Indeed, that matches the C operation derived earlier: p1 - 1 = C(L-1), p2 = C(R). And the operation F[p1..p2] += 1 corresponds exactly to C[L..R] ← C[L-1..R-1]. ✓ consistent.

So we need a data structure. Options:

Option A: Segment tree over indices with lazy add, storing min and max of the segment; since F is monotone, min of a node = F(left end), max = F(right end). To find p1 = min{p: F(p) >= v}: descend the tree comparing... O(log M). Range add: O(log M). So O(N log M) ≈ 2e5 * 20 = 4e6 operations with a Python segment tree — that's likely too slow in pure Python (each node op is heavy), but maybe feasible with an iterative approach? 4e6 node operations in Python ≈ 4-10 seconds. Hmm, risky.

Option B: Since F is monotone and starts as identity, maybe use a sqrt decomposition with numpy: blocks of size ~700; maintain for each block the min value and lazy add; range add +1 on [p1,p2]... Finding p1 via numpy searchsorted on a block-level structure. Hmm.

Option C: Think about the structure more cleverly.

Let's think about the structure of F over time. Hmm, F is monotone with F(p) >= p. Define h(p) = F(p) - p >= 0. Range add on [p1,p2] adds 1 to h on that range.

Hmm, note p1 = C(L-1)+1 and p2 = C(R). Since C(r) <= M...

Let's think about the total number of "operations" that do something. Hmm, all could do something.

Let me think about a numpy-vectorized approach:

Idea: process contests in blocks? Hmm.

Alternative idea: think of the problem as computing the final F via "batch processing" using the following observation: the operation only depends on the current values of F. If we could batch multiple contests...

Hmm, let's think about a cleverer representation. Let's think about the array C: C(r) = # particles with rating <= r. We do operations C[L..R] ← C[L-1..R-1].

Let me think about the final C in terms of an interesting invariant... 

Alternative: Let's think about the reverse process on C: The final C determines F. Hmm.

Hmm, let's think about the problem size again: M = 5e5, N = 2e5. If we use numpy with an O(M) operation per contest, that's 1e11 — no. If we use a segment tree in Python: ~4e6 basic operations but each involves Python overhead (~1µs each in the best case, more like 0.5-2 µs per loop iteration) → maybe 5-20 seconds. Risky but maybe OK if optimized? Actually, a Python segment tree with lazy propagation for this specific operation... Let's think about how to make it fast.

Wait. Let's think about the structure more. Since we always do "range add 1" (not general range add), and the range is determined by value thresholds...

Let's think about the inverse function G(v) = min{p : F(p) >= v} for v in [1, MAX+1]. Note G is non-decreasing, G(1) = 1, G(v) = M+1 for v > max F. Hmm, and p1 = G(L), p2 = C(R) = G(R+1) - 1 (since C(R) = # particles with F <= R = # particles with F < R+1 = G(R+1) - 1). So the operation is: F[p1..p2] += 1 where p1 = G(L), p2 = G(R+1) - 1.

Hmm what's the effect on G? For value v: the particles at value v move to v+1 (if v ∈ [L,R]).

We could think of the "counting array" P(v) = # particles at value v = C(v) - C(v-1) = D(v) as before. Ugh, same thing.

Let me think about a different strategy: **process the contests offline in a way that allows vectorization**.

Observation: F(p) >= p always. Also F(p) <= p + N.

Hmm, think about "how many contests does particle p participate in": k(p) = F(p) - p.

Let's think about the problem as follows: process contests in order. Particle p participates in contest i iff L_i <= F_{i-1}(p) <= R_i.

Alternative approach — **binary lifting / doubling over the value axis**: We want to compute the composition of N maps. Hmm.

Hmm, let's think about the "monotone array with range increment" problem more cleverly. Since increments are +1 on ranges, and ranges are defined by value thresholds on the same array...

Think of it as a "chip-firing on a path" or "Abelian sandpile"? Hmm. Actually! Here's a thought: this looks like the "Bulgarian solver"? No.

Let me think about the total displacement: Σ_p (F(p) - p) = Σ_i (number of particles moved at contest i) <= N*M. But also the total displacement relates to Σ_p (MAX - F(p)) decreasing... Hmm.

Let me think about whether the number of "useful" operations is small. Consider a contest [L, R]. The operation F[p1..p2] += 1 with p1 = G(L), p2 = G(R+1)-1. If p1 = 1 and p2 = M (all particles move), then it's a global increment — we can handle lazily. Hmm.

OK let's think about the implementation with a **sqrt decomposition with numpy**, which could be fast:

Maintain the array F as a numpy int32 array of size M, plus a block-level structure. Block size B ~ 1000, number of blocks ~500. Operations:
- Find p1 = min index with F(p) >= L: since F is monotone, we can do: check block-level minima... Actually with F monotone globally, we can use numpy: np.searchsorted requires sortedness — F IS sorted (monotone non-decreasing)! So p1 = np.searchsorted(F, L, side='left') and p2 = np.searchsorted(F, R+1, side='left') - 1. And searchsorted on a 5e5 numpy array takes O(log M) with C speed — very fast, maybe ~1-2 µs.
- Then range add: F[p1:p2+1] += 1 — this is O(range length) in numpy, which could be up to 5e5 per contest → 1e11 total. Too slow in the worst case.

But wait: can we be smarter? The range add on a contiguous range of a sorted array... Since F is sorted, adding 1 to a contiguous range keeps it sorted. Hmm, we need a lazy structure.

Idea: represent F as a "run-length encoded" array of blocks with lazy increments? Let's think: maintain the array as blocks of size B; each block has a lazy add and the base values. Range add touches partial blocks at the ends (O(B) work each) and full blocks (O(1) with lazy). So per contest: O(B) for the boundaries + O(#blocks) to update lazies... Actually with a lazy per block, updating all full blocks in the range is O(#blocks in range) which is O(M/B) worst case. With M=5e5, N=2e5: if B = 1000, #blocks = 500, per contest O(B + M/B) = 1000 + 500 = 1500 Python-level ops... times 2e5 = 3e8. Too slow in pure Python. But with numpy on block boundaries it might be OK? Hmm, still complex.

But wait: for searchsorted we need the actual array F to be materialized... With block lazies, we can maintain a "block representative" array (e.g., block min values) and do a hierarchical search: find the block containing p1 via searchsorted on block-min array (numpy, fast), then within the block.

Hmm, this is getting complicated. Let's think again about whether there's a fundamentally simpler algorithm.

Let me reconsider. Let's think about the C array operations: C[L..R] ← C[L-1..R-1].

Alternative view: think of the "particle positions" as a monotone sequence; the operation is a range shift. What if we think in reverse: process the contests from last to first, and think about "un-shifting"? Hmm.

New idea: **Think about the problem as a union-find / interval merge where we only care about distinct final values.** Note that F is monotone. The distinct values of F partition [1,M] into consecutive intervals. Let's think about the number of distinct values. Initially M distinct values (F = identity). Each contest... hmm, the operation F[p1..p2] += 1 can create new equalities (at the boundary p1-1/p1 and p2/p2+1) but not destroy them... hmm, actually it can't destroy equalities within the range (all shifted equally). So the number of distinct values only decreases? Let's see: the partition into level sets: within [p1, p2], the level sets are shifted, so equalities inside preserved; at the boundaries: if F(p1-1) == F(p1) before, after F(p1) increases so they differ → new distinct value created. Hmm, so the number of distinct values can increase by up to 2? But those merges: since F is monotone and we shift a range up by 1, if F(p2) + 1 == F(p2+1) they merge (count decreases by 1). Hmm. So counts change both ways. But actually, wait: can F(p1-1) = F(p1) with F(p1) >= L? p1 = min index with F >= L, so F(p1) >= L and F(p1 - 1) < L (if p1 > 1). So F(p1-1) < L <= F(p1). They could be equal only if... F(p1-1) < L <= F(p1) so F(p1-1) < F(p1) strictly. So no merge issue at p1: they were different and stay different. At p2: F(p2) <= R, F(p2+1) > R, so F(p2+1) >= R+1 >= F(p2)+1... if F(p2+1) = R+1 and F(p2) = R then after the op they're equal → merge. So the number of distinct values never increases! Great: it's monotonically non-increasing. Total decreases <= M.

Hmm, but that doesn't bound the work per contest.

Hmm OK. But maybe this gives an algorithmic idea: maintain the level-set structure. Each contest: increment a contiguous range of values... 

Hmm, here's a cleaner way to think about it. Let's think of the multiset of particle values as a sorted array A (size M). The operation: A[i] += 1 for i in [a+1, b]. Since the array is sorted, think of the "gaps": the array is determined by the counts per value. Let's define the value→count map. The operation: shift the counts in value range [L, R] to [L+1, R+1].

Since the number of occupied values is non-increasing over time (from the F-distinct-values argument? Hmm, is that the same as # occupied values? The occupied values are the distinct values of F. Yes! # distinct values of F = # occupied values in P. And we showed it never increases. Good.)

So: the number of occupied values starts at M (5e5) and only decreases. But each contest may touch a huge number of occupied values.

Hmm.

OK here's another thought: what if we process the contests in a smart order? Like, sort contests? No, order matters.

Let's think about the "merge" structure and simulate only the merges + count the increments... 

Alternative: think about the problem as: each particle p has a "trajectory". Two particles that are "adjacent in the level-set" — hmm.

Let me think about the following approach: **Process contests in order, but maintain the array F using a "linked list of constant-value groups" plus a Fenwick tree or a "value→group" map**, where the increment operation is applied lazily via... 

Hmm, what if we think about the total number of distinct values V_t at time t: V_0 = M, decreasing. Each contest: we need to increment all values in [L, R]. If the number of occupied values in [L,R] is k, we do k work. Total work = Σ_contests k_i. Adversarially: M=5e5 particles at values 1..5e5 (identity), and 2e5 contests each [1, 5e5] → each contest would move all 5e5 particles. But note: after the first such contest, values are 2..5e5+1 — still 5e5 distinct. So k = 5e5 each time → 1e11. But here's the thing: if all values shift uniformly (the range covers everything), we can handle it with a global lazy offset! Similarly, if the range covers a "block" of values... 

Hmm, general idea: **sqrt decomposition on the value axis with lazy offsets**: split the value axis [1, MAX] into blocks of size B. Each block has a lazy offset. A contest [L, R]:
- If the range [L,R] covers whole blocks: apply lazy offset +1 to those blocks: O(MAX/B) per contest... 5e5/1000 = 500 blocks → 2e5*500 = 1e8 Python ops. Too slow.

Hmm. But with numpy on the block-offset array: 5e5/B = 500 elements, vectorized → ~1-2 µs per contest. That's fine! But then partial blocks at the ends need element-wise work: O(B) with numpy → also fine (~few µs).

But the tricky part: the counts per value must be tracked to know p1, p2 and to correctly shift the partial blocks. Hmm, let's think.

Let me reconsider the representation. We have P[v] = # particles at value v (v ∈ [1, MAX]). Operation: P[L..R] ← shifted: P'[v] = P[v-1] for v ∈ [L+1, R+1], P'[L] = 0.

With block decomposition on the value axis: each block has an array of counts and a lazy shift. Hmm, the shift within a block by 1 is a "roll" operation: shift the block's array by one to the right and zero out the first element. With a lazy "roll" we can't just track an offset (a roll is not a translation of the array... well, actually it IS a translation within the block: P[v] for v in block moves to v+1; if the block is [b, b+B-1], then values b..b+B-2 move to b+1..b+B-1, and the value b+... the element at b moves to b+1, ..., the element at b+B-1 moves to b+B which is outside the block. So it's not a pure intra-block lazy operation; it needs a boundary element to move out and a zero inserted at the start.

So: a "block roll" = shift within block + carry out + carry in (0). If we track the lazy per block, we can compose: block with lazy shift s means P_actual[v] = P_base[v - s] + ... no, because elements that roll off the end. Hmm, but we can extend the block by one "ghost" element on the right to absorb the carry. So each block stores B+1 elements? Then a lazy shift keeps everything within [b, b+B] and when the shift is applied, the element at position b+B... hmm, when we roll, the element at b+B-1 moves to b+B, which is fine if we store B+1 slots (positions b..b+B). Then subsequent rolls move it to b+B+1 — out of range. So we need to flush carries occasionally.

This is getting complicated but might be manageable... Actually, let's think about it as: we want an efficient way to do "shift range [L,R] right by 1" on array P of size MAX with M total particles.

Alternative: think about C again: C[L..R] ← C[L-1..R-1]. C is a non-decreasing integer array from 0 to M. Hmm. What about representing C by its "run structure"? A run is a maximal interval of constant value. The operation copies a shifted window of C. 

Hmm, think about the number of runs: C starts with runs of length 1 each (C(r) = r for r <= M). The operation... hmm, does it reduce the number of runs? The copy of a shifted window: within [L,R] the runs are shifted. Hmm.

Let me think about the answer from a different angle: maybe there's an O(M + N) or O((M+N) log) algorithm based on the following idea:

**Idea: process contests in reverse, computing the "inverse map"**. Define the final function F. Let's compute the reverse: given the final F_N = F, we can "undo" contests. Undoing contest i: we know F_i (the function after contests 1..i) — hmm, we want F_0 = identity to verify, but we want F_N.

Alternatively, think about the "inverse image" approach: define the reverse-composition: Let R_i = the function "rating before contest i+1" as a function of "rating after contest i"? Since T_i is not injective, its inverse is a set. Hmm.

But here's a nice idea: we can compute the final F by processing contests in reverse if we track the "preimage counting function". Hmm.

Let's think about "T_i^{-1}" in terms of counting: we want, for each final value y, the distribution of starting values. Not a function.

OK, let's consider yet another angle: the problem might have a neat solution exploiting the fact that the answer F(p) for p=1..M is monotone and we can compute it with a **stack-based amortized algorithm**.

Let's think about what the operation does to the "level set" structure. Let me consider the sorted array A = F(1..M). Operation: find indices [a+1, b] where values in [L, R], increment.

Reformulate in terms of the "sorted list": the values are A[1] <= ... <= A[M]. Increment the entries with value in [L,R].

This is like a "binary indexed" problem: it's exactly the operation used in the classic problem "given N numbers, support queries: increment all numbers in [L,R]; find the final array". Hmm, I recall problems like this. 

Actually! Here's a classic trick: think of each value v as having a count cnt[v], and the operation moves the mass from [L,R] to [L+1,R+1]. This is like a "prefix sum with a moving window"... 

Hmm, here's a thought: use the "Fenwick tree over the count function C" and note that we need the whole array C at the end. What if we think of C's update as adding to a difference structure? Let's define C(r) and think of the operation in terms of "the operation modifies C at positions [L, R] by subtracting D(r) = C(r)-C(r-1)". Hmm: C_new(r) = C_old(r-1) = C_old(r) - D_old(r) for r ∈ [L,R]. So: for r ∈ [L,R]: C(r) -= D(r) where D(r) = C(r) - C(r-1). That's a "subtract the local difference" operation. In terms of D: D_new(r) = D_old(r-1) for r ∈ [L+1, R], D_new(L) = 0, D_new(R+1) = D_old(R+1) + D_old(R), D_new(R) = D_old(R-1)... 

Let's recompute D_new for r ∈ [L+1, R]: D_new(r) = C_new(r) - C_new(r-1) = C(r-1) - C(r-2) = D_old(r-1) (for r-1 >= L, i.e., r >= L+1 ✓; for r = L+1: D_old(L) ✓).
D_new(R+1) = C_new(R+1) - C_new(R) = C(R+1) - C(R-1) = D(R+1) + D(R).
So D is shifted right by 1 within [L+1, R+1] with D_new(L+1) = D_old(L), ..., D_new(R+1) = D_old(R+1) + D_old(R). And D_new(L) = 0.

Hmm, so it's: D[L..R] ← [0, D[L], D[L+1], ..., D[R-1]] and D[R+1] += D_old(R)... wait: D_new(R+1) = D_old(R+1) + D_old(R) and D_new(R) = D_old(R-1). So combined: D_new[r] = D_old[r-1] for r ∈ [L+1, R+1] with D_new(L)=0 — yes, so it's a shift of the range [L..R] to [L+1..R+1] and then D[R+1] gets its own old value back plus the shifted one. Anyway, it's the shift of the window [L..R] by one position, i.e., "roll".

So the operation on D: roll the window [L, R] right by one, with a zero inserted at the left end.

Now here's a classic technique for "rolling" operations: use a **balanced BST / treap with lazy roll**? Or use a **"deque-based" trick**? Hmm.

Alternatively: think of D as a sequence, and the operation "take the subsequence D[L..R], shift it right by 1 (dropping D[R]... no wait, it moves D[R] to R+1 and D[L] is dropped/zeroed)". Hmm, more precisely: new D[L..R+1] = [0, old D[L..R]]. So the window extends by one and the last element is duplicated at R+1? Let's recompute: new D[R+1] = old D[R+1] + old D[R]. And new D[r] = old D[r-1] for r ∈ [L+1, R]. So the elements old D[L..R] move to positions [L+1, R+1]... but old D[R] moves to R+1 AND old D[R+1] stays at R+1. So it's: old D[L..R] shift to [L+1, R+1], and then D[R+1] = old D[R+1] + old D[R]. Hmm, so it's not a pure shift; the element at R stays (in addition to being moved)? That contradicts... let me recheck.

Actually, D_new(R+1) = C_new(R+1) - C_new(R) = C(R+1) - C(R-1) [using C_new(R+1) = C(R+1) and C_new(R) = C(R-1)]. And C(R+1) - C(R-1) = D(R+1) + D(R). Yes. And old D[R] was "moved" to R+1 but the original D[R] value... in the C view: C_new(R) = C(R-1) (from the formula for r=R ∈ [L,R]) and C_new(R+1) = C(R+1) (unchanged). So the "mass" D(R) = C(R)-C(R-1) is now: C_new(R+1) - C_new(R) = C(R+1) - C(R-1) = D(R+1) + D(R). So yes, both. Right, because C_new(R) decreased by D(R) while C_new(R+1) stayed. So D is conserved in a "flow" sense.

OK let's just go with the C or F formulation and think about efficient implementation.

Let me reconsider: maybe a segment tree in Python with a clever "iterative + lazy" implementation could handle 2e5 operations of O(log M) each with small constants... Actually, let's think about what operations we need:

1. Find p1 = C(L-1) + 1: this is a "prefix count" query on D = value query on C. 
2. Find p2 = C(R).
3. Range update: C[L..R] ← C[L-1..R-1].

With a segment tree over the value axis storing C values with lazy... The update copies a shifted range — hard for a segment tree.

Alternatively segment tree over the INDEX axis (particles) with F values:
1. p1 = min index with F >= L: descend using node mins.
2. p2 = max index with F <= R: descend using node maxes.
3. Range add 1.
Segment tree with lazy add, storing min and max: since F is monotone, min of node = F at leftmost index, max = F at rightmost index. Standard lazy propagation with min/max. For finding p1: we want the first index where F >= L. Since F is monotone, we can descend: at each node, if node.min >= L, go left; else go right. That's O(log M) with the standard descent. Similarly p2: last index with F <= R: if node.max <= R go right else go left.

Then range add on [p1, p2]. Each operation: ~2 descents (each ~log M = 19 levels) + range add (~2*19 nodes). In Python, that's maybe 100-200 operations per contest → 2e5 * 150 = 3e7 Python operations → ~30 seconds. Too slow.

Hmm. We need something better for Python. Let's think about numpy-based approaches.

**Numpy approach idea**: Since the operation is "range add +1 on the sorted array F", and we need searchsorted each time... The range add is the problem.

Let's think about the total "work" differently: is there a way to batch?

Observation: Consider the value axis. Let's think about how the counts P[v] evolve. Total particles M. Hmm.

**Alternative idea: process in reverse using "the last contest" structure?** Hmm.

**Think about the problem as computing F via "union of intervals" with a clever greedy.**

Let me try to think about what F looks like. F is monotone. Let's think about the "gaps" between consecutive F values: G(p) = F(p+1) - F(p) >= 0. The operation F[p1..p2] += 1 changes: G(p1-1) += 1, G(p2) -= 1. So G changes at only two positions! Interesting. So the "gap array" G over p ∈ [1, M-1] (G(p) = F(p+1)-F(p) >= 0) has point updates: G(p1-1) += 1 and G(p2) -= 1.

Hmm, that's nice but we still need p1 and p2, which requires the searchsorted.

Since F(p) = F(1) + Σ_{q<p} G(q), and we need the first p with F(p) >= L — a prefix-sum search. With a Fenwick tree over G, we can binary search in O(log² ) or do a Fenwick descent in O(log M) — but that's per-contest O(log M) with Python overhead ~ 19*2 steps... Fenwick descent for "find first p with prefix sum >= target" is about 19 iterations with a few operations each. So per contest: Fenwick descent (~19 iterations * ~5 ops) + 2 point updates (~19*2 iterations). So maybe 150 Python ops per contest → 3e7 total. Still slow-ish (maybe 20-30 s in Python). Hmm.

We need to think about the constant factor. Let's think about whether there's an approach with a much smaller constant, e.g., O(1) amortized per contest with numpy.

Hmm, let's think about the structure of the gap array. Initially F(p) = p, so G(p) = 0 for all p. F(1) = 1. Each contest: G(p1-1) += 1, G(p2) -= 1. So the gaps are like a "difference" of some measure. And G(p2) -= 1 requires G(p2) >= 1 (we showed F(p2+1) >= R+1 > R >= F(p2), so G(p2) >= 1 ✓).

Hmm OK. So we need: prefix-sum-based search + point updates. Both Fenwick-ish.

Alternatively, think about C: C(r) = # particles with value <= r. And the operation C[L..R] ← C[L-1..R-1]. In terms of the "F" view: C(r) = max{p : F(p) <= r} (or 0 if none... careful with ties). Hmm.

Let's think about the numpy sqrt-decomposition on the index axis for F:
- Divide indices 1..M into blocks of size B.
- Maintain F as a numpy array (materialized, no lazies? then range add is O(range) — bad).

Hmm.

**Let me think about a completely different algorithmic idea: process contests offline with divide and conquer over the value axis.**

We want to compute F = T_N ∘ ... ∘ T_1 applied to each x. 

CDQ idea: split the value range into low half [1, mid] and high half [mid+1, MAX]. Particles in the low half can move to the high half, and vice versa? No! Particles only move right (increasing). So particles never move from high to low. So the process decouples?? No: a particle starting in the low half may move into the high half and then interact with particles from the high half (they can merge/collide but as we computed, the F function is just computed via the range operations; interaction is via the "order" only... hmm, but actually in the F formulation, the operations don't interact in a complicated way).

Hmm, but here's the thing: since particles only move right, the process is "triangular": the particle dynamics from the low half can affect only the low half and the high half; the high half dynamics affects only the high half. So: F_low = (composition restricted to contests affecting the low range, including those that "let particles escape") hmm. But a particle that escapes to the high half might then be affected by high-half contests, and might come back? No, it can't come back (only moves right). But its final position depends on the high-half contests.

So the recursion: F restricted to low range: for contests with R <= mid: standard. For contests with L > mid: no effect on low particles. For contests spanning: they affect low particles (those in [L, mid]) and move them to the high half — they escape.

So: solve low half with all contests having R <= mid plus "escape" handling for spanning contests; then solve high half with contests having L > mid plus the escaped particles (with their values at the time of escape)... The escaping is order-dependent, so it's complex. This is like a "merge sort" recursion. Complexity might be O((N + M) log) but with heavy constants and complex implementation. Hmm.

Let me think about whether there's an even simpler characterization of this specific problem. Let me look at the samples for insight.

Sample 2: 10 contests:
[1,1999] x2 (contests 1,2), [1200,2399], [1,1999] x3 (contests 4,5,6), [2000,500000], [1,1999] x2 (8,9), [1600,2799].
Queries: 1→8, 1995→2002, 2000→2003, 2399→2402, 500000→500001, 2799→2800, 1000→1007.

Let's compute F(1): 
c1 [1,1999]: 1→2
c2: 2→3
c3 [1200,2399]: 3 no
c4: 3→4
c5: 4→5
c6: 5→6
c7 [2000,500000]: 6 no
c8: 6→7
c9: 7→8
c10 [1600,2799]: 8 no. F(1) = 8 ✓.

F(1995): c1: 1995→1996; c2: 1996→1997; c3 [1200,2399]: 1997 → 1998; c4: 1998→1999; c5: 1999→2000; c6: 2000 ∉ [1,1999]; c7 [2000,500000]: 2000 → 2001; c8 [1,1999]: 2001 no; c9: no; c10 [1600,2799]: 2001 → 2002. F=2002 ✓.

OK the problem is as expected.

Let's think about the complexity we need: N=2e5 contests, M=5e5. In Python, we can afford maybe 2e5 * 50 = 1e7 operations, or numpy vectorized ops over 5e5-sized arrays a few hundred times.

Idea: **Batch processing with numpy using the "sorted array + range add" but with a twist**: Note that a range add of +1 on a sorted array [p1, p2]... 

Hmm, what if we reverse the roles: think of the array C (non-decreasing, values 0..M) and the operation C[L..R] ← C[L-1..R-1]. If we think of C as a sorted-ish... C is non-decreasing with values in [0, M]. Its "inverse" F. Hmm.

**Another idea: think about the process in terms of "which contests does each particle participate in", computed via a different decomposition.**

Let's think about the following: Let's define the answer for a particle at value x. It participates in contest i if x_i ∈ [L_i, R_i]. Hmm.

**Alternative idea: binary search on the answer for each query with parallel simulation?** Hmm.

Let's revisit the possibility that the intended solution is O(N log N + Q) or O((M + N) log). Let me think about the segment tree approach over the value axis with a different update formulation.

Hmm wait. Let's reconsider the C update: C[L..R] ← C[L-1..R-1]. Let's think about what this does to the "run structure" of C. C is a staircase. Let's think of C as a set of "particles" (the particle positions). Actually here's a cleaner idea: think of the complement: the number of particles at value >= r, or the "surviving" structure.

Hmm, let me think about the problem from the perspective of "each particle's final value". Since particles only move right and merge, and the final F is monotone...

**Let me think about the amortized complexity of the "block lazy" approach:**

Actually, here's a cleaner idea for the F array with sqrt decomposition and lazy block offsets, using the gap structure:

Represent F implicitly: F(p) = base[p] + lazy[block(p)]. Where base is a numpy array. Range add +1 on [p1, p2]:
- If p1 and p2 are in the same block: base[p1:p2+1] += 1 (numpy slice op, O(B) worst case ~ 1000 elements, fast in numpy).
- Else: partial at both ends via numpy slice ops, and full blocks in between: lazy[block] += 1 for those blocks → we can maintain a lazy array (numpy) and do lazy[blockstart:blockend] += 1 (vectorized!). 

That's O(1) numpy calls per contest, each on arrays of size ~B (for partial) or ~M/B (for lazy). With B = 700: partial ops ~700 elements each, lazy ops ~700 elements. So per contest ~3 numpy calls of ~700 elements → maybe 5-10 µs per contest → 2e5 contests → 1-2 seconds. 

And finding p1, p2: we need searchsorted on the logical array F. With block lazies, F is not materialized. Options: maintain a "block min" array (blockmin[b] = base value at the left end of block b + lazy[b])? But since F is monotone, F's block minima are increasing... Let's think: we want p1 = first index with F(p) >= L. Using block minima: find the last block whose min < L (block minima array is non-decreasing since F monotone) → searchsorted on blockmin array (numpy, size M/B ~ 700, O(log) with C speed) → then scan within that block (numpy: compare block values with L, use argmax on boolean → index). Then p1 = that index.

Hmm, but the block values need materialization: base[b*B:(b+1)*B] + lazy[b]. That's a numpy op of size B.

So per contest: ~2 searchsorted + a few numpy ops. Should be OK: maybe 20-30 µs per contest → 2e5 * 25µs = 5 s. Hmm, borderline. Let's think about optimizing.

Actually, maybe we can avoid the searchsorted overhead. Alternatively, think about a smarter algorithm.

Hold on. Let me reconsider the problem. Maybe there's an O(M + N) or O((M+N) log) approach with a neat observation.

Let me think about the structure of F over time again: F(p) = p + h(p) where h(p) = number of contests hit. The operation F[p1..p2] += 1 means h[p1..p2] += 1.

Since h >= 0 and F monotone... 

Hmm, here's an important observation: **the ranges [p1, p2] might have nice nesting/structure over time.** For instance, p1 = min index with F(p) >= L: as time goes on, F increases, so for a fixed L, p1 increases over time. Hmm.

Alternatively, let's think about the C array: C(r) = # particles with F <= r. C starts as C(r) = min(r, M). Over time C decreases pointwise. Hmm.

Let me think about the total number of contests that "do something". Hmm, all of them potentially.

Let me think about the problem in terms of a different simulation: **simulate the merges**. Since the number of distinct values of F only decreases (from M down), maybe the total "merge" work is O(M) but the increments... 

Hmm, here's an important realization: Let's think about the groups (maximal runs of equal F value). Let's say at time t there are V_t groups. The operation increments a contiguous range of values [L, R] — in terms of groups, this increments all groups whose value is in [L,R]. Now, if two adjacent groups have the same value... they'd be one group. So groups have distinct values, sorted increasingly. The operation: increment all groups with value in [L,R]. After this, some groups may collide with their neighbors (the group just below the range and the group just above). So merges happen only at the boundaries!

So the operation is: "increment all groups with value in [L, R]". If we could do this lazily... Note that groups' values are increasing. Incrementing a contiguous range of groups by 1 preserves the order and the distinctness? Values in [L,R] incremented → [L+1, R+1], still distinct and ordered ✓. Only collisions at boundaries: group with value v < L (max such) and the group that had value L (now L+1): if v = L+... wait v < L so v <= L-1 < L+1: no collision. Similarly at the top: group with value R+1 (unchanged) and the group that had R (now R+1): collision if that group exists → merge. And group with value below L: its value v <= L-1, and the group above (which had L, now L+1) — no collision. Hmm, so only ONE possible merge per contest: at the top boundary. Wait, but also we should double check: is it possible that after the increment, group i (value in [L,R]) equals group i+1 (value in [L,R])? No, since both incremented by 1, difference preserved. Group i-1 (value < L, unchanged) vs group i (value >= L, now >= L+1): difference was >= 1, now >= 2. Group j (value R, now R+1) vs group j+1 (value > R, i.e., >= R+1, unchanged): difference was >= 1, now >= 0 → could be 0 → merge.

So each contest causes at most one merge! Total merges <= M-1. 

But the cost per contest is "increment all groups in [L,R]" — which is O(#groups in range). That's the problem. Unless we can do it lazily with a structure.

Idea: maintain the groups in a balanced BST keyed by value, with lazy "add" on ranges... Since the values are increasing along the list and we increment a contiguous range of the list (by value range = contiguous in list order), we could use a "rope"/balanced BST with lazy add on a subtree. Hmm, complex.

Alternatively: think about the potential differently. Hmm, what if the number of groups doesn't matter and instead we think about the total number of "value ranges" that contain many groups...

Let's think about the worst case for the "increment all groups in [L,R]" approach: M groups (values 1..M) and N contests [1, M]: each contest increments all M groups → O(N*M). But with a lazy "global offset" it's O(1). Hmm, in general the range [L,R] might cover a large part.

OK, let me think about the sqrt-decomposition on the group list. Hmm.

Alternatively, let's revisit: maybe we can bound the total work by thinking of it as "the number of (contest, group) pairs where the group's value is in [L,R]". Hmm. Is there a bound like O((M + N) sqrt) or O(M log)? Consider: M particles at distinct values 1..M, contests all equal to [1, M/2]. First contest: increments M/2 groups (values 1..M/2 → 2..M/2+1). After that, values: 2..M/2+1 and M/2+1..M — wait, the group with value M/2 moves to M/2+1 which collides with the existing group at M/2+1 → merge. So after contest 1: groups at values 2,3,...,M/2+1 (merged) and M/2+2,...,M. Number of groups ~ M/2+1. Second contest [1,M/2]: increments groups with values in [1, M/2] → values 2..M/2 → all of them (M/2-1 groups). Then collisions at the top: group M/2 → M/2+1 collides with existing M/2+1 → merge. So each contest does ~M/2 work → total N*M/2 = 1e10. Bad.

So we need lazy propagation.

Hmm OK. Let me think about the sqrt-decomposition more concretely, on the VALUE axis, maintaining the count array P (particles per value), with block structure. Actually, let's think in terms of C or F.

Let's go back to the F formulation with sqrt decomposition on the index axis and lazy block offsets:

State: numpy array `base` of length M+1 (1-indexed conceptually), `lazy` array of length numBlocks+1. F(p) = base[p] + lazy[block(p)].

Invariant: F monotone non-decreasing.

Operations:
1. p1 = min{p : F(p) >= L}, p2 = max{p : F(p) <= R} (or p2 = 0 if none, and handle empty).
2. F[p1..p2] += 1.

For (1) and (2), we need efficient search. Approach: maintain a "block representative" array `bmin[b]` = F(block b's first element) = base[b*B] + lazy[b]. Since F is monotone, bmin is non-decreasing. Then:
- To find p1: find the last block with bmin < L via searchsorted on bmin (side='right' - 1) → block index k. Then within block k (and possibly earlier blocks? No: all blocks before k have bmin < L... wait, we need the first p with F(p) >= L. Blocks before k have all values < L? Block j < k has bmin[j] < L, but F within block j could be >= L for later elements! Since bmin[j] = F(first element of block j) and F is monotone, the values in block j range from bmin[j] up to F(end of block j). So blocks before k may contain values >= L. Hmm. So the search must consider within-block variation.

Since F is monotone, the first index with F >= L is in the first block whose max >= L. Block max = F(block's last element). So we'd need a "block max" array too: bmax[b] = F(last element of block b) = base[(b+1)*B - 1] + lazy[b], also non-decreasing. Then: find the first block with bmax >= L (searchsorted on bmax), then within that block, find the first index with base + lazy >= L → np.argmax(base_slice + lazy_k >= L) or use searchsorted on the slice? The slice base[k*B:(k+1)*B] + lazy_k is sorted (monotone), so we can use np.searchsorted on it — but we'd need to materialize the sum first (O(B) numpy op).

That's O(B) per contest for materializing + searchsorted. With B = 500-1000 and numpy, that's maybe 3-5 µs per op. Times 2e5 contests, times ~2 searches → maybe 2-4 s. Hmm. Risky but perhaps acceptable? AtCoder Python time limit is usually 2s... but this is just "generate a correct program" for tests, maybe with a generous limit. Hmm, I should aim for something reasonably fast.

Let me think about reducing the per-contest numpy overhead.

Alternative idea: **Use the C array formulation with a different decomposition.**

Hmm, let's think about the problem again. Maybe there's an approach with O((M+N) log) that's numpy-friendly, e.g., processing all contests in "phases".

**Batch idea**: Process contests in chunks of size K. Within a chunk, the F values change by at most K. So for the chunk, the "value axis" can be partitioned into slabs of width K: particles whose values are in a slab... Hmm, but a contest [L,R] can span many slabs.

Hmm, let's think about the structure: within a chunk of K contests, each particle's value increases by at most K. So consider the value axis partitioned into intervals of length K: [jK, (j+1)K). A particle starting in interval j stays within [jK, (j+1)K + K]. Hmm.

Actually, here's a classical technique for this: **"divide and conquer on the value axis with a sweep"**. Since particles only move right by 1 per contest, consider the "flow" between value ranges.

Let me think about this: define the process where we compute F for all p. Alternative approach: simulate the particle system using a "counting" method with the following structure: process contests one at a time, but batch the numpy operations over "value blocks".

Hmm, let me think about the following concrete approach:

**Approach: maintain the count array P over values with numpy, using the "shift" operation implemented as a slice copy.** Cost O(R-L+1) per contest. Worst case 5e5 * 2e5 = 1e11. No.

**Approach: amortized over the total movement?** Total movement = Σ contests (# particles moved). Could be huge (e.g., 2e5 contests each moving 5e5 particles = 1e11). But wait — in such a case, would the particles merge? Let's see: contests [1, 500000] repeated: all particles move; after the first contest, values are 2..500001; second contest [1,5e5] moves all particles with values in [1,5e5] = all except the one at 500001 → so 5e5 particles move again. Total movement huge. But the answer: F(p) = p + N (roughly). So we need laziness.

OK so laziness/blocking is essential. Let's think about the best blocking strategy.

**Insight**: The operation "F[p1..p2] += 1" on a sorted array. Let's think about the "gap array" G(p) = F(p+1) - F(p) with point updates G(p1-1) += 1, G(p2) -= 1. And F(p) = F(1) + prefix_sum(G). We need prefix-sum searches.

Alternative: think in terms of the C array with the operation C[L..R] ← C[L-1..R-1] — that's a "range copy" which is bad. In terms of G/D arrays it's point updates but then searching requires prefix sums.

Hmm, here's another thought: **What if we use the "merge" structure with a union-find and process contests with a "sorted by value" trick?**

Let's think about the total number of merges: at most M. And each contest causes at most one merge (we showed). Hmm, wait, that's an important observation: **each contest causes at most ONE merge**! Because increments preserve differences within the range.

Hmm, but that doesn't directly bound the work.

Let's think about the structure of the group list: groups g_1 < g_2 < ... < g_V (by value, and also by position). Each contest: increment a contiguous range of groups. Since the values are strictly increasing along the list, and we increment a contiguous range...

New idea: **Represent the group list as a "difference" sequence**: Let the group values be v_1 < v_2 < ... < v_V. Define the "gaps" d_i = v_{i+1} - v_i >= 1. Then the operation: increment v_i for i in [a, b] (contiguous range). In terms of gaps: d_{a-1} += 1, d_b -= 1. So again point updates on the gap array!

And the operation "increment all groups with value in [L,R]" = "find a = first group with value >= L, b = last group with value <= R". With the values being a strictly increasing sequence, we need: prefix sums of gaps to locate. Same structure as before.

Hmm, but here's a thought: the gaps d_i are positive integers summing to (v_V - v_1) <= M + N. And point updates: d_{a-1} += 1, d_b -= 1. Merges: when d_b becomes 0, merge groups b and b+1.

We need a data structure supporting:
- Find index a = min{i : v_i >= L} where v_i = v_1 + Σ_{j<i} d_j.
- Find index b = max{i : v_i <= R}.
- Point update d_{a-1} += 1, d_b -= 1 (with merge if d_b = 0).

This is a Fenwick tree with binary search: O(log M) per operation with ~2*log steps for the descent. In Python, a Fenwick descent is ~19 iterations of simple arithmetic. Two descents + 2 point updates (each 19 iterations) → ~4*19 = 76 iterations of Python-level loop per contest → 2e5 * 76 = 1.5e7 loop iterations ≈ 10-15 s in Python. Too slow.

Hmm. But maybe we can vectorize? Not easily.

Let's think about a smarter algorithm with better constants, ideally O(M + N) total or O(N sqrt) with numpy.

Hmm, let's think about the problem again... Maybe there's a neat O(M + N) solution.

Let me think about the C array: C(r) for r ∈ [0, MAX], non-decreasing, C(0) = 0, C(MAX) = M. Operation: C[L..R] ← C[L-1..R-1].

Since C only decreases pointwise... Let's think about how C(r) can decrease: C(r) decreases when particles move out of <= r. Hmm.

Let me think about the final C: C_final(r) = #{p : F(p) <= r}.

Alternative idea: think about "for each particle, the sequence of contests it participates in" — hmm.

Let's think about the problem from the "offline queries" angle: maybe we only need F at Q points (3e5). Hmm, that's more than M=5e5? No, 3e5 < 5e5.

Hmm, what about a completely different idea: **compute F by "binary lifting" on the composition of maps?** The map T_i is simple. Composition of N such maps... Consider representing the composed map as a monotone step function with a "difference array" and see if the composition can be done in batches.

Alternatively: **exploit that many contests have the same [L,R]?** Not guaranteed.

Hmm, let me think about the structure of the operation on the group list again:

Groups: v_1 < v_2 < ... < v_V (values), with counts c_i (number of particles at v_i). Contest [L,R]: find a = first index with v_a >= L, b = last index with v_b <= R. If a > b, nothing. Else: increment v_i for i in [a,b]; merge adjacent if v_b + 1 == v_{b+1} (i.e., after increment, v_b = v_{b+1}).

Wait, careful: the merge happens if v_b (new) == v_{b+1} (old), i.e., v_b_old + 1 == v_{b+1}. Also what about merging within? No.

Hmm, also: after merging, could a further merge cascade? v_{b+1} (new) = old v_{b+1} = v_b_old + 1, and v_{b+2} > v_{b+1}. So no cascade. ✓.

So the algorithm: maintain a list of (value, count) groups; per contest, find the range [a, b] by binary search on values, increment all in range, merge at the end.

The cost is O(b - a + 1) per contest. To make it efficient, we want to avoid touching each group. 

**Idea: "lazy offset" per group-run.** If the groups in [a,b] are numerous, we want to represent them compactly. Hmm.

**Key structural insight attempt**: Consider the "count array" P over values. Total particles M. The number of occupied values V decreases over time. But we could have V ~ M throughout (e.g., identity-like config) while doing many contests each affecting a large range. Hmm, but wait: if V = M (all distinct), then each value has exactly one particle. Hmm.

Let's think about the worst case for the naive group approach: contests [1, 5e5] repeated N times, M = 5e5 particles. Each contest: a=1, b=V (all groups) → O(M) per contest → 1e10. Too slow. But with the observation that this is a "global shift", we could handle it... 

What if we use the following heuristic/algorithm: maintain the group list, and for the increment operation, if the range covers a large fraction, use a lazy "offset" tag on a contiguous chunk of the group list (like a sqrt decomposition over the group list). Since merges only reduce the list... Hmm.

Alternatively: **sqrt decomposition over the VALUE axis with the count array P, and lazy shifts per block.** Let's think this through properly, since I think it can work with numpy.

Value axis: [1, MAXV] where MAXV = M + N + 10 = 7e5. Blocks of size B. Each block b covers values [b*B, (b+1)*B). We store for each block: a count array cnt[b][0..B-1] (numpy int32) and a "shift" value? The problem: shifting counts within a block is a roll.

Alternative representation: store for each block a "pending shift" s_b: meaning the actual counts are cnt[b][v - s_b]... but particles shifting out of the block break this.

Hmm, what if we allow the block to hold B+1 slots and the shift to move things right? Let's define: block b holds values [start_b, start_b + B] (B+1 slots). The stored array A_b[0..B], where actual count at value start_b + i = A_b[i] - (carry out?) Hmm.

Let me think again: A "shift right by 1 within [L,R]" operation. If [L,R] covers whole blocks, then each fully-covered block's contents shift right by 1: the element at the block's last value goes to the first value of the next block. If we store blocks with a "carry" structure, we can compose shifts: block b has contents and a pending shift amount s_b; but the carry-out depends on the previous pending... Actually, here's a cleaner way: think of each block as a queue!

Hmm, honestly, maybe a simpler approach: **sqrt decomposition over the group list with "run" compression**.

Let's think about the group list differently: what if we maintain the groups as a list and process contests with the following trick: **since each contest increments a contiguous range, and merges only happen at the right boundary, maybe the total number of "distinct value-ranges" is small?** Hmm.

Let me think about the actual worst case more carefully. Is the naive group approach really that bad? The worst case: contests that each affect a huge number of groups without merging. E.g., M = 5e5 particles at values 1, 3, 5, ..., (only odd values?) Hmm, the adversary controls the contests. E.g., contests [1, 500000] repeated: each affects all groups. But if the group values are 1..5e5 initially (all distinct, one particle each) and we apply contest [1, 499999] N times: after contest 1, values become 2..500000 (with 500001? no: value 500000 stays, others shift: values 2..500000 where 500000 has 2 particles? Let's see: particles at 1..5e5, contest [1, 499999] → those move to 2..5e5, so value 5e5 now has 2 particles (from 499999 and 5e5). Groups: 5e5 groups. Second contest [1,499999]: groups with value in [1, 499999]: all except the group at 5e5 → ~5e5 groups affected. So yes, O(M) per contest, N contests → 1e10. Naive is too slow.

OK so we need laziness. Let's think about the sqrt decomposition on the value axis with counts.

Hmm, wait. Let's think about the problem in terms of C once more, and think about a "Fenwick-like" or "binary indexed" solution where each operation is O(log) but with small constant... In Python, that's still slow.

Let me reconsider the numpy sqrt decomposition on the index axis for F (the array of particle final positions). I think that's the most practical. Let's flesh it out:

M = 5e5 particles (indices 1..M). B = block size (say 1024). Number of blocks NB = ceil((M+1)/B) ≈ 490.

Arrays:
- `base`: numpy int32 array of size M+1, base[p] = "F(p) without block lazies".
- `lazy`: numpy int32 array of size NB, lazy[b] added to all F(p) for p in block b.

F(p) = base[p] + lazy[p // B].

Invariant: F monotone non-decreasing (globally). Within a block, base is monotone (since lazy is constant within a block).

Operations per contest [L, R]:
1. Find p1 = min{p : F(p) >= L}: 
   - Compute block minima: bmin[b] = F(b*B + 1)? Actually the first element of block b. Since F is monotone, bmin is non-decreasing. Find the first block with max >= L: bmax[b] = F(last element of block b). Hmm, we need both bmin and bmax arrays, maintained under updates (which change base and lazy).
   
   Simplification: since F is monotone, we can find p1 via searchsorted over a materialized F? Materializing F (size M) per contest is O(M) — too slow.

   Alternative: maintain the arrays bmin[b] and bmax[b] (size NB ~ 490). Under a range add, these change only for affected blocks (the blocks touched). Updating them costs O(number of affected blocks) — which could be up to NB = 490 per contest. With numpy vectorization, we can update bmin/bmax for the affected block range in O(1) numpy calls.

   Hmm, but bmin[b] for a block b = base[first of block b] + lazy[b] — if lazy changes, bmin changes by the same amount; if base changes at the boundary element, recompute. So: for full-block lazy updates, bmin[range] += 1 and bmax[range] += 1 (vectorized). For partial blocks at the ends, recompute bmin/bmax for those two blocks from base (O(B) numpy, or just recompute from the slice: O(B) with numpy — fine).

   Then to find p1: idx = searchsorted(bmax, L, 'left') → the first block whose max >= L. Then within that block: materialize the block's F values: blk = base[start:end] + lazy[b] (O(B) numpy), then pos = searchsorted(blk, L, 'left') → the first index within the block with F >= L. p1 = start + pos (if pos == B then... shouldn't happen since bmax[b] >= L means some element >= L; but with side='left' searchsorted on a sorted array gives the first index with blk[idx] >= L, which exists since blk[-1] = bmax >= L ✓).
   
2. Similarly p2 = max{p : F(p) <= R}: find the last block with min <= R: idx = searchsorted(bmin, R+1, 'left') - 1 → the last block whose min <= R. Then within: blk = base[start:end] + lazy[b]; we need the last index with blk <= R: use np.searchsorted(blk, R+1, 'left') - 1 → if that's -1, then... hmm, if the block's min <= R, then blk[0] <= R so searchsorted gives >= 1, so result >= 0 ✓.

   Wait, careful: we need max{p: F(p) <= R} globally. Since F is monotone, all elements <= R form a prefix. The last block containing such elements is the last block with min <= R. Then within that block, the last index with F <= R. But we must ensure p2 >= p1; if there are no elements with F in [L,R], then p1 > p2 and we skip.

   Hmm, also careful: p2 must be >= p1 - 1... if the range is empty (no elements with value in [L,R]), then p1 > p2 and we do nothing.

3. Range add: F[p1..p2] += 1.
   - If p1 and p2 are in the same block: base[p1:p2+1] += 1 (numpy slice). Then update bmin/bmax for that block: recompute from base slice (O(B)).
   - Else: 
     - partial first block: base[p1:end_of_block] += 1; recompute bmin[b1], bmax[b1].
     - partial last block: base[start_of_block..p2] += 1; recompute bmin[b2], bmax[b2].
     - full blocks in between: lazy[b1+1:b2] += 1; bmin[b1+1:b2] += 1; bmax[b1+1:b2] += 1.

Per contest: a few numpy operations on arrays of size ~B (1024) and ~NB (490). Each numpy op has overhead ~1-5 µs. We have maybe 12-15 numpy calls per contest → ~30-50 µs per contest → 2e5 contests → 6-10 s. Hmm, that's too slow probably.

We need to reduce the number of numpy calls. Alternatively use a bigger block size to reduce the per-call cost? The numpy call overhead dominates (~1-2 µs each), so with B = 4096, NB = 122: per contest: materializing 2 blocks (4096 elements each ~ 2-4 µs), searchsorted on 122-element arrays (~1 µs), etc. Maybe ~20 numpy calls * 2 µs = 40 µs. Hmm, similar.

Alternatively, think about reducing the number of numpy calls per contest to ~5. Let's see:
- 2 searchsorted on bmax/bmin (numpy, fast for small arrays ~ 1-2 µs).
- 2 block materializations + searchsorted within block (~3 calls).
- The range add: 3-6 calls.
- bmin/bmax updates: could be avoided by computing them lazily?

Hmm. Alternatively, use a different approach for finding p1, p2 that avoids maintaining bmin/bmax: 

Since F is monotone and F(p) >= p, we have p1 = min{p : F(p) >= L} <= L (since F(L) >= L... wait, F(p) >= p means F(L) >= L, so the first p with F(p) >= L is <= L). Hmm nice! So p1 <= L. Similarly, p2 = max{p : F(p) <= R}: since F(p) >= p, if F(p) <= R then p <= R, so p2 <= R.

Also, F(p) <= p + N (at most N contests) → p1 = min{p: F(p) >= L}: since F(p) <= p + N, we need p + N >= L → p1 >= L - N. So p1 ∈ [L-N, L]. Similarly p2 ∈ [?, R].

Hmm, that gives a bounded search range of size N+1 = 2e5 which is not smaller.

Hmm. OK, let me think about a fundamentally better algorithm. Let me think about the problem constraints again: N ≤ 2e5, M ≤ 5e5, Q ≤ 3e5, values ≤ 5e5. The intended solution is probably O((N + M) log) or O(M + N log) in C++, which translates to... hmm. For Python we need something clever or use a fast approach.

Hmm wait. Maybe I'm overcomplicating. Let's think about the C array operation once more:

C[L..R] ← C[L-1..R-1].

**What if we use a "Fenwick/segment tree over the value axis" and represent C implicitly via a different structure?** 

Hmm, let me think about the final answer differently: F(p) = p + (number of contests hit by particle p).

**Alternative idea: process the contests in reverse and think about the "inverse" mapping.** Define the final F. For the last contest N: F_N(p) = p + [L_N <= ... ]. Hmm, we'd need F_{N-1}.

Let's think about "reverse simulation": We want F = T_N ∘ ... ∘ T_1. Equivalently, we can compute the inverse image: for each value y, the set of p with F(p) = y — but that's a set.

Hmm, think about the counting function of the inverse: Let's define the "backward counting": for the last contest, we can compute C_N from... no.

OK here's another thought. What about a **different decomposition: process contests in order, but group them by "how the value ranges interact"**. Hmm.

Let me think about the structure: the operation on C is "shift a range". Note that C is monotone with values in [0, M]. Consider the "level sets" of C: for each v ∈ [0, M], the set {r : C(r) = v} is an interval (possibly empty). Define E(v) = the first r with C(r) >= v = F(v). So the level sets are [F(v), F(v+1) - 1]. The operation: C[L..R] ← C[L-1..R-1] means the level sets shift... 

We're going in circles. Let me just try to think about what's implementable and fast in Python.

**Practical approach: sqrt decomposition with numpy, optimized.**

Actually, wait. Let me reconsider the problem size. N = 2e5 contests. Even at 10 µs per contest, that's 2 s. At 20 µs, 4 s. Hmm. Python's typical judge limits... The problem says "generate a correct Python program that matches the specification and passes all tests". The tests might have generous time limits, but let's aim for efficiency.

Let me think about whether we can vectorize across contests. Hmm, the operations are sequential and dependent.

**Alternative: think about the "merge" structure and process with a union-find + sorting?**

Hmm, here's another thought experiment. Let's consider the following observation: the group values v_1 < v_2 < ... < v_V, and each contest increments a contiguous range [a,b] and merges at the right end. What if instead of tracking each group, we track the "boundaries"?

Let's think about the "gap" representation again: d_i = v_{i+1} - v_i >= 1 for i = 1..V-1, and the operation: d_{a-1} += 1, d_b -= 1 (if b < V; if b = V, nothing beyond). Hmm wait: if b = V (the last group is in the range), then no merge at the right.

Hmm, so in the gap array, each contest is 2 point updates! And the queries are: find a and b.

Let's think about the structure: the gaps are like a "chip" distribution. Total gap sum = v_V - v_1 <= (M + N) - 1. Each contest adds one "chip" to position a-1 and removes one from position b. Total chips moved: N. Hmm, but we need to locate positions a and b quickly.

Fenwick over gaps with binary search: each query O(log), each update O(log). In Python, ~76 loop iterations per contest. Let's estimate: a Python loop iteration with simple arithmetic ~ 0.1 µs? More like 0.05-0.1 µs for very simple ops... Actually a typical Python loop iteration is ~50-100 ns for simple operations; a Fenwick descent iteration involves a few operations, maybe 200-300 ns. So 76 * 0.25 µs ≈ 19 µs per contest → 4 s for 2e5 contests. Too slow.

Hmm. Can we do better? What if we use a **sqrt decomposition on the gap array with numpy**? The gap array has V-1 <= M entries. Operations: point updates and "find index by prefix sum" queries. With sqrt decomposition: block sums (numpy), then a scan over blocks (numpy cumsum + searchsorted) then scan within block (numpy). That's maybe 6-10 numpy calls per contest → 10-20 µs. Not obviously better.

OK, let me think about the problem differently. Perhaps there IS a neat O((M+N)) or O(M log) solution.

Let me think about the C function again: C(r) = #{p : F(p) <= r}, with the update C[L..R] ← C[L-1..R-1].

Think about the "particles" as points. Note that C(r) - r is non-increasing... hmm, let's check: initially C(r) - r = 0 for r <= M. After the update: C'(r) = C(r-1) for r ∈ [L,R] so C'(r) - r = C(r-1) - r <= C(r) - r ✓ (decreases). For r < L or r > R: unchanged... but wait, does the "non-increasing" property hold across the boundary? At r = L: C'(L) - L = C(L-1) - L <= C(L-1) - (L-1) ✓. At r = R+1: C'(R+1) - (R+1) = C(R+1) - R - 1 <= C(R) - R? We need C(R+1) <= C(R) + 1. Hmm, is that invariant true? C(r+1) - C(r) = # particles at value exactly r <= 1? Not necessarily (multiple particles can share a value).

Hmm, but in our case: is C(r+1) - C(r) <= 1 always? C(r+1)-C(r) = # particles with F(p) = r. Initially 1 each. After operations, can it exceed 1? Yes: contest [3,5] example: particles at 3 and 4 both move: particle from 3 → 4, so value 4 has particles from 3 and 4? No wait: particle at 4 moves to 5, particle at 3 moves to 4, so value 4 has only the one from 3. Hmm. Let's find a case: contests [1,2] then [1,2]: particles 1,2 → 2,3 → 3,4. Each value has 1. Hmm. Contest [2,2]: particle at 2 → 3; now value 3 has 2 particles (the original 3 and the one from 2). Yes! So counts can exceed 1. OK.

So no.

Let me think about the problem from the perspective of the total number of "particle moves" being huge, so we need aggregation. Aggregation happens naturally when many particles share the same value... but they might not.

Hmm, hold on. Let's reconsider: maybe there's a neat way to think about the process where we handle each contest in O(log) amortized using the merge structure and the fact that the total number of merges is bounded by M, plus something.

Let's think about the group list with values v_1 < ... < v_V and counts c_i. Each contest: increment v_i for i in [a,b]; merge if v_b + 1 == v_{b+1}.

Now, consider the sum of "counts" in the range [a,b]... Hmm.

Alternatively, think about it as: the total number of groups V. Each contest either (i) merges (V decreases) or (ii) doesn't. In case (ii), we did work proportional to (b-a+1). Hmm.

Hmm, what if we bound the work by the number of "distinct values in [L,R]"? Since we increment them all... 

New idea: **Amortize using the "potential = number of groups"**? Each contest costs O(k) where k = number of groups in the range. Hmm, if we could show that k is amortized small... but the counterexample above shows k can be M per contest consistently.

But hold on! In that counterexample (contests [1, 499999] repeated with M=5e5 particles at 1..5e5), after each contest, the groups become values 2..5e5 (with 5e5 having 2 particles) — so V decreases by 1 each contest? Let's see: initial values 1..5e5 (V=5e5). After contest [1,499999]: values 2..499999+1=500000 and 500000 → the group at 500000 (old, count 1) merges with the group that was at 499999 (now 500000, count 1) → count 2. So V = 5e5 (values 2..5e5). Hmm, so V stays ~5e5. And each contest touches ~5e5 groups. So the naive approach is O(N*M). And the merge potential doesn't help.

So we really need lazy range operations. 

**Let me think about a "range add" friendly structure: a segment tree over the group list with lazy adds.** The group list changes (merges), which is hard for a segment tree. But we could use the value axis as the segment tree domain, with each node storing... hmm.

Hmm, here's an idea: **sqrt decomposition over the VALUE axis, where each block stores a sorted list of the values present in it and a lazy add**, and we handle "increments of a value range" by: for blocks fully inside [L,R], apply lazy += 1 (O(1) each, but O(#blocks) per contest); for partial blocks, we need to increment each element in the block whose value is in [L,R] — that's O(B) or O(size of block). With numpy per block... Hmm, per contest we'd touch up to NB blocks fully (each O(1) but Python loop → slow) and 2 partial blocks (numpy ops).

To avoid the Python loop over full blocks, we can maintain the lazy array as a numpy array and do `lazy[i:j] += 1` — one vectorized call. But then the "values present in the block" for partial blocks need materialization: block_values = stored_values + lazy[b] → O(B) numpy.

Then the merges: when the value at the right boundary collides. Hmm, merges change the block contents. This is getting complicated. Also we need the counts per value... 

Wait. Actually, maybe we don't need counts at all! Let's reconsider: we need F(p) for each p (the final value of particle p). The group-based view with counts is one way; the F-array view (indexed by particle) is another. In the F-array view, we have M entries, and the operations are range adds. The search operations need the array to be sorted (it is). So the sqrt decomposition on the index axis with lazy per block seems right, and the "merge" concept isn't needed.

Let's carefully design the numpy sqrt decomposition for the F array:

M = 5e5 (number of particles, indices 1..M; use 0-indexed arrays with index p-1).
Block size B. NB = ceil(M / B).

Arrays:
- `base`: int32 numpy array, size M. F(p) = base[p] + lazy[block(p)].
- `lazy`: int32 numpy array, size NB.
- For searches: we need to find the first index with F >= L and the last index with F <= R.

Search approach without maintaining block maxima/minima: We can use the monotonicity + the fact that F(p) >= p.

Hmm, here's a neat trick: to find p1 = min{p : F(p) >= L}: Note that F(p) >= p, so for p > L, hmm, that doesn't bound below.

Let's think about maintaining block min/max arrays. `bmin[b] = base[b*B] + lazy[b]` (first element of block b), `bmax[b] = base[(b+1)*B - 1] + lazy[b]` (last element of block b). Both non-decreasing in b (since F monotone). 

Updates: when we do a range add, only blocks intersecting [p1,p2] change. For full blocks: lazy[b] += 1 → bmin[b] += 1, bmax[b] += 1 (vectorized slice update). For partial blocks: recompute bmin/bmax from base (O(1) each: bmin[b] = base[start] + lazy[b], bmax[b] = base[end-1] + lazy[b]) — O(1) per partial block, cheap Python ops!

Great, so maintaining bmin/bmax is cheap.

Search for p1: 
- k = searchsorted(bmax, L, side='left') → the first block index with bmax[k] >= L. (bmax is non-decreasing ✓.)
- Then within block k: we need the first index with F >= L. blk = base[k*B : (k+1)*B] + lazy[k]; pos = searchsorted(blk, L, 'left'). p1 = k*B + pos.
  - Note: we can avoid materializing by using: pos = searchsorted on (base_slice + lazy_k). We must materialize (numpy add creates a new array of size B). Alternatively, since the block is sorted, we can compute pos = searchsorted(base_slice, L - lazy_k, 'left')! Because base_slice + lazy_k >= L ⟺ base_slice >= L - lazy_k. ✓ Nice, no materialization needed.
  
Similarly, p2 = max{p : F(p) <= R}: 
- Find the last block with bmin <= R: k = searchsorted(bmin, R+1, 'left') - 1. If k < 0 → no particles with F <= R → then p2 doesn't exist (empty). 
- Within block k: last index with base_slice <= R - lazy[k] → pos = searchsorted(base_slice, R - lazy[k], 'left') - 1. p2 = k*B + pos. If pos < 0, then... bmin[k] <= R means the first element of block k is <= R so pos >= 0 ✓.
- But we must also ensure that block k is not beyond the last block. Also handle block boundaries (partial last block).

Then if p2 < p1: no operation. Else: range add.

Range add on [p1, p2] (0-indexed inclusive):
- b1 = p1 // B, b2 = p2 // B.
- If b1 == b2: base[p1:p2+1] += 1; then update bmin[b1], bmax[b1].
- Else: 
  - base[p1 : (b1+1)*B] += 1; update bmin[b1], bmax[b1].
  - base[b2*B : p2+1] += 1; update bmin[b2], bmax[b2].
  - if b2 > b1+1: lazy[b1+1:b2] += 1; bmin[b1+1:b2] += 1; bmax[b1+1:b2] += 1.

Number of numpy calls per contest: ~2 searchsorted (small arrays) + 2 searchsorted (block slices ~B) + up to 6 slice ops + a few scalar updates. Maybe 12-16 numpy calls → at ~1.5 µs each ≈ 20 µs per contest → 4 s for 2e5. Hmm, still slow. 

Hmm. Can we reduce? Note that searchsorted on a block slice of size B: with B = 1024, np.searchsorted has overhead ~2-3 µs. Hmm.

Alternatively, use a smaller block size (e.g., 256) so the slice ops are cheaper (but numpy overhead is roughly constant ~1-2 µs regardless of size for small arrays). The dominant cost is the number of numpy calls (~15 per contest). So ~15-30 µs per contest. 2e5 contests → 3-6 s. Hmm.

Is there a way to reduce the number of numpy calls per contest to ~5? Let's see...

Alternative idea: **use a different data structure with O(1)-ish numpy operations**: 

What about maintaining the array C (counting function) as a numpy array and doing the "shift" operation with numpy slicing? That's O(R-L+1) per contest — too slow in the worst case, but hmm, is it? The total could be 1e11. No.

What about the following: **process the contests in a batch using the "value axis block" approach where each contest is O(1) numpy calls on the whole array?** Hmm.

Let me think about the problem from yet another angle: maybe there's a mathematical shortcut.

Think about F(p) = p + h(p). Let's think about when particle p participates in contest i: when F_{i-1}(p) ∈ [L_i, R_i].

Hmm, let's consider the "sorted" structure: the array F is sorted; the operation increments a contiguous range of the sorted array. Equivalently, in the C array (which is the inverse), it's a shift. 

**Alternative idea: simulate on the C array but with a "rope" / implicit structure.**

Hmm, what about this: think about the sequence of C values as a word/string, and the operation is "replace the substring C[L..R] with the substring C[L-1..R-1]". Hmm, this is like a "copy-paste" operation. With a rope data structure, copy-paste is O(log) amortized... but implementing a rope in Python is heavy.

OK, let me estimate more carefully whether the numpy sqrt-decomposition approach is fast enough. Actually, let me reconsider the block size and the number of operations.

Actually, here's a thought: maybe we can use a **larger "chunk" granularity with the observation that many contests don't change much**. Hmm.

Alternatively — think about **processing the contests in reverse!** Here's an idea: the operation in reverse is C[L-1..R-1] ← C[L..R], which in terms of F is... hmm, let's derive the reverse operation on F. Forward: F[p1..p2] += 1 where p1 = C(L-1)+1, p2 = C(R). Reverse: we know F_i (after contest i) and want F_{i-1}: we need to decrement F[p1..p2] by 1 where p1, p2 are determined by the pre-state. Hmm, the ambiguity: given the post-state, we can't determine p1, p2 uniquely? Let's think: post-state F_i. The particles that moved: those that were in [L,R] before and are in [L+1,R+1] after. Hmm, in the post state, particles with value in [L+1, R+1] — some moved, some didn't. Ambiguous. So reverse doesn't work directly.

Hmm.

OK, let me think about whether there's an O(M + N) or O((M+N) log) algorithm using a completely different idea: **the "two-phase" approach where we first determine the "merge structure"**.

Think about it: F(p) = F(q) for p<q means they merged. Hmm.

Alternatively, think about the problem as computing the final positions of M particles moving on a line. This is like the "totally asymmetric exclusion process"? Hmm! Actually, this looks similar to TASEP-ish dynamics.

Hmm, let me think about the specific structure: at each step, all particles in a value range shift right by 1.

Let me think about the inverse problem: given the final configuration, ... hmm.

Let me try yet another idea: **compute F via "divide and conquer on the value axis" (CDQ)**:

We want to compute the final positions of all particles. Divide the value axis into two halves: LOW = [1, mid], HIGH = (mid, MAX]. Particles in LOW never enter HIGH... no wait, particles in LOW can move into HIGH. Particles in HIGH stay in HIGH (they never move left). So:

Step 1: Process all contests restricted to the LOW part, tracking which particles escape into HIGH. But the escaping is determined by the contests... Since particles only move right, the process for particles starting in LOW: they evolve under contests; those with R <= mid affect them; those with L > mid don't; those spanning (L <= mid < R) move particles in [L, mid] up to mid+1 (escaping) — but wait, the particle moves to mid+1 which is in HIGH, and then subsequent contests might affect it further (as part of HIGH).

Hmm, so the recursion is: solve(LOW): apply contests with R <= mid normally; for spanning contests, move the particles in [max(L,·), mid] to the right, and they escape. Then those escaped particles join the HIGH process, but they arrive at time of the spanning contest, and the HIGH process must incorporate them at the right time. So it's not a clean recursion — the escaped particles must be inserted into the HIGH simulation at the appropriate time.

This is O(N log) total but with complex logic. Hmm.

Alternatively, divide and conquer where we handle "spanning" contests by fully simulating them on the boundary... Hmm.

Hmm, let's think about the complexity differently: is there an O((M + N) log) algorithm using a segment tree on the value axis with "range add" on particles?

Hmm, what about this: we can think of the process as: F is the sorted array; the operation is "add 1 to a contiguous range of the sorted array". This is equivalent to: maintain the array in a "lazy" way where we track, for each index p, the number of increments. Hmm.

**New idea: use the "inverse" C array and note that C(r) is the number of particles with value <= r. The operation C[L..R] ← C[L-1..R-1] can be seen as: C_new(r) = C_old(r - 1) for r ∈ [L,R]. So C_new = C_old "delayed" in that window.** 

Hmm, think of it as a "signal propagation": C_new(r) = C_old(r-1) means information flows right by 1 in the window.

Alternatively, in the D (difference) array: D[L..R+1] shifts right with D[L] = 0 and D[R+1] += old D[R]. Hmm.

OK, let me think about the problem in terms of "the number of distinct values V". We showed V only decreases and each contest causes at most one merge. But the increments can affect many groups. What if we maintain the groups in a way where the increment is lazy per "run of groups"? 

Hmm, here's an idea: **maintain the groups in a sorted list; use a "sqrt decomposition on the group list" where each chunk of groups has a lazy add.** Then the increment operation: partial chunks (recompute) + full chunks (lazy add, O(1) per chunk, but Python loop over chunks...). With numpy: chunks array of lazies, `lazy[i:j] += 1` vectorized ✓. And for partial chunks: we need to increment all values in the chunk that are in [L,R] — since the chunk's values are sorted, it's a contiguous range within the chunk → `chunkvals[i:j] += 1` vectorized (but we need the values materialized: chunk values + lazy). Hmm, but the "group list" also has counts...

Ugh, and merges: when the value at the right boundary collides, we merge two groups. This changes the list structure (deleting an element), which breaks the chunk structure periodically (O(sqrt) rebuild).

I think the F-array approach (indexed by particle, range adds) is cleaner because we don't need counts or merges. Let's go with the sqrt decomposition with numpy and optimize the constant.

Actually, WAIT. Let me reconsider. There might be a much better approach exploiting the specific structure: **the operation adds 1 to a contiguous range of a sorted array**, and the array has M = 5e5 entries with values in [1, 7e5]. 

Hmm, think about the complement: the "gap" representation G(p) = F(p+1) - F(p). Initially all 0. Each contest: G(p1-1) += 1, G(p2) -= 1. So the gap array is sparse (at most 2N nonzero "events"). And F(p) = p + Σ_{q<p} G(q) = p + prefix sum.

We need to find p1 = min{p : F(p) >= L} and p2 = max{p : F(p) <= R}. Since F(p) = p + PrefixG(p) where PrefixG(p) = Σ_{q=1}^{p-1} G(q)... 

Hmm, the gap array has at most 2N = 4e5 "event" positions but the array is of size M = 5e5. Not sparse enough.

Hmm, what about this: think of the problem as a "prefix-sum with point updates" structure = Fenwick. And the searches are Fenwick descents. In Python, that's slow.

Let's estimate the numpy sqrt decomposition cost more carefully by writing pseudo-code:

```python
import numpy as np
B = 1024  # block size
NB = (M + B - 1) // B
base = np.arange(M+1, dtype=np.int32)  # base[p] for p in 0..M-1 (particle p+1)
lazy = np.zeros(NB, dtype=np.int32)
bmin = base[::B] + lazy  # bmin[b] = base[b*B] + lazy[b]
bmax = np.empty(NB, dtype=np.int32); for b: bmax[b] = base[min((b+1)*B, M)-1] + lazy[b]
```
Hmm, `base[::B]` gives the first elements ✓.

Per contest:
```python
# find p1: first index (0-based) with F >= L
k = np.searchsorted(bmax, L, 'left')   # scalar; use int() 
# careful: if k >= NB, then no index has F >= L → no particles move (p1 > p2) 
blk = base[k*B:(k+1)*B]  # slice
pos = np.searchsorted(blk, L - lazy[k], 'left')
p1 = k*B + pos
# find p2: last index with F <= R
k2 = np.searchsorted(bmin, R+1, 'left') - 1
if k2 < 0: empty
blk2 = base[k2*B:(k2+1)*B]
pos2 = np.searchsorted(blk2, R - lazy[k2], 'left') - 1
p2 = k2*B + pos2
if p2 < p1: continue
# range add
...
```

Using np.searchsorted with scalars returns np.intp; converting to int is a Python-level op (~0.5 µs each?). Actually, `np.searchsorted(arr, v)` where arr is a numpy array and v is a Python int: it returns a numpy scalar. The call overhead is ~1-2 µs. We have 4 searchsorted calls per contest → ~6 µs. Plus the range add: several slice ops. Hmm.

Total maybe 15-20 µs per contest → 3-4 s for 2e5 contests. Hmm. That might be acceptable if the time limit is generous (often these tasks allow more time). But risky.

Can we speed up by avoiding numpy for the small operations? E.g., maintain bmin/bmax as Python lists (for scalar searchsorted we can use `bisect` which is very fast!). bisect on a list of size ~490: ~1 µs? Actually bisect is C-implemented, very fast (~0.2-0.5 µs for a list of 500). ✓.

And for the within-block search: we need to find the first index in a block with base[i] >= X. With base as a numpy array, we could use... hmm, we could maintain the blocks as Python lists? Then the range add would be slow.

Alternative: keep `base` as a numpy array but for the within-block search, use a "sub-block" structure? Hmm.

Alternative: note that within a block, we could binary search using numpy scalar indexing — that's a Python loop of 10 steps with numpy element access (~0.5 µs each) → 5 µs. Worse.

Hmm. What if we use a **two-level structure with Python lists for the top level and numpy for the bottom**? 

Let me think about the sizes: M = 5e5. Choose B = 1024 → NB = 489 blocks. Hmm, what if instead we think about it as: maintain the "block first values" as a Python list (bmin) and "block last values" as a list (bmax). Then:
- Find candidate block via bisect (fast).
- Within the block: we need a search. Idea: maintain a "sub-block" summary? Or: use the fact that within a block, values range from bmin to bmax, and we want the first index with value >= L. Hmm.

Alternative idea: **use a completely different decomposition: maintain the array F as numpy, but do the search via np.searchsorted on a "sparse" view?** Hmm.

Actually — wait. What about maintaining the array C instead, and using searchsorted on it? C is also monotone! C(r) = #{p: F(p) <= r} is non-decreasing in r. And the answer for a query p is min{r : C(r) >= p}. Hmm, but the operation on C is a range shift (bad).

Hmm, but for the SEARCH we could use C or F. The search "first p with F(p) >= L" — if we had F materialized as a numpy array (no lazies), it's a single np.searchsorted call (~2-3 µs for a 5e5 array? Actually searchsorted on a 5e5 sorted array is O(log) ≈ 19 comparisons plus overhead ~1-2 µs). So if we could avoid the lazies, the searches would be cheap: 2 searchsorted calls per contest. The problem is the range add (O(range) worst case).

Hmm! But here's an idea: **hybrid**: maintain a materialized numpy array F, but handle large ranges lazily... Hmm, when is the range add expensive? When p2 - p1 is large. 

Alternatively: **use a "lazy" materialization scheme**: maintain a numpy array F that is "correct" at certain times, and apply batched updates...

Hmm, let's think about the total cost of the naive "materialized + slice add": Σ (p2 - p1 + 1) over contests. Worst case 1e11. But is that worst case achievable while... yes, easily (contests [1,5e5] repeated).

OK so we need laziness for large ranges.

**Hybrid idea**: maintain the materialized array F, but only "flush" lazies when needed for a search. Hmm, i.e., a "queue of pending range adds" that we apply when the next search comes. That doesn't help since every contest has a search.

**Alternative idea**: Use a segment tree over the index axis with lazy add and min/max, implemented with arrays and iterative descent... Python-level: too slow.

Let me reconsider. Maybe think about the problem in terms of the value axis and the count array P with the "shift" operation, and find a smarter amortization.

Hmm hold on. Let me reconsider the problem. Let's think about the number of DISTINCT VALUES present, V. Initially V = M = 5e5 (values 1..5e5, one particle each). Hmm, what if instead we think about the process from the perspective of "the set of occupied values" and note that after k contests, ... hmm.

Let me look at the problem from the answer's perspective once more. 

F(p) = final rating of the particle starting at p. Let's think about "the number of particles with F = v".

Alternatively, let's think about the inverse: G(v) = the number of p with F(p) <= v = C(v). We want F.

Hmm hmm.

Let me try to think about whether the total work of the naive "group" simulation (increment all groups in [L,R]) can be bounded in terms of N and V in a way that's amenable to sqrt decomposition... 

Actually, let's revisit the idea of **sqrt decomposition on the group list with numpy**, but let's think about the merge operations. Alternatively, use the F-array approach with sqrt decomposition, which needs no merges. I'll go with that and optimize.

Let me now think really carefully about minimizing per-contest work in the F-array sqrt decomposition.

Alternative representation to reduce numpy calls: maintain TWO structures:
1. A materialized numpy array `Fmat` that is always up-to-date (no lazies) — used for searches via np.searchsorted (2 calls, fast).
2. Hmm, but then the range add is O(range) — bad.

What if we do the range add lazily into a "difference" structure and periodically rebuild? Like: maintain a list of pending range-adds; when the number of pending adds exceeds some threshold T, apply them all (each is a slice add, O(range)) and rebuild... but the pending adds change the array, and subsequent searches in the same "phase" would be wrong.

Hmm! Unless... here's an idea: **batch the searches within a phase**? No, contests must be processed sequentially.

Hmm, what about the following observation: if we defer the updates, then the array F is "stale" and searches give wrong results. But maybe the error is bounded? Hmm, the searches determine p1 and p2; if F is stale by a few increments, the search results would be off, leading to incorrect results. Not acceptable.

OK, let's think about the sqrt decomposition cost again and try to minimize the constant:

Per contest operations:
(a) bisect on bmax list (Python list, size ~NB) → find block k1 for p1. Fast (~0.3 µs).
(b) bisect on bmin list → find block k2 for p2. Fast.
(c) Within-block search: need "first index i in block k1 with base[i] >= L - lazy[k1]" and "last index i in block k2 with base[i] <= R - lazy[k2]".

For (c), if blocks are Python lists, we'd need bisect on the list — but the list elements are the raw base values, and we need the shifted comparison: bisect_left(block_list, L - lazy_k) — that works! Since the block's base values are sorted, bisect works on the list directly ✓. And if base is stored as Python lists per block, then the range add on partial blocks is a Python loop over the partial range (up to B elements) — slow (B=1024 → 1000 iterations per contest → 2e8 total). No.

So we need blocks as numpy arrays for the range add, but then the within-block search needs a numpy searchsorted (overhead ~1.5-2 µs). 

Alternatively: use a two-level structure where the "leaf" blocks are small enough that a Python-level loop is OK, e.g., B = 64, with NB = 7813 blocks. Then:
- Top-level search: bisect over 7813 blocks (Python list) — ~0.5 µs.
- Within-block: Python loop over up to 64 elements... but we can use bisect on the block's list! If each block is a Python list of values (sorted), bisect is O(log 64) ~ fast (~0.5 µs). ✓
- Range add on partial blocks: Python loop over up to 64 elements (two partial blocks → up to 128 iterations). Hmm, that's 2e5 * 128 = 2.5e7 iterations → ~10-20 s. Too slow.

Hmm. What if the partial-block adds are done via numpy on the whole block (B=64)? `base_np[start:end] += 1` — a numpy call with ~1.5 µs overhead. Then per contest: ~4-6 numpy calls (2 for partial adds, maybe 1 for the full-block lazy range which we can do as a numpy slice op on the lazy array) + a few bisects. Plus updating the block first/last values in the Python lists.

Let's count numpy calls per contest with the F-array sqrt decomposition:
1. `np.searchsorted(bmax_np, L)` — but bmax as a Python list with bisect is faster. Use bisect.
2. bisect on bmin list.
3. within-block search: `np.searchsorted(base_slice, X)` → 1 call each (2 total). But note: base_slice is a view (no copy) ✓.
4. Range add: 
   - partial block 1: `base[p1:e1] += 1` (1 call)
   - partial block 2: `base[s2:p2+1] += 1` (1 call)
   - full blocks: `lazy[b1+1:b2] += 1` (1 call) and `bmin_np[...]+=1`, `bmax_np[...] += 1` — but if bmin/bmax are Python lists, updating them for the full block range is a Python loop → slow (up to NB iterations). Hmm.
   
   Solution: keep bmin/bmax as numpy arrays too, and use bisect on numpy arrays? bisect on numpy arrays works but is slow (each element access via numpy). Better: use `np.searchsorted` for those (1 call each, ~2 µs). Or convert: we can search the block index using np.searchsorted on bmax (numpy) — 1 call.

So per contest: 
- np.searchsorted(bmax, L) → k1 [1 call]
- np.searchsorted(bmin, R+1) → k2 [1 call]
- np.searchsorted(base_slice1, L - lazy[k1]) → pos1 [1 call + a scalar read of lazy[k1] (~0.3 µs)]
- np.searchsorted(base_slice2, R - lazy[k2]) → pos2 [1 call]
- 3 slice adds [3 calls]
- 2 scalar updates for bmin/bmax of partial blocks [cheap]
Total ~7-8 numpy calls ≈ 10-16 µs per contest → 2-3 s for 2e5 contests. Plus overhead. Hmm. It's borderline but might be OK. Actually, numpy call overhead is more like 1-1.5 µs for small arrays, so maybe 8-12 µs per contest → 1.6-2.4 s. Hmm.

Alternatively, maybe I can reduce further. Let's think about whether we can merge some operations.

Idea: instead of maintaining both bmin and bmax, note that we need:
- p1 = first index with F >= L.
- p2 = last index with F <= R.

Alternative: p1 = C(L-1) + 1 and p2 = C(R) where C is the counting function... but we don't maintain C.

Hmm, here's a thought: since F is monotone, the "first index with F >= L" and "last index with F <= R" are related: p2 = (first index with F > R) - 1 = (first index with F >= R+1) - 1. So both are "first index with F >= X" queries with X = L and X = R+1! So we need one search primitive: `first_index_with_F_ge(X)`. 

So: p1 = find(L), p2 = find(R+1) - 1. If p2 < p1 → skip.

That's 2 calls of the same primitive. 

The primitive: given X, find the smallest p with base[p] + lazy[p//B] >= X. Implementation:
- k = searchsorted(bmax, X, 'left') → the first block whose max >= X. (bmax non-decreasing.) If k >= NB → return M (or "not found" meaning all F < X).
- pos = searchsorted(base[k*B:(k+1)*B], X - lazy[k], 'left'); return k*B + pos.

Note: pos could be == B? No: since bmax[k] >= X, the last element of block k is >= X, so pos <= B-1 ✓ (as long as the block is full; for the last partial block, bmax must be defined as base[last valid index] + lazy).

Careful with the last block if M is not a multiple of B.

So per contest: 2 searches (each 2 numpy calls + scalar ops) + range add (3 calls) ≈ 7 numpy calls. Plus Python overhead for index arithmetic (~1-2 µs). Total maybe 10-15 µs. → 2-3 s. Hmm.

Can we reduce the search to 1 numpy call? Idea: combine the two searchsorted calls into one by searching a 2-element array of queries? np.searchsorted supports an array of values: `np.searchsorted(bmax, [X1, X2])` → 1 call for both blocks! ✓ That saves a call. Then two searchsorted calls on the two block slices (can't combine since different arrays). Hmm, unless the two blocks are the same (common case? maybe).

Alternatively, use a bigger block size and accept the slice op cost (numpy slice adds are O(len) but with small overhead). Hmm, if B is large (e.g., 4096), the within-block searchsorted on a 4096-element array is still ~2 µs (it's O(log) comparisons plus overhead). And partial range adds on up to 4096 elements: ~2-3 µs. Hmm, roughly the same. The total is dominated by the number of numpy calls (~7) times ~1.5-2 µs = 10-14 µs.

Alternatively: reduce to fewer numpy calls by handling "small ranges" with Python loops? Hmm.

Let me think about the expected/typical performance. Actually, maybe I should consider the actual test data: N=2e5 with random intervals. The ranges [p1,p2] could be large. Hmm.

Let me think about a potentially much faster approach: **use numpy to process the whole thing with a "batch" strategy**?

Hmm, let me think about the problem structure again. Actually, hold on! Let me reconsider the problem. Let's think about the C array operation: C[L..R] ← C[L-1..R-1]. 

What if we think about the process in terms of "the value axis sweeps"? Hmm.

Alternatively, think about **the total movement being concentrated**: Let's think about Σ_p (F(p) - p) — the total displacement. Each contest contributes (p2-p1+1) ≤ M. So total ≤ N*M = 1e11. But also, the total displacement is bounded by Σ_p (F(p) - p) where F(p) <= p + N... and also, hmm, the sum of displacements = Σ_v (number of particles at value v) * ... 

Hmm, here's a cleaner bound: total displacement = Σ_i (number of particles moved in contest i). And also total displacement = Σ_p (F(p) - p). Is there a bound like O(M * something small)? No: e.g., contests [1,5e5] N times → each particle moves N times → total = M*N.

OK. So we need the lazy structure. Let me think about how to make it as fast as possible.

**Alternative idea: use a Fenwick tree over the index axis for the "gap" array with numpy-vectorized operations?** Hmm.

**Alternative idea: use the fact that the search is on a sorted array and use `numpy.searchsorted` on the FULL materialized array, but maintain the materialization cheaply.** The issue is the range add. Hmm.

Hmm, what about this: **maintain the array F as a numpy array where large range adds are represented as a "difference array" lazily**... 

Actually here's an idea! Let's think about the operation as modifying the GAP array G(p) = F(p+1) - F(p) at two points. And F(p) = p + Σ_{q<p} G(q). What if we maintain the materialized F array, and for each contest, we update the two gap positions... but then F must be recomputed (prefix sum) — O(M).

Hmm, no.

Let me think about the structure of the problem from the perspective of the answer: we need F(p) for Q queries. Maybe we don't need all of F! We need F only at the Q query points (3e5 of them, but M=5e5, so it's not a big saving). Hmm, but wait: maybe we can process queries differently — for each query, simulate N contests: 3e5*2e5 = 6e10. No.

Hmm, but here's a thought: maybe we can use the "merge" structure: F(p) for different p often coincide... no guarantee.

OK, let me think about the sqrt-decomposition implementation more concretely and try to make it as tight as possible. Actually, maybe there's a smarter way to organize.

**Reformulation**: Let's define the array C (counting function) over the value axis, C(r) for r ∈ [0, MAXV]. The operation: C[L..R] ← C[L-1..R-1]. The answer: F(p) = min{r : C(r) >= p}.

Hmm, what if we maintain C materialized as a numpy array and implement the operation as a slice copy: `C[L:R+1] = C[L-1:R]`? That's O(R-L+1) — but wait, in the value axis, the range [L,R] can be up to 5e5 wide. Hmm, but hold on: is there a constraint that makes the value range small? No.

OK.

Let me think about the amortized complexity of the "increment all groups in [L,R]" approach with the following optimization: **compress runs of consecutive values**? Hmm.

Alright, let me think about the following alternative: **offline processing with "parallel binary search"?** Hmm, that's for different problem types.

Hmm, let me think about the problem in terms of "the answer as a function of the initial rating" and think about monotonicity in the contest dimension...

Honestly, I think the sqrt decomposition with numpy is the way to go. Let me now also consider: maybe pure Python with a Fenwick tree and careful optimization is about the same speed. Let's estimate the Fenwick approach: per contest, we need:
- Find p1 = C(L-1) + 1 where C(r) = # particles with F <= r. Hmm, in the gap formulation: F(p) = p + Σ_{q<p} G(q). We need the first p with F(p) >= L, i.e., p + PrefG(p) >= L. Hmm, that's a search on a monotone function involving a prefix sum. With a Fenwick tree over G (point updates, prefix sums), we can do a Fenwick descent: find the smallest p with PrefG(p) + p >= L. The descent: iterate over bit lengths, tentatively add, and check if the "value" (p + prefix) >= L. This requires maintaining, alongside the Fenwick tree, the "position" component. Standard technique: store in the Fenwick tree the value G, and we want the smallest p with p + Σ_{q<=p} G(q) >= L. We can do a Fenwick descent where at each step we check the condition using the partial sums accumulated. Each step: read tree[i], add to acc, and check if (cur + step) + acc + tree[i] >= L... Let's define: we're building p incrementally. Condition for "the answer is > current p candidate": hmm.

Let me think: we want the smallest p such that H(p) := p + Σ_{q<p} G(q) >= L (with the convention Σ over q from 1 to p-1). Hmm, define S(p) = Σ_{q=1}^{p} (G(q) + 1) = p + Σ_{q<=p} G(q). Then F(p+1) = S(p). We want the smallest p with F(p) >= L. 

Fenwick descent: standard "find smallest index with prefix sum >= target" works when the array is non-negative and we're comparing a plain prefix sum. Here we have H(p) = p + Σ_{q<p} G(q) which is a "weighted prefix sum" where each element contributes (G(q)+1). If we store the array W(q) = G(q) + 1 >= 1 in a Fenwick tree with point updates, then H(p) = Σ_{q<=p-1} W(q) = prefix(p-1). So we want the smallest p with prefix(p-1) >= L - ... hmm: F(p) = p + Σ_{q<p} G(q) = Σ_{q<=p} (1 + G(q)) - 1 - G(p)? Let me recompute. F(p) = F(1) + Σ_{q=1}^{p-1} G(q) where G(q) = F(q+1)-F(q) and F(1) = 1 initially... but F(1) changes over time (contests increment it). Hmm, right: F(1) can increase. In the gap formulation, when we do F[p1..p2] += 1 with p1 = 1, the "F(1)" changes. Let's define the array W over indices 1..M: W(p) = F(p) - F(p-1) for p >= 2, and W(1) = F(1). Then F(p) = Σ_{q<=p} W(q). The operation F[p1..p2] += 1: W(p1) += 1, W(p2+1) -= 1 (if p2+1 <= M). And W(1) += 1 if p1 == 1. Note W(1) = F(1) >= 1 and W(p) = G(p-1) >= 0. Also W(p2+1) -= 1 requires W(p2+1) >= 1 (we showed F(p2+1) > F(p2) so W(p2+1) >= 1 ✓, unless p2 = M
</thinking>

