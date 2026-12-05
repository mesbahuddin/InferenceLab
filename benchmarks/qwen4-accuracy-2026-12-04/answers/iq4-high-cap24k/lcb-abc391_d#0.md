<thinking>
Let me think about this problem.

We have a grid with W columns, blocks fall down. Each column behaves independently. Within each column, blocks stack up. When a column is full (bottom row... wait, "if the entire bottom row is filled with blocks, then all blocks in the bottom row are removed" — so the bottom row is filled means all W columns have a block in row 1? Hmm, but blocks only move downward, they don't shift horizontally. So a column that is full of blocks... Actually the bottom row being filled: blocks fall down, so a column with k blocks occupies rows 1..k. The bottom row (row 1) is filled iff every column has at least one block. Hmm, so it's a global condition, not per-column.

Hmm, let's think again. Blocks only move down, so each column's blocks stay in that column. The bottom row is filled when all W columns have a block at row 1. Then all blocks in the bottom row are removed (one block from each column in row 1), and then the remaining blocks fall down by one.

So effectively: consider each column as a stack. Total number of blocks N. Let's think about time evolution.

At each time step, if row 1 has a block in all W columns (i.e., every column is non-empty), then remove one block from each column (W blocks removed), then everything falls down by 1.

Wait but careful: after removal, blocks fall. So column with k blocks (k>=1) becomes k-1 blocks after removal, then falls—still occupies rows 1..k-1.

Hmm, but actually there's subtlety: does the "bottom row filled" condition happen at every step? Let's simulate: Suppose W=3, columns have heights h1, h2, h3. At t=1: if all hi >= 1, remove row 1: heights become h1-1, h2-1, h3-1. Then fall — heights stay. Repeat each time step as long as all heights >= 1.

So the process: while all columns non-empty, decrement all heights by 1 simultaneously. Once some column becomes empty (height 0), then row 1 isn't filled, so no removals happen, and blocks just fall — heights stay the same forever (they're already stacked at bottom).

Wait, but after removal, some column could be 0 while others aren't. Then no more removals ever. So heights stay constant.

Hmm, but wait: is that right? Let's check with sample 2: W=2, blocks at (1,1),(2,1),(1,2). Column 1 has heights 2 (rows 1,2), column 2 has height 1. Time 1: bottom row filled (both columns have row 1 blocks). Remove: column1 now has block at row 2 only → falls to row 1, height 1. Column 2: empty. Time 1.5: block 1 at (1,1) exists → Yes? But expected output for query 1 (T=1, A=1) is "No". Hmm.

Wait sample 2 output: query 1: T=1, A=1 → No. Query 2: T=1, A=2 → No. Query 3: T=1, A=3 → Yes. Query 4: T=2, A=3 → Yes.

So block 1 at (1,1) disappears at time 1. Hmm, so the removal removed block 1 which is at (1,1) and block 2 at (2,1). Then block 3 at (1,2) falls to (1,1). At time 1.5, block 1 gone, block 2 gone, block 3 present at (1,1). Yes matches: block1 No, block2 No, block3 Yes.

OK so my model is right. Sample 1: W=3. Columns: col1 has blocks 1 (Y=1), 2 (Y=2); col2 has blocks 3 (Y=2), 5 (Y=3); col3 has block 4 (Y=2). Heights: 2,2,1.

Time 1: bottom row filled → remove blocks at row 1: block 1 (col1), block 3 (col2), block 4 (col3). Then fall: block 2 → (1,1), block 5 → (2,1). Time 1.5: block1 gone? But query 1 says T=1, A=1 → Yes. Hmm.

Query 1: T=1, A=1 → Yes. So block 1 exists at time 1.5. Hmm, that contradicts.

Let me re-read: "At times t=1,2,…, block moved according to rules". Query at time T+0.5 means after T moves. Hmm, sample says "At time 1.5, block 1 exists, so the answer is Yes." and "Block 3 disappears at time 2, so it does not exist at time 2.5".

Hmm, wait. Let's reconsider. Maybe query 3: T=2, A=3 → No means block 3 gone at time 2.5. Query 1: T=1, A=1 → Yes means block 1 exists at 1.5. So block 1 survives 1 step but block 3 doesn't survive 2 steps? Block 1 is at (1,1), block 3 at (2,2).

Hmm, so at time 1, the row 1 is filled with blocks 1 (1,1) and 4 (3,2)? No wait, at time 0, row 1 contains block at (1,1) only (block 1). Column 2 has blocks at rows 2 (block 3) and column 3 at row 2 (block 4). So row 1 is NOT filled at time 0. At time 1, all blocks fall: block 3 → (2,1), block 4 → (3,1), block 2 → (1,2), block 5 → (2,2)... wait block 5 at (2,3) falls to (2,2) but block 3 is at (2,2)... Let's do carefully.

At time 0: col1: blocks 1 (y=1), 2 (y=2). col2: block 3 (y=2), block 5 (y=3). col3: block 4 (y=2).

At t=1: rule 1: bottom row filled? Row 1 contains only block 1 (col1). Not filled (col2 and col3 empty at row 1). So skip. Then falling: block 1 at bottom row → does nothing. Block 2 at (1,2), below is (1,1) occupied → does nothing. Block 3 at (2,2), below empty → moves to (2,1). Block 5 at (2,3), below (2,2) now empty → moves to (2,2). Block 4 at (3,2) → moves to (3,1).

Order matters but the net result is the same as falling: column stacks compact downward.

At t=2: bottom row: col1 has block 1, col2 has block 3, col3 has block 4 → filled! Remove blocks 1, 3, 4. Then fall: block 2 → (1,1), block 5 → (2,1). So at time 2.5: block 1 gone, block 3 gone, block 5 present.

Query 1: T=1, A=1 → at time 1.5 block 1 at (1,1) → Yes ✓.
Query 2: T=1, A=2 → block 2 at (1,2) → Yes ✓.
Query 3: T=2, A=3 → block 3 removed → No ✓.
Query 4: T=2, A=5 → block 5 at (2,1) → Yes ✓.
Query 5: T=3, A=4 → block 4 removed at t=2 → No ✓.
Query 6: T=3, A=5 → block 5 still at (2,1)? At t=3: bottom row has col1 block 2, col2 block 5, col3 empty → not filled → nothing. So Yes ✓.

Great, matches. So my model: heights h_j for each column. Each step: if all h_j >= 1, decrement all (remove bottom block from each column); else nothing more happens (blocks are already compacted).

Actually wait — need to double check: what if some column becomes empty? Then bottom row never filled again, so heights stable. Yes.

So: let m = min over columns of h_j. Let S = min height (0 if some column empty). After S steps, min height column becomes empty, and process stops. Wait, careful: at each step where all h_j >= 1, we decrement all. So after step S (where S = min h), the column with min height becomes 0. Then process stops.

Hmm, but careful about the timing: the removal happens at the beginning of a step, then falling. Actually the sequence within a step: check bottom row filled, remove, then fall. So the falling is simultaneous with... hmm, actually within a single time step both removal and falling happen. But since falling just compacts the column, the effect is heights decrement by 1.

But actually there's a subtlety: blocks that fall in a step—does the falling happen only one cell per step, so a column might not be compact if the column below has gaps? No — in a column, blocks are contiguous from the bottom once compacted. Actually initially a column may have gaps (blocks not contiguous). E.g., column with blocks at y=2 and y=5 with nothing below. Then at t=1, block at y=2 falls to y=1, block at y=5 falls to y=4 (only one move per step). Hmm! So compaction isn't instantaneous.

Wait — but does that matter? Let's think: within a column, blocks fall one cell per step. So a block at height y reaches the "stack position" after some steps. Hmm, so the state isn't simply "column heights".

But actually, for a column, blocks falling one per step: the block at rank r from bottom (in sorted order of y positions) will end up at position r eventually after max(y) - r steps or something. The column compacts in time equal to the largest gap.

Hmm, so let's reconsider. The key question: when is a block removed? A block in a column at position p (the p-th from bottom in the sorted order of its y-coordinates... hmm).

Let me think about it more carefully. Let's define for each column the multiset of initial Y values. Over time, each block falls one step per time until it lands on something.

Let's define the "final" position of a block in its column: if the column has k blocks initially, sorted by y: y_(1) < y_(2) < ... < y_(k). In the final compacted state, block at rank r occupies row r. The number of steps needed for block at rank r to reach row r: Let's compute. Block at rank r: it must fall until there are r-1 blocks below it. The number of steps is max over... Let's think: the block at rank r is at y_(r). Below it there are r-1 blocks at positions y_(1) < ... < y_(r-1). The lowest block below it, y_(1), reaches row 1 at time y_(1). Hmm, but blocks stack.

Actually simpler: block at rank r reaches row r at time t_r = max_{j <= r} (y_(j)) - ... hmm. Let's think: the block at rank r needs to fall so that exactly r-1 blocks are beneath it. The blocks beneath are y_(1..r-1) which compact to rows 1..r-1. The bottom-most of these compacts quickly... Actually all blocks below rank r compact to rows 1..r-1 by time... The block at rank r can be at row r once the blocks below occupy rows 1..r-1.

Let's define c_j = time when the j-th lowest block (in initial y-order within its column) settles at row j. Then c_1 = y_(1). c_r = max(y_(r) - ? ...). Hmm, when block at rank r falls, it falls until it hits the block below. It's essentially: c_r = max(y_(r), c_{r-1} + 1). Because it needs to be above position c_{r-1}+1... Actually the block below settles at row c_{r-1} at time c_{r-1}, and the block above must land on top of it: it can be at row c_{r-1}+1 at time max(y_(r)-... hmm. Since each block falls one per step, block r can be at row max(y_(r) - t, ...). Let me think of "fall time": block r at initial row y_(r) falls; it stops when the block below stops. It's like a "falling sand" — the settle time of rank r is c_r = max(y_(r), c_{r-1} + 1). Yes, this is standard.

Hmm OK. But also removals complicate this: when a removal happens, all columns lose their bottom block.

Let me think about the overall process differently. Since removal requires all columns to be non-empty at row 1, and blocks fall down...

Let's think about it: total time for a column with k blocks to compact is c_k = max_j (y_(j) + (k - j))... Actually c_k = max over j of (y_(j) + (k-j))? Let's verify with c_r = max(y_(r), c_{r-1}+1): c_r = max(y_(r), y_(r-1)+1, ..., y_(1) + (r-1)) = max_{j<=r} (y_(j) + r - j). Yes.

Now, removal: at time t, the bottom row is filled if each column has a block at row 1 at that moment, i.e., each column is non-empty AND compacted... hmm, a column has a block at row 1 iff it's non-empty and its lowest block has settled at row 1, i.e., t >= y_(1) (lowest block's initial y). Actually the lowest block falls each step until row 1, so at time t it's at row max(1, y_(1) - t). So row 1 has a block in column j at time t (during a step) iff t >= y_(1) for that column, and the column is non-empty.

But wait — removal happens only when row 1 is fully filled. After removal, the column heights drop by 1 and the blocks compact one step later.

Hmm, this is getting complex. Let me think about what actually happens.

Key insight: Since removals only happen when all columns are full at row 1, and after a removal each column's bottom block is removed. Let's think of the process in terms of "rounds".

Let me think about the minimum initial y among all blocks in a column. Hmm.

Alternative approach: Let's think about when the first removal happens. The first time the bottom row is full: let M = max over columns j of (min y in column j) — no wait, we need all columns non-empty at row 1 simultaneously. Column j has a block at row 1 at time t iff t >= m_j where m_j = min y in column j (its lowest block settles at row 1 at time m_j, assuming nothing removed). So the first removal happens at time T0 = max_j m_j... but wait, is that right? Blocks fall one per step, so the lowest block of column j reaches row 1 at time m_j. Yes.

Hmm, but blocks from removals... no removals yet. So first removal at time T0 = max_j m_j. But note: if some column is empty (W > number of columns used), then never any removal. Since W <= N but a column might have 0 blocks. If any column is empty, then the bottom row can never be filled (blocks never move horizontally), so no block ever disappears. Then answer: block A exists at time T+0.5 iff... well, all blocks exist forever? Hmm, but blocks fall. They still exist. So all "Yes".

Wait, careful: what if a column is empty at the start but... no, blocks never move horizontally. So yes.

Now suppose all W columns are non-empty. Then the first removal at time T0 = max_j m_j where m_j = min y in column j. Hmm, but at time T0, is the bottom row filled? At time T0 the blocks fall... Let's define carefully.

Time step t: (1) check row 1 filled → remove; (2) fall.

State at time t+0.5 = state after step t. State at time 0.5 = initial state (no step done yet). Query T_j + 0.5 → after T_j steps.

So after step t, state S_t. Step t: if S_{t-1} has full bottom row, remove bottom blocks, then fall.

Bottom row full in S_{t-1}: column j has a block at row 1. In S_{t-1}, the lowest block of column j is at row max(1, m_j - (t-1)) (if no removals happened yet). So it's at row 1 iff t-1 >= m_j.

So first removal at step t where t-1 >= max_j m_j, i.e., t = max_j m_j + 1 = M+1 where M = max_j m_j.

Hmm, but wait: blocks fall one per step only if there's nothing below. The lowest block falls freely to row 1 (nothing below it in its column). Yes, it reaches row 1 at step m_j (after m_j steps it's at row 1). So after step m_j, i.e., in S_{m_j}, column j has a block at row 1. So bottom row full in S_{M} where M = max_j m_j, meaning removal happens at step M+1.

OK so let's think about the general structure. After a removal, the column's blocks shift down. Then the new "lowest" block needs time to fall to row 1.

Let's model each column as a stack. Let me think of the column state as a sequence of blocks sorted by row from bottom. Removal removes the bottom block. Then all blocks fall to fill.

Let's think about column j's blocks sorted by y: y_1 < y_2 < ... < y_k. After the first removal (at step M+1), the bottom block (y_1) is removed. Then the remaining blocks fall. The new bottom block (y_2) needs to reach row 1: it settles at row 1 at settle time... Let's compute: after removal at step M+1 (removal happens first, then fall in same step).

Hmm, actually here's a cleaner way to think: Let's track, for each column, the "position" (row) of each block over time and the removal events.

Alternative cleaner model: think of each column independently but with synchronized removals.

Let me think of it as: consider the "virtual" process where column j's blocks are at positions given by falling, and removal events happen at times determined by the max across columns.

Let me think about this: Suppose all columns have full stacks eventually. Let's consider the following: define for column j, the sorted initial y values. Let's think about the timeline of removals: removal at times T_1 < T_2 < ... Each removal takes the bottom block of each column.

Claim: The process is: after removal #r, the state of column j is: the blocks y_{r+1}, ..., y_k compacted... not exactly, since falling takes time.

Hmm. Let me think about the settle times more carefully.

Let's define the process where each column's blocks fall. Actually, here's a thought: consider the "effective" positions. Since falling is one cell per step and removals happen simultaneously in all columns, maybe we can define things in terms of "rank" and "virtual settle time".

Let's think about it as: block at rank r in column j (sorted by initial y). Its position over time. Before any removal in its column: position at time t (after t steps) = max(r, y_r - t)? Hmm, no. Let's think: block r falls until it lands on block r-1 which has settled at row c_{r-1}(t) at time t. Where c_j(t) = position of rank-j block at time t = max(j, y_j - t)? Let's check: block 1: position = max(1, y_1 - t). Block 2: position = max(2, y_2 - t, c_1(t) + 1) = max(2, y_2 - t, max(1,y_1-t)+1) = max(2, y_2 - t, y_1 - t + 1) = max(2, y_2-t, y_1-t+1). Hmm, and generally c_r(t) = max(r, max_{j<=r}(y_j - t + r - j)) = max(r, max_{j<=r} (y_j - j) - t + r).

That's before removals. After a removal (rank 1 block removed), ranks shift: block that was rank 2 becomes rank 1, etc. But the positions don't just shift; the removed block's position... Let's just say after removal, block with old rank r becomes rank r-1 and continues falling from its current position.

Hmm, this is getting complicated but maybe there's a neat characterization.

Let me think about the structure: after removal #r (the r-th removal), the bottom block of each column is removed. Column j's blocks y_1..y_k: after r removals, blocks y_1..y_r are gone (assuming they were the bottom ones — yes, removals always remove the bottom block). The remaining blocks are y_{r+1}..y_k, and they will settle to rows 1..k-r.

Question: at which times are removals possible? Removal happens when all columns have a block at row 1.

Let's compute, for column j, the time when its "current bottom block" (after r removals) settles at row 1.

Let's define: after removal #r, the bottom block is y_{r+1}. When does it reach row 1?

Hmm. Let's think recursively. Let's define the settle time of the block that is at rank 1 after r removals.

Alternatively, let's think about total "flow". Let's think of a simpler equivalent: think of column j as a sequence of blocks and time.

Idea: Let's think of "the column j blocks are at positions p_1(t) <= p_2(t) <= ... and each falls at rate 1 per step until blocked". This is like a "queue".

Alternative approach — think of it in terms of a transformed coordinate. Hmm.

Let me try a different framing: think of the total number of removals R that happen over all time. The process stops when some column becomes empty (all its blocks removed) — actually no, it stops when some column has no block at row 1, which happens when the column becomes empty. Once a column is empty, no more removals ever. So R = min over columns of (number of blocks needed to empty it)? Not exactly — the process stops when the min-height column becomes empty.

Actually more precisely: removals stop when some column becomes empty. Let's say column j has k_j blocks. The process ends after min_j k_j removals? Hmm, when column j has had k_j removals, it becomes empty (all blocks removed). So the process ends after the (min_j k_j)-th removal... but careful: is it possible that a column becomes "temporarily empty" at row 1 while having blocks above? No—if a column has blocks, and the bottom one is removed, the next one falls, taking some time. During that time, row 1 in that column is empty, so no removal happens until it settles at row 1. So removals are spaced out.

So: total removals = min_j k_j where k_j = number of blocks in column j? Hmm, not quite: the process stops at the moment when a column becomes empty. Before that, all columns have >= 1 block, but do all columns have a block at row 1 at the same time repeatedly?

Let's see: column j's blocks settle at rows 1, 2, .... After r removals, if column j has at least r+1 blocks, then eventually a block reaches row 1. The time it takes might differ per column. Removals happen when ALL columns have a block at row 1 simultaneously.

Let's define f_j(r) = the time (step number) when column j's (r+1)-th block settles at row 1 after r removals. Then removal #(r+1) happens at time max_j f_j(r) + 1? Something like that. Let's carefully define.

Let me re-derive: removal at step t requires S_{t-1} (state after t-1 steps) has all columns with a block at row 1. Then removal happens at step t, and the falling in the same step t brings everything down.

Let me define F_j(r) = the earliest step time T such that in state S_T, column j has a block at row 1 and exactly r removals have occurred in total (as of step T... careful: the removal at step T happens at start).

Hmm, let's define more carefully with a concrete recursive computation.

Let's think about column j's blocks and their rows over time, given the sequence of removal times R_1 < R_2 < ... (global times, same for all columns).

Column j blocks: y_1 < y_2 < ... < y_k initially.

Let's track position of block r at time t. Between removals, blocks fall one cell per step until they land.

Hmm, key: I wonder whether there's a simpler invariant. Let's think about the "potential" of a column: define for column j, sorted y's. Consider the quantity y_r - r for rank r. Hmm.

Let's think about it differently: consider the "water level" analogy. Hmm.

Alternative: Let's think of each column as a pile of blocks with gaps, and think of time as follows: define d_r(t) = position of rank-r block at time t (before removal at that step). 

Claim: For a column with no removals yet, position of rank r at time t = max(r, max_{i<=r}(y_i - (t - i)))... = max(r, max_{i<=r}(y_i - i) + r - t).

Let's denote a_i = y_i - i (for i = 1..k). Note a_i can be anything. Then position of rank r = max(r, r - t + max_{i<=r} a_i) = r + max(0, A_r - t) where A_r = max_{i<=r} a_i. Interesting! So the position of rank r is r + max(0, A_r - t) where A_r = max_{i<=r} (y_i - i).

So all blocks with A_r > t are "in the air" with height offset A_r - t, and blocks with A_r <= t are settled at row r.

Nice. Now, the settle time of rank r block is t >= A_r.

Now after removals: at removal step, the bottom block (rank 1) is removed, and ranks shift. Let's see: before removal #1 at step R_1, the positions are r + max(0, A_r - R_1 - 1)... hmm, let's define state S_t.

S_t state: rank r at row r + max(0, A_r - t)? Let's verify: at t=0 (initial), position of rank r = y_r, and r + max(0, A_r - 0) = r + max(0, max_{i<=r}(y_i - i)). Hmm, is that equal to y_r? Not necessarily! E.g., y = (1, 5): a_1 = 0, a_2 = 3. A_2 = 3. At t=0, rank 2 should be at row 5, but formula gives 2 + 3 = 5. ✓. Another example: y = (1,2): a_1=0, a_2=0, A_2 = 0, formula: 2 + 0 = 2 ✓. y=(3,4): a_1=2, a_2=2, A_2=2, formula 2+2=4 ✓. y=(1,10): a_1=0,a_2=8, A_2=8 → 2+8=10 ✓. Hmm what about y = (2,3): a_1=1, a_2=1, A_2=1 → 2+1=3 ✓.

In general, rank r at t=0: r + max(0, max_{i<=r}(y_i - i)) . Since y_i >= i (as y's are distinct positive integers sorted, y_i >= i), a_i >= 0, so max is max_{i<=r}(y_i - i) and the formula gives r + max_i(y_i - i) = max_i (r + y_i - i) = max_i (y_i + (r-i)) >= y_r. Hmm, that's not necessarily y_r. E.g., y = (5, 6): a_1 = 4, a_2 = 4, A_2 = 4, formula for r=2: 2+4 = 6 = y_2 ✓. y=(1,2,10): a_1=0, a_2=0, a_3=7, A_3=7 → 3+7=10 ✓. Hmm, when would max_{i<=r}(y_i + r - i) > y_r? That needs y_i + r - i > y_r for some i < r, i.e., y_r - y_i < r - i. But y_r > y_i and both integers so y_r - y_i >= r - i. So y_r - y_i >= r-i, thus y_i + r - i <= y_r. Great, so max = y_r. Good, formula consistent at t=0.

So position of rank r at time t (with no removals) = r + max(0, A_r - t).

Now, at removal time R_1 (a step where removal occurs): the state before is S_{R_1 - 1}, rank r at row r + max(0, A_r - R_1 + 1). For all columns to have a block at row 1, we need rank 1 in every column at row 1: 1 + max(0, a_1 - R_1 + 1) = 1 → a_1 <= R_1 - 1, i.e., R_1 >= m_j + 1 for column j (a_1 = y_1 - 1 = m_j - 1). So R_1 >= max_j (m_j) + 1? Wait a_1 = y_1 - 1 where y_1 = m_j (min y in column j). So condition: m_j - 1 <= R_1 - 1 → R_1 >= m_j. Hmm let me redo: a_1 - R_1 + 1 <= 0 → R_1 >= a_1 + 1 = m_j. So R_1 >= max_j m_j = M. So the first removal is at step R_1 = M... 

Hmm, earlier I computed the removal at step M+1. Let me recheck. In S_{t}, rank 1 is at row 1 + max(0, a_1 - t) = 1 + max(0, m_j - 1 - t). That's row 1 when t >= m_j - 1. So in S_{m_j - 1}, column j's bottom block is at row 1. So the bottom row is full in S_{M-1} where M = max m_j. Then removal occurs at step M. Hmm, earlier I said block reaches row 1 after m_j steps. Let's check: block at y=2, at time 0.5 it's at row 2. Step 1: falls to row 1. So after 1 step it's at row 1, and m_j = 2. m_j - 1 = 1 step ✓. OK so I made an off-by-one earlier. Fine: R_1 = M = max_j m_j.

Hmm wait, but is that right — the block at row y falls one cell per step, reaching row 1 after y-1 steps. Yes.

Now after removal at step M: rank 1 removed; ranks shift. Let's compute the new state. In S_{M-1}, rank r at row r + max(0, A_r - M + 1). After removing rank 1 and falling in step M: the new rank r' = r - 1 corresponds to old rank r = r'+1. Its position after removal: it's at old position (possibly one above), then falls.

Let's compute: old rank r+1 at row (r+1) + max(0, A_{r+1} - M + 1). After removal of rank 1, hmm, the row indices: removing the bottom block means everything above... in the actual grid, removing the bottom block leaves blocks where they are (the ones in rows >= 2), then they fall.

So new position of old rank r+1 after the fall in step M: it's at row (old row) - 1 at least, then continues falling. Let's define: new rank s = r (for old rank r+1). Position after removal but before fall: (r+1) + max(0, A_{r+1} - M + 1) - 1 = r + max(0, A_{r+1} - M + 1). Then it falls: but in the same step M, the falling happens once. So after step M, position = r + max(0, A_{r+1} - M + 1) - 1? Hmm no. Let's be careful.

Within step M: (a) remove bottom block from each column; (b) each block falls one cell if possible (processing bottom to top). The result: after step M, what's the position?

Let's compute for a single column. Before step M: positions p_r = r + max(0, A_r - (M-1)) for r=1..k. After removing block at rank 1: blocks are at positions p_2, p_3, ..., p_k. Then fall one cell each (if not blocked / at bottom). Since falling one cell each is exactly what "fall" does, and blocks are ordered with gaps >= 1 (they're distinct positions with at least 1 gap? p_1 < p_2 < ...? p_r = r + max(0, A_r - M + 1); since A_r >= A_{r-1}, p_r >= p_{r-1} + 1, yes strictly increasing). So after removing p_1 and falling one cell each: new positions p_r - 1 for r >= 2. But wait, the bottom-most block p_2 - 1: if p_2 - 1 = 1 it's fine; if p_2 - 1 > 1, it falls (allowed since falling one cell is allowed if cell below is empty — yes it is). But could a block "fall more than one cell" in one step? No, only one cell per step.

Hmm, but there's a subtlety: after removal and falling, could blocks overlap? p_r - 1 for r>=2 gives strictly increasing positions with p_2 - 1 >= 1. So no overlap. Good.

So new position of new rank s (old rank s+1): p_{s+1} - 1 = (s+1) + max(0, A_{s+1} - M + 1) - 1 = s + max(0, A_{s+1} - (M - 1)).

Interesting! So the new state is: new rank s at row s + max(0, A_{s+1} - (M-1)). Compared to the "no removal" formula with a shifted time parameter.

Hmm, let's define things in terms of a general formula. Let me hypothesize: after r removals, at time t, rank s position = s + max(0, B - t) for some adjusted quantities? Let's test with a simple example.

Let me try to find a clean formulation. Let's define for column j: the sorted initial positions y_1 < ... < y_k. Define A_r = max_{i <= r}(y_i - i) for r = 1..k, and A_r = -inf for r > k (meaning settled/absent).

Hmm, after r removals, we remove ranks 1..r. What is the position formula?

Let's compute by induction. After removal #1 at time R_1 = M, positions: s + max(0, A_{s+1} - (M - 1)).

Let me define after r removals, at time t >= R_r, position of rank s = s + max(0, C^{(r)}_s - (t - \delta_r))? Let's compute the next removal time first.

After removal #1 at step M: at time t (state S_t, t >= M), position of rank s = s + max(0, A_{s+1} - M + 1 - (t - M))? Hmm, let me recompute. We found that after step M, rank s at row s + max(0, A_{s+1} - (M-1)). For subsequent steps t > M, the block falls further: position = max(s, s + max(0, A_{s+1} - M + 1) - (t - M)) = s + max(0, A_{s+1} - M + 1 - (t-M)) = s + max(0, A_{s+1} + 1 - t).

Check at t = M: s + max(0, A_{s+1} + 1 - M) — and we computed after step M: s + max(0, A_{s+1} - M + 1) ✓.

So after removal #1 at time M, rank s is at row s + max(0, A_{s+1} + 1 - t).

Compare to pre-removal formula: rank r at row r + max(0, A_r - t). So post-removal, rank s behaves like "A_{s+1} + 1" instead of A_s. Interesting.

So the next removal (removal #2) needs all columns' rank 1 at row 1: s=1: 1 + max(0, A_2 + 1 - t) = 1 → t >= A_2 + 1. So R_2 = max_j (A^{(j)}_2 + 1) = max_j max_{i<=2}(y_i - i) + 1.

Hmm interesting. Then after removal #2 at time R_2: state after step R_2: rank s at row s + max(0, A_{s+2} + 2 - R_2)? Let's verify the pattern: after removal #r at time R_r, rank s at row s + max(0, A_{s+r} + r - R_r) — hmm, let's verify with r=1: s + max(0, A_{s+1} + 1 - R_1) with R_1 = M = A_1 + 1 (where A_1 = max over columns of a_1 = M - 1). Then rank s at row s + max(0, A_{s+1} + 1 - A_1 - 1) = s + max(0, A_{s+1} - A_1). Hmm, that doesn't match what I derived (s + max(0, A_{s+1}+1-t) at time t=R_1=M=A_1+1 gives s + max(0, A_{s+1} + 1 - A_1 - 1) = s + max(0, A_{s+1} - A_1)). OK consistent. Fine.

Let me redo the derivation for general r using the pattern.

Postulate: before removal #r (i.e., in states S_t for t in [R_{r-1}, R_r - 1]... hmm, careful — the state changes as blocks fall during that interval), rank s is at row s + max(0, \tilde{A}^{(r-1)}_s - t) where \tilde{A}^{(0)}_s = A_s and after removal #r the "A" index shifts.

Let's re-derive properly. Claim: For t in the interval where the last removal was at time R_{r-1} (or start), positions are p_s(t) = s + max(0, B_s - t) for some constants B_s per column (independent of t).

Base: r=0 (no removals): p_s(t) = s + max(0, A_s - t) ✓ (verified above for t=0 and derived for all t).

Inductive step: Suppose before removal #r at time R_r, positions are p_s(t) = s + max(0, B_s - t) for t <= R_r - 1 hmm, and specifically at state S_{R_r - 1}: p_s = s + max(0, B_s - R_r + 1).

During step R_r: remove rank 1 block, then fall one cell. New positions: q_s = p_{s+1} - 1 = (s+1) + max(0, B_{s+1} - R_r + 1) - 1 = s + max(0, B_{s+1} - R_r + 1).

For subsequent times t >= R_r: q_s(t) = max(s, q_s - (t - R_r)) = s + max(0, B_{s+1} - R_r + 1 - t + R_r) = s + max(0, B_{s+1} + 1 - t).

So new B'_s = B_{s+1} + 1. 

So B^{(r)}_s = B^{(0)}_{s+r} + r = A_{s+r} + r (for r <= k, with A_{s+r} defined as... for s+r > k, there are no blocks).

And the removal time R_r = the earliest t such that all columns have rank 1 at row 1 in S_{t-1}: p_1(t-1) = 1 → B^{(r-1)}_1 - (t-1) <= 0 → t >= B^{(r-1)}_1 + 1. So R_r = max_j (B^{(r-1), (j)}_1 + 1) = max_j (A^{(j)}_{r} + r - 1) + 1 = max_j (A^{(j)}_r + r).

Since R_r must also be > R_{r-1}, which should hold automatically? Let's assume.

Also, removal #r requires that column j still has blocks: column j has at least r blocks remaining... Actually, if column j has fewer than r blocks (i.e., k_j < r), then column j is empty at that point and the removal can't happen — the process stops. Also, the process could stop earlier if some column becomes empty. Let's define: the process ends after R_r removals where r = min_j k_j. Because after r = min_j k_j removals, some column becomes empty, so no more removals.

Hmm wait, but we also need to double check: what if column j has fewer blocks than needed such that at time R_r, column j is already empty? Then removal stops. So the total number of removals is min_j k_j.

Hmm, but careful: does the process necessarily stop exactly at min_j k_j removals? Column j becomes empty after k_j removals. The process stops at the first time a column is empty. So yes, total removals = min_j k_j = R_total. But also we need to double check that R_r is well-defined and increasing, and that no column "runs out" of blocks in a way that... Well if all columns have >= r blocks before removal r, fine.

Hmm, wait. But there's a subtlety with the falling formula when a column has gaps due to the initial configuration. Let me re-examine: p_s(t) = s + max(0, A_s - t) with A_s = max_{i<=s}(y_i - i). This assumed blocks fall freely. I verified at t=0 that p_s(0) = y_s requires y_r - y_i >= r - i for i<r, true. And the falling dynamics: block s falls at rate 1 per step unless blocked by block s-1 or the floor. p_s(t) = max(s, p_{s-1}(t) + 1, y_s - t). Let's check with formula: s + max(0, A_s - t) vs max(s, (s-1) + max(0, A_{s-1} - t) + 1, y_s - t).

- s ✓ term.
- (s-1) + max(0, A_{s-1}-t) + 1 = s + max(0, A_{s-1} - t) <= s + max(0, A_s - t) ✓ (since A_{s-1} <= A_s).
- y_s - t: need y_s - t <= s + max(0, A_s - t) = max(s, s + A_s - t). Since A_s >= y_s - s, s + A_s - t >= y_s - t ✓. And s >= y_s - t? Since y_s <= ... hmm, y_s - t <= s iff t >= y_s - s. Since A_s >= y_s - s, if max(0, A_s - t) = A_s - t >= 0 then t <= A_s, but we need t >= y_s - s; hmm. If A_s - t = 0, i.e., A_s <= t, then s + 0 = s and we need y_s - t <= s, i.e., t >= y_s - s. Since A_s >= y_s - s and A_s <= t, we get y_s - s <= t ✓. 

But wait, this recursion assumed p_{s-1}(t) is the position of block s-1 at time t and block s lands one above. But this is the "falling" recursion for one step: p_s(t) = max over "falls freely" or "rests on p_{s-1}(t)+1". Actually the exact dynamic is: p_s(t) = max(1?, ...) — the standard: a block falls at most 1 per step, so p_s(t) >= p_s(t-1) - 1, and p_s(t) <= p_s(t-1). Combined with resting conditions: p_s(t) = max(p_s(t-1) - 1, s, p_{s-1}(t) + 1). Hmm, but the formula p_s(t) = max(s, y_s - t, p_{s-1}(t)+1) — is it consistent with p_s(t) >= p_s(t-1) - 1? Let's trust the physics: the closed form for the falling with stacking is p_s(t) = max(s, max_{i<=s}(y_i - (t - (s - i))) ) hmm, that's max(s, max_{i<=s}(y_i - t + s - i)) = s + max(0, A_s - t) if A_s - t >= 0; if A_s - t < 0 then p_s = s. But the correct formula should be p_s(t) = max(s, max_{i<=s}(y_i - t + s - i)) — when A_s - t < 0, then max_i(y_i + s - i) - t < s, so max(s, ...) = s ✓. Yes consistent.

Good. So the formula p_s(t) = s + max(0, A_s - t) is correct for the no-removal case, and the induction gives: after r removals, B^{(r)}_s = A_{s+r} + r, and removal times R_r = max_j(A^{(j)}_{r} + r) — hmm wait, R_r = max_j (B^{(r-1),j}_1 + 1) = max_j (A^{(j)}_{r} + (r-1) + 1) = max_j(A^{(j)}_r + r). ✓.

Also note R_r should be increasing in r: A^{(j)}_{r} is non-decreasing in r, so A^{(j)}_r + r is strictly increasing ✓.

But hold on: is R_r really achievable, i.e., at time R_r - 1 all columns have a block at row 1 with all columns having >= r blocks? We need k_j >= r for all j, i.e., r <= min_j k_j = K. And R_r for r <= K.

Hmm, but also, there's a subtlety: at time R_r - 1, is the column j's rank-1 block at row 1? We have p_1(t) = 1 + max(0, B^{(r-1)}_1 - t) where B^{(r-1)}_1 = A^{(j)}_r + r - 1. At t = R_r - 1: B^{(r-1)}_1 - t = A^{(j)}_r + r - 1 - R_r + 1 = A^{(j)}_r + r - max_j(A^{(j)}_r + r) <= 0 ✓ (with equality for the maximizing column). So yes, at time R_r - 1 all columns have rank-1 at row 1. And R_r is the earliest such time since for t = R_r - 2, the maximizing column has B - t = 1 > 0. ✓.

Great. So now we know all the removal times R_1 < R_2 < ... < R_K where K = min_j k_j, R_r = max_j (A^{(j)}_r + r), with A^{(j)}_r = max_{i<=r}(y^{(j)}_i - i) over the sorted y's of column j.

Now, the queries: does block A exist at time T + 0.5? Block A is removed at step R_r where r = its rank in its column (sorted by y). Because removals remove the bottom block, so the block of rank r is removed at removal #r (if r <= K; if r > K, the block is never removed since the process stops after K removals).

Wait: the process stops after K = min_j k_j removals. So blocks with rank r > K in any column are never removed.

Hmm, but careful: removal #r removes rank r from every column. So block of rank r in column j is removed at time R_r if r <= K, else never.

So the answer: block A with rank r in column j: it is removed at time R_r if r <= K. Otherwise it survives forever.

So query (T, A): answer Yes iff r > K, or T < R_r. Wait, "exists at time T + 0.5" means after T steps, i.e., state S_T. Block removed during step R_r, so it's gone in S_{R_r} and later. So exists iff T < R_r, i.e., T <= R_r - 1.

Let's verify with sample 1: W=3. Column 1: blocks 1 (y=1), 2 (y=2) → k_1=2, sorted y = [1,2], A_1 = 1-1 = 0, A_2 = max(0, 2-2) = 0. Column 2: blocks 3 (y=2), 5 (y=3) → sorted [2,3]: A_1 = 2-1=1, A_2 = max(1, 3-2)=1. Column 3: block 4 (y=2) → A_1 = 1, and k_3=1.

K = min k_j = 1 (column 3). So only 1 removal: R_1 = max_j (A^{(j)}_1 + 1) = max(0+1, 1+1, 1+1) = 2. ✓ matches my earlier simulation (removal at step 2 of blocks 1, 3, 4).

Queries: (T=1, A=1): block 1 rank 1, r=1 <= K=1, R_1 = 2, T=1 < 2 → Yes ✓. (1,2): block 2 rank 2 > K=1 → never removed → Yes ✓. (2,3): r=1, R_1=2, T=2 >= 2 → No ✓. (2,5): block 5 rank 2 > K → Yes ✓. (3,4): block 4 rank 1, R_1=2, T=3 >= 2 → No ✓. (3,5): Yes ✓.

Sample 2: W=2. Column 1: blocks 1 (y=1), 3 (y=2) → k=2, A_1 = 0, A_2 = max(0, 0) = 0. Column 2: block 2 (y=1) → A_1 = 0, k_2=1. K = 1. R_1 = max(0+1, 0+1) = 1. So removal #1 at step 1 removes blocks 1 and 2 ✓ (matches simulation). Blocks with rank > 1 never removed: block 3 (rank 2 in column 1) never removed ✓.

Queries: (1,1): r=1 <= K=1, R_1=1, T=1 >= 1 → No ✓. (1,2): No ✓. (1,3): r=2 > K → Yes ✓. (2,3): Yes ✓.

All match.

Also handle the case where some column is empty: then K = 0, no removals, all blocks survive → all Yes.

Wait, but W <= N and each column might be empty. K = min over all W columns of k_j. If any column is empty, K = 0, so no removals. ✓.

Now, complexity: N, Q up to 2e5. We need for each block its rank r in its column and column's k. And R_r for r = 1..K. Then for query (T, A): if r > K → Yes; else Yes iff T < R_r.

Computing A^{(j)}_r for all j and r: total sum of k_j = N. A^{(j)}_r = running max of (y_i - i). R_r = max_j (A^{(j)}_r + r) = r + max_j A^{(j)}_r. So we need, for each r, M_r = max_j A^{(j)}_r (over columns with k_j >= r). Then R_r = M_r + r.

We can compute this by grouping blocks by rank: for each rank r, the set of blocks with that rank; A^{(j)}_r for block with rank r in column j. Then M_r = max over those blocks of (y - r). We compute M_r for r = 1..K. Then R_r = M_r + r.

Then answer queries.

Note: R_r could be large (up to 1e9), fine.

Edge: A^{(j)}_r is defined only if k_j >= r. So M_r = max over blocks of rank r of (y - r). Since every block of rank r corresponds to column j with k_j >= r, and each such column contributes exactly one block of rank r. So M_r = max_{blocks with rank r} (y - r) ✓.

Implementation:
- Read N, W.
- cols = dict mapping X -> list of (Y, index).
- Sort each column's Y's, assign rank.
- K = min over j in 1..W of len(col j) (columns with no blocks → 0).
- For r in 1..K: M_r = max over blocks with rank r of (y - r).
- R_r = M_r + r.
- For query (T, A): r = rank of A, if r > K → Yes else Yes iff T < R_r.

Let me double check the removal timing definition once more with a trickier example where a column has gaps and removals happen.

Example: W=1, single column with blocks at y=1, y=3. k=1, A_1 = 0, A_2 = max(0, 3-2) = 1. K = min k = 1 (only column). R_1 = A_1 + 1 = 1. So at step 1, the bottom block (y=1) is removed. Let's simulate: t=1: bottom row filled? Row 1 has block at (1,1) → yes (W=1 so the row is filled). Remove it. Then fall: block at y=3 falls to y=2. So at time 1.5, block 1 is gone, block 2 at (1,2) ✓. Then t=2: row 1 empty → nothing. Correct.

Another example: W=2, column 1: y=1, y=5; column 2: y=2. k_1=2, k_2=1, K=1. A^{(1)}_1 = 0, A^{(1)}_2 = max(0, 3) = 3. A^{(2)}_1 = 1. R_1 = max(A^{(1)}_1, A^{(2)}_1) + 1 = max(0,1)+1 = 2.

Simulate: t=1: row 1 has block in col1 (y=1) but col2 empty → not full. Fall: block (2,2) → (2,1); block (1,5) → (1,4). State S_1. t=2: row1: col1 ✓, col2 ✓ → full. Remove both: block at (1,1) removed, block at (2,1) removed. Then fall: block at (1,4) → (1,3). S_2: block (1,5) now at (1,3) — wait it was at (1,4) in S_1, then falls to (1,3). So at time 2.5, only block (1,5) remains at row 3 ✓ (per formula: after removal, rank 1 = old rank 2, position = 1 + max(0, B'_1 - t) with B'_1 = A_2 + 1 = 4; at t=2: 1 + max(0, 4-2) = 3 ✓).

Then t=3: row 1 empty (col 2 empty) → stop.

Great.

Now let's double check the formula for blocks that are never removed and their positions — not needed since we only care about existence.

One more consideration: the problem says "if the entire bottom row is filled with blocks, then all blocks in the bottom row are removed". Since blocks never move horizontally, my model holds.

Hmm, wait. But there's an important subtlety I want to re-examine: the falling step. "For each remaining block, in order from bottom to top, perform: if the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing. Otherwise, move the block one cell downward." Processing from bottom to top means each block moves at most one cell down, and it can't pass through the block below. So it's the standard compaction. ✓.

But wait — there's a subtlety in the ordering within a column: processing from bottom to top, a block moves down if the cell below is empty. Since we process bottom-to-top, block s-1 has already moved down (if it could), so block s sees the updated position. This gives exactly the falling dynamics I modeled. ✓.

Hmm, but also there's a subtlety across columns—no interaction. ✓.

Now about the potential issue: what if a column has blocks and after removal it's empty, but other columns still have blocks — then bottom row not full → stop. ✓ K = min k_j.

Hmm, one more: what if the process would have removals where a column's rank-1 block hasn't yet settled? We computed removal times correctly using the closed form.

Wait, but I should double check the case where a column becomes empty mid-way. E.g., column j has k_j blocks; the process stops after K = min k_j removals. But suppose two columns tie at K. Fine.

But here's a subtle thing: what if a column has k_j blocks but the removal #r happens at time R_r > ... and the column's rank-r block exists. Yes all columns have >= K blocks for r <= K, so all ranks 1..K exist in every column.

So the answer: block A with rank r in column c: removed iff r <= K and T >= R_r.

Now let's also double-check with a scenario where removals occur multiple times.

Example: W=1, column with y = 1, 2, 3 (blocks stacked). k=3, K=1 (min over 1 column = 3? No, only one column, so K = k_1 = 3). A_1 = 0, A_2 = max(0, 0) = 0, A_3 = 0. R_r = 0 + r = r. So removals at steps 1, 2, 3. Simulate: t=1: row1 full (block y=1) → remove. Fall: block y=2 → y=1, block y=3 → y=2. S_1: heights 2. t=2: row 1 filled → remove. Fall. S_2: 1 block. t=3: remove last. S_3: empty. ✓.

Another: W=1, column y = 1, 3 (gap). k=2, K=2. A_1 = 0, A_2 = 1. R_1 = 1, R_2 = 2. So both blocks removed by step 2. Simulate: t=1: remove (1,1). Fall: (1,3) → (1,2). S_1. t=2: row1 empty → nothing happens! Hmm, that contradicts R_2 = 2.

Wait, K = min_j k_j = k_1 = 2. But after removal #1, the column has 1 block at row 2. At step 2, row 1 is empty → no removal. Then it stays at row 2 forever. So R_2 doesn't exist!

Ah, I see the issue. The formula R_r = max_j(A^{(j)}_r + r) is valid only if... hmm. Let's recheck: with one column, R_2 = A^{(1)}_2 + 2 = 1 + 2 = 3? Let me recompute: A^{(j)}_r for r=2: A_2 = max(y_1 - 1, y_2 - 2) = max(0, 1) = 1. R_2 = A_2 + 2 = 3. I mistakenly wrote R_2 = 2. Let me redo: R_r = M_r + r where M_r = max_j A^{(j)}_r. R_1 = 0 + 1 = 1, R_2 = 1 + 2 = 3.

Simulate again: t=1: remove block at (1,1). Fall: (1,3)→(1,2). S_1: block at row 2. t=2: row 1 empty → nothing. Fall: nothing. S_2: block at row 2 still (it can't fall since row 1... wait, row 1 is empty! The block at row 2 should fall to row 1!

Oh no. I think I messed up. Let's re-simulate: after removal at t=1, the block originally at y=3 is at y=2 (moved from 3 to 2). At t=2: bottom row is empty; the block at row 2 falls to row 1. So S_2: block at row 1. t=3: bottom row filled → remove. So R_2 = 3 ✓. 

And using the formula: after removal #1 at R_1=1, rank 1 (old rank 2) at row s + max(0, B'_1 - t) = 1 + max(0, A_2 + 1 - t) = 1 + max(0, 2 - t). At t=1: 1+1 = 2 ✓. At t=2: 1+0 = 1 ✓. At t=3: row 1 filled at t-1=2 ✓, removal at step 3 ✓. Great, R_2 = 3 ✓. My formula holds; I just made an arithmetic error before.

So all good.

Now, the K = min_j k_j logic: in the above, column 1 is the only column, k=2, so K=2 and both blocks get removed (at R_1=1 and R_2=3) ✓.

Another check: W=2, col1 has 1 block, col2 has 3 blocks. K = 1. So only one removal: R_1 = max(A^{(1)}_1, A^{(2)}_1) + 1 = max(y^{(1)}_1 - 1, y^{(2)}_1 - 1) + 1 = max(min y over columns) = M. ✓ (first removal when all columns' lowest blocks reach row 1).

Great.

Now the algorithm:

1. Read N, W.
2. For each block i, store (X_i, Y_i).
3. Group by X: for each column, sort Y values, assign ranks 1..k.
4. K = min over columns 1..W of count (0 if any empty).
5. For r = 1..K: M_r = max over all blocks with rank r of (Y - r). Note: every column with k_j >= r has exactly one block with rank r. Since K = min k_j, all W columns have k_j >= K >= r for r <= K. So M_r is well-defined over all W columns.
6. R_r = M_r + r.
7. Query (T, A): r = rank[A]; if r > K: Yes; elif T < R_r: Yes; else No.

Wait: T < R_r means exists. T >= R_r means removed → No.

Hmm, but careful: is it possible that R_r computed as above is not the actual removal time because a column's rank-r block would have to be "the bottom" — yes it is by definition.

Edge: what if K = 0 (some column empty)? Then all r >= 1 > 0 = K → all Yes ✓.

Implementation details for efficiency: N up to 2e5, fine.

Let me write the code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx+=1
    W = int(data[idx]); idx+=1
    Xs = [0]*N
    Ys = [0]*N
    cols = [[] for _ in range(W+1)]
    for i in range(N):
        x = int(data[idx]); idx+=1
        y = int(data[idx]); idx+=1
        Xs[i] = x
        Ys[i] = y
        cols[x].append(y)
    # ranks
    rank = [0]*N
    K = None
    counts = [0]*(W+1)
    for x in range(1, W+1):
        lst = cols[x]
        lst.sort()
        counts[x] = len(lst)
        if K is None or len(lst) < K:
            K = len(lst)
    # assign ranks: need mapping from (x,y) to rank
    # build dict per column
    # simpler: for each column, iterate over blocks with that column
    col_blocks = [[] for _ in range(W+1)]
    for i in range(N):
        col_blocks[Xs[i]].append(i)
    for x in range(1, W+1):
        lst = cols[x]  # sorted y
        bl = col_blocks[x]
        # bl sorted by y
        bl.sort(key=lambda i: Ys[i])
        for r, i in enumerate(bl, 1):
            rank[i] = r
    # M_r
    # for r in 1..K: M_r = max over blocks with rank r of (Y - r)
    best = [0]*(K+2)
    # compute max of (Y - rank) grouped by rank
    maxdiff = {}
    for i in range(N):
        r = rank[i]
        if r <= K:
            v = Ys[i] - r
            if v > maxdiff.get(r, -1<<60):
                maxdiff[r] = v
    R = [0]*(K+2)
    for r in range(1, K+1):
        R[r] = maxdiff[r] + r
    Q = int(data[idx]); idx+=1
    out = []
    for _ in range(Q):
        T = int(data[idx]); idx+=1
        A = int(data[idx]); idx+=1
        r = rank[A-1]
        if r > K or T < R[r]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```

Careful with the case K = 0: then R array empty and all r > 0 = K → Yes. ✓

Also careful: when K=0, maxdiff empty, fine.

Hmm, wait. I want to double-check the claim that removals always remove the block of rank r in each column (rank w.r.t. initial y-order in that column). Since removals always remove the bottom-most remaining block, and blocks never change relative order within a column (they can't pass each other), yes, removal #r removes the block that was initially the r-th lowest in that column ✓ (as long as the column has such a block).

Also verify: does the process ever remove a block from a column when the column's rank-1 hasn't settled? No, by definition of "bottom row filled".

One more consideration: is it possible that the bottom row is filled but the blocks in the row include blocks at row 1 that came from... no.

Hmm, another subtle point: what if W columns, and one column is empty — then blocks never removed, but do blocks fall? Yes they fall but they still exist. So all "Yes" ✓.

Let me also reconsider the derivation of the position formula once more, in particular the induction step involving whether the "fall" in the removal step is properly accounted.

At step R_r: (a) remove bottom block from each column; (b) fall one cell each (bottom to top).

Before step: in S_{R_r - 1}, column j: rank s at row s + max(0, B^{(r-1)}_s - (R_r - 1)).

After removal of rank 1: blocks at rows (old positions of ranks 2,3,...). Then in step (b), each block falls 1 cell if possible. The block now at the bottom (old rank 2) is at row p_2 = 2 + max(0, B_2 - R_r + 1) >= 2 > 1 so it can fall ✓ (assuming p_2 - 1 >= 1 which holds since p_2 >= 2). Each other block falls 1 cell (cell below is empty since positions strictly increasing, after removal positions are p_2 < p_3 < ..., gaps >= 1, so each has an empty cell below) ✓. So new positions: p_{s+1} - 1 = s + max(0, B_{s+1} - R_r + 1) ✓.

Then for subsequent steps, the position is s + max(0, B_{s+1} + 1 - t) as computed ✓.

So B'^{(r)}_s = B^{(r-1)}_{s+1} + 1 ✓.

And B^{(0)}_s = A_s = max_{i<=s}(y_i - i) ✓.

So B^{(r)}_s = A_{s+r} + r ✓.

Removal #r+1 requires rank 1 at row 1 in S_{t}: 1 + max(0, B^{(r)}_1 - t) = 1 → t >= B^{(r)}_1 = A_{r+1} + r. So S_{A_{r+1} + r} has all columns' rank 1 at row 1 (need A^{(j)}_{r+1} + r <= t for all j → t = max_j A^{(j)}_{r+1} + r = M_{r+1} + r = R_{r+1}) ✓. So removal at step R_{r+1} = M_{r+1} + (r+1) ✓ matches R_r = M_r + r.

Great.

Now let me also handle potential issue: what if some column has more blocks but the min K is determined... fine.

Let me also double check M_r computation: M_r = max over columns j of A^{(j)}_r where A^{(j)}_r = max_{i<=r}(y^{(j)}_i - i). Note that this is NOT the same as max over blocks of rank r of (y - r)! Because A^{(j)}_r is the running max, which may be attained at a block of rank i < r.

Hmm! Important. A^{(j)}_r = max_{i <= r}(y_i - i) — the max could be attained at i < r. So M_r = max_j max_{i<=r}(y^{(j)}_i - i) = max over all blocks with rank <= r of (y - rank). So I should compute prefix maxima!

Let me redo: M_r = max_{i<=r} (over columns) of (y_i - i) = max over all blocks of rank <= r of (y - rank).

So compute d_r = max over blocks with rank exactly r of (y - r), then M_r = max(d_1, ..., d_r) — prefix max.

Let me verify with the earlier example: W=1, y = [1,3]. d_1 = 1-1 = 0, d_2 = 3-2 = 1. M_1 = 0, M_2 = max(0,1) = 1. R_1 = 0+1 = 1 ✓, R_2 = 1 + 2 = 3 ✓. Great, matches.

But actually, is A_r non-decreasing in r? A_r = max_{i<=r}(y_i - i) — yes non-decreasing by definition. And M_r = max_j A^{(j)}_r is non-decreasing ✓. So using prefix max of d is the same as computing per-column running max and taking max over columns. Both work; prefix max is simpler.

Hmm, but careful: R_r = M_r + r must be increasing (which it is since M_r non-decreasing and r increasing).

Let me re-verify sample 1 with prefix max: Column 1: y=[1,2]: d_1 = 0, d_2 = 0. Column 2: y=[2,3]: d_1 = 1, d_2 = 1. Column 3: y=[2]: d_1 = 1. K = 1. d_1 = max(0,1,1) = 1, M_1 = 1, R_1 = 2 ✓.

Sample 2: col1 y=[1,2]: d_1=0, d_2=0. col2 y=[1]: d_1=0. K=1, M_1=0, R_1=1 ✓.

Great.

Now, code efficiency: sorting N blocks by (x,y): we can sort indices. Use a single sort of pairs (x, y, index). Let's do:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); W = int(data[pos+1]); pos += 2
    xs = [0]*N; ys = [0]*N
    counts = [0]*(W+2)
    for i in range(N):
        x = int(data[pos]); y = int(data[pos+1]); pos += 2
        xs[i] = x; ys[i] = y
        counts[x] += 1
    # order blocks by (x, y)
    order = sorted(range(N), key=lambda i: (xs[i], ys[i]))
    rank = [0]*N
    cur = 0
    prev_x = -1
    # K = min count over 1..W
    K = min(counts[1:W+1])
    for i in order:
        if xs[i] != prev_x:
            cur = 1
            prev_x = xs[i]
        rank[i] = cur
        cur += 1
    # d_r
    d = [0]*(K+2)
    for i in range(N):
        r = rank[i]
        if r <= K:
            v = ys[i] - r
            if v > d[r]:
                d[r] = v
    # prefix max
    R = [0]*(K+2)
    run = -1 << 62
    for r in range(1, K+1):
        if d[r] > run: run = d[r]
        R[r] = run + r
    Q = int(data[pos]); pos += 1
    out = []
    for _ in range(Q):
        T = int(data[pos]); A = int(data[pos+1]); pos += 2
        r = rank[A-1]
        if r > K or T < R[r]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out))
main()
```

Note: `min(counts[1:W+1])` — if W could exceed N... constraint says W <= N, fine. counts array has size W+2 and indices 1..W used.

Sorting with a key lambda on 2e5 elements is fine.

Alternatively, sort a list of tuples: `order = sorted(zip(xs, ys, range(N)))` then process. Let's do something more efficient:

```python
blocks = sorted(zip(xs, ys, range(N)))
```
Then iterate: prev x tracking.

Let me finalize:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); W = int(data[p+1]); p += 2
    xs = [0]*N; ys = [0]*N
    counts = [0]*(W+2)
    for i in range(N):
        x = int(data[p]); y = int(data[p+1]); p += 2
        xs[i] = x; ys[i] = y; counts[x] += 1
    K = min(counts[1:W+1])
    blocks = sorted(zip(xs, ys, range(N)))
    rank = [0]*N
    cur = 0; prev_x = 0
    for x, y, i in blocks:
        if x != prev_x:
            cur = 1; prev_x = x
        rank[i] = cur
        cur += 1
    d = [0]*(K+2)
    for i in range(N):
        r = rank[i]
        if r <= K:
            v = ys[i] - r
            if v > d[r]:
                d[r] = v
    R = [0]*(K+2)
    run = -(1<<62)
    for r in range(1, K+1):
        if d[r] > run: run = d[r]
        R[r] = run + r
    Q = int(data[p]); p += 1
    out = []
    for _ in range(Q):
        T = int(data[p]); A = int(data[p+1]); p += 2
        r = rank[A-1]
        out.append("Yes" if (r > K or T < R[r]) else "No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```

This should be efficient enough.

Wait, one more consideration about K: K = min over columns 1..W of count. But what if W columns and a column index > W? Not possible since 1 <= X_i <= W.

Hmm, but there's an important nuance: what if the min column count column becomes empty only after... Let's reconsider: The process stops when a column becomes empty (no blocks at row 1 and no blocks at all — actually when a column has no block at row 1, the bottom row isn't filled, and blocks never move horizontally, so that column stays empty forever, and no more removals ever). A column becomes empty after k_j removals. So the total removals = min_j k_j = K. ✓ And R_K is the last removal time. ✓

But hmm, one thing: could a column temporarily have no block at row 1 but still have blocks above (i.e., in between removals)? Yes! For example, after a removal, the column's new bottom block takes some steps to reach row 1. During those steps, the bottom row of that column is empty, so no removal happens. That's exactly what the R_r formula handles (waiting until the block settles at row 1). ✓ Good.

Let me test the logic on a trickier example manually.

Example: W=2. Column 1: y = [1, 2]. Column 2: y = [10, 11]. k_1 = k_2 = 2, K = 2.
d_1 = max(1-1, 10-1) = 9. d_2 = max(2-2, 11-2) = 9. M_1 = 9, M_2 = 9. R_1 = 10, R_2 = 11.

Simulate: blocks fall. Column 1: (1,1) at row1, (1,2) at row 2. Column 2: (2,10) at row 10, (2,11) at row 11. 
Steps 1..9: column 2's blocks fall: at t=9, (2,10) at row 1, (2,11) at row 2. Column 1 unchanged (already compacted).
Step 10: bottom row full → remove (1,1) and (2,10). Fall: (1,2)→(1,1), (2,11)→(2,1). S_10: 2 blocks.
Step 11: bottom row full → remove (1,2)... wait (1,1) which is block with y=2, and (2,1) with y=11. Then S_11 empty ✓ R_2 = 11 ✓.

Formula check for B: after removal #1 at step 10, column 1's rank 1 (old rank 2, y=2): position = 1 + max(0, B'_1 - t) with B'_1 = A_2 + 1 = max(y_1-1, y_2-2) + 1 = max(0,0)+1 = 1. At t=10: 1 + max(0, 1-10) = 1 ✓ (at row 1). Column 2: A_2 = max(10-1, 11-2) = 9, B'_1 = 10; at t=10: 1 + max(0, 10-10) = 1 ✓. Removal #2 at step >= max(B'_1) = 10... wait, R_2 requires t such that in S_{t-1}, all rank-1 at row 1: t - 1 >= max_j B'^{(1),j}_1 = max(1, 10) = 10 → t >= 11 ✓ R_2 = 11 ✓. 

Another test: W=2. Column1: y=[5], column2: y=[1,2,3]. k_1=1, K=1. d_1 = max(5-1, 1-1) = 4, R_1 = 5. Simulate: column 2's lowest block reaches row 1 at step 0 (already at y=1). Column 1's block at y=5 reaches row 1 at step 4. So at S_4, both at row 1. Step 5: remove both. Then column 2 has blocks at rows 2,3 → fall to 1,2 at step 5. S_5: 2 blocks. Then stop since column 1 empty ✓. R_1 = 5 ✓.

Another test with gaps: W=2, col1: y=[1, 100], col2: y=[2]. k_1 = 2, k_2 = 1, K = 1. d_1 = max(1-1, 2-1) = 1. R_1 = 2. Simulate: t=1: col1 has row1 block, col2 block at row 2 falls to row 1. S_1: col2 at row 1. t=2: bottom row full → remove col1's (1,1) and col2's (2,1). Then col1's (1,100) falls to (1,99). S_2. Then no more removals ✓. R_1 = 2 ✓.

Now, one more important check on the formula derivation: the claim p_s(t) = s + max(0, A_s - t) assumes blocks fall freely without any removal. But what if a block is at row 1 and doesn't need to move, etc.? Covered.

I'm fairly confident. Let me also consider a potential edge case: what if a block's rank r <= K but the removal time R_r — we need T < R_r for "Yes". Note at time T+0.5 the state is S_T. Block removed during step R_r → gone at S_{R_r}. So exists iff T <= R_r - 1 ✓.

Let's also double check the queries could have T up to 1e9 and R up to ~1e9 + something. Fine with Python ints.

Final code. Let me also use faster IO.

One concern: `sorted(zip(xs, ys, range(N)))` creates N tuples — fine for 2e5.

I'll finalize.
</thinking>

## Analysis

**Key observations:**

Blocks never move horizontally, so each column is independent (except that a removal requires **all** columns to have a block in row 1).

For a column with sorted initial rows $y_1 < y_2 < \dots < y_k$, let $A_r = \max_{i\le r}(y_i - i)$. Then before any removal, the block of **rank** $r$ sits at row $r + \max(0, A_r - t)$ (easy to verify: it's the falling-stacking closed form, and $y_r - y_i \ge r-i$ ensures correctness at $t=0$).

**Removal step:** if the bottom row is full, the bottom block of *every* column disappears and everything falls one cell. If before removal #r the rank-$s$ block sits at $s+\max(0,B_s-(t-1))$, then after removal #r (occurring at time $R_r$) the new rank-$s$ block (old rank $s+1$) sits at $s + \max(0, (B_{s+1}+1) - t)$.

So after $r$ removals: $B^{(r)}_s = A_{s+r} + r$.

Removal #$(r{+}1)$ needs every column's rank‑1 block at row 1 in $S_t$: $t \ge B^{(r)}_1 = A_{r+1} + r$, giving

$$R_r = \max_j\big(A^{(j)}_r\big) + r = M_r + r,\qquad M_r=\text{prefix max of } (y-\text{rank}) \text{ over blocks of rank} \le r.$$

**Stopping:** the process ends when some column becomes empty, i.e. after $K=\min_j k_j$ removals. So a block whose rank in its column is $r$ is deleted exactly at step $R_r$ if $r\le K$, and never otherwise.

**Query (T, A):** answer *Yes* iff $\text{rank}(A) > K$ or $T < R_{\text{rank}(A)}$.

Verified against both samples (e.g. sample 1: $K=1$, $R_1=2$ → Yes, Yes, No, Yes, No, Yes).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); W = int(data[p+1]); p += 2
    xs = [0]*N; ys = [0]*N
    counts = [0]*(W+2)
    for i in range(N):
        x = int(data[p]); y = int(data[p+1]); p += 2
        xs[i] = x; ys[i] = y; counts[x] += 1
    K = min(counts[1:W+1])          # number of removals that ever happen
    blocks = sorted(zip(xs, ys, range(N)))
    rank = [0]*N
    cur = 0; prev_x = 0
    for x, y, i in blocks:
        if x != prev_x:
            cur = 1; prev_x = x
        rank[i] = cur
        cur += 1
    d = [0]*(K+2)
    for i in range(N):
        r = rank[i]
        if r <= K:
            v = ys[i] - r
            if v > d[r]:
                d[r] = v
    R = [0]*(K+2)
    run = -(1 << 62)
    for r in range(1, K+1):
        if d[r] > run:
            run = d[r]
        R[r] = run + r              # removal time of rank r blocks
    Q = int(data[p]); p += 1
    out = []
    for _ in range(Q):
        T = int(data[p]); A = int(data[p+1]); p += 2
        r = rank[A-1]
        if r > K or T < R[r]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```