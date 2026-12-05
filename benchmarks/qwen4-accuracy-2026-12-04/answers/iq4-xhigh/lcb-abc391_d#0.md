<thinking>
Let me think about this problem.

We have a grid with W columns, infinite rows. Blocks fall down. At each time step:
- If the entire bottom row (row 1) is filled with blocks (W blocks), remove them all.
- Then each block falls one cell if the cell below is empty.

Actually, the process: at each time step, first check if bottom row full → remove all blocks in bottom row. Then all blocks fall by one if possible (this is a simultaneous "fall by one" but done in bottom-to-top order which effectively makes each block fall until it rests... let's think).

Actually the description says: for each remaining block, in order from bottom to top: if the block is in the bottom row, or there is a block immediately below it, do nothing; otherwise move the block one cell downward. Since we process bottom to top, and each block moves down at most one cell... Hmm, with bottom-to-top ordering, a block above could move down into a cell that was just vacated? Let's think: bottom-to-top: block at row 1 doesn't move. Block at row 2: cell below is row 1 which is occupied (that block didn't move), so it doesn't move. So with bottom-to-top processing, each block moves at most one down and only if the cell below was empty and stays empty. Wait, but a block below could move down and leave its cell empty. Processing bottom to top: block at row 1 stays. Block at row 2: cell below (row 1) occupied → stays. So actually a block can only fall into an already-empty cell that was empty before. Hmm, that's equivalent to standard gravity: each block falls if cell below is empty (in the configuration at the start of the step). Processing bottom to top ensures each block moves at most once per step, into a cell that was empty at step start and... Actually if the block below is at row r, it will not move down (since processing bottom-to-top, block below row r moves only if the cell below it is empty, leaving row r empty). Then the block at r+1 sees row r as... hmm, the state is modified in place. Let's re-read: "For each remaining block, in order from bottom to top, perform the following: If the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing. Otherwise, move the block one cell downward."

So it's in-place modification. Processing bottom-to-top: block at row 1 → nothing. Block at row 2 → cell below (row 1) has a block → nothing. Block at row 3 → cell below (row 2) has a block → nothing. So actually each block falls only if there was a gap directly below it originally. Hmm, but consider blocks at rows 1 and 3 in a column. Block at row 1 stays. Block at row 3: cell below row 2 is empty → moves to row 2. So one cell per step, correct gravity behavior.

So it's standard Tetris-like falling: each column is a stack? No—blocks within a column always maintain their relative order and gaps, and blocks fall at 1 cell/step. Since blocks in a column never pass each other (bottom-to-top order prevents overtaking), and blocks in the same column: the y-coordinates... Actually, blocks in a column maintain relative vertical order. Within a column, blocks fall until they land on top of another block or the bottom.

Standard problem: AtCoder ABC ... This is ABC 297 or similar? Let me recall: "There is a grid with 10^9 rows and W columns" — This is AtCoder ABC 262? Hmm. Let me think about the known solution.

Known approach: Process blocks in order of falling: blocks fall in order of Y, tie-break by X? The classic problem is ABC "Tetrionino"? Let me think from scratch.

Key insight: Consider blocks sorted by Y (then some tie-break for same Y). Each block falls; the number of steps it takes before it "settles" relates to the count of blocks below it in its column plus blocks that will land beneath it... Hmm, but blocks below might be removed later.

Let's think about the process more concretely. Standard approach for this problem (I recall it's ABC 297 E? no). Let's search memory: "There is a grid with 10^9 rows and W columns" - AtCoder Beginner Contest 293 or "AGC"? Actually I recall this is ABC 297 F? Hmm.

Let me think about it independently.

Observation: Blocks never move horizontally. Removal happens only when the bottom row is fully occupied (all W cells in row 1 have blocks), at which point all W blocks in the bottom row are removed simultaneously.

So the structure: The whole configuration evolves; think of "settled" blocks. Let's think about how the state evolves: after enough time, blocks pile up.

Alternative view: consider each column as a stack of blocks sorted by Y. Blocks fall one per step. When does a block settle permanently (i.e., never move again)? A block stops when there's a block below it. Blocks below can be removed later when the bottom row fills.

Hmm, this is complicated. Let me think about the standard solution.

I recall the solution: For each block, determine the time at which it "dies" (is removed) if it is removed at all, and the time it lands. Then answer queries by comparing T with the death time / landing time.

Let's think about the sequence of events. The removal events happen at specific times. Let's think about it as: think of the process as a sequence of "fills". 

Let me think about this: The bottom row gets filled when W blocks arrive at row 1 at the same time... Actually blocks arrive at row 1 at various times. Hmm, but blocks fall at the same speed, and all blocks fall simultaneously. So the time for a block to reach the bottom depends on obstacles.

Let me think of a cleaner model. Let's define, for each block, its "resting" position over time. Consider the classic approach: sort blocks by Y ascending. Process blocks in order (this simulates the falling). Hmm.

Alternative known approach (I now recall this is AtCoder ABC 293 E? no). Let me just derive.

Let me think of the process in terms of "levels". Since all blocks fall at speed 1 simultaneously (each step, each block falls if it can), consider a block b at position (x, y). At time t, where is it? Without interactions, it would be at y - t. With interactions, blocks stack.

Consider the set of blocks sorted by Y. Let's think of "column stacks": In a column, blocks sorted by Y: y_1 < y_2 < ... < y_k. Each block falls; block i cannot go below min(y_i - t, (position of block i-1) + 1). Since blocks in a column keep their order and can't overlap, at time t the position of block i is min over j >= i of (y_j - (t - (j - i)))? Hmm, no: blocks stack from bottom: block i's position p_i(t) = min(y_i - t, p_{i-1}(t) + 1) where p_0 = -inf. So p_i(t) = min_{j>=i} (y_j - t + (j - i))... wait careful: p_i(t) = min_{j >= i} (y_j - t - (j - i))? Let's see: p_i(t) = min(y_i - t, p_{i-1}(t)+1) = min(y_i - t, y_{i-1} - t + 1, ...). Hmm that's wrong direction: p_{i-1} is below p_i. p_{i-1}(t) = min(y_{i-1} - t, p_{i-2}(t)+1). So p_i(t) = min(y_i - t, p_{i-1}(t)+1) ≤ min(y_i - t, y_{i-1} - t + 1, p_{i-2}(t)+2) ... = min_j (y_j - t + (i - j)).

Hmm, that seems wrong: p_i(t) = min_{j<=i} (y_j - t + (i-j))? Let's verify with 2 blocks in a column at y=1 and y=5. p_2(t) = min(5 - t, p_1(t) + 1) = min(5-t, min(1-t, ...)+1) = min(5-t, 2-t) = 2-t for t large... but that's negative. Actually the bottom block rests at row 1 and doesn't go below. Right, because the bottom row rule: "If the block is in the bottom row, ... do nothing." So p ≥ 1.

So p_i(t) = max(1, min_{j ≤ i} (y_j - t + (i - j)))? For y=1,y=5: p_2 = max(1, min(5-t, 1-t+1)) = max(1, 2-t) = 2 for t ≥ 2. Hmm, but block at row 1 stays at row 1, and block at row 5 falls: at t=1: 4, t=2: 3, t=3: 2, t=4: 1? But it can't occupy row 1 if block below at row 1 occupies it. So p_2 = 2 after 4 steps? Let's simulate: t=0: blocks at rows 1 and 5. Step 1: bottom row filled? only 1 block, W≥1... if W=1 then bottom row is full → removed. Let's take W=2 with another block elsewhere. Step: block at row 1 stays (bottom row), block at row 5 → row 4. t=1: rows 1, 4. t=2: rows 1, 3. t=3: rows 1, 2. t=4: block at row 2: below is row 1 occupied → stays. So p_2 = 2 forever. Yes matches.

OK so within a column, positions are determined. But removals complicate: when the bottom row fills up completely (all W columns have a block at row 1), all those W blocks are removed, and then everything falls again.

So the process: at each step, first remove full bottom row, then fall.

So the key: after a removal, blocks above fall into the bottom row again, etc.

Hmm, this is like a "queue" process. Let's think about the total number of blocks in the system: N ≤ 2e5. Each block is removed at most once. So each block has a "death time" (or never). We need to answer, for query (T, A): does block A exist at time T+0.5. Block A exists at time T+0.5 if it hasn't been removed before... but wait, removal happens at integer times. Let's define: at time t (integer), the removal happens (before falling). Then falling happens during the step. At time t+0.5 the configuration is after the fall of step t? Let's re-read the sample.

Sample 1: 5 blocks, W=3: (1,1),(1,2),(2,2),(3,2),(2,3). Queries: T=1 A=1 → Yes; T=1 A=2 → Yes; T=2 A=3 → No (block 3 disappears at time 2); T=2 A=5 → Yes; T=3 A=4 → No; T=3 A=5 → Yes.

Initial: column 1: rows 1,2; column 2: rows 2,3; column 3: row 2.

t=1: bottom row (row 1) has only block 1 → not full. Then fall: block1 at row 1 stays. Block2 (1,2): below (1,1) occupied → stays. Block3 (2,2): below (2,1) empty → moves to (2,1). Block4 (3,2): below (3,1) empty → moves to (3,1). Block5 (2,3): below (2,2) now empty (block 3 moved)... but processing order bottom-to-top: block 3 moves first (to (2,1)), then block 5 at (2,3): below is (2,2) which is now empty → block 5 moves to (2,2). Yes! So bottom-to-top ordering allows multiple falling into a "wave" — effectively all blocks fall one step. Good, it's standard gravity: everything falls one cell (if it can), and since blocks fall at the same speed, no overtaking occurs.

So at t=1 (after step 1): (1,1),(1,2),(2,1),(3,1),(2,2). Query T=1 A=3: at 1.5 → yes.

t=2: bottom row = row 1: blocks 1 (col1), 3 (col2), 4 (col3) → full (W=3) → remove blocks 1,3,4. Then remaining: block 2 at (1,2), block 5 at (2,2). Fall: block 2 → (1,1); block 5 → (2,1). So at t=2 after step: (1,1) block2, (2,1) block5. Query T=2 A=3 → No. Correct. T=2 A=5 → Yes. Correct.

t=3: bottom row: (1,1) block2, (2,1) block5, (3,1) empty → not full. No removal. Fall: nothing can fall (both at bottom). So at t=3: block 2 at (1,1), block 5 at (2,1). Query T=3 A=4 → No (dead). T=3 A=5 → Yes. Correct.

Good.

Now, we need an efficient algorithm. N, Q up to 2e5.

Known solution approach: I recall this problem is AtCoder ABC "Blocks" ... Let me think about the structure.

Think about it in terms of "each block's fall is constrained". Let's think about the process from the perspective of: at any time, the configuration consists of settled blocks (resting) and falling blocks. Actually, let's think in a different way: simulate using a priority/heap-based approach.

Alternative approach: think of the "arrival order". A block dies only as part of a bottom-row fill event. A bottom row fill event requires W blocks arriving at row 1 simultaneously (all at the same time). Hmm, all blocks in row 1 at the same time — that means they all reached row 1 at the same step.

Key: the blocks that fill the bottom row all reach row 1 at the same time. Since blocks fall at speed 1 and stack, when a group of blocks arrives... Hmm.

Let me think about this differently. Known editorial approach (I think this is ABC 297 or ABC 262 ... let me just derive an algorithm).

Idea: Simulate with a "time" pointer and events. Let's think about which blocks are in the bottom row at each moment. Since blocks fall one cell per step, a block's position at time t (before any removal at time t) is determined. Let's think about a simpler sub-problem: ignoring removals, each block's position is p_i(t) = max(1, min_{j ≤ i in column} (y_j + (i - j) - t)) using 1-indexed within column sorted by y ascending. Blocks reach the bottom at different times.

But removals change things: once blocks are removed, blocks above fall further.

Hmm, I think there's a neat characterization: The whole process is equivalent to: sort all blocks by Y (with tie-break by ... something), and treat them as a global sequence. Actually here's a thought: consider a global order of blocks by Y. The blocks fill from the bottom. Hmm.

Let me think about the structure: at any time, the "bottom row" is filled by blocks that are at row 1. When a bottom row fill happens, W blocks are removed. Then the blocks directly above (in each column) drop to row 1 at the next step... wait, they drop one cell per step. After removal at time t, at time t they fall: blocks at row 2 go to row 1. So the next bottom row is formed from blocks at row 2, but they must all be at row 2 at that moment. Hmm, blocks at row 2 at time t after fall will be at row 1 at t+1, but only if they could fall (they can, since the cell below is now empty). But blocks that were at row 3 move to row 2, etc. So after a fill+removal, the next layer at row 1 consists of the blocks that were at row 2 at time t (after fall). But some columns may not have a block at row 2 — then that column's bottom cell will be filled later by blocks falling from higher.

Hmm, so it's like: each column has a "stack" of blocks; the bottom block of each column's stack settles at row 1 (eventually), and the fill requires all W columns to have a block at row 1 simultaneously.

Let me think of it as a simulation with events where the time complexity is O((N+Q) log N).

Let me think about the known editorial. I'm fairly confident this is AtCoder ABC 297 F? Hmm. Let me think: "10^9 rows and W columns", "10^100 time". This might be ABC 293 Ex? Let me just think about the intended solution.

Intended solution idea (my guess): Sort blocks by (Y, X) or process by "levels". Compute for each block the time at which it dies (or infinity). The key claim: blocks are removed in batches of W, and the batches are determined by processing blocks in a specific order (like a "merge" of columns).

Let me think about a cleaner invariant. Claim: The configuration always has the property that in each column, blocks form a contiguous-ish structure? No, gaps exist (falling blocks).

Let's think about the dynamics as follows. Since all blocks fall at the same speed, consider the "free fall" positions. Define for block b a quantity d_b = "the number of blocks below it in the same column plus ..." hmm.

Alternative approach: think of each block's arrival time at row 1 in the absence of removals. Then removals accelerate.

Let me think of a simulation approach: We can simulate the process but only at event times (when something interesting happens: a removal, or a block reaching rest). Between events, things just fall.

Let me think about the structure of the process more carefully with the "settled" concept.

Observation: At any time, consider the set of blocks that are "at rest" (not going to move again unless something below them is removed). Hmm.

Let me think about the process in terms of "columns are independent except for synchronization". Since removal happens only when ALL columns have a block at row 1 simultaneously.

Let's define for each column c, the sequence of blocks in that column sorted by Y: they will fill up the column over time. In column c, at time t, the blocks that have arrived form a stack from row 1 upward (possibly with gaps above due to falling blocks). Actually, since blocks fall one per step and land on top, the settled portion of a column is a contiguous stack from row 1 up to some height, and blocks above are still falling (with gaps).

Wait, is that true? Blocks fall into the column: the first block falls to row 1 (if column was empty). The second block lands on top at row 2 once it catches up. So yes, in each column, the settled part is a contiguous stack from the bottom, and remaining blocks are falling above with possible gaps.

Hmm, but here's the thing: after a bottom-row removal in column c, the entire stack drops by... no, they fall one cell per step, so the stack remains contiguous. So each column's settled stack is contiguous from row 1 (after removal, the stack shifts down, still contiguous).

Wait, but after removal at time t, the stack in that column (minus the removed block) starts at row 2 (if it had height ≥ 2), and falls one per step to become contiguous again. So it stays contiguous, just lower. But the column may be momentarily shorter, allowing other columns' blocks... no, blocks don't move horizontally.

So: in each column, blocks are ordered by Y, and the settled stack occupies rows 1..h_c(t) where h_c(t) = number of settled blocks. Blocks in the column arrive one at a time in increasing Y order.

Now: the arrival time of the k-th block (in Y-order) in column c: it falls until it lands on top of the stack. If the stack has height h at the moment the block lands, it lands at row h+1.

Hmm, but the stack height changes over time due to removals.

Key simplification: consider the process as: each column has a "counter" of settled blocks. Blocks are added in Y order. When a block is added, it lands on top. Time of landing = time when the block reaches the top of the stack.

Let's define time. Let's think about a single column: blocks arrive with fall. Block with y-coordinate y: if nothing below (empty column) it reaches row 1 at time y-1. If the column already has blocks...

Actually let's define the "settle time" of each block: the time at which it lands (stops falling permanently, assuming no removal below it later).

Let me think about the whole thing as follows: sort all blocks globally by Y. Hmm, and there's a "water level" concept.

Let me consider the following approach: simulate the process in terms of "rounds". In each round, a set of columns get filled to row 1. Actually, let's think about the sequence of removal events:

Removal event k happens at time t_k, removing W blocks (one from each column, the bottom block of each column's stack). Between removal events, the stacks grow.

Claim: The bottom row fills only when all W columns have a block at row 1 at the same instant. Since blocks fall one cell per step, the block arriving at row 1 in column c at time t is the "next" block in that column's sequence.

Let's think about it as: for each column, define a function f_c(t) = height of the settled stack at time t. Then the bottom row is filled at time t iff f_c(t) ≥ 1 for all c (at the moment of checking, i.e., after the fall at time t-1... hmm, need care with timing).

Let me define timing precisely. Let state S_t = configuration right after the processing of step t (i.e., at time t+0.5, per the sample: at T=1, query about time 1.5 refers to state after step 1). Let's define:

State S_0 = initial. For t = 1, 2, ...: 
- if bottom row of S_{t-1}... hmm wait. Let's re-read: "At times t=1,2,…, the blocks are moved according to the following rules: If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed. For each remaining block ... move one cell downward."

So during step t: check the state at time t-0.5... hmm. Actually the state at "time t" is S_{t-1}? Let's define: at time t+0.5 we have state A_t. At time t (integer) the transition occurs: from state A_{t-1}, we remove the full bottom row and then fall, obtaining A_t. And "at time T+0.5" the state is A_T. Query answer: block A exists in state A_T.

But careful: the removal check is based on the state before falling (A_{t-1}). If the bottom row of A_{t-1} is full, remove, then fall.

Hmm, so a block that lands at row 1 at step t is in A_t at row 1; at step t+1 the bottom row might be full → removed. In sample: at t=1: A_0 = initial with block 1 at (1,1) but not full. A_1 has blocks 1,3,4 at row 1 → full! At step 2 we remove them. So they're gone from A_2. Query T=2 A=3 → No. ✓. And query T=1 A=3: block 3 is in A_1 → Yes ✓.

So: define death times. A block that is at row 1 in state A_{t} for full bottom row dies at step t+1, i.e., it exists at time (t+1)+0.5? No: it exists in states A_0..A_t, and not in A_{t+1} onwards. So query "does block exist at T+0.5" → answer Yes iff T ≤ t where t is the last state index it's in, i.e., T < death_step where death_step = t+1. Equivalently, block exists at T+0.5 iff T ≤ (death time - 1).

OK so let's now think about the algorithm.

Approach: simulate events. Let's think about how to compute, for each block, the time at which it lands at row 1 (or gets stuck).

Let me think about the "free fall" model with removals. Alternative: think of the process in terms of a global "time offset" per block.

Hmm, let me think about the known solution. I'll try to recall... This looks like AtCoder ABC 297 E? Let me think about "Chord"? Hmm.

Let me try a different angle: think of the problem in terms of "the number of blocks in the bottom row over time".

Simplification: Let's think about the process as follows. Since removals remove exactly W blocks (all of row 1) and happen simultaneously across columns, and blocks fall at speed 1...

Consider the "potential" idea: Let's assign each block a value φ = y - (number of blocks below it in its column) — no wait.

Let's think about the settled stack heights. Let h_c = number of settled blocks in column c at time t. The next block to be added to column c will land at row h_c + 1.

Claim: at time t, the state of column c is: settled stack of h_c blocks (rows 1..h_c), plus falling blocks above. A falling block in column c with free-fall target... 

Let's think about when the next block lands. Actually here's a cleaner way to think: consider the process as a whole and think about the "bottom row filling events". Between two consecutive removal events, each column gains some blocks.

Hmm, let me think about the total picture differently. 

Alternative clean idea: **Think of the process reversed / think of blocks as a global sequence sorted by Y, and the columns as a queue.**

Hmm, let's think about the case W=1: then every block is removed as soon as it's alone at row 1 (bottom row full = 1 block). Actually at time t, if the block is at row 1 in A_{t-1}, it's removed at step t. So a block with y = 1 is removed at step 1 (so it exists at T+0.5 for T=0 only, but T ≥ 1, so answer No for all queries). A block with y=2: at step 1 it falls to row 1, A_1 has it at row 1; step 2: removed. So exists at T=1 → Yes, T≥2 → No. Generally block with y dies at step y, exists for T ≤ y-1.

Now general W: The system is like W columns feeding a "conveyor".

Let me think about the following: **simulate with a heap and event-based approach**.

Let's define the state at integer time t (state A_t). We process events: removals and landings.

Alternative approach that I think is the intended one: 

For each block, compute the time at which it would "land at the bottom row" if there were no removals interfering... Hmm, but removals cause blocks to fall faster (they arrive earlier).

Let me think about the structure: Let's sort blocks by Y. Process blocks in increasing Y order. Hmm, blocks with the same Y in different columns all fall in parallel.

Let me think about the "arrival time" recursion. Define for block b in column c: it's the k-th block in column c (sorted by Y). Let a_b = time at which it lands (becomes part of the settled stack, i.e., stops moving down, assuming no later removal). Let h = height of column c's stack when it lands → it lands at row h+1.

Hmm, this couples across columns via removals.

Let me think about it as a flow: Consider the "row 1" cells. A removal happens when all W row-1 cells are occupied simultaneously.

Alternative idea: think of it as each column has an infinite supply of blocks and the process is like a "chip-firing"? Hmm.

Let me try yet another angle: Let's think about the process in terms of "levels" and note that blocks in the same "diagonal" arrive together? Since all blocks fall at the same speed, consider the diagonal quantity d = y + x? No...

Hmm, think about it: In the absence of removals, block positions are p_b(t) = max(1, min over blocks b' in same column with y_{b'} ≤ y_b of (y_{b'} + (rank difference) - t)). Actually p_b(t) = max(1, min_{b' in column, y_{b'} ≤ y_b} (y_{b'} + (k_b - k_{b'}) - t)) where k is the rank in the column.

Define for block b: q_b = min_{b' in column with y_{b'} ≤ y_b} (y_{b'} + (k_b - k_{b'})). Then p_b(t) = max(1, q_b - t). So without removals, block b reaches row 1 at time q_b - 1 (if q_b - 1 ≥ 0), and stays there forever (settling at row 1, blocking). Note q_b ≥ y_b ≥ 1 so q_b - 1 ≥ 0.

Now with removals: when blocks are removed from row 1, the blocks above can fall further. But wait — the formula p_b(t) = max(1, q_b - t) already accounts for stacking within the column. Removals only matter in that they free up space, but since p_b is already ≥ 1 and blocks stack from row 1, removals only allow... hmm, actually removals don't change the formula since the formula gives the minimum possible position (constrained by stacking). Wait, but the stacking constraint uses only blocks that are still present! If a block below is removed, the formula changes: q_b would be recomputed without the removed block, giving a smaller q_b, so the block falls further? No wait — if a block below is removed, then the block above falls to fill in. But in the "no-removal" formula, the block above would be resting on the removed block. So removal makes the block above fall further (down to a lower position than it would in the no-removal formula).

Hmm, but actually the "no-removal formula" already gives the position where blocks stack compactly. When a block is removed from row 1, the blocks above it were resting on it, and now they fall. But their positions in the compact-stack formula: block above at position p (row 2, say) would need to fall to row 1. In the new formula (without the removed block), q_b decreases by 1 for all blocks above the removed one in that column... hmm, not exactly by 1 — let's see.

Hmm OK. Let's think about the global structure: the whole system, at any time, has W stacks (columns), each stack being a contiguous set of rows from 1 to h_c, plus falling blocks. The removal removes the bottom block of each column when all columns have h_c ≥ 1.

Key realization: Let's track the "arrival process". Each column c has blocks in Y-order: the 1st, 2nd, ... They land one at a time on top of the stack. Time of landing = when the block reaches row h_c+1 at the moment of landing.

Since blocks fall at speed 1 and there might be other falling blocks above in the same column, a block's landing time is: max(free-fall time to reach the top of the stack, ...). Hmm, and the falling blocks in the same column can't overtake.

This is getting complex. Let me look for the actual editorial approach. The problem is from AtCoder. Let me recall: "There is a grid with 10^9 rows and W columns" ... I believe this is ABC 293 E? no. Hmm, maybe it's "ABC 297 F - Range Pairing"? No.

Maybe it's from ABC 300+ ... Let me think of the problem name: maybe "Falling Blocks". Hmm.

I think this could be AtCoder Beginner Contest 305 or 306... Actually, I have a feeling this is ABC 291 or an "AtCoder Regular Contest". Let me just design an algorithm.

**Design: Event-driven simulation.**

Let's think about what happens over time. Let's think of the "bottom row fill" events. Between fill events, each column's stack grows as blocks land.

Alternative approach: **Think of blocks in a global sorted order and simulate "the process" using a priority queue of landing events.**

Hmm, here's an idea based on a key structural claim:

Claim: The blocks that fill the bottom row at a given fill event are, in a sense, the "next W blocks in the global order". 

Let me think about the following: define the "arrival sequence" for column c: blocks in Y order. At any time, the top of the stack in column c is at height h_c. The next block for column c will land at row h_c + 1, at time = (time when it can reach there).

Hmm, let's think about the timing. Let's think of a simpler model: Let's track for each column the time when the next block will land.

Let me think about the free-fall positions again but including the "stack top" constraint. Actually, let's use the following insight: **blocks never overtake each other within a column, and also across columns? No, different columns are independent (except for removal synchronization).**

OK here's another thought. Let's consider the whole process and think about it as a "1D" simulation of the bottom row.

Let me define the state at time t: heights h_1..h_W of settled stacks, plus falling blocks. Actually the falling blocks in each column: since blocks in a column fall at speed 1 and land on the stack, and the blocks come in Y order, at any moment column c has a set of falling blocks above the stack, in Y order, each falling.

A falling block in column c at position (c, y) will land when it reaches the current top+1. Since the top may rise (as other blocks land) — but the blocks in the same column land in order, so the falling block below any other falling block will land first. So: let the falling blocks in column c be b_1, b_2, ..., b_m in order (bottom to top). The bottom-most falling block b_1 lands at time when its position reaches h+1 where h is the current settled height. Since blocks fall one per step: b_1's position at time t is (its current position) - (t - t_now), unless it lands. It lands at time t_now + ceil(pos - (h+1))... 

So essentially the landing time of the block = its free-fall time to reach row h+1, given h at that time. But h might increase before that (if another block lands first) — but no, since b_1 is the lowest falling block in that column, no other block in that column can land before it (blocks above can't overtake; and the stack is below). So h stays constant until b_1 lands. 

So the algorithm: 
- For each column, maintain settled stack height h_c and the current position of the lowest falling block (or more generally, a queue of falling blocks).
- Landing time of the lowest falling block b at position y: it lands at time t + (y - h_c - 1) where t is current time and h_c is the stack height... careful: it lands at row h_c+1 at time t + (y - (h_c+1)). At that moment, it becomes part of the stack and h_c increases by 1.
- But also the next falling block above: its position updates accordingly (it falls too). We can lazily handle: keep the position of the lowest falling block; when it lands, the next falling block's position becomes... we know all blocks in the column, so we can just know which blocks are still falling. Since the falling block below lands at a computed time, and the ones above just follow.

Hmm, but here's a subtlety: the block above might be at a position such that it's blocked by the falling block below. But since they all fall at speed 1, the one above just continues falling; it lands after the one below at time = its own free fall to h+1... Let's see: block above at position y', lands when it reaches row (h+1) if the block below has landed and the stack grew by 1 → then it needs to reach h+2. Hmm.

Actually here's a simpler way to handle a column: think of the column as: blocks in Y order b_1, b_2, ..., b_k (sorted). The "landing" of each block: block b_i lands at row h_i + 1 where h_i is the number of blocks that landed before it. Since blocks land in order 1, 2, 3, ..., and a block lands as soon as it can.

Let's compute the landing time of each block in a column in isolation (ignoring removals from below). Hmm, but removals from below reset the heights.

OK let's simplify by noting: **A removal in column c removes the bottom block of column c, and after that, the stack in column c is shifted down by one (all blocks in the stack), and the blocks above (falling) continue.** Actually the removal happens simultaneously in all columns.

Let me now think about the whole process as: we need to determine, for each block, when it lands and when it dies.

Simplification attempt: Let's think about the "level" structure. Suppose no removals ever happen. Then in each column, blocks land at positions 1, 2, 3, ... in Y order, and the landing times can be computed. But W columns each filling up... the bottom row fills at various times; the removal event requires all columns to have h_c ≥ 1 simultaneously.

Let me think about the timing more concretely with an example. W=2, blocks: (1,1), (2,1), (1,2), (2,2)... Sample 2: 3 blocks, W=2: (1,1),(2,1),(1,2). 

A_0: (1,1) block1, (2,1) block2, (1,2) block3.
Step 1: bottom row: (1,1) and (2,1) both occupied → full → remove blocks 1 and 2. Then fall: block 3 at (1,2) → (1,1). A_1: block 3 at (1,1). Queries: T=1 A=1 → No ✓ (block 1 gone in A_1). T=1 A=2 → No ✓. T=1 A=3 → Yes ✓. T=2 A=3: step 2: bottom row = (1,1) occupied but (2,1) empty → not full. Fall: block3 at row 1, nothing. A_2 has block 3 → Yes ✓.

Great, matches.

Now, how to compute efficiently in general?

Let me think about the following approach: **simulate the process "event by event" where each event is either a landing or a removal, and the number of events is O(N + W) since each block lands once and dies once.**

State: current time t; for each column, the settled stack height h_c and the next block to land (and its free-fall arrival time at row 1... hmm).

Let's define for each column c: a list of pending blocks in Y-order (those not yet landed). The landing of the pending blocks: block b (the lowest pending) will land at row h_c+1. Its current position: let's track the position of the lowest pending block. Actually, we can compute: the lowest pending block b has "free fall" position; but there might be a subtlety: if b is currently blocked by another pending block below it? No — pending blocks are those that haven't landed, and they're in Y order; the lowest pending block is the one that will land first. Blocks above it are just following at speed 1 (they might be blocked but they'll fall once the one below lands... wait, if block b is falling, block b' above it is falling too, they maintain distance).

So: track for column c: y_next = current position of the lowest pending block. Then landing time of b = t + (y_next - (h_c + 1)) if y_next > h_c+1, else it lands at time t (i.e., it's already at row h_c+1? that can't happen since it would have landed).

Hmm, but actually the pending blocks' positions: since they all fall at speed 1 and maintain relative positions, we could track just the lowest pending block's position and the fact that others are at fixed offsets. Actually simpler: when a block lands, the next pending block in the column's Y-list takes its place... no.

Let's simplify: since blocks in a column land in Y order, and each lands when it reaches the top of the settled stack +1, let's track for column c: the current "profile". Let me define: for the lowest pending block b at position p (which is ≥ h_c+1 + 1 typically), landing time = t + (p - h_c - 1). When it lands at time t', we set h_c += 1, and remove b from pending. The next pending block b' had position p' (which we track by... we need to know p' at time t'). Since between landings, all blocks fall at speed 1 (unless blocked by the one below which is also falling — so all pending blocks fall at speed 1 as long as there are no "gaps"). Hmm, but there could be gaps: e.g., blocks at rows 5 and 2 in a column with stack height 0: block at row 2 falls first (reaching row 1 at time 1), block at row 5 falls until... at time t it's at 5-t; it lands at row 2 at time 3. But wait, it could land on top of the first block which is at row 1... no, it's falling freely until it reaches row 2 which is above row 1. It lands at row 2 when? It keeps falling: at time 3 it's at row 2, then at time 4 it moves to row 1? No, row 1 is occupied. So it lands at row 2 at time 3 (its position stops being 1 and becomes 2). Hmm, so its landing time is when it reaches the top of stack.

OK so the general rule: a pending block in column c with position p at time t lands at time t + (p - h_c - 1) (arriving at row h_c+1), assuming h_c stays constant until then. Since blocks land in order and the lowest pending block lands first, h_c changes only when the lowest pending block lands, or when a removal happens.

But tracking each pending block's position over time is annoying if we process events out of order. Alternative: track only the lowest pending block per column, and when it lands, recompute the next one's position.

Hmm, here's a neat trick: instead of tracking positions, note that for the pending blocks in a column, define the "offset" o_i = y_i - (number of blocks that will be below it when it lands)... 

Let's think again. In a column, blocks b_1, ..., b_k in Y order. If no removals ever happened in this column, b_i lands at row i (when the stack reaches i). Its free-fall position at time t is y_i - t (if no blocking). Blocking happens when it would go below the stack. So the landing time of b_i = max over j ≤ i of (y_j - (i - j)) - 1 = (max over j≤i of (y_j + j) ... let me recompute: b_j lands at row j; b_i must not be below row j+1 while b_j is at row j... 

Let's define L_i = landing time of b_i (the time at which it comes to rest at its final position). b_i comes to rest at row (stack height at that time + 1). Without removals, if b_i is the i-th to land, it lands at row i, at time L_i = max_{j ≤ i} (y_j - 1 - (i - j))? Let's derive: b_i can't fall below row i (since i blocks are below it eventually). It reaches row i at time y_i - i if unobstructed, but must wait for b_1..b_{i-1} to be in place. Actually the correct formula: b_i's position p_i(t) = max(i, min_{j≤i}(y_j - t + (i-j))) — but with removals, "i" is replaced by the current stack height.

Without removals: p_i(t) = max(i, min_{j≤i}(y_j + i - j - t)). So b_i lands at time L_i = min{t : p_i(t) = i} = min_{j ≤ i}(y_j + i - j) - i = max_{j≤i}(y_j - j). Wait: min over j≤i of (y_j + i - j) is the time when it first reaches row i... Let me redo: p_i(t) = min_{j≤i}(y_j + (i-j) - t) and it's clipped at row i. So b_i reaches row i at time t* = min_{j≤i}(y_j + i - j) - i = min_{j≤i}(y_j - j). Hmm, that gives min_{j≤i}(y_j - j) which for j=i is y_i - i and for j<i is y_j - j which could be larger. Let me recompute: p_i(t) = min over j≤i of (y_j + (i-j) - t)? Let's verify: b_i is above b_j (j < i). b_j settles at row j. b_i must stay above b_j: p_i ≥ p_j + (i - j) = j + (i-j) = i eventually. And during free fall, b_i is at y_i - t, but constrained by b_{i-1}: p_i ≤ p_{i-1} + 1. So p_i(t) = min(y_i - t, p_{i-1}(t) + 1) = min over j ≤ i of (y_j - t + (i - j)) and clipped at 1 (bottom).

min_{j≤i} (y_j + i - j - t) = i - t + min_{j≤i}(y_j - j).

So p_i(t) = max(1, i - t + min_{j≤i}(y_j - j)). Hmm interesting, so define m_i = min_{j≤i}(y_j - j) — a running minimum. So p_i(t) = max(1, i - t + m_i). Then b_i reaches row i (its final resting place if it's the i-th) at time i - i + m_i... p_i(t) = i when i - t + m_i ≤ i → t ≥ m_i. So b_i settles at row i at time m_i = min_{j≤i}(y_j - j). Hmm, but is that right? If y_1 = 1 and y_2 = 100: m_2 = min(0, 98) = 0. So b_2 settles at row 2 at time 0?? That's wrong: b_2 is at row 100 at time 0.

I think I messed up. p_i(t) = min over j ≤ i of (y_j - t + (i-j)) — for j=1: y_1 - t + (i-1) = 1 - t + 1 = 2 - t (for i=2). For j=2: 100 - t. min is 2-t for t≥0. So p_2(t) = 2 - t, clipped at 1 → 1?? But b_2 is at row 100, not row 1! I think the constraint is the other way: b_i must be ABOVE b_j, so p_i ≥ p_j + (i-j), meaning p_i = max over j≤i of (p_j + (i-j)), and p_i ≤ free fall? No: p_i is limited by falling: p_i(t) ≤ y_i - t (it can't be below its free-fall position)... no wait. Falling means it goes down as long as it can. So p_i(t) = min(y_i - t, constraints from below). The constraint from below is p_i ≥ p_j + (i-j) for j<i. Hmm, these are contradictory unless we take the max of the lower bounds and then... 

p_i(t) = max(1, max_{j<i}(p_j(t) + (i-j)), ...)? No. Let's think: p_i(t) = min( y_i - t, [something] )? Hmm, the correct recursion: p_i(t) = if cell below (p_i(t-1) - 1) is empty then p_i(t-1)-1 else p_i(t-1). With the bottom-to-top processing, this equals: p_i(t) = max(p_i(t-1) - 1, p_{i-1}(t) + 1, 1)? Let's check: if p_{i-1}(t) = p_{i-1}(t-1) - 1 (moved down), then p_i can move down to p_{i-1}(t-1) = p_{i-1}(t)+1. Yes. So p_i(t) = max(1, min(p_i(t-1) - 1, p_{i-1}(t) + 1))... Hmm, min of "free fall" and "constraint". Actually p_i(t) = min(p_i(t-1) - 1, p_{i-1}(t) + 1) then clipped at ≥ 1. Hmm, if p_{i-1}(t)+1 > p_i(t-1)-1, then free fall applies. So p_i(t) = min(p_i(t-1)-1, p_{i-1}(t)+1), clipped at 1.

So unrolling: p_i(t) = min over j≤i of (y_j - t + (i-j))... let's check with y_1=1, y_2=100, i=2: min(100 - t, (p_1(t)+1)). p_1(t) = max(1, 1-t). At t=0: p_1=1, p_2 = min(100, 2) = 2?? That's wrong!

Hmm, where's the error? p_2(t) = min(p_2(t-1) - 1, p_1(t) + 1). At t=1: p_2(1) = min(100-1, p_1(1)+1) = min(99, 1+1) = 2. That says block 2 teleports from row 100 to row 2. Clearly wrong. The issue: the constraint is p_2(t) ≥ p_1(t) + 1, not an upper bound. The upper bound is free fall: p_2(t) ≤ p_2(t-1) - 1 (it falls one or stays). So p_2(t) = max(p_1(t) + 1, 1, ... ) and also ≤ p_2(t-1)... The correct: p_2(t) = min(p_2(t-1) - 1, ...) hmm no.

Let me re-derive from the rule: "If the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing. Otherwise, move the block one cell downward." Processing bottom to top. So the block moves down iff the cell below is empty (after processing lower blocks, i.e., in the updated configuration).

So: p_i(t) = p_i(t-1) - 1 if (p_i(t-1) - 1 ≥ 1 and no block at p_i(t-1)-1 in the updated configuration at time t). The updated configuration at time t: blocks with index < i have already been processed (moved down if possible), and blocks with index > i haven't moved yet (still at their t-1 positions). So the cell below i is p_i(t-1)-1: is it occupied? By block i-1 (which is now at p_{i-1}(t) after moving) — if p_{i-1}(t) = p_i(t-1)-1, occupied. Or by a block i+1 or above? No, they're above. So the cell below is occupied iff p_{i-1}(t) = p_i(t-1) - 1, or p_i(t-1) = 1.

So p_i(t) = p_i(t-1) - 1 iff p_i(t-1) > 1 and p_{i-1}(t) ≠ p_i(t-1) - 1.

Equivalently: p_i(t) = max(p_{i-1}(t) + 1, 1) ... and also p_i(t) ≤ p_i(t-1). Hmm, combined: p_i(t) = min(p_i(t-1), max(p_{i-1}(t)+1, 1))? Let's check the case: p_i(t-1) = 100, p_{i-1}(t) = 1 → max(2,1) = 2, min(100, 2) = 2. Still wrong!

Hmm, no: if p_i(t-1) = 100 and p_{i-1}(t) = 1, then the cell below block i is 99, which is empty, so block i moves to 99. So p_i(t) = 99. The formula min(p_i(t-1), max(p_{i-1}(t)+1, 1)) = min(100, 2) = 2 — wrong. The correct is: p_i(t) = p_i(t-1) - 1 if p_i(t-1) - 1 > p_{i-1}(t) [and p_i(t-1) > 1]. So p_i(t) = max(p_i(t-1) - 1, p_{i-1}(t) + 1)? Let's check: p_i(t-1)=100, p_{i-1}(t)=1: max(99, 2) = 99 ✓. Another case: p_i(t-1) = 3, p_{i-1}(t-1) = 2 (so p_{i-1}(t) ∈ {1,2}), then cell below i is 2, occupied by i-1 unless i-1 moved. If i-1 moved to 1, then p_i(t) = 2 = p_{i-1}(t)+1 = max(2, 2) = 2 ✓. If i-1 stayed at 2, p_i(t) = 3 = max(2, 3) = 3 ✓. 

So p_i(t) = max(p_i(t-1) - 1, p_{i-1}(t) + 1, 1). Since p_{i-1}(t) ≥ 1 always, and blocks can't be at the same cell. So the recursion is: p_i(t) = max(p_i(t-1) - 1, p_{i-1}(t) + 1). Unrolling: p_i(t) = max over j ≤ i of (p_j(t') - (t - t') ...). Standard result: p_i(t) = max_{j≤i}(y_j - (t - (j... )) hmm. Let's just say: p_i(t) = max(1, max_{j≤i} (y_j + (i - j) - t))? Check y_1=1, y_2=100, i=2, t=0: max(1, 100, 1+1-0=2) = 100 ✓. At t=50: max(1, 100-50=50, 1+1-50 <0) = 50 ✓ (free fall). At t=99: max(1, 1, -48) = 1 ✓. At t=100: max(1, 0, ...) = 1 ✓. Hmm, but block 1 is at row 1 always and block 2 should land at row 2 at time 99? Let's see: p_2(99) = max(1, 100-99=1, 1+1-99) = 1. But block 1 is at row 1! Conflict.

Ah I see the error: p_2(t) = max(p_2(t-1) - 1, p_1(t) + 1). With p_1(t) = 1 always: p_2(t) ≥ 2. So p_2(t) = max(p_2(t-1)-1, 2). So p_2(99) = 2, not 1. The unrolled formula should be: p_i(t) = max over j ≤ i of (y_j - (t - ?) ...). Let's unroll properly: p_i(t) = max(p_i(t-1)-1, p_{i-1}(t)+1) = max(p_i(t-1)-1, p_{i-1}(t-1)-1+1 or p_{i-1}(t-1)+1) ... 

Let's define for each pair: the constraint is that block i can't go below p_j + (i-j) where p_j is the position of block j at the same time t. Since block j's position over time is non-increasing... Hmm, the standard formula for such "falling" processes: p_i(t) = max_{j≤i} (p_j(0) - (t - s_j) + ...). Let me think again.

Let's define f_i(t) = p_i(t). We have f_i(t) = max(f_i(t-1) - 1, f_{i-1}(t) + 1, 1).

Claim: f_i(t) = max_{j ≤ i} max_{s ≤ t} (y_j - (t - s)·0 ...). Hmm. Let's think about it as: block i is at position ≥ (position of block j at time s) - ... 

Alternative: think of the "release time". Let's define for block i: it stops falling (i.e., f_i(t+1) = f_i(t)) at the first time t when f_i(t) = f_{i-1}(t+1) - ... ugh.

Let's just think about it as: define g_i(t) = f_i(t) + i? Hmm. Let's define d_i(t) = f_i(t) - f_{i-1}(t) ≥ 1.

Try small example: W=1... let's do the general formula: I'll claim f_i(t) = max(1, max_{j ≤ i}(y_j - (t - (i - j)) ... hmm that's for "block i falls one step per step but must wait for block j to land". 

Actually let's reconsider. Block i's fall is blocked by block i-1 only when block i-1 has landed (stopped). Before block i-1 lands, block i just free-falls (but can't overlap: f_i ≥ f_{i-1} + 1).

Hmm, if block i-1 is falling and block i is directly above and both fall, they maintain distance 1. So the constraint f_i ≥ f_{i-1}+1 is automatically maintained during free fall. The real constraint: block i stops when block i-1 is at rest below it (f_{i-1}(t) = f_{i-1}(t-1)) — then f_i(t) = f_{i-1}(t) + 1 if that's ≤ ... 

OK let's think about it via the "free-fall with waiting" model: block i lands (comes to rest) at time L_i at position R_i. Before landing, it's at y_i - t... but only if not blocked by the block above? No, blocks above don't block.

Hmm, but actually there's the constraint that block i can't be above... it can't pass block i-1.

Let's define: L_i = landing time of block i (the first time it comes to rest), and R_i = its resting position. Then R_i = R_{i-1} + 1? No — with removals, R_i could be different. Without removals, blocks land in order at rows 1, 2, 3, ....

Without removals: block i rests at row i (assuming i ≤ final height). Its free-fall would put it at y_i - t. It lands when it reaches row i, but it also can't be at row i before block i-1 is at row i-1. Since block i-1 lands at time L_{i-1} at row i-1, and block i at time L_{i-1} would be at y_i - L_{i-1} ≥ i (else conflict)... 

So L_i = max(y_i - i, L_{i-1})? Let's check: y_1 = 1: L_1 = 1 - 1 = 0 (already at rest at row 1 at time 0) ✓. y_2 = 100: L_2 = max(100-2, L_1=0) = 98. Check by simulation: block 2 at row 100 falls; reaches row 2 at time 98 ✓. And at time 98, block 1 is at row 1 ✓. Good.

Another: y_1 = 5, y_2 = 1: sorted order means y_1 ≤ y_2 always (we sort within column). So y_i is increasing. Then L_i = max(y_i - i, L_{i-1}).

Hmm, is that right? Block i free-falls to row i at time y_i - i, but if block i-1 hasn't landed by then (L_{i-1} > y_i - i), then block i would be at row i or below at time y_i - i, which is blocked. So it waits? Actually it wouldn't get to row i; it stops at row i+... Let's see: at time L_{i-1}, block i-1 lands at row i-1; block i is at y_i - L_{i-1} which is ≤ i (since L_{i-1} ≥ y_i - i). But it can't overlap; since block i is above block i-1, block i is at ≥ row i. So block i is at row exactly i (if y_i - L_{i-1} < i, then block i would have been pushed up? No — block i can't be pushed up!). 

Hmm, wait. Can block i be at a position above its free-fall position? Yes, if it's blocked. But it only gets blocked by what's below. If block i-1 is below at row i-1 and block i is falling from above, block i stops at row i when it reaches it. If block i-1 was slower... Let's think: block i free-falls at speed 1; block i-1 also free-falls at speed 1 (or slower if blocked). Since they maintain their distance while both falling, block i reaches row i at time y_i - i, and if block i-1 is at row i-1 at that time, block i stops. If block i-1 is not yet at row i-1 (i.e., L_{i-1} > y_i - i), then block i-1 is below row i-1, so block i keeps falling... but then would block i overlap block i-1? Block i-1 at row < i-1 and block i at row... if block i-1 is below, block i can fall past? No! Block i would fall onto block i-1's head. Hmm, but they started with y_i > y_{i-1} and fall at the same speed. Block i-1 is blocked by something else (block i-2 or the ground). So block i-1 stops earlier and block i falls until it hits block i-1's top.

So: L_i = max(y_i - i, L_{i-1})? Let's test: y_1 = 5, y_2 = 6, y_3 = 100, W=1 (but W≥1 and column has these blocks). Hmm, W=1 means removals happen. Let's use a tall column with W=1 conceptually but ignoring removals. Block1 at row 5 falls to row 1, landing at time 4. Block 2 at row 6: free-falls to row 2 at time 4, but blocked by block 1 at row 1 → it lands at row 2 at time 4. So L_2 = 4 = max(6-2, 4) = 4 ✓. Block 3 at row 100: lands at row 3 at time 97 = max(100-3, 4) = 97 ✓.

Another test: y_1 = 10, y_2 = 11: L_1 = 9, L_2 = max(11-2, 9) = 9 ✓ (block 2 lands at row 2 at time 9).

Another: y_1 = 1, y_2 = 100: L_1 = 0, L_2 = max(98, 0) = 98 ✓.

So L_i = max(y_i - i, L_{i-1}) where L_0 = 0 (or -inf). Actually, L_i = max_{j ≤ i} (y_j - (i - j)) = max_{j≤i}(y_j + j) - i. So L_i = max_{j≤i}(y_j + j) - i.

Great, that's the no-removal landing time. But with removals, the stack shrinks and blocks land lower (and earlier).

Now let's incorporate removals. Hmm.

Removals: when the bottom row is full, all bottom-row blocks are removed. After that, each column's stack shifts down (all blocks fall one per step, so the stack becomes shorter by one at the bottom, and takes... well, it stays contiguous).

Key question: when does the bottom row become full?

Let me think about the structure: the bottom row is full at time t iff every column has a block at row 1 at time t (state A_t). A column has a block at row 1 iff its stack height h_c ≥ 1.

So removal at step t+1 happens iff h_c(t) ≥ 1 for all c (using states A_t). Wait: at step t+1, we check the state A_t (the current configuration). If the bottom row of A_t is full → remove. So the removal at step t+1 removes the bottom blocks of state A_t, and the resulting state is A_{t+1}.

So: if for all c, column c has a block at row 1 in A_t, then at step t+1 all those are removed, and everything falls.

So the process: define times when all columns have h_c ≥ 1. At the first such time t_1, removal happens at step t_1+1. Then stacks shrink; blocks fall; new times when all h_c ≥ 1 again, etc.

Hmm, but there's subtlety: a column might have a block at row 1 that is a "just-landed" block or a "falling-through" block. Let's define h_c(t) = number of blocks in column c at rows ≤ ... no, let's just say column c has a block at row 1 at time t.

Let me reconsider: the "stack" of column c: is it always contiguous from row 1? Suppose column c has blocks at rows 1 and 3 (block at row 3 falling). Row 2 is empty. Then h_c... the stack isn't contiguous. Then at some point, the block at row 3 lands at row 2. So "column has a block at row 1" is a well-defined condition, but the "stack height" isn't the right measure for landing.

Let's re-think using the landing model: In each column, pending blocks land one at a time in Y-order. The landing position of the next block = 1 + (number of blocks currently in the column at rows below... ) hmm, the landing position is determined by the block below it (the previously landed block or a pending one above? no).

Let me define: in column c, the blocks that have landed form a contiguous stack from row 1 upward? Is that true even with removals? After removal, the bottom block is removed and the rest of the stack falls; but during the fall (one step), the stack is at rows 2..h. Then at the next step, it's at rows 1..h-1. Meanwhile, a new block might land on top. Hmm, so the stack remains contiguous but may be shifted up temporarily. Hmm, but can a new block land "in the middle"? If the stack is at rows 2..h (temporarily, after a removal), a new block falling from above lands on top of the stack at row h+1. So no gaps.

Hmm, but what if the stack is at rows 2..h and the block below is falling to fill... yes contiguous. OK so within a column, after each removal, the settled blocks are contiguous but may be "in the air" for a step. Actually more carefully: after removal at step t+1, the remaining blocks fall one cell during step t+1 (the fall part of the step). So at state A_{t+1}, the stack is at rows 1..h-1 (contiguous from row 1). Wait: at state A_t, the stack is rows 1..h (contiguous). At step t+1: remove the bottom block (row 1) → stack at rows 2..h. Then all fall one cell → rows 1..h-1. So A_{t+1} has the stack at rows 1..h-1, contiguous ✓.

But hold on: blocks above the stack that are still falling also fall one cell. So the whole column shifts. And a pending block that was about to land... fine.

But there's another subtlety: after removal, a pending block above the stack might now be able to land at row h (the new top). And it lands at the appropriate time.

So: model per column: the stack (settled blocks) is contiguous from row 1 (in states A_t), of height h_c(t). Pending blocks are above, falling.

Wait, but is the pending block's landing position always (stack height + 1)? What if there's a gap because a block landed while the stack was "in the air"? Let's see: after a removal at step t+1, the stack goes from rows 2..h to rows 1..h-1 within the same step. So in state A_{t+1} everything is contiguous. But during step t+1 (transiently), blocks fall. Can a new block land at row h+1 during the transient and then... hmm, the landing happens as part of the fall. Let's think: at state A_t: stack rows 1..h, pending blocks above. Step t+1: remove bottom → stack rows 2..h. Then fall: all blocks fall one cell (each block falls if the cell below is empty in the updated config). The stack (rows 2..h) falls to rows 1..h-1. The pending blocks fall one cell each. So no landing happens in this step? Well, a pending block could land at row h... hmm, the pending block at row h+1 (say) would move to row h, but row h is now... after the stack fell to rows 1..h-1, row h is empty. Hmm, wait, the pending block moves from h+1 to h if row h is empty. Let's re-examine: at state A_t: stack rows 1..h, pending block at row h+2 (row h+1 empty). Step t+1: remove bottom → stack rows 2..h, pending at h+2. Fall (bottom-to-top): the block at row 2 (bottom of stack) → row 1 ✓. Then row 3 block → row 2. ... Then row h block → row h-1. Then pending at h+2: cell below is h+1, empty → moves to h+1. So at A_{t+1}: stack rows 1..h-1, pending at h+1. Then next steps: pending falls to h, then lands at h... wait it needs to reach the top of the stack which is h-1, so it lands at row h. Yes, so the landing position = stack height + 1 ✓.

OK so the model: per column, we have a stack (height h_c) and pending blocks in Y order. The lowest pending block lands at row h_c+1 at time = (its current row) - (h_c+1) + (current time), assuming h_c doesn't change before then. But h_c changes only when (a) a pending block lands (increases h_c) or (b) a removal (decreases h_c by 1). And (b) happens only at global events.

Hmm, this is getting complicated but might be tractable. However, the interplay between columns (removal requires ALL columns to have h_c ≥ 1) makes it tricky: a column with a tall stack might not have a block at row 1... wait, if a column has landed blocks, its stack starts at row 1, so h_c ≥ 1 means it has a block at row 1. But a column might have h_c = 0 (no landed blocks) while having pending blocks. So the removal event requires all W columns to have h_c ≥ 1 simultaneously.

So the process: We need to find times when all columns have h_c ≥ 1.

Hmm. Let's think about a cleaner formulation: think of each column's "bottom block arrival". For column c, the first block lands at row 1 at time = y_{c,1} - 1 (free fall, since it's the first). The second lands at row 2 at time max(y_{c,1}-2, y_{c,2}-1)... 

With removals: after the first removal in column c (which requires all columns to be filled), the stack height decreases, and subsequent blocks land lower and earlier.

Let me think about the global structure: Let's define the removal events in order: E_1 at step s_1, E_2 at step s_2, .... At event E_k, all W columns have h_c ≥ 1 in state A_{s_k - 1}, and W blocks are removed.

Hmm. Let's think about the total picture: I recall that in such problems, the key is: the blocks in the bottom row at a removal event are determined by a global order. Let me think about which blocks are "next" to be at row 1 in each column.

Let's simplify by thinking about a single column in isolation with the "landing" recursion, but where the landing position depends on the current stack height.

Alternative idea: think of the process as a "conveyor belt" where the bottom row is a global queue.

Hmm, let me think about the problem from the perspective of the answer: for each block, we need its death time (or none) and its landing time (to know if it exists — but it exists from time 0 until death, so we only need the death time!).

Wait — actually, that's a great simplification! A block exists from time 0 until it's removed. So we just need, for each block, the last time it exists (or infinity). Query (T, A): answer Yes iff T < death_time... let's define death step d = the step at which it's removed, meaning it exists in states A_0..A_{d-1}, so query T: Yes iff T ≤ d-1, i.e., T < d.

So we need to compute for each block its removal time (or ∞). 

Now: the removal events happen in batches of W blocks. Each block is removed exactly once (or never). Total number of blocks removed ≤ N. Total removal events ≤ N/W.

So we need to compute, for each removal event, the time and which W blocks are removed.

Let's think about how the process evolves between events. Between events, blocks land in columns. Each landing is an event too. Total landings ≤ N (each block lands once... well, does a block land more than once? A block lands (comes to rest) and then might be lifted? No, blocks only move down. Once a block lands and the stack it's in stays contiguous... after a removal, blocks fall. Hmm, a block that landed on top of the stack stays on top relative to the column; when the bottom is removed, it falls again. So a block can "land" multiple times (each time the stack shrinks). Hmm, that complicates counting.

But: the number of "landings" is at most the number of blocks + the number of removals? Each removal reduces a stack by 1, and then that stack refills... Hmm, total landings ≤ N + (number of removals) ≤ N + N/W. Hmm, actually each landing event corresponds to a block moving down into contact; each removal causes each column's stack to shrink by 1, and refilling requires a landing. Let's bound: total number of "settle events" is O(N) roughly.

Hmm, but actually the number of times a block "re-lands" could be O(N/W) per block? No. Let's think: each block moves down at most 10^9 cells... but the number of "landing events" (moments of coming to rest) for a single block is bounded by the number of removals in its column ≤ N/W. So total landing events could be O(N · N/W) = too many. Hmm, but actually each landing event in a column requires a block to arrive. Let me count differently: total landings = total number of blocks that come to rest + re-lands. Each re-land in column c after a removal corresponds to... Hmm.

Let's think again: total removals ≤ N/W... no: total removed blocks ≤ N, each removal event removes W blocks, so events ≤ N/W. Between consecutive events, each column's stack shrinks by 1 (from a removal) and grows by landings. Total growth (landings) ≤ total removals + N (initial landings) ≤ N + N/W = O(N). OK good: each column's stack height goes from 0 to at most... hmm. Let's argue: total landings across all columns = (total stack height increase) + (number of re-landings). Total stack height increase over all time: each column's height increases by 1 per landing; heights start at 0 and end at ≤ ... the total number of blocks is N so total "arrivals" is N; but a block can re-land. Hmm.

Let me think about it as: each column c has a sequence of blocks in Y-order. The blocks arrive (land) in order. The stack height h_c changes: +1 on a landing, -1 on a removal. Since h_c ≥ 0 always and the total number of blocks is N, the total number of landings across all columns is ≤ N + (total removals) ≤ N + N/W. Because h_c = (landings in c) - (removals in c) and landings in c ≤ h_c^{max} + removals in c ≤ ... hmm, h_c can be at most the number of blocks in column c. So landings in c ≤ (max h_c) + removals in c ≤ |blocks in c| + removals in c. Total landings ≤ N + N/W. 

So the total number of landing events is O(N). So we can simulate all events if we can compute them efficiently!

Now, the challenge: computing the events. Let's define the simulation:

State: time t (current state A_t). For each column c: stack height h_c, and a pointer to the next pending block, and the position of that block... Actually we need to know when the next pending block lands.

Let's track for each column c: 
- h_c: current stack height (in state A_t).
- The lowest pending block b and its position p at time t. Then it lands at time t + (p - h_c - 1) at row h_c + 1. But h_c may change before that due to a removal.

Hmm, but also there may be multiple pending blocks in the column, and they all fall together. Since only the lowest matters for the next landing, we can track just it. When it lands, we move to the next pending block; but we need its position at that time. Its position = ? We could track positions relative to the lowest pending block: if we know the gaps... Hmm. Alternatively: since blocks in a column fall at speed 1 and maintain their relative order, and gaps only change when a block lands... 

Let's track for column c a value: the position of the lowest pending block at time t. When that block lands at time t', the next pending block's position at time t' = (its free-fall position, considering it's been falling since the last time we could compute it). Hmm, tricky because the block above might be blocked by the one below (which was falling too).

Alternative approach: track for each column c, the "virtual" position: since all pending blocks fall at speed 1 (they're all in free fall or resting on each other), let's define the column's pending list and a reference: at time t, let the lowest pending block be at position p. All other pending blocks are at positions ≥ p + (their index difference)... but their actual positions depend on history.

Hmm. Let's think about it differently: Let's track the position of each pending block lazily: position(b, t) = pos0(b) - t, unless it landed... but blocks that are blocked don't fall. Ugh.

Hmm, wait. Let's reconsider: within a column, when can a block be blocked while another block below it is still falling? If block b' is above block b and both are falling: b' is at position p' and b at p < p'. If b is falling freely, then the cell below b is empty, so b' could be at p'+... Since they both fall at speed 1, the gap between them is constant while both fall. The gap changes only when one lands. So: while block b is falling (not landed), block b' above is either falling at the same speed (constant gap) or... b' can only land if it reaches the top of the stack, but b is below b' and b hasn't landed. Hmm, b' lands when it reaches (stack top + 1). Since b is between, b' can't land before b (it would have to pass through b's position or be at the stack top which is below b). Actually if the stack top + 1 = p (b's position)? Then b would land. So b' lands after b. So while b is pending and falling, b' is falling with constant gap: p'(t) = p'(t_0) - (t - t_0).

So we can track the gap between consecutive pending blocks in a column, which only changes when a landing happens. Hmm, but landings change the gap.

Alternative: when a block lands, we can recompute the next block's position: at the landing time t', the landed block is at row h+1 (new stack top). The next pending block b' is at some position ≥ h+2. Its position at time t' can be computed if we knew it earlier... 

Simplest: maintain for each column a "pending position counter". Let's think about the moment when a block lands. At that moment, the next pending block b' was at position q at time t' - 1 and moves to q - 1 (if it can). Hmm.

Alternative cleaner approach: since all pending blocks in a column fall at the same speed until one lands, let's track the position of the lowest pending block, and the relative offsets of the blocks above it. When the lowest lands (at time t'), the next lowest's position = old_lowest_position_at_landing_time + offset... Since offsets are fixed while both fall, and the landed block is at row h+1: the next pending block b' is at position ≥ h+2 and its position = (position it would have if it kept falling). Since before landing, b was at h+1 at time t' (having landed) — and b' was at h+1+gap. But b didn't move at t' (it landed). So b' moved to h+gap. So b' position = h + 1 + gap where gap = offset from b at landing time... but b' might have landed itself in the same step? Only if gap = 1, in which case b' lands at row h+2 at the same time? Let's see: at time t'-1: b at h+2, b' at h+3, stack top h. At time t': b falls to h+1 and lands (stack becomes h+1, i.e., b is now settled). b': cell below is h+2 which is now empty → b' moves to h+2. Does it land? It's at row h+2 = stack top (h+1) + 1 → yes, it's now resting on b. So b' also lands at time t'. So multiple blocks can land simultaneously.

OK, this is getting complicated but let's think about the overall algorithm structure:

We need to handle:
1. Landings per column.
2. Removal events when all columns have h_c ≥ 1.

Hmm, the interaction is complex. Let me think about whether there's a simpler characterization.

**Simplification attempt**: Let's think about the "level" of the process. Let's consider the sequence of removal events. At event k (step s_k), the W blocks removed are the bottom blocks of each column's stack. 

Let me think about a different, elegant model: think of each column's blocks as a queue that feeds into the "bottom row" one at a time. The bottom row is filled by the W columns each providing a block. A removal happens when all W "feeds" are simultaneously at row 1.

Let me define for each column c a function: the time at which the k-th block (in Y order) of column c is at row 1. Hmm.

Alternatively, let's think about the problem as a "simulation with a global clock and events", where we can process events in time order:

Events:
- Landing events: block b in column c lands at row h_c+1 at time t_b.
- Removal events: when all h_c ≥ 1.

Since removals require synchronization, let's define: at time t, let S(t) = {c : h_c(t) ≥ 1}. A removal at step t+1 happens iff S(t) = all columns.

Hmm, here's a thought: let's process the simulation "phase by phase": in each phase, we compute the next event. Events are: the next landing in any column, and the time when all columns first have h_c ≥ 1.

Actually here's a cleaner way to think about it: Let's think about when the bottom row becomes full. Let T_full = min{t ≥ t_last_event : for all c, h_c(t) ≥ 1}. Since h_c(t) ≥ 1 means column c has landed at least one block since the last removal... 

Hmm wait, more precisely: after a removal at step s (state A_s), all columns have h_c = 0? No! After the removal, each column's stack loses its bottom block, so h_c becomes h_c - 1, which could still be ≥ 1 if the stack was taller.

Hmm, right. So "bottom row full" doesn't mean all columns had h_c = 1.

Let me re-think: after a removal event at step s (removing all row-1 blocks in state A_{s-1}), in state A_s all stacks are shifted down by one (contiguous from row 1). So the column that had height h now has h-1, and if h-1 ≥ 1 it still has a block at row 1. So the next removal event can happen quickly.

OK let's think about the algorithm complexity. Let's define the simulation:

We maintain a current time t and, for each column, its state (stack height + next pending block info). We compute the next event time = min over columns of (next landing time), and also check whether a removal is imminent.

But a removal happens at a step where the state has all h_c ≥ 1. So we need to know, at each time, whether all columns have h_c ≥ 1. Since h_c only changes at landings and removals, we can maintain a count of columns with h_c ≥ 1... but that requires knowing when h_c drops to 0 and when it becomes ≥ 1.

Hmm, but there's a subtlety: a removal removes the bottom block from EVERY column with h_c ≥ 1. So after a removal, the number of columns with h_c ≥ 1 becomes the number of columns with h_c ≥ 2 before.

Let me think about the structure differently. Let's consider the "diagonal" structure: since all blocks fall at speed 1, let's think of the state at time t as a function of positions. 

**Alternative idea (probably the intended one):** Let's think about the "arrival" of blocks to the bottom row as a global sequence. I recall a similar problem where the solution is: sort blocks by (y, x) or process in order of y and use a data structure.

Let me think about the problem from the "no removals within a column" perspective and see how removals affect it.

Hmm, let me think about the total number of blocks that pass through each "level".

New idea: Let's think about the system as a whole with "columns as pipes". Consider the "flow" of blocks: each block falls down its column, and when it reaches the bottom, it waits for the global removal.

Let's define the process in terms of "the bottom row occupancy pattern over time". 

Honestly, let's try to think about the intended solution. Let me reconsider the problem constraints: N, Q ≤ 2e5, W ≤ N. Y up to 1e9, T up to 1e9. Time up to 1e100 suggests that blocks can survive for a long time but the queries are only up to 1e9. Hmm, 1e100 is just the stated max time.

Since queries T ≤ 1e9 and Y ≤ 1e9, maybe the relevant times are bounded.

Let me think about the key insight for this problem. Let me search my memory harder: I believe this is AtCoder ABC 293 Ex? no... Let me think about "Tsumugi"? Hmm.

Actually — I think I recall this problem: it's from AtCoder Beginner Contest 305? Or maybe it's "AGC 059"? Hmm. Let me think about the solution approach that would be "editorial-like":

**Approach**: For each block, compute the time it dies. Process blocks in order of Y (or in the order they'd be removed). Use a simulation with a priority queue.

Let me think about the structure of the removal events. Here's a thought: consider the first removal event. It happens at the earliest time t such that all columns have a block at row 1. For column c, the first block (smallest Y) lands at row 1 at time y_{c,1} - 1. So the first removal is at step t+1 where t = max_c (y_{c,1} - 1) = max_c y_{c,1} - 1. And the blocks removed are the first blocks of each column!

Wait, is that right? A column's first block lands at row 1 at time y_{c,1} - 1 (free fall from row y_{c,1} to row 1 takes y_{c,1} - 1 steps). So all columns have a block at row 1 from time max_c(y_{c,1}) - 1 onwards. So the first removal is at step max_c(y_{c,1}), i.e., the state A_{max y_{c,1} - 1} is the first state where the bottom row is full. So the removal happens at step S_1 = max_c y_{c,1}. The removed blocks are the first blocks of each column (at time S_1 - 1, all are at row 1).

Hmm nice! But wait — could a column have its second block land at row 1 before the first removal? No, the second block lands at row ≥ 2 (stack has one block). Unless the first block was removed... which hasn't happened yet. OK.

So: the first removal removes the first block of each column, at step S_1 = max over columns of (min Y in that column). Note: columns with no blocks? W ≤ N and every column... hmm, a column might have no blocks! W ≤ N but that doesn't guarantee all columns are used. If a column has no blocks, the bottom row can never be full → no removals ever. Then blocks just fall to the bottom and stay. We need to handle that: if some column has no blocks, then no removals ever happen, and each block's position is p = max(1, y - t)... wait, no: within a column with blocks, they stack. Let's handle: if any column is empty, then answer is: block A exists at time T iff ... it never dies, so answer is always Yes! (Since the block never gets removed.) Yes, if any column has no blocks, all blocks live forever → all queries "Yes".

Hmm wait, but also we need to double check the query answer: blocks are never "destroyed" otherwise. So all Yes.

Now, the second removal: after the first removal at step S_1, the stacks are shifted down. For a column c with first block b_1 and second block b_2 at Y = y_2: after the removal, b_2 lands at row 1 at time = ? Let's compute: at state A_{S_1 - 1}, column c has blocks: b_1 at row 1, and pending blocks above at positions y - (S_1 - 1) (free fall, if unobstructed). b_2's position at time S_1 - 1: max over j≤2 of ... using the no-removal formula p_i(t) = max(i, ...) hmm, we derived p_i(t) = max(p_i(t-1)-1, p_{i-1}(t)+1, 1). Let's just say: b_2's position at time t is max(1, y_2 - t, p_1(t) + 1) = max(2, y_2 - t) if b_1 is at row 1... Let's verify with the recursion: b_1 at row 1 always (settled). b_2(t) = max(b_2(t-1) - 1, b_1(t)+1=2, 1). So b_2(t) = max(2, y_2 - t) ✓ (for y_2 > 2). So b_2 lands at row 2 at time y_2 - 2 (if y_2 - 2 ≥ 2, i.e., y_2 ≥ 4; in general at time max(0, y_2-2)).

Hmm OK. So after the first removal, at state A_{S_1} (after the removal at step S_1 and the fall during step S_1): column c's stack: b_1 removed, b_2 (and others) fell one cell. So b_2's position at A_{S_1} = position at A_{S_1-1} minus 1 = max(2, y_2 - S_1 + 1) - 1 = max(1, y_2 - S_1). Hmm, that's only if b_2 was falling during step S_1 — yes, everything falls during the step after removal.

Wait, careful: the fall happens for all blocks in the step, not just after removals. So at step S_1: remove bottom row, then everything falls one cell. So state A_{S_1}: column c's blocks: b_1 removed; b_2 at position max(1, y_2 - (S_1-1) - 1) = max(1, y_2 - S_1) [if b_2 is the only remaining]. Hmm, but if b_2 was at row 2 at time S_1-1 and it's now the lowest block, it falls to row 1 ✓ (since the cell below is empty after removal).

OK so now we have a recursive structure. Let's think about the general pattern:

**Hypothesis**: The removal events happen in batches, and the blocks removed in batch k are determined by a global ordering of blocks. Let's explore sample 1 to see the pattern.

Sample 1: columns: col1: [y=1 (b1), y=2 (b2)], col2: [y=2 (b3), y=3 (b5)], col3: [y=2 (b4)].
First removal: S_1 = max(1, 2, 2) = 2 → removal at step 2 of blocks b1, b3, b4 ✓ (matches: at state A_1, row 1 has b1 (col1), b3 (col2), b4 (col3) → removed at step 2 ✓).

After removal: col1 has b2 remaining (was at (1,2) at A_1, falls to (1,1) at A_2). col2: b5 was at (2,2) at A_1 → falls to (2,1) at A_2. col3: empty at A_2.
Then step 3: bottom row: (1,1) b2, (2,1) b5, (3,1) empty → not full. So no removal. Block 4 is dead. ✓ matches.

Great.

Now let's think about the general algorithm. Let me think about a cleaner way to model this:

**Model**: For each column c, maintain:
- h_c: current stack height at the current time.
- next pending block and its "landing time".

And a global counter of how many columns have h_c ≥ 1.

But the tricky part: after a removal, columns with h_c ≥ 2 still have blocks at row 1, and the removal condition is "all columns have h_c ≥ 1".

Let's think about the timing of the next removal. Hmm.

Alternatively, here's a cleaner idea: let's think of the problem in terms of "how many blocks have passed through the bottom row". Hmm.

Let me think about the following invariant: consider the quantity Φ(t) = Σ_c h_c(t) + (number of pending blocks)... no.

Let me think about the "level" structure: Let's define, for the whole system, the "diagonal" D = {(x,y) : x + y = const}? Blocks on the same anti-diagonal fall in parallel.

Hmm, let me think about the problem in terms of "the process is equivalent to sorting blocks in a global order and dealing them out".

Let me think about the case where all columns have the same set of blocks... 

Let me think about a cleaner formulation of the whole process. 

**Key insight attempt**: Think of the process as follows: define for each block b a value r_b = "the number of blocks that will be below it in its column when it lands". Hmm.

Let's think about the first removal: it removes the first block of each column at step max_c(y_{c,1}). The second removal: after that, column c's next block b_{c,2} needs to reach row 1. Its position at A_{S_1} is max(1, y_{c,2} - S_1) [assuming it's the only remaining block in the column, which is true if the column has only 2 blocks or the others are higher up]. Hmm, wait, if the column has 3 blocks with y_1 < y_2 < y_3, then after the removal, b_2 and b_3 are both falling. b_2 lands at row 1 when? It's at position max(2, y_2 - t) before the removal. After the removal at step S_1, at A_{S_1} it's at max(1, y_2 - S_1). Then it continues falling: it reaches row 1 at time S_1 - 1 if y_2 - S_1 ≤ 1, i.e., y_2 ≤ S_1 + 1. Hmm, let me recompute: at A_{S_1}, b_2 is at row max(1, y_2 - S_1). Then it falls one row per step: at A_{S_1 + k}, it's at max(1, y_2 - S_1 - k). So it's at row 1 at time S_1 + max(0, y_2 - S_1 - 1) = max(S_1, y_2 - 1). 

Hmm, so the second block of column c reaches row 1 at time max(S_1, y_{c,2} - 1)?? Let's sanity check with a simple case: W=1, column with blocks at y=1 and y=2. Hmm, W=1: S_1 = y_{c,1} = 1. Then block b_2 at y=2: at A_0 it's at row 2. Step 1: bottom row = row 1 has the block → full (W=1) → remove. Then fall: b_2 at row 2 → row 1. So A_1 has b_2 at row 1. So b_2 reaches row 1 at time 1 = max(S_1=1, y_2 - 1 = 1) = 1 ✓. Then step 2: bottom row full → remove b_2 at step 2. So b_2 dies at step 2 ✓ (as computed earlier: block with y=2 dies at step 2 ✓).

Another check: W=2, col1 has blocks at y=1, y=5; col2 has block at y=3. S_1 = max(1, 3) = 3. At step 3, col1's b_1 (row 1), col2's block (row 3-2 = 1 at time 2, at row 1 at time 2)... let's compute: col2's block reaches row 1 at time y-1 = 2. col1's b_1 at row 1 at time 0. So at time 2, both columns have row 1 occupied → removal at step 3 ✓ = S_1 = max(1,3) = 3 ✓. At step 3: remove both. Then fall: col1's b_2 at position 5-2 = 3 at time 2, then falls to 2 at A_3. col2 empty. Now col2 has no blocks → future removals need col2's blocks... col2 has no more blocks → no more removals. Then b_2 falls to row 1 and stays.

OK. So the general algorithm needs to handle: for each column, the sequence of blocks landing at row 1 over time, and the synchronization.

Let me now think about the following approach: **simulate the process in "rounds"**. 

Let's define the state as: for each column, a pointer to the next block to land, and the "free-fall time" info. And we simulate events.

Let me define more carefully. Let's think about what determines a block's landing.

Let's track for each column c: 
- `pos_c`: the current position of the lowest pending block at the current time t (or infinity if no pending blocks).
- `h_c`: the stack height.

The lowest pending block lands at time t + (pos_c - h_c - 1) if pos_c > h_c + 1, at row h_c+1.

But we also need to handle the case where the pending block is blocked by... nothing. Pending blocks in a column: the lowest is always in free fall (nothing below it except the stack which is below its landing point). Yes.

Hmm wait, but there's a subtlety: what if the stack is "in the air"? We established stacks are contiguous from row 1 in states A_t. But between states (during a step), the removal + fall happens... Let's define everything at states A_t (integer times). Then landing events happen at integer times: a block lands at row h+1 at time t means in state A_t it's at row h+1 and it won't move unless something below is removed.

So the event simulation at integer times:
- At time t, the state A_t is known.
- The next landing in column c: the lowest pending block at position pos_c (at time t) lands at row h_c+1 at time t + (pos_c - h_c - 1).
- Actually careful: during those steps, h_c might change due to a removal.

So the algorithm: process events in time order. Events: landings (per column) and removals. The removal happens at step t+1 if at state A_t all columns have h_c ≥ 1.

Hmm, but how do we know when the removal condition is first met? We'd have to check at each time. The condition "all h_c ≥ 1" changes only when some h_c changes from 0 to ≥1 (a landing) or from ≥1 to 0 (a removal). So we can maintain a counter.

Hmm, but there's a catch: after a removal, all columns with h_c ≥ 1 lose their bottom block. So columns with h_c = 1 go to 0. So the condition changes at removal events too.

Let me structure the algorithm:

```
t = 0
for each column c: h_c = 0; pending list; compute pos of lowest pending at time 0: pos = y (initial).
   Actually at time 0, the lowest pending block is at row y_{c,1} (the smallest Y).
count_full = number of columns with h_c >= 1... 
```

Wait, but the condition for removal isn't "all h_c ≥ 1" in terms of just counts; it's about the actual state. If h_c ≥ 1, the stack occupies rows 1..h_c so row 1 is occupied ✓.

So: removal at step t+1 iff ∀c: h_c(t) ≥ 1.

Algorithm:
```
t = 0
compute h_c(0) = 0 for all c (initially no blocks are settled? Well, blocks at row 1 initially are "settled" at row 1 — h_c = number of blocks at row 1 initially, which is 1 if some block is at (c,1)).
```
Hmm, careful with initial conditions: blocks initially at row 1 are at rest. So h_c(0) = [column c has a block at row 1]. And the lowest pending block: the smallest Y block in column c that is not at row 1... Let's define: blocks in column c sorted by y: y_1 < y_2 < ... < y_k. If y_1 = 1, then it's settled at row 1, h_c = 1, and the lowest pending is y_2. Else h_c = 0 and lowest pending is y_1 at position y_1.

Landing time of the lowest pending block = pos - (h_c + 1) + t.

Then, the next event time = min over columns of the next landing time, and also we need to detect when all h_c ≥ 1.

Hmm, the removal detection: we want the earliest time t ≥ current where all h_c ≥ 1. As we process landings, the set of columns with h_c = 0 shrinks. Let's maintain the set of columns with h_c = 0 ("empty columns"). A column becomes non-empty when it has a landing (h_c goes 0 → 1). Wait, but h_c can go back to 0 only at removals.

So: the earliest time when all columns have h_c ≥ 1 = max over "still-empty columns" of (their next landing time), if there are empty columns; if no empty columns, then the removal is immediate at the next step.

Hmm, that's a nice way to think: let E = set of columns with h_c = 0 at the current time. If E = ∅ → removal at step t+1. Otherwise, the next candidate removal time = max_{c ∈ E} (landing time of the block that will make h_c ≥ 1) — but careful: landings happen at other columns too, and after each landing, E shrinks. Also, could a column's h_c go from 1 to 0 without a removal? No, blocks only move down; the stack stays contiguous from row 1. So h_c decreases only at removals.

Wait, one more: what if a column's stack is removed and it becomes 0, while others remain? Then E includes that column, and we wait for it to get a new block at row 1.

So the algorithm:
```
Process:
  current time t, states h_c, pending blocks.
  Loop:
    compute for each column the next landing time (or infinity).
    Let E = {c : h_c == 0}.
    If E is empty: a removal happens at step t+1. Perform removal: for each column with h_c ≥ 1, remove the bottom block (death time = t+1); h_c -= 1 for all columns with h_c ≥ 1... but careful: the blocks above fall one cell.
      Actually, after the removal and the fall, the state A_{t+1}: all blocks that were at rows ≥ 2 in the stack move down by 1 (if they can). Since the stack is contiguous from row 1 (before removal), after removing row 1 the stack is at rows 2..h, and after falling it's at 1..h-1 ✓. Pending blocks fall one cell each (they were falling).
      Then t = t+1 and recompute.
    Else: next event = min( min over c of next landing time, max over c in E of next landing time )... 
      Actually the next event is min(over all c of next landing time), and if that landing time equals max_{c∈E} landing time... hmm.
```

Let's simplify: the next event is the minimum landing time among all columns; but we also need to check if after processing all landings up to some time, the removal becomes possible. Since removal requires all columns to have h_c ≥ 1, and the "last" column in E to get a block is at time M = max_{c∈E} (time when h_c becomes ≥ 1). Then removal at step M+1 (if no other changes). But between now and M, landings occur in non-E columns; those don't affect E. So the next removal time is M+1 where M = max_{c ∈ E} landing_time(c) (the time when column c's next block lands). Hmm, but landing_time(c) is computed at the current time; as time advances and landings occur in column c, the "next landing" changes. So we can recompute iteratively: 

next_removal_time = max over c ∈ E of (time when column c next lands a block). But careful: a column c ∈ E might have multiple landings before... no, the first landing after the current time makes h_c ≥ 1 (from 0). So M = max over c∈E of (first landing time of column c after current time). Then removal at step M+1 — provided nothing changes E before then. But could a landing happen at time M in column c ∈ E and then... at state A_M, h_c ≥ 1 for all c ✓ → removal at step M+1 ✓.

But wait, there's an issue: what if two columns land at the same time? Fine.

And what if E is non-empty but some column in E never lands again → no more removals ever → all remaining blocks live forever.

So the algorithm: 
- Compute the "removal time" R = max over c∈E of (next landing time of column c). If some column has no more pending blocks → R = ∞.
- The next event is min(next landing among all columns, R). Hmm, but if R is the min, then we process the removal. Otherwise we process a landing.

Hmm, but processing landings one at a time: total landings is O(N) as argued. And each removal event is O(W) which could be up to 2e5 per event and there could be O(N/W) events → O(N) total. 

But hold on: is the number of landings really O(N)? Let me re-examine. Each landing increases some h_c by 1. Removals decrease heights. Total landings = total increase in heights = (final total height - initial) + total decrease = ... over the whole simulation, the total number of landings ≤ N + total removals ≤ N + N (each removal removes ≥1 block, and total blocks removed ≤ N, so total removal events ≤ N). Hmm, that's too weak: total removals ≤ N means at most N blocks are removed, and each removal event removes W blocks, so events ≤ N/W. Total decrease in heights = number of removal events × (number of columns with h ≥ 1) ≤ N/W × W = N. So total landings ≤ N + N = 2N ✓. 

But the issue: each landing event costs O(log) with a heap, so O(N log N) total. But wait, when we do a removal, we need to update all W columns' states → O(W) per event → total O(W × N/W) = O(N) ✓.

Hmm, but actually, each removal removes W blocks and we need to compute their death times — that's O(W) per event, and there are ≤ N/W events → O(N) total ✓.

But there's a subtlety: the landing of a block and the recomputation of the column's next pending block position. Let's think about how to compute the position of the next pending block after a landing.

Let's define, for column c, at time t: the lowest pending block b at position p (at time t). It lands at time t_l = t + (p - h_c - 1) at row h_c+1. What about the next pending block b'? Its position at time t is p' and at time t_l it's at p' - (t_l - t) — but only if it was falling the whole time. Is that true? b' is above b. Both are falling (b is falling since it hasn't landed). If b' were blocked, it would be blocked by b (since b is the lowest pending, the only thing between b' and b... hmm, there could be other pending blocks between them, but all falling at the same speed). So the gap between b and b' is constant while both are pending and falling. Actually, is that guaranteed? Both fall at speed 1 as long as neither lands. b' can't land before b (as argued). So the gap p' - p is constant until b lands.

When b lands at time t_l at row h_c+1, b' is at row (h_c+1) + gap where gap = p' - p... but wait, at time t_l, does b' move? b was at row h_c+2 at time t_l - 1 and moved to h_c+1 and landed. b' was at h_c+2+gap. At time t_l, the cell below b' is h_c+1+gap which is empty (since b landed at h_c+1 and the stack top is h_c+1). So b' moves to h_c+1+gap ✓.

So: after b lands, the new lowest pending block b' is at row (h_c + 1) + gap where gap = p' - p (computed at the current time t). So we need to know p' = the position of the next pending block. Hmm, we can maintain per column a sorted structure... but we know the blocks in the column sorted by Y; the pending blocks are a contiguous suffix? No! Pending blocks are those that haven't landed. Since blocks land in Y order, the pending blocks form a contiguous suffix of the column's Y-sorted list ✓ (the landed ones are a prefix). 

So for column c, we have a pointer to the first pending block. And we need the position of the next pending block after the current one lands. The gap: we need to know the position of block b' at time t. Hmm.

Alternative: maintain per column the position of the "front" pending block, and also the relative offset to the next pending block. The offset changes only when a landing occurs (when a block lands, the gap to the next block shrinks? Let's see: b at row h+1+g' ... hmm let me recompute.

Let me re-derive: at time t, block b at row p, block b' at row p' > p. Both falling at speed 1. b lands at time t_l = t + (p - h - 1) at row h+1. At that time, b' is at p - (t_l - t) = p - (p - h - 1) = h+1 + (p' - p) = h + 1 + gap where gap = p' - p. So the new lowest pending (b') is at row h+1+gap, and the new stack height is h+1. So the new gap between the stack top and b' is gap.

So we need to track the gap. How do we get the gap? We need the position of b'. We know all blocks in the column with their Y values. But their positions depend on history. Hmm.

Alternative approach: track the position of each pending block "virtually": since all pending blocks in a column fall at the same speed until the first one lands, we can define a per-column "virtual time shift". Hmm.

Let me think differently: let's track for each column c a value `z_c` = the position of the "phantom" reference. Actually here's a cleaner idea: For column c, let's track the position of the first pending block b (call it p, at time t). The other pending blocks are above. When b lands, we need the position of b'. 

Idea: Note that b' at time t is at position p' where p' ≥ p + 1. When b lands, b' is at (h+1) + (p' - p). Hmm, we need p'. 

Alternative idea: process the column's blocks in a different way: note that b' will land at row (h+1) + 1 = h+2 eventually... but not necessarily immediately.

Hmm, but here's a thought: maybe we don't need to track individual positions of upper pending blocks. Because: when block b lands at row h+1 at time t_l, and block b' is above at row q ≥ h+2, then b' will land at row h+2 at time t_l + (q - h - 2)... but q depends on history.

Let's think about the position of b' differently: b' has been falling since the last "landing" event in this column. Hmm, but the falling might have been interrupted... no, actually pending blocks are always falling (they're pending, meaning not at rest). Hmm, is that true? A pending block is one that hasn't come to rest. Could a pending block be at rest temporarily? E.g., block at row 2 with a settled block at row 1 and another settled block at row 3? Impossible (stack is contiguous). So the cell below a pending block: either it's the stack top (then the block would land, contradiction) or empty. So yes, pending blocks are always falling. ✓

So all pending blocks fall at speed 1 continuously. Therefore, the position of block b (the first pending) at time t is: (its position at the time it became pending) - (t - t_became_pending). And similarly for others. So if we track when the "pending window" started... but each block becomes pending at a different time (when the block below it lands). Hmm, but here's the thing: when b lands, b' becomes the first pending, and we know its position at that moment. So we need to know b's position at the moment b lands to compute the gap.

Let's track: for column c, maintain `p` = position of the first pending block at the current time t. Also maintain `delta` = gap to the next pending block (b' - b). Hmm, but we don't know the gap without knowing b'.

Alternative: maintain, for each column, the position of the first pending block AND a "list of pending blocks with offsets from the first". Since the offsets are constant until the first lands, we could store: when block b is the first pending with position p at time t, the offsets are fixed. When b lands at time t_l at row h+1, the new first pending (b') is at row h+1+offset_1 where offset_1 = p' - p... which we need.

Hmm, so we need the offset. But we can compute the offset only if we know the positions. Circular.

New idea: Let's track per column the position of the topmost... no.

**Alternative idea**: track per column the position of the *last* pending block? No.

**Better idea**: Note that the offsets between consecutive pending blocks are constant while they're all pending. When block b (first pending) lands, the offsets change: b' is now at stack_top+1+old_offset... wait, I need to recompute. Let's say at time t: b at p, b' at p+d (d ≥ 1). b lands at time t_l at row h+1, and b' is at row h+1+d at that time. So the new stack top is h+1, and b' is at h+1+d. So the new "offset" from the stack top is d. And the new first pending is b', at position h+1+d, and the next pending b'' is at h+1+d+d' where d' = old offset between b' and b''. So the offsets are preserved!

So we can store the offsets of pending blocks relative to the first pending block, and they never change while pending. Hmm, but we need to know the actual positions to determine the offsets. Ugh — the offsets are determined by the initial positions minus the landing history.

Hmm, wait. Let's think about the offsets between consecutive pending blocks. Initially, the pending blocks in column c are at rows y_1 < y_2 < ... (some suffix), with offsets y_{i+1} - y_i. These offsets are preserved as long as they're all pending. When the first lands, the offsets between the remaining ones are unchanged. So: **the offsets between consecutive pending blocks in a column are always equal to their initial Y differences**! Because blocks fall at the same speed and the relative distances only change when a landing occurs, and landings occur from the bottom.

Wait, let me double check with an example: column with blocks at y = 1, 5, 6 (W=1... let's ignore removals). h=0 initially, pending = all three at rows 1, 5, 6. First pending b=1 at row 1: it lands immediately (at time 0) at row 1 (h becomes 1). Now b' = 5 at row 5, offset from stack top = 4. Then b'' = 6 at row 6, offset from b' = 1 ✓ (initial difference). Then b' lands at row 2 at time 5-2 = 3: at time 3, b' is at row 2 ✓, and b'' was at row 6-3 = 3 → after b' lands at row 2 at time 3, b'' moves to... at time 3, b'' was at 3 (from 6-3), and the cell below is 2 which is now occupied by b' → so b'' stays at 3. So the offset between stack top (2) and b'' (3) is 1 ✓. Great, the offsets are preserved.

Hmm, but wait: in that example, at time 3, b'' was at row 3 = 6-3. And the offset from b' (at row 2) is 1 ✓ consistent with initial difference (6-5=1) ✓.

Another example: blocks at y=2 and y=3 in a column, stack height 0. b=2 lands at row 1 at time 1. b'=3 at time 1 is at row 2, offset from b (which was at row 2 at time 1 before landing? hmm). Let's redo: at time 0, b at row 2, b' at row 3, offset 1. b lands at time 1 at row 1 (h goes 0→1). At time 1, b' is at row 2. New offset from stack top (row 1) = 1 ✓ = old offset ✓.

Great. So: **the offset between consecutive pending blocks is constant and equal to their initial Y difference**. But is it really always equal? Let's consider a trickier case: blocks at y=1, 2, 10 in a column with h=0. b=1: lands at row 1 at time 0. b'=2: offset 1 from b, at row 2, lands at row 2 at time 0 (already there). Then b''=10: offset from b' = 8. After both land, h=2, b'' at row 10, offset from stack top (2) = 8 ✓.

Another: blocks at y=3, 4 with h=0: b=3 lands at row 1 at time 2. At time 2, b'=4 is at row 2 → offset from stack top 1 ✓.

Now a case where the block lands and the one above is right on top: blocks at y=2,3, h=0, and at time 1, b lands at row 1, b' at row 2. Then at time 2: b' falls to row 2? The cell below is row 1 which is occupied → stays at row 2 ✓. So b' lands at row 2 at time 1. So landing time of b' = 1 = (position 2 at time 1) - (h+1 = 2)... landing when position = h+1 = 2 → at time 1 ✓.

OK so here's the refined model for a column:
- Pending blocks in Y order: b_1, ..., b_m (a suffix of the column's blocks).
- The first pending block b_1 at time t is at position p_1(t) = P_1 - (t - t_1) where... let's just track p_1 at the current time.
- The gap between b_1 and b_2 is g_1 = initial Y difference? NO wait. Hmm, careful: the gap between b_1 and b_2 is the initial Y difference only if they haven't been affected. But actually when b_1 lands, b_2's position relative to the stack top becomes the previous gap. So the "gap" that matters for computing the next landing is the gap between the current first pending and the next pending, which is preserved as the difference of their positions... 

Hmm, let me re-define cleanly: Let the pending blocks be at positions q_1 > q_2 > ... (rows) at time t, with q_{i+1} - q_i = Δ_i = (Y_{i+1} - Y_i) initially? We showed that the differences are preserved. Let me double check with a case where a landing "compresses": Suppose stack height h=3, pending blocks at rows 5 and 6 (Δ=1). Block at row 5 falls to row 4 and lands at time t_l (stack becomes 4). Block at 6 moves to 5. Then it lands at row 5 at time t_l. So at time t_l, both land. The difference is preserved ✓.

Another: stack height 3, pending at rows 5 and 10 (Δ=5). Block at 5 lands at row 4 at time t_l; block at 10 is at 10-(t_l - t) = 10 - (5-4) = 9. So the new gap from the stack top (4) to the next pending (9) is 5 ✓.

Great, so differences between consecutive pending blocks are constant. So we can track: for each column, a pointer to the first pending block index, its current position p, and... we need the position of the next pending block = p + Δ where Δ = Y_{next} - Y_{cur}? Is that right? Since the difference between consecutive pending blocks is preserved and equals the initial Y difference ✓ (because initially they're at their Y positions and all move at speed 1).

So: position of next pending = p + (Y_{next} - Y_{cur}) where cur is the current first pending. 

So when b_cur lands at row h+1 at time t_l, the next pending b_next is at row (h+1) + (Y_{next} - Y_{cur}).

Wait let me double check with the example: stack h=0, pending at rows 2 and 3 (Δ=1). b_cur at row 2 lands at row 1 at time 1. Then b_next is at row 1 + 1 = 2 ✓ (as computed).

Another: stack h=3, pending at 5 and 10. b_cur (at 5) lands at row 4 at time t_l. b_next is at 4 + 5 = 9 ✓.

So the algorithm per column:
- `pend_idx`: index of the first pending block.
- `p`: its position at the current time t.
- Landing time: t + max(0, p - h_c - 1)? If p > h_c + 1, landing time = t + (p - h_c - 1). If p == h_c + 1, it should have landed already (so p > h_c+1 always for a pending block? At the moment it becomes pending, could it be at row h+1? Let's see: after b_cur lands at row h+1 (new h = h+1), b_next is at (h+1)+Δ ≥ h+2 ✓. So p ≥ h+2 always ✓.)

Great, so landing time of the current pending block = t + (p - h_c - 1), landing row = h_c + 1, then h_c += 1, p becomes (h_c_new) + Δ_next = (h+1) + Δ... and pend_idx advances.

Now the removal handling: at a removal event (step t+1 given state A_t with all h_c ≥ 1):
- All blocks at row 1 die (death step = t+1). These are the bottom blocks of each column's stack.
- h_c -= 1 for all c.
- All pending blocks fall one cell: p -= 1 for all c (since each pending block falls one cell — yes, because the cell below is empty after the shift).
  Hmm, careful: after removing the bottom block, the stack is at rows 2..h; the pending blocks above are at positions p_c. Do all of them fall? A pending block falls iff the cell below is empty. The stack occupies rows 2..h (before falling, but processing is bottom-to-top so the stack falls first). So the pending block at p_c: cell below is p_c - 1; is it occupied? The blocks between the stack top (h) and p_c: none (since the pending blocks are the only ones above the stack, and p_c is the first pending, so p_c ≥ h+1... hmm, p_c could be h+1? Let's see: if p_c = h+1 then the block would be resting on the stack → it would have landed. So p_c ≥ h+2. After the removal, the stack is at rows 2..h (top at h), then falling to 1..h-1 (top at h-1). The pending block at p_c falls to p_c - 1 if p_c - 1 is empty. p_c - 1 ≥ h+1 > h = old stack top → empty ✓. So yes, all pending blocks fall one cell ✓.
  
  Wait, but I need to double check the case where p_c - 1 equals... the stack top after falling is h-1, and p_c - 1 ≥ h+1 > h-1 ✓ empty.

  Hmm, but actually careful: after the removal at step t+1, the removal removes only the row-1 blocks. Then all blocks fall one cell. The stack was rows 1..h; after removal, rows 2..h; after falling, rows 1..h-1 ✓. So new h_c = h_c - 1 ✓ and p_c decreases by 1 ✓.

Hmm, but wait: what if the column has h_c = 0? Then no removal in that column and the pending block falls (if possible) ✓ p_c -= 1.

But hold on: at a removal event, ALL columns have h_c ≥ 1 (by the condition). So all W columns lose a block ✓.

Now, the event-driven simulation:
```
t = 0
initialize h_c, p_c (first pending position = Y of the first block in the column, if it's not at row 1; if the first block is at row 1, then h_c = 1 and the first pending is the second block at position Y_2).
Loop:
  1. Compute the set E of columns with h_c == 0.
  2. If E is empty → removal event at step t+1: perform it, t += 1, continue.
     Wait, but this could loop many times? Each removal reduces heights; total removals ≤ N. Actually each removal event processes W columns... total work O(W × #events) ≤ O(W × N/W) = O(N) ✓.
  3. Else: compute R = max over c ∈ E of (landing time of column c) [∞ if some column in E has no pending blocks → then no more removals, break].
     Compute L = min over all c (with pending blocks) of landing time.
     If L < R: process the landing at time L (there might be multiple landings at the same time L in different columns) → advance time to L, process them, continue.
     Else (L == R or L > R): advance time to R, process removal at step R+1.
```

Hmm, careful with the "advance time to R" and processing: at time R, all columns in E have landed (h_c ≥ 1) — and columns not in E already had h_c ≥ 1. So at state A_R, all h_c ≥ 1 → removal at step R+1.

But careful: landings at time R: a column in E lands at time R making h_c ≥ 1; also other columns might land at time R. Both are consistent with state A_R having all h_c ≥ 1. So we should process landings with time ≤ R first, then do the removal.

Let me restructure:
```
loop:
  compute L = min landing time over all columns with pending blocks.
  compute R = max over c ∈ E of (landing time of column c), where E = {c : h_c == 0}. If E empty, R = -inf (meaning removal is immediate at t+1... i.e., R = t? hmm).
```
Hmm, let me define: if E = {c : h_c = 0} is empty, then the removal happens at step t+1 (i.e., at time t, the state A_t has all h_c ≥ 1). Let's set R = t in that case (the removal occurs at step t+1 given state A_t). Actually let's define R as the earliest time τ ≥ t such that at state A_τ, all h_c ≥ 1. If E = ∅ at time t, then R = t. Otherwise R = max over c∈E of the time when column c next lands (which makes h_c ≥ 1). Note: this is well-defined as long as each column in E has a pending block. Then at step R+1, a removal occurs.

Then:
- If L ≤ R: process all landings at time L... hmm, but if L ≤ R, we advance time to L and process landings at L, then recompute. But careful: if L = R, then we should process the landings at time R and then do the removal. Let's handle: if L < R: advance to L, process landings at time L (all columns with landing time = L), continue. If L == R: advance to R, process landings at time R (those columns now have h ≥ 1), then R is still valid (all h ≥ 1 at time R) → do the removal. Hmm, but after processing landings at time R, is it guaranteed that all h_c ≥ 1? The columns in E landed at ≤ R; those not in E already had h ≥ 1 and landings only increase h ✓. So yes.

Hmm, but there's a subtlety: after processing landings at time L < R, the recomputation of R and L is needed (cheap if we maintain a heap).

Implementation with heaps:
- Heap H1: (landing_time, column) for all columns with pending blocks. Pop the min; if it's stale (recomputed), skip.
- For R: we need max over c ∈ E of the landing time of c. Maintaining a max over a dynamic set E... E shrinks over time (columns leave E when they land) and grows at removals (columns whose h drops to 0). Hmm. We can use a heap too: maintain a max-heap of (landing_time, column) for c ∈ E, but entries become stale. Alternatively, since E is a set that changes, we can use a different approach: 

Alternative approach: maintain a min-heap of landing events (time, column). Also maintain the set E. To compute R, we need max over E of the current landing time. We could use a lazy max-heap: push (landing_time, column) whenever a column's landing time changes or it joins E; when querying R, pop from the max-heap until we find a column in E with the matching (current) landing time. Since each push corresponds to a change in landing time (O(N) total pushes) plus join-E events, this is O(N log N) amortized ✓.

Hmm, but there's a catch: the max-heap must contain the *current* landing time for each column in E, and we need the max. When we pop entries that are stale, we discard them. But if a column's landing time increases later... can it? A column's landing time changes when: a landing occurs in that column (h increases → the next pending block lands earlier? Let's see: after a landing at time t_l, the new pending block's landing time = t_l + (new p - h - 1) which could be later than the previous landing time... yes, landing times of subsequent blocks are later). Hmm, so a column's "next landing time" increases over time. So the max-heap entries for a column would need to be updated (push new entries, discard old). Since each column's landing time is recomputed at each of its landings, the total number of pushes is O(total landings) = O(N) ✓.

Hmm, wait. But there's a subtlety: we need max over E of the *current* next landing time. When we pop from the max heap the entry with the largest time, we check if the column is in E and the entry is current; if not, discard and pop again. That works.

Alternatively, simpler: note that R is needed only to decide whether to process the next landing or the next removal. Alternatively, we can just process events in time order and check after each event whether the removal condition holds. Specifically:

```
t = 0
while True:
   # find next landing
   if no columns have pending blocks: break (no more events; all blocks live forever)
   L = min landing time (from heap)
   if E == empty (i.e., all columns have h ≥ 1) at time t:
       # removal now at step t+1
       do removal; t += 1; continue
   # we need to know if a removal will occur before the next landing:
   R = max over c in E of next landing time
   if L >= R: 
       # advance time to R, processing landings at columns in E with time <= R... 
       hmm, but landings at times < R in other columns must be processed too. 
```
Hmm, that's not right: if L < R, we process the landing at L first. If L ≥ R... but R is the max over E of their landing times, and L is the min over ALL columns. If L ≥ R, then all landings happen at times ≥ R ≥ (landing times of E columns), meaning the E columns land exactly at R (since R is the max of their landing times and R ≤ L ≤ their landing times → all equal R). Hmm, so if L ≥ R, then all columns in E land at time exactly R, and other columns land at ≥ R. So we can advance time to R, process all landings at time R... but wait, there might be landings in non-E columns at times in [t, R) — no, since L ≥ R ≥ t... if L > R, there are no landings before R. If L == R, landings happen exactly at R. OK so:

if L > R: advance time to R (no landings in between), do the removal at step R+1... hmm, but wait: at time R, all E columns have landed. But is it true that at time R all columns have h ≥ 1? Yes: E columns landed at R (making h ≥ 1) and non-E columns had h ≥ 1 already ✓. But careful: could a non-E column have landed at a time < R? That's fine (h only increases).

Hmm, but actually there's a subtlety I keep missing: at time R, some column might land and... no, h only increases with landings ✓.

if L == R: process the landings at time L=R (all columns with landing time R), then all h ≥ 1 → removal.

So the loop is:
```
while True:
    if E is empty: do removal at step t+1; t += 1; continue.
    else:
        L = min landing time over all columns with pending blocks.
        R = max over c in E of landing time of c.  # ∞ if some c in E has no pending blocks → then break (no more removals)
        if L > R: t = R; do removal at step t+1... 
```
Hmm wait, I need to be careful: after setting t = R and processing the landings that happened at time R (in E columns and possibly others), we then do the removal at step t+1 = R+1. But the state A_R must be computed: landings at time R must be applied. Then the removal.

Let me restructure the loop to always: (1) advance time to the next event time, (2) process events at that time, (3) check for removal.

Cleaner:
```
t = 0
init states
while True:
    # Determine the next event: removal or landing.
    if E == empty:
        # removal at step t+1
        removal(t+1); t += 1; continue
    R = max_{c in E} landing_time(c)   # may be inf
    if R == inf: break   # no more removals ever
    L = min over all columns with pending blocks of landing_time
    if L <= R:
        # process all landings at time L (there might be several)
        # but careful: we must advance time to L, and update the states of columns landing at L, and also update the positions of other columns' pending blocks to reflect time L.
        process_landings_up_to(L)
        t = L
        continue  # loop again: recompute E, etc.
    else:
        # L > R: advance to R (no landings happen in (t, R))
        # all columns in E land at time R; update their states; time = R
        process_landings_up_to(R)  # this includes the E columns' landings at R
        t = R
        # now E should be empty
        # removal at step R+1
        removal(t+1); t += 1; continue
```

Hmm, this has redundancy: `process_landings_up_to(L)` should handle multiple landings at the same time and update all columns' pending positions to reflect the new time. Updating all columns' pending positions to reflect elapsed time is O(W) per call — too slow if called O(N) times!

Better: keep a global time offset. Since all blocks fall at the same speed between events, we can store positions in "absolute" terms: define the "virtual position" v_b = y_b (initial). Then the actual position at time t of a block that has never been affected by landings is y_b - t. Hmm, but blocks that landed are at fixed rows.

Let's use a global "time shift": let's store, for each column, the pending position in terms of a formula: pos_c(t) = P_c - (t - T_c) where P_c is the position at time T_c. Instead, let's store the "free-fall time" parameter: for a pending block, define f = "the time at which it would reach row 0" or something. Let's define for each pending block b: its position at time t is (Q_b - t) where Q_b is a constant while the block is falling freely. Since all pending blocks fall freely (we established pending blocks are always falling), we can store Q_b = position + t. Then:
- Landing condition: the block lands when its position would reach row h_c + 1, i.e., when Q_b - t = h_c + 1 → t = Q_b - h_c - 1.
- When the block below lands at time t_l, the next pending block's new Q: its position at time t_l is (old Q - t_l), and after landing of the block below (which is at row h+1), the next block's Q stays the same? No! Because the next block's position at time t_l is Q_old - t_l, and it continues falling freely → its Q remains Q_old. Wait, but I derived earlier that the new first pending block's position is (h+1) + Δ. Let's check consistency: Q_old = p + t (position p at time t). The current block lands at time t_l = Q_old - h - 1 (when position = h+1). At time t_l, the next block's position = Q_old + Δ - t_l = Q_old + Δ - Q_old + h + 1 = h + 1 + Δ ✓ matches. And its Q = Q_old + Δ (unchanged!) ✓ 

So: for pending blocks, Q_b = position + time is invariant while pending. And when the previous block lands, the next block's Q is unchanged ✓. So we can precompute: Q for the first pending block in a column, and when it lands, the next pending block's Q = Q_prev + (Y_next - Y_prev)... Hmm, but that's just cumulative: Q for block at index i = Y_i - (something)? Let's see: initially (time 0), the first pending block b_k is at row Y_k, so Q = Y_k. When it lands and the next becomes pending, Q_{next} = Q_k + (Y_{k+1} - Y_k) = Y_{k+1}. Interesting! So Q_b = y_b for the first pending block always?! 

Hmm, wait. That can't be right, because the Q values should account for the blocks having landed. Let me re-check: at time t=0, column with blocks at rows 1, 5, 6 (W large, no removals). h=0 initially... but the block at row 1 is settled (h=1). Let's say the first pending is the block at row 5: Q_5 = 5. It lands at row h+1 = 2 at time 5 - 2 = 3. At time 3, the block at row 6 is at row 3 = 6 - 3 ✓ (Q_6 = 6). Then it lands at row 3 at time 6 - 3 = 3 ✓ (h becomes 2 after the previous landing). ✓. So Q_b = y_b always? Let's check a case with removals: 

Column c: block at y=10, and a removal happens at step 5 affecting this column's stack. Suppose at time 5, the stack has height 3 and the pending block is at row 10 - 5 = 5?? But that's below the stack top+1 = 4... contradiction. Hmm, the pending block can't be below the stack. Let's think: pending block at row p ≥ h+2 at time t. So Q = p + t ≥ h + 2 + t > t. Hmm, so Q ≥ t + 2. OK.

Let's test: column with blocks at y=3 and y=10 (W=1, but let's ignore removal for a moment... W=1 means removals immediately). Let's use W=2 with the other column having a block far away.

Column c1: blocks at y=3, y=10. Column c2: block at y=100.
- t=0: h_1 = 0, first pending = block A (y=3), Q_A = 3. Lands at row 1 at time 3 - 0 - 1 = 2. Block B (y=10): Q_B = 10.
- At time 2: A lands at row 1 (h_1 = 1). B at position 10-2 = 8. 
- B lands at row 2 at time 10 - 1 - 2 = 7.
- t=2..: no removal until c2 has a block at row 1, which is at time 99. So no removals in between.
- At time 7: B lands at row 2, h_1 = 2.
- At time 99: c2's block lands at row 1 (h_2 = 1). c1 has h_1 = 2 ≥ 1. So at time 99, all columns have h ≥ 1 → removal at step 100. At that point, the bottom block of c1 (A at row 1) dies, and the bottom block of c2 dies.

OK so Q_b = y_b holds here. Let's test a case where a removal changes things:

W=1, blocks at y=1 and y=2 in column 1 (say W=1).
- t=0: h=1 (block at y=1 settled at row 1). First pending: block at y=2, Q=2. Lands at row h+1 = 2 → time 2 - 1 - 1 = 0. So it lands at time 0 (already at row 2) ✓ h becomes 2.
- Removal: at time 0, all columns (just column 1) have h ≥ 1 → removal at step 1: the block at row 1 dies. Then h becomes 1, and the pending... no pending. All blocks fall: the block at row 2 falls to row 1 at A_1.
- At time 1: h_1 = 1 (the block now at row 1). Removal at step 2: it dies ✓.

OK. Now let's think about whether Q_b = y_b in general. The concern: when a removal happens, all pending blocks fall one cell, which keeps Q invariant ✓ (position decreases by 1, time increases by 1). And landings: shown Q invariant ✓. And a column's h changes at landings (increase) and removals (decrease). So Q_b = y_b + (initial offset 0) ✓ always.

Hmm nice, so for pending blocks, the landing time of block b in column c = (y_b - t) - h_c - 1 + t... wait: position at time t is y_b - t. It lands when position = h_c + 1 → but h_c changes over time. The landing time = (time when position = current h_c + 1). If h_c is constant until then: y_b - t_land = h_c + 1 → t_land = y_b - h_c - 1. 

So the landing time of a pending block b = y_b - h_c - 1 where h_c is the current stack height (which doesn't change until b lands, since only b's landings and removals change h_c, and removals happen at global events which we detect). Hmm, but h_c could change due to a removal before b lands. In the event simulation, when a removal occurs, we recompute h_c and the pending blocks' landing times.

So the landing time formula: t_land(c) = y_{b} - h_c - 1 where b is the first pending block of column c. And note this must be ≥ current time t. Let's verify: at time t, the first pending block's position = y_b - t ≥ h_c + 2 → y_b - h_c - 1 ≥ t + 1 > t ✓.

Hmm, but is y_b - t ≥ h_c + 2 always maintained? After a removal, h decreases by 1 and positions decrease by 1 → the gap is preserved ✓. After a landing, h increases by 1 and the new first pending has position = h_new + 1 + Δ ✓ (≥ h_new + 2).

Great, this is a clean model!

So the per-column state: (h_c, index of the first pending block). The next landing time of column c = y_{first pending} - h_c - 1 (if any pending).

Now the simulation:
```
t = 0
for each column: h_c = (1 if there's a block at row 1 in that column else 0); first pending = the smallest-Y block with Y > 1 if h_c == 1 else the smallest-Y block.
```
Hmm wait, careful: if a column has a block at row 1 initially, then h_c = 1 and the first pending is the next block. But what if a column has multiple blocks at row 1? Impossible (distinct cells).

Hmm, but here's a subtlety: what if a column has blocks at rows 1 and 2 initially? Then h_c = 1 (only the block at row 1 is settled? or is the block at row 2 also "settled"?). The block at row 2 has the block at row 1 below it, so it's at rest → it's part of the stack. Hmm! So the stack is contiguous from row 1 and includes all resting blocks. Let's define h_c = the height of the contiguous settled stack. Initially, in column c, the blocks at rows 1, 2, 3, ..., k are settled (if present) and the rest are pending.

So h_c(0) = the number of blocks in column c at consecutive rows starting from row 1.

And the first pending block is the next one (at row y > h_c + 1). And its landing time = y - h_c - 1 ✓.

Hmm, but wait: what about a column where the blocks are at rows 1, 3 (not contiguous)? Then h_c = 1 and the pending block at row 3 lands at row 2 at time 3 - 1 - 1 = 1 ✓ (at time 1 it's at row 2 ✓, resting on the block at row 1).

Great.

Now, the removal condition: all columns have h_c ≥ 1.

Hmm, one more consideration: the removal condition is about the state A_t. Our model has h_c(t) = the stack height in state A_t. But careful: is the stack height in state A_t exactly what we track? During a step, the removal happens first and then the fall. Our model: at state A_t, the stack is contiguous rows 1..h_c ✓ (we showed this is maintained).

Hmm, but hold on: there's a subtlety with the fall within a step: during a step, blocks fall one cell. If a block lands during the fall (reaches the stack top), it becomes part of the stack. We've modeled landings as happening at integer times ✓.

But: could a block "land" during a step and then the stack height be h+1 at state A_t ✓ that's what we do.

Another subtlety: after a removal at step t+1, the fall happens; a pending block might land during that fall. Our model: after the removal, h decreases by 1, and the pending block's position decreases by 1 → its landing time = y_b - h_new - 1 which is 1 less than before... but the current time is now t+1. Let's check: before the removal at time t, the pending block is at position y_b - t ≥ h_old + 2. After: at time t+1, position y_b - (t+1), stack height h_old - 1, landing row = h_old, landing time = y_b - (h_old - 1) - 1 = y_b - h_old. And the position at time t+1 is y_b - t - 1, and it needs to fall to h_old... Let's verify: at time t+1 the block is at row y_b - t - 1 and the stack top is at h_old - 1, so it needs to fall (y_b - t - 1) - (h_old - 1) = y_b - t - h_old steps, arriving at time t+1 + y_b - t - h_old = y_b - h_old + 1. Hmm, that doesn't match the formula t_land = y_b - h_new - 1 = y_b - (h_old - 1) - 1 = y_b - h_old. Discrepancy of 1!

Let me recheck. Hmm. Let's redo: the landing time formula t_land = y_b - h_c - 1 assumes the position at time t is y_b - t. Let's verify this formula's derivation: the block lands when its position reaches h_c + 1: y_b - t_land = h_c + 1 → t_land = y_b - h_c - 1 ✓. With h_new = h_old - 1: t_land = y_b - h_old. And the direct computation gives t+1 + (y_b - t - 1 - (h_old - 1)) = t+1 + y_b - t - h_old = y_b - h_old + 1. These differ by 1. So one is wrong.

Let's carefully recompute. At time t (before removal), the block is at row p = y_b - t, and the stack is rows 1..h_old, with p ≥ h_old + 2. At step t+1: remove the stack's bottom block → the stack becomes rows 2..h_old, then everything falls one cell → stack rows 1..h_old - 1, and the pending block at row p falls to p - 1. So at time t+1, the block is at row p-1 = y_b - t - 1, and the stack top is h_old - 1. If p - 1 > h_old - 1, i.e., p > h_old, it continues falling. The number of steps to reach row h_old: (p-1) - h_old = p - 1 - h_old. So it lands at time (t+1) + (p - 1 - h_old) = t + p - h_old = t + (y_b - t) - h_old = y_b - h_old.

I made an arithmetic error before: (y_b - t - 1) - (h_old - 1) = y_b - t - h_old. So steps = y_b - t - h_old, landing time = t + 1 + y_b - t - h_old = y_b - h_old + 1. Hmm, let me redo: the block is at row (p-1) at time t+1. It needs to reach row h_old (the new stack top + 1 = (h_old - 1) + 1 = h_old). Number of steps = (p-1) - h_old. Landing time = (t+1) + (p-1-h_old) = t + p - h_old = y_b - h_old ✓ (since p = y_b - t). 

I previously wrote the stack top as h_old - 1 and computed steps to reach h_old - 1 + 1 = h_old: (p-1) - h_old ✓ = y_b - t - 1 - h_old. Then landing time = t+1 + y_b - t - 1 - h_old = y_b - h_old ✓. Great, I made an arithmetic slip. So the formula t_land = y_b - h_c - 1 with h_c = h_old - 1 gives y_b - h_old ✓ consistent.

Good. So the formula holds: **t_land = y_b - h_c - 1** where h_c is the current stack height and y_b is the Y of the first pending block.

Wait, but this requires that h_c doesn't change before t_land. Since h_c changes only at landings in that column (blocked by events) and removals (global events), and we handle events in time order, we should be careful: a removal might occur at a time before t_land. In that case, h_c decreases and t_land decreases by 1 (moves earlier). Hmm, that could mean the landing happens "in the past"? Let's see: at time t, t_land = y_b - h_old - 1 > t (since the block is at row ≥ h_old + 2). A removal at step t' + 1 where t' ≥ t: the new t_land' = y_b - (h_old - 1) - 1 = y_b - h_old. Is t_land' > t'? We have t' ≥ t and t_land = y_b - h_old - 1 > t. If the removal happens at step t'+1 (state A_{t'}), then t_land' = t_land + 1 > t + 1 ≥ t' + 1 > t'. Hmm, so t_land' ≥ t'+1? Let's see: t_land' = y_b - h_old = t_land + 1 > t+1. And t' could be large (up to just before the removal). Hmm, we need t_land' > t'. 

The removal happens at step t'+1 where t' is the state time. If the removal is at step t+1 (immediately), then t' = t and t_land' = t_land + 1 ≥ t + 2 > t' ✓. If the removal is at step t'+1 with t' > t, then... but wait, between t and t', the column's pending block might have landed (if t_land ≤ t'). Since t_land > t, if t_land ≤ t' then the block lands before the removal, so h_c would be updated properly. So in the event simulation, we process landings in time order, and the removal only happens after we've processed all landings with time ≤ t'. But our algorithm computes the removal time R = max over E of the landing times, and processes landings with time ≤ R before the removal. Hmm, so if a column c ∉ E has a landing at time ≤ R, we process it (and then recompute). So the invariant holds: when we do the removal at step t'+1, all landings with time ≤ t' have been processed ✓.

Hmm, but there's a subtlety: our formula for t_land assumes h_c is constant. When a removal occurs, we recompute h_c and thus t_land for all columns. Since we recompute lazily (when we need), it's fine as long as we handle the time correctly: the formula t_land = y_b - h_c - 1 is valid as long as h_c remains constant from now until t_land. After a removal, h_c decreases by 1 → t_land increases by 1. But the current time also increases. So we need to recompute after each removal. In the simulation, after a removal we recompute all columns' states anyway (O(W) per event) ✓.

OK, so now the algorithm. Let's also double check the "removal" more carefully: the removal removes ALL blocks in the bottom row. The bottom row is occupied iff h_c ≥ 1 for that column. So we remove the bottom block of each column with h_c ≥ 1. But at a removal event, all columns have h_c ≥ 1, so we remove all W bottom blocks ✓ (death step = t+1 for those blocks).

Now, one more important check: the removal condition requires the bottom row to be FULL, i.e., every column has a block at row 1. ✓.

Now let's also handle the case where some column has no blocks at all: then it can never have h_c ≥ 1 → no removals ever → all blocks live forever → all queries Yes. Also, if a column has no pending blocks left but h_c ≥ 1, that's fine (it's settled).

Hmm wait, but careful: if a column has no pending blocks and h_c = 0 (impossible: if no blocks in the column, h=0). So: if a column has no blocks → no removals ever.

But also: what if all columns have blocks but eventually some column runs out of blocks and has h_c = 0? E.g., W=2, column 1 has 5 blocks, column 2 has 3 blocks. After all of column 2's blocks are removed, h_2 = 0 and no pending → the next removal can't happen → all remaining blocks live forever. That's handled by R = ∞ → break ✓.

Now let's think about the total complexity: the number of removal events ≤ N/W... each removal event costs O(W) → total O(N) ✓. The number of landing events ≤ O(N), each O(log N) with a heap ✓.

Hmm, but wait: there's an issue with the heap and recomputing landing times after removals. After a removal, all columns' h_c change → all landing times change → we'd need to re-push all W columns into the heap → O(W) pushes per removal event → O(W × N/W) = O(N) total pushes ✓ fine.

Hmm, but hold on: is the number of removal events really ≤ N/W? Each removal event removes W blocks (one per column), and total blocks ≤ N, so yes, ≤ N/W events ✓. And each event costs O(W) → O(N) total ✓.

But wait, there's a subtlety: landings. Total landings ≤ N + N/W? Let me re-derive: each landing increases some h_c by 1. Each removal decreases the h_c of every column by 1 (total W per event). Total decrease over all events = W × #events ≤ N. Total increase = total landings. Since h_c ≥ 0 always and starts at ≤ ... total landings = total decrease + (final h - initial h) ≤ N + final total h ≤ N + N = 2N ✓.

Great, so total landings is O(N) ✓.

Hmm, but each landing event requires finding the minimum landing time. With a lazy heap: push (t_land, column) each time a column's state changes. Total pushes = O(landings + removals × W) = O(N) ✓. Each pop is O(log). Fine.

Now, the R computation: R = max over c ∈ E of t_land(c). E changes over time. Approach: maintain a max-heap of (t_land, column) for columns in E, with lazy invalidation. Hmm. Alternatively:

Alternative approach for R: note that R = max over c ∈ E of t_land(c). Instead of computing R exactly, we can just process landings one at a time and check the removal condition after each landing... but that requires knowing when E becomes empty. Hmm: after each landing, if E becomes empty, then a removal is possible. But we also need to handle the case where the removal is possible at a time before any landing...

Let me think again: the removal happens at the earliest time τ ≥ t such that all columns have h ≥ 1 in state A_τ. Since E = {c : h_c = 0}, and h_c increases only at landings, τ = max_{c ∈ E} (the time when c's first landing occurs after t). If E = ∅, τ = t.

So we need max over E of the current landing time. Options:
1. Use a max-heap with lazy deletion.
2. Recompute R from scratch when needed: O(W) per computation, but we might need it O(N) times → O(NW) too slow.
3. Use a different strategy: process landings in time order using a min-heap. After each landing, if E is empty → do the removal. Otherwise, we need to know whether the next event (next landing) happens after R... 

Hmm, here's a cleaner strategy: use a min-heap for landings. Process the next landing at time L. But before that, check if a removal is due: a removal is due at time τ = max_{c∈E} t_land(c). If τ ≤ L, then the removal comes first. Hmm, we still need τ.

Alternative: maintain a counter of |E| and a max-heap. Let's just use a max-heap with lazy deletion. Since E's membership changes only when a column lands (E → not E) or a removal (h drops to 0 → E), and t_land changes at each landing/removal, we can push (t_land, c) whenever t_land changes for c ∈ E, and pop stale entries when querying the max. Stale entries: (t_land_old, c) where either c ∉ E or t_land_old ≠ current t_land(c). We can check validity by storing a version number or comparing with the current values.

Total pushes: O(N) (each landing changes one column's t_land; each removal changes all W columns'). So O(N) pushes total ✓ and O(N log N) time ✓.

Hmm, but actually there's a subtlety: when we pop from the max-heap to find the max valid entry, we might pop many stale entries, but each is popped once → amortized fine ✓.

Hmm, wait. Actually, I realize there might be an issue with computing R: R must be the max over E of the *current* landing times. But as we process landings in other columns (not in E), R doesn't change ✓. So we only need to recompute R when (a) a column in E lands (removing it from E, and other columns' times don't change) — then R = max over the remaining E, or (b) a removal occurs (all columns' h change → all t_land change) — then recompute R for the new E.

Since each removal is O(W) anyway, we can recompute R in O(W) at each removal. And when a column leaves E, we can use the max-heap or recompute... Hmm, recomputing max over E after each landing would be O(|E|) per landing → could be O(N·W) in the worst case (e.g., W = 1e5, N = 2e5 → hmm, #events × W). Let's use the max-heap for safety.

Actually, let's think about the alternative: instead of computing R exactly, note that we can just process the landing events one at a time and check whether a removal is due. Here's a cleaner approach:

Process events in time order:
- The next candidate event is either a landing (min over columns of t_land) or the removal at time τ+1 where τ = max over E of t_land.
- Since τ is the time when the last E column lands, and landings in non-E columns happen at various times, we can process landings one at a time as long as they're < τ. When we reach τ... 

Hmm, we do need τ. OK let's just maintain the max-heap. Or:

Alternative: maintain |E| and use the following: process landings one at a time from the min-heap; after each landing, decrement |E| if the column was in E; if |E| becomes 0, then a removal is due right now (at the current time) → do it. But we might have a situation where |E| becomes 0 not due to a landing but... no, |E| only decreases via landings or removals. And after a removal, |E| = (number of columns with h = 1 before) which might be 0 → then the removal is immediate again? Hmm: after a removal at step t+1, the state A_{t+1} has h_c = h_c^old - 1. If all h_c^old = 1, then all h_c = 0 → E = all columns → no removal at step t+2 unless landings occur. But if some h_c^old ≥ 2, then E after the removal = those columns. Hmm, so after a removal, we recompute E.

So the issue: after a removal, we need to determine the next removal time τ = max over E of t_land(c) (or ∞). This is O(W) at a removal event ✓ (fine, O(W) per removal, O(N) total).

And between removals, we process landings one at a time; each landing might remove a column from E. The next removal happens when the last column in E lands... but we don't need to know exactly when! We can process landings one at a time; when |E| becomes 0, we do the removal immediately. Because: the removal happens at step τ+1 where τ = the time when the last E column lands. But if there are landings between now and τ (in non-E columns), we process them first (they're earlier in time) — and they don't affect E. So processing landings one at a time until |E| = 0 works ✓. When |E| = 0 at time τ, we do the removal at step τ+1 ✓.

But careful: what if a landing in a non-E column occurs at a time > τ? That can't happen: τ is the time when the last E column lands; landings after τ would be processed after the removal. Hmm, but our loop processes landings in time order via the min-heap. If |E| > 0 and the next landing is at time L, we process it (it's the earliest event). Since landings in E columns are ≤ τ, and non-E landings are processed in order... The loop: while |E| > 0: pop the min landing (time L), process it, advance time to L. This processes landings in increasing time order. The last one processed before |E| hits 0 is at time τ ✓. Then the removal at step τ+1.

Hmm, but wait: is it valid to advance the time to L and process a landing even if there are no other considerations? Yes: landings happen at specific times; between them, nothing else happens (blocks just fall). ✓

But hmm, there's one thing: after processing a landing at time L, the time becomes L, and other columns' pending positions advance. But our t_land formula = y_b - h_c - 1 is time-independent given h_c! So we don't need to track time except for the removal timing ✓. Nice.

Hmm, but there's a subtlety: after a landing at time L in column c1, column c2's t_land is unchanged (h_{c2} unchanged) ✓. But we need to ensure that t_land(c2) ≥ current time... it should be automatically ✓ (since the block is pending and above the stack).

Hmm, one more: after a removal at step τ+1, all h_c decrease by 1 → t_land increases by 1 for all columns. And the time advances to τ+1. ✓

So the algorithm:

```
Read input.
Group blocks by column; sort each column's Y values ascending.
If any column is empty → print "Yes" for all queries; done.

For each column c:
  blocks sorted: y_1 < y_2 < ...
  h_c = number of leading blocks at consecutive rows starting at 1: i.e., count of i such that y_i = i (for i = 1..). Actually h = the largest k such that y_j = j for all j ≤ k.
  ptr_c = h_c + 1 (index of the first pending block, 1-based) or "none" if ptr > count.
  t_land(c) = y_{ptr} - h_c - 1 if pending else ∞.

death[b] = None for all blocks (or a large value).

t = 0
E = {c : h_c == 0}
# But wait: at time 0, is E = {c : h_c == 0}? Yes.

loop:
  # First, handle the case where the removal is due.
  # We process landings until E is empty, then do the removal.
  
  Actually let's structure:
  
  while True:
      if E is empty:
          # removal at step t+1
          for each column c: death of the bottom block of column c's stack = t+1; h_c -= 1; ptr unchanged (the pending blocks stay the same);
             Wait: the removed block is the one at row 1, which is the last block added to the stack. So we need to know which block is at the bottom... The stack's top block is the last landed one. Hmm, we removed the BOTTOM block, which is the first block in the stack (the one that landed first, or rather the one at row 1).
             
             Hmm! We need to know which block is at row 1. The stack is a set of landed blocks. The block at row 1 is the first one that landed in this "cycle"? Let's track it.
```

Ah, here's an important detail: we need to track which specific block is at row 1 of each column (for the death assignment). Since blocks land in Y order and the stack is contiguous, the block at row 1 is the one that landed... hmm. Let's think: the stack is a list of blocks in order of landing? No! The stack from bottom to top is: row 1 has the first block that landed in the current "epoch"? Hmm.

Let's think: after a removal, the stack shifts down but keeps its order. So the stack (from bottom to top) is a fixed sequence of blocks; the bottom one is removed at the next removal.

Let's track per column a list (or deque) of landed blocks in bottom-to-top order. Since blocks land in Y order... is the bottom-to-top order the same as the Y order? Not necessarily! Consider: blocks land at rows 1, 2, 3 in Y order (say blocks A(y=1), B(y=5), C(y=6)). The stack from bottom: A, B, C. After a removal of A, the stack is B, C (bottom to top). Then a new block D with y=2 lands at row 2 (on top of C? no, on top of the stack which has height 2) → row 3. So the stack is B, C, D. Y order: B(5), C(6), D(2). So the stack order ≠ Y order ✓.

So we need to track the landed stack per column as a list. The removal removes the bottom element (row 1). Using a deque per column: append on landing, pop from the front on removal. Total O(N) operations ✓.

Hmm, but with the "stack shifts down" behavior: when we remove the bottom block, the rest shift down but keep their order ✓ deque works.

Hmm, wait, one more check: is it possible that a new block lands BELOW existing landed blocks? No: a new block lands on top of the stack ✓.

But hold on: what about the initial configuration where blocks are at rows 1, 2, 3 (contiguous)? Those are the stack (bottom to top in increasing Y) ✓.

OK so now the algorithm with deques. But we also need to handle: after a removal, h_c decreases and t_land increases by 1 for all columns.

Let me now write the simulation:

```
import heapq

def solve():
    read N, W
    cols = [[] for _ in range(W)]
    for i in range(N): read X, Y; cols[X-1].append((Y, i))  # i = block index
    for c in range(W): cols[c].sort()
    if any(len(cols[c]) == 0 for c in range(W)): 
        # no removals ever
        print Yes for all queries
        return
    
    # per column state:
    h = [0]*W  # stack height
    stack = [deque()] * W  # landed blocks, bottom to top
    ptr = [0]*W  # index into cols[c] of the first pending block
    # initialize: the leading contiguous blocks at rows 1..h
    for c in range(W):
        j = 0
        while j < len(cols[c]) and cols[c][j][0] == j+1:
            stack[c].append(cols[c][j][1]); j += 1
        h[c] = j
        ptr[c] = j
    # pending: cols[c][ptr[c]] if ptr[c] < len(cols[c])
    
    t = 0
    E = set of c with h[c] == 0
    
    death = [None]*N  # death step
    
    # heap of (t_land, c) for columns with pending blocks
    heap = []
    for c in range(W):
        if ptr[c] < len(cols[c]):
            heapq.heappush(heap, (cols[c][ptr[c]][0] - h[c] - 1, c))
    
    while heap:  # if heap is empty, no more landings → no more removals
        # check if removal is due
        if not E:
            # removal at step t+1
            for c in range(W):
                # remove bottom block
                b = stack[c].popleft()
                death[b] = t+1
                h[c] -= 1
            t += 1
            # update h → all t_land change: +1 for all columns
            # rebuild heap
            heap = []
            for c in range(W):
                if ptr[c] < len(cols[c]):
                    heapq.heappush(heap, (cols[c][ptr[c]][0] - h[c] - 1, c))
            # recompute E
            E = {c for c in range(W) if h[c] == 0}
            continue
        # else: process the next landing
        tl, c = heapq.heappop(heap)
        # check staleness: the current expected t_land for column c
        # we need a way to check. Let's store cur_tland[c] and compare.
        ...
```

Hmm, staleness checking: let's maintain `cur[c]` = the current t_land for column c (or -1 if none). When popping (tl, c) from the heap, if tl != cur[c] or c is not a valid pending column → skip.

But rebuilding the heap after each removal is O(W) ✓ fine.

Hmm, but there's a potential issue: the loop "process landings one at a time until E is empty" — but between landings, time advances. Does time affect anything besides the removal timing? The t_land formula is time-independent ✓. And the death times are computed from t ✓. So we're fine.

But hmm, wait. There's a subtle issue with processing landings one at a time when E is non-empty: we process landings in increasing time order, but a landing in column c might have t_land < current time?? Let's ensure: t_land(c) = y_{ptr} - h_c - 1 ≥ t+1 at all times? Let's verify: the pending block is at position y - t ≥ h_c + 2 → t_land = y - h_c - 1 ≥ t + 1 ✓. So all t_land are ≥ current time + 1 ✓ (well, ≥ t+1). Good.

Hmm, but is the invariant "pending block position ≥ h_c + 2" maintained? After a landing: the new pending block's position = h_new + 1 + Δ ≥ h_new + 2 ✓ (Δ ≥ 1). After a removal: h decreases by 1, position decreases by 1 → position - (h+1) unchanged ✓.

OK. But hmm, wait. I want to double check the claim "the pending block's position is y_b - t" more carefully in the presence of removals. Let's re-derive: the pending block falls one cell per step as long as the cell below is empty. We established pending blocks always fall (never blocked) ✓. And they start at their initial Y positions ✓. So position = y_b - t ✓. 

Hmm, but hold on: is it possible for a pending block to be blocked by a landed block? The landed blocks form the stack (rows 1..h). The pending block is above. The cell below the pending block: if it's part of the stack (i.e., position - 1 ≤ h), then the block is resting → not pending. So position ≥ h + 2 → the cell below is empty ✓ (and remains empty until the block lands... well, unless another block lands in between? No, the stack top is h; the cell below the pending block is at position-1 ≥ h+1 > h → empty ✓).

Hmm, but multiple pending blocks in a column: the first pending is at position p ≥ h+2; the second pending at p' > p. Both fall ✓.

OK, now: what about the case where two blocks land at the same time in the same column? E.g., pending blocks at rows h+2 and h+3 (Δ=1): the first lands at row h+1 at time t1 = (h+2) - (h+1) = ... let's use the formula: t_land = y_1 - h - 1 where y_1 is the Y value; hmm, I should be careful: the formula uses the Y value, not the current position. Let me redo: the pending block b has Y_b, and its position at time t is Y_b - t. It lands when its position = h+1, i.e., at time Y_b - h - 1. The next pending block b' with Y_{b'} = Y_b + 1 (Δ=1): its position at time t is Y_b + 1 - t. At time T = Y_b - h - 1 (when b lands at row h+1), b' is at row h+2. Then the stack top is h+1, so b' is at row h+2 = (h+1)+1 → it's resting → it lands at the same time T. So both land at time T. In our simulation, we'd process them as two separate landing events at the same time ✓ (the second one's t_land = Y_{b'} - h - 1 = Y_b + 1 - h - 1 = T - 1?? That's wrong!).

Hmm! Let's recompute. If b lands at time T = Y_b - h - 1 at row h+1, then h becomes h+1. Now b' has t_land = Y_{b'} - (h+1) - 1 = (Y_b+1) - h - 2 = Y_b - h - 1 = T ✓. Good, so b' lands at time T too ✓. So we need to recompute t_land after each landing (which we do) ✓. And b''s t_land = T which equals the current time T. Hmm, that's a problem: after processing the landing of b at time T, we set t = T, and then b' has t_land = T = t, not t+1. So we'd process the landing at time T (the same time) ✓ which is correct. But my earlier invariant "t_land ≥ t+1" would be violated. Let's just handle it: process events with time ≤ current; the loop pops the min and processes it. Since we set t = tl when processing, and then the next pop might have tl' = t → process it too ✓. Fine, no infinite loop as long as we always make progress (each pop processes a real landing and advances ptr) ✓.

Hmm, but careful with the removal check: after processing landings at time T, if E becomes empty, we do the removal at step T+1 ✓.

Let me re-examine: is the removal check "if not E: do removal at step t+1" correct when t hasn't advanced? Suppose at time T (current), E is empty → the removal happens at step T+1 ✓, and after it, t becomes T+1 ✓.

Hmm, but there's a subtle issue: what if the removal should happen at step t+1 but there are pending landings at time t+1... no, landings at time t+1 would be in state A_{t+1}, after the removal. Hmm, but our model: at state A_t, we check if the bottom row is full. If yes → removal. The fall in step t+1 happens after. So the removal takes priority ✓. And landings at time t+1 (which occur during step t+1's fall) happen after the removal ✓ consistent with our simulation (we do the removal first, then update h, then process landings).

Hmm, but careful: after the removal, h decreases → t_land increases by 1 → a landing that was scheduled at time t+1 might now be at time t+2. Our simulation handles this by recomputing ✓.

Hmm, wait, there's a subtle issue: the removal happens at step t+1 based on the state A_t. But what if a landing occurs at time t (already processed) making E empty — then the removal is at step t+1 ✓ correct.

But: what if a landing occurs at time t making E empty, AND we haven't yet processed... no, we process all landings at time ≤ t before checking.

Hmm, but here's a real concern: the order of processing. Suppose at time t, two columns land, one of them being the last in E. We process landings in heap order (arbitrary among equal times). After processing both, E is empty → removal at step t+1 ✓.

Another concern: suppose E is non-empty and the next landing (min over all) is at time L. But the removal time τ = max over E is < L? Impossible: τ is the time of the last landing in an E column, so τ ≤ L? Hmm, τ = max over E columns of their landing times, and L = min over all columns. If an E column's landing time is ≤ L, then τ ≤ L. Since E columns' landing times are all ≥ L? Hmm: L is the min over ALL columns, so every column's landing time ≥ L. So all E columns' landing times ≥ L → τ ≥ L. So the next event is the landing at time L (if L ≤ τ) ✓. And when τ = L (the last E column lands at time L), after processing all landings at time L, E might be empty → removal at step L+1 ✓.

Great, so the algorithm is: process landings one at a time (in time order); after each landing (or after processing a batch), check if E is empty → removal.

Wait, but there's still an issue: what if E is empty initially at time 0? E.g., every column has a block at row 1. Then the removal is at step 1 ✓. Our loop: check E empty → removal at step t+1 = 1 ✓.

Hmm, and one more: what if E is empty but... we should double check the state A_t has all h_c ≥ 1 → bottom row full ✓.

Now, the loop terminates when the heap is empty (no more pending blocks anywhere) → no more landings → no more removals (since E non-empty forever... well, if E is non-empty and there are no pending blocks in some E column, no more removals). Actually the loop condition: while the heap is non-empty. If the heap is empty, break. But also we should check: if E is non-empty and some column in E has no pending blocks → no more removals → break. Hmm: if the heap is empty, then no columns have pending blocks. If E is non-empty, then some column has h=0 and no pending → that column will never have a block at row 1 → no more removals ✓ break.

Hmm, but if E is empty and the heap is empty: then all columns have h ≥ 1 and no pending blocks. Then a removal happens at step t+1 and then... after the removal, h decreases; if some h becomes 0, E becomes non-empty and no pending → no more removals. So we'd do at most one more removal. Let's structure the loop to handle it: the loop checks E first (removal) then the heap. If we break when the heap is empty and E is non-empty, we might miss a removal... Let me structure:

```
while True:
    if not E:
        do removal at t+1; t += 1; recompute h-based stuff and E; 
        continue
    # E non-empty
    if not heap:  # no pending blocks anywhere
        break  # no more landings → no more removals (since some E column has no pending)
    pop min landing; process it
```
Hmm, but if E is empty and the heap is empty: we do the removal, then E becomes... some columns might have h-1 = 0 → E non-empty; and the heap is still empty → break ✓. But if all h were ≥ 2 before, then E is still empty → another removal... This could loop many times? Each removal costs O(W), and the total number of removals is bounded by N/W ✓ (since each removal removes W blocks and there are ≤ N blocks). But wait: if the heap is empty and E is empty, we keep doing removals until some h hits 0. That's at most min(h) removals. Total removals across the whole simulation ≤ N/W ✓ so it's fine.

Hmm, but hold on: after all blocks have landed (heap empty) and removals continue, the stacks just drain. Total removals ≤ N/W ✓ so the loop is bounded ✓.

OK, now let's also double check the total work: the landings loop runs at most ~2N times, each O(log N) ✓. The removal events ≤ N/W each costing O(W) → O(N) ✓.

Wait, but there's an issue: when we do a removal, we need to update `cur[c]` (the t_land) for all columns → O(W) per removal → O(N) total ✓.

Hmm, but actually the number of removal events is at most N/W, but each removal event does O(W) work → total O(N) ✓.

Now let's handle the queries: for query (T, A): answer Yes iff T < death[A] where death[A] is the death step (the block exists in states A_0..A_{death-1}), i.e., Yes iff T ≤ death[A] - 1, i.e., T < death[A]. If death[A] = None (never dies) → Yes.

Hmm wait, let me double-check with the sample: block 3 (in col 2) died at step 2 (removed at step 2). Query T=2 → 2 < 2 false → No ✓. Query T=1 for block 1 (died at step 2): 1 < 2 → Yes ✓. Query T=3 for block 4 (died at step 2): No ✓. Query T=2 for block 5 (never dies): Yes ✓. Query T=3 for block 5: Yes ✓.

Let's now trace sample 1 through the algorithm:
Blocks: 1:(1,1), 2:(1,2), 3:(2,2), 4:(3,2), 5:(2,3).
Columns: col1: [(1,block1), (2,block2)]; col2: [(2,block3), (3,block5)]; col3: [(2,block4)].
Init: col1: j=0: cols[0][0][0] = 1 == 0+1 ✓ → stack=[b1], j=1. cols[0][1][0] = 2 == 1+1 ✓ → stack=[b1,b2], j=2. So h_1 = 2, ptr=2 (no pending).
col2: j=0: y=2 != 1 → h=0, ptr=0. Pending: b3 (y=2). t_land = 2 - 0 - 1 = 1.
col3: h=0, ptr=0, pending b4 (y=2). t_land = 1.
E = {col2, col3} (h=0).
Heap: (1, col2), (1, col3).
Loop: E non-empty. Pop (1, col2): process landing at time 1: block b3 lands at row h_2+1 = 1 → stack_2 = [b3], h_2 = 1, ptr=1 (pending b5, y=3). t_land(col2) = 3 - 1 - 1 = 1. t = 1. E = {col3} (h_3 = 0).
Pop (1, col3): process landing at time 1: b4 lands at row 1, h_3 = 1, no pending. t = 1. E = {} ✓.
Now E is empty → removal at step 2: remove the bottom blocks: col1: b1 (row 1) → death[b1] = 2 ✓; col2: b3 → death=2 ✓; col3: b4 → death=2 ✓. h becomes [1, 0, 0]. t = 2. 
Heap rebuild: col1: ptr=2 → no pending. col2: pending b5 (y=3), h=0 → t_land = 3 - 0 - 1 = 2. col3: no pending. Heap = [(2, col2)].
E = {col2, col3}.
Loop: E non-empty, heap non-empty: pop (2, col2): b5 lands at row 1 (h=0 → lands at row 1), h_2 = 1, no pending. t=2. E = {col3}.
Loop: E non-empty, heap empty → break.
Deaths: b1=2, b3=2, b4=2; b2, b5 never.
Queries: (1,1): 1 < 2 → Yes ✓. (1,2): Yes ✓. (2,3): 2<2 No ✓. (2,5): Yes ✓. (3,4): No ✓. (3,5): Yes ✓. 

Sample 2: blocks 1:(1,1), 2:(2,1), 3:(1,2). W=2.
col1: [(1,b1),(2,b3)]: init: y=1==1 ✓ stack=[b1], j=1; y=2 == 2 ✓ → stack=[b1,b3], j=2. h_1 = 2, no pending.
col2: [(1,b2)]: h_2 = 1, no pending.
E = {} → removal at step 1: remove b1 (col1 row 1) → death[b1] = 1; remove b2 → death[b2] = 1. h = [1, 0]. t=1. Heap: col1 has no pending (ptr=2); col2 no pending. E = {col2} (h=0).
Loop: E non-empty, heap empty → break.
Queries: (1,1): 1 < 1? No ✓. (1,2): No ✓. (1,3): b3 never dies → Yes ✓. (2,3): Yes ✓. 

Now let's think about potential pitfalls:

**Pitfall 1**: The initial stack computation: blocks at rows 1..k contiguous. ✓

**Pitfall 2**: Multiple landings at the same time in the same column ✓ handled.

**Pitfall 3**: A landing and a removal at the same time? E.g., a block lands at row 1 at time t and a removal happens at step t+1. Our model: process the landing (h increases, E might become empty), then the removal at step t+1 ✓. Correct: at state A_t, the block is at row 1 ✓ and the bottom row might be full ✓.

Hmm, but here's a subtle thing: could a block land at row 1 at exactly the moment when a removal happens? The removal at step t+1 uses state A_t. If a block lands at row 1 at time t (during step t's fall), it's in state A_t ✓ so it's subject to the removal at step t+1 ✓ our model handles it.

**Pitfall 4**: What about a block that lands at row 1 at time t where t is also... fine.

**Pitfall 5**: The claim that a pending block's landing time = y_b - h_c - 1 assumes the block falls freely. But what if the block is blocked by a landed block from a *previous* epoch? The stack is contiguous from row 1, and the pending block is above the stack ✓.

Hmm, wait. Actually, I want to re-examine one thing: after a removal, the stack shifts down. But could a pending block land *during* the step in which the removal occurs, and would that matter? Let's see: at step t+1: remove bottom blocks, then fall. During the fall, a pending block might reach the new stack top and land. In our model, after the removal, h decreases by 1 and t_land increases by 1, so a block that would have landed at time T now lands at T+1. Let's verify with a concrete example: 

Column c: stack height h=1 (block A at row 1), pending block B at row 3 (y_B - t = 3 → if y_B = 3, at t=0). At step 1 (t=0): suppose a removal occurs (all columns full) → A dies. Then everything falls: B at row 3 → row 2. State A_1: stack = [B] at row 1?? Wait, after the removal, the stack is empty (A removed), so B falls from row 3 to row 2 at step 1. Then at step 2, B falls to row 1. So B lands at row 1 at time 2.

Our model: after the removal, h_c = 0, and t_land(B) = y_B - h - 1 = 3 - 0 - 1 = 2 ✓ (originally t_land = 3 - 1 - 1 = 1). ✓ 

**Pitfall 6**: The removal is "all blocks in the bottom row are removed". If a column's stack height is h ≥ 1, exactly one block is at row 1 ✓.

**Pitfall 7**: What if W columns but some column never gets a block → handled (all Yes).

**Pitfall 8**: Timing semantics — let me re-verify the death time semantics once more. Query at time T+0.5 → state A_T. Block exists in A_T iff it hasn't been removed at steps 1..T. If death step = d (removed at step d), then the block exists in A_0..A_{d-1} → exists at T+0.5 iff T ≤ d-1 ⟺ T < d ✓.

Now let me reconsider the complexity of the removal loop. Consider W=1: then every removal event costs O(1) and there can be up to N removal events → O(N) ✓. And landings: each landing... with W=1, the pattern is: block lands at row 1, then is removed at the next step, etc. Total events O(N) ✓.

Consider W = 1e5 and N = 2e5: removals ≤ 2 per event... each removal event costs O(W) = 1e5 → total O(2e5) ✓ fine.

Hmm, but the "rebuild the heap after each removal" is O(W log W)? Let's do O(W) with a heapify from a list ✓.

Hmm, one concern: the loop `while True: if not E: removal` — after a removal, if E is still empty, we do another removal. This could happen many times in a row (draining stacks). Each is O(W). The total number of removal events is bounded by N/W ✓ so total O(N) ✓.

Hmm, but wait: is that right? Each removal event removes W blocks (all columns have h ≥ 1 when the removal happens). Total blocks ≤ N. So #removal events ≤ N/W ✓. And each costs O(W) → total O(N) ✓.

Now let's think about whether the number of landings could blow up. Total landings = total increase in Σh_c. Σh_c increases by 1 per landing, decreases by (number of columns with h ≥ 1) per removal event ≤ W. Hmm, the total decrease over all events = Σ_events (#columns with h ≥ 1) = total blocks removed ≤ N. And Σh_c ≥ 0 always, so total increase ≤ N + final Σh_c ≤ N + N = 2N ✓.

Great, O(N) landings.

Hmm, but each landing event involves a heap pop/push: O(log N) ✓.

Now, one more consideration: the heap might contain many stale entries. Total pushes = O(#landings + #removals × W) = O(N) ✓.

Let me now also double check the landing rule once more with a tricky case: a column where a block lands while another block is pending above it and the pending block is directly above.

Column: stack h=2 (blocks at rows 1,2), pending blocks at rows 4, 5 (Δ=1). t_land(first) = ... let's use Y values. Say the column's blocks are at y = 1, 2, 10, 11 and W is large. Init: h = 2 (rows 1,2 occupied), ptr = 2 (block at y=10), t_land = 10 - 2 - 1 = 7. At time 7: block at row 10-7 = 3 = h+1 = 3 ✓ lands. h → 3. Next pending: y=11 → t_land = 11 - 3 - 1 = 7 ✓ same time. At time 7, the block at y=11 is at row 4 = h_new + 1 = 4 ✓ lands ✓. Good, both land at time 7 ✓ (makes sense: they land at rows 3 and 4 respectively at time 7).

Another test: what if a block lands and then, due to a removal in the same step... covered.

Now let's consider the correctness of the removal condition more carefully. The removal happens iff the bottom row of A_t is full, i.e., every column has a block at row 1, i.e., h_c ≥ 1 for all c ✓.

Hmm, but here's a subtlety I want to double check: is it possible for a column to have a block at row 1 that is NOT part of the "stack" (h_c = 0)? E.g., a block that is falling and passes row 1? No — blocks stop at row 1 ✓. So if a column has any block at row 1, that block is settled (part of the stack), so h_c ≥ 1 ✓. Conversely h_c ≥ 1 → a block at row 1 ✓.

Hmm, wait. What about this: a block falls into row 1 and then, in the same step... no.

Let me reconsider one thing: the removal condition is checked on the state A_t BEFORE the fall of step t+1. And our h_c is the stack height in state A_t ✓.

OK, now let me also handle the edge case: what if a column has blocks but the total number of columns W > number of distinct columns used → handled ✓.

Let me now write the code.

```python
import sys, heapq
from collections import deque

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx+=1
    W = int(data[idx]); idx+=1
    cols = [[] for _ in range(W)]
    for i in range(N):
        x = int(data[idx]); idx+=1
        y = int(data[idx]); idx+=1
        cols[x-1].append((y, i))
    for c in range(W):
        cols[c].sort()
    Q = int(data[idx]); idx+=1
    queries = []
    for j in range(Q):
        T = int(data[idx]); idx+=1
        A = int(data[idx])-1; idx+=1
        queries.append((T, A))
    
    # check for empty columns
    for c in range(W):
        if not cols[c]:
            out = "\n".join(["Yes"]*Q)
            sys.stdout.write(out + "\n")
            return
    
    death = [None]*N  # death step, None = alive forever
    
    # per column
    stack = [None]*W   # deque of block indices, bottom to top
    h = [0]*W
    ptr = [0]*W
    for c in range(W):
        d = deque()
        lst = cols[c]
        j = 0
        while j < len(lst) and lst[j][0] == j+1:
            d.append(lst[j][1]); j += 1
        stack[c] = d
        h[c] = j
        ptr[c] = j
    
    # current landing time per column, -1 if none
    cur = [-1]*W
    heap = []
    for c in range(W):
        p = ptr[c]
        if p < len(cols[c]):
            v = cols[c][p][0] - h[c] - 1
            cur[c] = v
            heap.append((v, c))
    heapq.heapify(heap)
    
    # E: set of columns with h == 0; maintain count and a set/list
    E = [c for c in range(W) if h[c] == 0]  # we mainly need "is E empty"
    # Actually we need to know if all h >= 1. Maintain count of columns with h==0.
    zero_cnt = sum(1 for c in range(W) if h[c] == 0)
    
    t = 0
    while True:
        if zero_cnt == 0:
            # removal at step t+1
            t += 1
            for c in range(W):
                d = stack[c]
                b = d.popleft()
                death[b] = t
                h[c] -= 1
            zero_cnt = sum(1 for c in range(W) if h[c] == 0)
            # rebuild cur and heap
            heap = []
            for c in range(W):
                p = ptr[c]
                if p < len(cols[c]):
                    v = cols[c][p][0] - h[c] - 1
                    cur[c] = v
                    heap.append((v, c))
                else:
                    cur[c] = -1
            heapq.heapify(heap)
            continue
        if not heap:
            break
        v, c = heapq.heappop(heap)
        if v != cur[c]:
            continue  # stale
        # process landing at time t = v
        # (time advances to v; but we don't need the exact time except for removals)
        # process: the block lands
        b = cols[c][ptr[c]][1]
        stack[c].append(b)
        ptr[c] += 1
        h[c] += 1
        if h[c] == 1:
            zero_cnt -= 1
        t = max(t, v)   # hmm, time should be set to v
        # update cur for column c
        p = ptr[c]
        if p < len(cols[c]):
            cur[c] = cols[c][p][0] - h[c] - 1
            heapq.heappush(heap, (cur[c], c))
        else:
            cur[c] = -1
    ...
```

Hmm, wait: there's an issue with `t` handling. Let's think: we process landings in increasing order of v. The current time t should be set to v when we process a landing at time v. But if we pop stale entries, that's fine. Let's set t = v (not max). Actually since we process in increasing order of v and t is the last processed event time... hmm, but the removal sets t += 1 which might make t > v for subsequent landings? Let's check: after a removal at step t (t was incremented), the landing times increase by 1 for all columns: v_new = v_old + 1. And the current time is t. Is v_new ≥ t? We had v_old ≥ t_old + 1 = (t-1)+1 = t → v_new = v_old + 1 ≥ t+1 > t ✓. Good.

So after a removal, all pending landings are at times > t ✓. And landings processed before have times ≤ t. So setting t = v when processing a landing is consistent ✓. Actually, hmm: is it possible that a landing time v < t when we pop it? Let's see: after a removal, all v's are ≥ t+1 ✓. Between removals, we process landings in increasing order, so v ≥ previous v ✓. So no.

But careful: when we process a landing at time v and then more landings at the same time v (other columns), t stays v ✓ fine.

Hmm, but there's an important subtlety: when a landing happens at time v, could other columns have landings scheduled at times < v? No, because v is the minimum ✓.

Wait, but actually there's a subtlety with the staleness check `if v != cur[c]`. Since we rebuild the heap after removals and all entries are fresh, and between removals, each column's cur changes only when it lands (and we push a new entry). So stale entries have v < cur[c] ✓.

Hmm, but there's an issue: `cur[c]` is a single value per column, and a stale entry (v_old, c) has v_old ≠ cur[c] ✓ detected.

Now, one thing I'm worried about: the zero_cnt update. When a column's h goes from 0 to 1 (a landing), zero_cnt decreases ✓. When a removal happens, h decreases for all columns; we recompute zero_cnt in O(W) ✓ fine.

Hmm, but there's an issue with the removal: after the removal, we recompute the heap in O(W log W) (heapify is O(W)) ✓.

Now let's think about the case where zero_cnt == 0 and the heap is empty: we do the removal, then recompute; if zero_cnt becomes > 0 and the heap is empty → break ✓. If zero_cnt stays 0 (all columns had h ≥ 2), we do another removal ✓. This is bounded by N/W events ✓.

Hmm, one problem: when zero_cnt == 0 and we do a removal, the loop continues; but we should also consider: what if W is large and there are many consecutive removals? Each is O(W), and the total number of removal events ≤ N/W, so total O(N) ✓.

Hmm, but wait: is #removal events ≤ N/W really guaranteed? Each removal event requires all columns to have h ≥ 1, and removes exactly one block from each column → removes W blocks. Total blocks = N → #events ≤ N/W ✓.

Now the query answering: `print Yes iff death[A] is None or T < death[A]`.

Wait, but I should double check: the block exists in state A_T iff T < death ✓.

Let me now think about whether there are any remaining correctness issues.

**Issue: the pending block's landing position and the stack.** When a block lands, it's appended to the column's stack deque. But is the landing always on top of the current stack? Yes ✓ (it lands at row h+1).

Hmm, but here's a scenario: what if a block is pending in a column, and then a removal occurs, and then... the pending block lands at a lower row. Fine ✓.

**Issue: multiple blocks landing at the same time in the same column** — e.g., pending blocks at rows h+2, h+3 with Δ=1. The first lands at row h+1 at time T; then h becomes h+1 and the next block's t_land = (Y+1) - (h+1) - 1. Let's verify with numbers: h=1, pending Y values 5 and 6 (positions at time t: 5-t and 
</thinking>

