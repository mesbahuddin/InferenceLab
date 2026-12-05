<thinking>
Classic AtCoder problem (ABC 268 E? Actually it's ABC 268 ... let me recall: "Grid and Blocks"? It's ABC 268 F? Hmm). Anyway, standard solution:

For each column, sort blocks by y. Process column by column: blocks in a column fall until they hit bottom or a block below. Blocks in the same column with same y — no, distinct positions but same y possible across columns.

Standard approach: For each block i, define the "time" it becomes stationary (stops moving) and its final resting y position (position at time infinity). Then answer queries: block A_j at time T_j: it exists if at time T_j+0.5. A block disappears when the row it occupies at time 0 becomes the bottom row filled... Actually the process: the row gets filled eventually, and then the whole bottom row is removed. So blocks disappear when the accumulated number of blocks removed reaches something.

Known solution: Sort blocks by y. For each block, compute the number of blocks that must "fall" onto it... Let me recall the standard editorial for ABC 268 E? Let me think: This is AtCoder ABC 268 "F"? Hmm. Actually I think it's ABC 268 E: "Fraction Operation"? no. Let's just derive.

Let me think about the dynamics. Each column has blocks. Blocks fall down as long as nothing below. Since a column's blocks fall one at a time per step, and blocks in a column can't pass each other.

Key insight: A block in column x at height y, once it falls, will come to rest at a certain final y determined by the blocks below it in its own column and the "floor" level (which rises? no, floor is fixed at row 1). Actually blocks never fall below row 1; they stack from row 1 upward. But the bottom row gets removed when it's full. So after removal, things shift.

Standard solution approach: Think of blocks in order of their Y coordinate. Process blocks sorted by (Y, X). Maintain a count of removed blocks. For each block i, we compute:
- The number of blocks that fall below it before it becomes stationary? Hmm.

Let me recall the known editorial (ABC 268 F? Let's search memory: "There is a grid with 10^9 rows and W columns" — this is AtCoder ABC 268 E? Actually I recall problem "ABC 268 G"? Hmm. Let me just derive.

Let's define for each block its initial position. Blocks fall down. Consider a block at (x, y). Blocks below it in the same column with smaller y: they also fall. Actually all blocks in a column with y < some value fall too.

Think of it as: for each column, blocks are stacked. Consider all blocks with Y <= some threshold. Hmm.

Alternative known approach: The order of removal: blocks are removed one full row at a time from the bottom. Let's think about which blocks get removed first.

Let me think about the classic solution: For each block, sort all blocks by Y ascending, tie-break by X? Then for each block i in this order, we simulate: block i will fall down until it lands. Number of "slots" it can take. Actually let's think about the process more concretely.

Observation: The process is like a "tetris" where blocks fall. Because all blocks fall simultaneously but blocked ones don't move. Blocks fall to fill the lowest empty cells in each column? Not exactly — a column's blocks all fall down, filling the bottom of the column contiguously? Let's check: In a column, blocks fall until they hit the floor or another block. Since they all move at the same time and can't pass each other, the blocks in a column maintain their relative order. Each block falls until either it reaches row 1 or rests on a block below. So after enough time, each column's blocks become contiguous from row 1? No — if a column has blocks at y=5 and y=100, the one at y=5 falls to row 1, and the one at 100 falls to rest on... nothing below, so it falls all the way to row 2. So yes, blocks in a column fall until contiguous from the bottom (unless blocked by... nothing else blocks). Wait, blocks never get blocked from falling in a column except by the floor and other blocks in the same column, and blocks in other columns don't matter. Since blocks are 1x1 in a grid and there's no lateral movement, columns are independent except for the removal of a full bottom row.

So each column's blocks eventually become a contiguous stack from row 1. The bottom row is full when every column has a block at row 1. Then all bottom row blocks are removed, and everything falls by 1.

So: essentially, we have blocks that fall down in their columns. The first "row" to be completed is the set of blocks that end at row 1 after falling.

Now, consider block i at (x, y). Let's determine its final resting place, and how many blocks are removed before it gets removed.

Let's think: define for block i: the number of blocks below it in its column (with smaller y) — say c_x(block) = number of blocks in column x with y < y_i. Then, without removals, block i would rest at row c_x + 1 (after all fall). But removals change this: when the bottom row is removed, all blocks shift down by 1, so blocks in columns with blocks below... Hmm, actually after removal each column's stack shifts down by 1 but stays contiguous from row 1.

Let's define: Let's think of "the height of the stack in column x" as counting blocks. Removals remove blocks from all columns at once (the bottom row). So after k removals, each column's stack has lost... hmm, each column loses at most 1 block per removal.

Actually, the k-th removal removes the bottom row, which contains a block from each column (if every column has a block). So the k-th removal removes exactly one block from each column (the lowest remaining one). Then everything shifts down by one.

So: the total process: For column x with blocks sorted by y: y_1 < y_2 < ... The lowest block y_1 falls to row 1. In general, the block ranks: the j-th lowest block in column x rests at row j once the bottom (j-1) rows have been removed... Hmm, but the removal happens only when a full row is filled.

Let's formalize: think of blocks in terms of "level". Level L (L=0,1,2,...) is the L-th row above the current bottom. Blocks settle into levels. Level 0 gets removed as a whole when complete. A block at (x,y) — the number of blocks below it in the same column is c. Then it settles at level... hmm, not exactly, because blocks below it might be removed.

Let me think again: the block with the c-th lowest y in column x will rest at level c relative to the "current floor" — but as removals happen, the blocks below get removed, so the block moves down.

Actually here's a cleaner way: consider the moment when the removal count is k. A block in column x that has more than... hmm.

Let's think: initially, each column x has n_x blocks. The blocks fall and form contiguous stacks. Column x has stack heights from level 0 up. When all columns have a block at level 0 (i.e., all columns nonempty), level 0 is removed. Since W <= N and each column... hmm, some columns might be empty (a column could have 0 blocks). Wait, W <= N but not every column necessarily has blocks. Then the bottom row is never full! Hmm, if some column has no blocks, then the bottom row can never be filled, so nothing is ever removed.

Hmm wait, but blocks fall into empty columns? No, blocks don't move horizontally. So if column x has no blocks initially, it stays empty forever, and the bottom row is never full, so no removals ever happen. Hmm, but then the answer for queries would be about blocks that fell.

Wait, but hold on. Let me re-read: "If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed." So if some column is empty, no removal ever. Hmm, but the problem says W <= N, which doesn't guarantee all columns nonempty.

Hmm, but wait — actually, hmm, but blocks fall only downward, so an empty column stays empty. So indeed if any column is empty, no removals.

Hmm, but that contradicts typical problem structure. Let me reconsider — maybe blocks fall diagonally? No, "move the block one cell downward".

Hmm OK so let me reconsider. Let's just handle: if any column has no blocks, then no removals ever; block i rests at row (count of blocks below it in its column) + 1, and exists at time T if T >= (its falling time)... Actually let's define arrival time.

Let me now handle the general case where all columns are nonempty.

Hmm, let me think about the standard solution I vaguely remember. I recall this is AtCoder ABC 268 F? Let me think about "ABC 268 E"? Hmm. Let me recall: There's an AtCoder problem "Blocks Under Floating" no... Let me search memory: "There is a grid with 10^9 rows and W columns" — I believe it's ABC 268 problem F "Tiles"? Not sure. Let me just derive the solution.

Derivation:

Since columns are independent for falling, and removal removes the entire bottom row (one block from each column, the lowest), the process is like: 

Think of each column x as a sorted list of blocks by y: positions p_1 < p_2 < ... < p_{n_x}. In the "settled" state (no removals yet), block j rests at row j.

Now the removal of level 0: this happens at the first time when all columns have a block at row 1. Since all columns are nonempty, eventually every column's lowest block reaches row 1. The time when a block from column x reaches row 1 is p_1 (its initial y is p_1, and it falls at 1 cell per time step; block at y=p falls to row 1 taking p-1 steps, so at time p-1 it's at row 1, i.e., it's in the bottom row at time T where... at time t it's at row max(1, y - (t)) ... let's define: at time t (integer, after t moves) the block is at row max(1, y - t)? Let's check: at t=0, at row y. After one move (at time 1... hmm, "At times t=1,2,..., the blocks are moved". So at time t=1, moves happen; the query asks at time T+0.5, i.e., after T moves have occurred (and removal after the first move? Let's see the rules: at each time step, first if bottom row full remove, then move blocks down). Hmm, order: "If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed. For each remaining block, ... move one cell downward."

So at each time step t: first check removal, then move.

Let's verify with sample 1: 5 blocks, W=3.
Blocks: 1:(1,1), 2:(1,2), 3:(2,2), 4:(3,2), 5:(2,3).
t=1: bottom row (row 1): has block 1 at (1,1). Columns 2,3 empty in row 1. Not full. Then move: block 1 at (1,1) is in bottom row, stays. Block 2 (1,2): below it at (1,1) is block 1, stays. Block 3 (2,2): below (2,1) empty, moves to (2,1). Block 4 (3,2) → (3,1). Block 5 (2,3): below it (2,2) now empty (block 3 moved), so moves to (2,2). Hmm, careful: "For each remaining block, in order from bottom to top" — so processed bottom-to-top, so block 3 moves first then block 5 moves into (2,2). At time 1.5: block 1 at (1,1), block 2 at (1,2), block 3 at (2,1), block 4 at (3,1), block 5 at (2,2).

Query 3: T=2, A=3 → answer No. Let's continue: t=2: bottom row: (1,1) block1, (2,1) block3, (3,1) block4 → full! Remove all three. Now remaining: block2 at (1,2), block5 at (2,2). Move: block2 → (1,1), block5 → (2,1). At time 2.5: blocks 2 at (1,1), 5 at (2,1). Query 3 asks about block 3 at time 2.5: it was removed → No. ✓.

Query 4: T=2, A=5 → Yes ✓.
Query 5: T=3, A=4 → No ✓ (removed at t=2).
Query 6: T=3, A=5 → Yes. Let's check: t=3: bottom row (1,1) block2, (2,1) block5, (3,1) empty → not full. Move: nothing moves (both in bottom row). At 3.5, block 5 still exists → Yes ✓.

Good, so my model works: the removal removes the bottom row.

Now key: after removal at time 2, block 2 (which was at (1,2)) fell to (1,1) at time 2... it takes 1 step to fall one cell.

OK so general model. Let me think about the structure of removals.

Let's think of "levels". Define for each block a "level" = number of blocks below it in its column initially (count of blocks in the same column with smaller y) — call it r. Then, without any removals, block rests at row r+1, reached after max(0, y - (r+1)) moves.

With removals: the k-th removal (k=0,1,2,...) removes level 0 at that time. After k removals, a block with rank r in its column will settle at row r - k + 1, provided r >= k. If r < k, that block has been removed already (in the k'-th removal for k' <= r).

Hmm, is that right? Let's think. Initially (k=0 removals), the blocks settle: block with rank r settles at row r+1. Then when the bottom row is removed, all remaining blocks shift down by one: block with rank r settles at row r. Then block with rank 0 has been removed (it was in the bottom row). So after k removals, block with rank r is at row r+1-k.

But careful: removals happen at times when the bottom row is full. When is the bottom row full? The bottom row (current level 0) consists of, for each column, the block that has settled to the lowest position. That's the block with rank 0 (lowest initially) in that column, and it settles at row 1 at time... Its initial y is p_1 = y of the lowest block. It falls to row 1 taking y_1 - 1 moves. But wait, is it blocked? No, it's the lowest in the column, so it falls freely to row 1 (unless already at row 1). So it reaches row 1 at time max(0, y_1 - 1). Hmm, but at time t it's at row max(1, y_1 - t). So it's at row 1 at time >= y_1 - 1.

But careful: blocks above it also fall; but they don't affect it.

So the first removal happens at time t1 = max over columns x of (y_{x,0} - 1) where y_{x,0} is the lowest y in column x? Let's check sample: columns: col1 lowest y=1, col2 lowest y=2, col3 lowest y=2. t1 = max(0, 1, 1) = 1. At time 1: bottom row check happens before move: row 1 has block 1 at (1,1) only (col 2 and 3 blocks still at row 2). So not full. Removal at time 2. Indeed at time 2, first removal. So the removal happens at time t = max(y_{x,0}) (not y-1). Because the check is before the move. At time 2 = max over columns of y_{x,0}? col1: y=1, col2: 2, col3: 2 → max = 2. Yes, the first removal is at time 2. Hmm, so let's define: block at (x,y) reaches row 1 after y-1 moves, i.e., at time t where t >= y-1 means at time t (after t moves) it's at row 1. But the check at time t happens before moves at time t. So at time t = y-1 the check happens before the final move. Hmm: at time t, before moving, the block is at row max(1, y - (t-1)) = number of moves completed = t-1. So block at (x,y) is at row max(1, y-t+1) during the check phase at time t. It's at row 1 iff y - t + 1 <= 1 iff t >= y.

So the first removal time is T_1 = max over columns x of y_{x,0} (the minimum y in column x). And removals happen at times T_1 < T_2 < ...? Actually, after removal at time T_1, all blocks shift down. Then a new bottom row forms. The next removal requires all columns to have a block at row 1 again.

Hmm, but careful: after a removal at time T, the blocks are shifted down by one but they still need to fall. Let's think in terms of "effective positions".

Alternative cleaner model: define for each block i a value d_i = the number of "levels" below it = rank r_i (number of blocks in the same column with smaller y). Then the block settles at "level" r_i - k after k removals. But the timing: hmm.

Let me think about this differently using a known technique: I recall the solution involves sorting blocks by y and computing for each block: the number of blocks that will have fallen below it (i.e., its resting position), and the number of removals before it, then answering queries with a comparison.

Let me think about it more carefully with the "level" model.

Since all blocks fall at speed 1 and columns are independent, let's think of the process in terms of an "abstract" system. Let me define positions in a frame where we subtract the total number of removals that have occurred.

Alternative approach: think of each block i as having a "target": It will settle at a final position. Let's compute the final resting position of each block, and the time at which it reaches that resting position (and whether it's removed before).

Hmm, let's think about the whole system: All columns are non-empty (else no removals ever — special case). Then:

Claim: Removals occur at times... let's think about the sequence of removal times. Let's define, for column x, the sorted y values: y_{x,0} < y_{x,1} < ... (0-indexed rank). The rank-r block in column x settles at row r+1-k after k removals.

Hmm, this suggests that at any time, the bottom row consists of the rank-0 blocks (before first removal), then after first removal, the rank-1 blocks (which are now at rank 0 relative to new floor)... but only when they've had time to fall.

Let's define the "absolute" coordinate: let's think of each block's position in a coordinate system where we count from the original floor. Define for block with rank r in column x, its "position value" P = y (initial). When it falls freely, y decreases by 1 per time step, until it rests.

Alternatively, define the "absolute index": The k-th removal removes blocks at row 1 (current). Let's think of it as: the total "descent" is 1 per removal for all blocks that survive.

Let's think of the "final configuration": eventually, all columns' blocks stack up, and removals happen whenever the bottom row is full. Eventually all blocks are removed (since all columns non-empty, every block eventually gets removed as the stack shrinks). Wait — is that true? Each column has a finite number of blocks. Each removal removes exactly one block from each non-empty column. So after max(n_x) removals, everything is gone. Yes.

Now let's figure out the removal times. Let's think about it as: at any time t, let k = number of removals so far. Each surviving block is somewhere. Hmm.

Let me think about it as a "falling with a moving floor" model. Alternative: Let's think of a "potential" function: for block i with rank r_i in column x_i, define its "phase" as the quantity s_i = (current row) - (r_i - k + 1), which is >= 0 if it hasn't settled yet... Hmm, this is getting complex because removals and falling interleave.

Let's think about it as: consider the transformation to a "relative frame". Define u_i(t) = current_row_i(t) - k(t) where k(t) = number of removals up to time t. Hmm, but blocks fall at rate 1 in the absolute frame; in the relative frame they'd... this doesn't simplify.

Let's think about the concrete timing. Let's simulate the sample to get intuition, then find the pattern.

Sample 1: 
Columns: col1: [1 (block1), 2 (block2)]; col2: [2 (block3), 3 (block5)]; col3: [2 (block4)].
Ranks: block1 r=0 (col1), block2 r=1 (col1), block3 r=0 (col2), block5 r=1 (col2), block4 r=0 (col3).

t=1: check row1: only (1,1) block1. Not full. Move: block3→(2,1), block4→(3,1), block5→(2,2). 
t=2: check row1: (1,1) b1, (2,1) b3, (3,1) b4 → full. Remove b1,b3,b4. Move: b2 → (1,1), b5 → (2,1).
t=3: check row1: (1,1) b2, (2,1) b5, (3,1) empty → not full. Move: nothing.
... forever nothing. So b2 and b5 remain forever.

Interesting: column 3 became empty after removal at t=2, so no more removals.

So the process: after each removal, the columns with fewer blocks become empty and then... well, no more removals happen since bottom row never full again. Actually if a column becomes empty, no further removals ever. So the total number of removals = min over columns of n_x? Hmm, not exactly — a column becomes empty exactly when all its blocks are removed, which happens after n_x removals... but wait, blocks above might not have fallen into the bottom row yet. Hmm, but the removals remove the block currently at row 1 in each column, which is the lowest surviving block in that column. So after k removals, column x has n_x - k blocks if k <= n_x. So the number of removals = min_x n_x. Hmm, but is it possible that a column's blocks never reach row 1 in time? They will eventually (each block falls at speed 1 and nothing blocks it below except the blocks below it, which are also at row 1... hmm).

Hmm wait. Let's reconsider. In column x, after k removals, the surviving blocks are ranks k, k+1, ..., n_x - 1. The lowest one (rank k) falls to row 1 and stays. Then the next removal removes it. But between removals, the rank-(k+1) block falls to rest on top of it, i.e., row 2, then after removal it becomes the lowest at row 1. So yes, each column loses its lowest block per removal, and blocks cascade down. Since each block falls at speed 1, there are delays.

So the number of removals R = min_x n_x, and the removal times depend on the falling times.

Let's compute removal times. Let's define for each column x and rank j, the y value y_{x,j}. 

First removal time: t^{(0)} = max_x y_{x,0}? Let's double check with the check-before-move semantics. At time t, before moving, the blocks have completed t-1 moves. Hmm, wait: at time t=1, the moves happen. Before the move at time t, the number of completed moves is t-1. So block with initial y is at row max(1, y - (t-1)).

But after a removal at time T, blocks shift down by 1, which is like an extra "free descent" of 1 for all blocks. Hmm.

Let me define things in terms of "steps needed". Let's think of a block that has rank r in column x. It settles at row r+1-k after k removals. Before the first removal, it needs to fall from y_{x,r} to r+1 (if y > r+1).

Hmm, I think a cleaner way: Let's define for each block i a value "final row" and "arrival time".

Let's think about the total process differently: think of a global "clock" where each removal shifts everything down.

Alternative approach that I now recall from editorial (I think this is ABC 268 F? or maybe it's "ABC 268 E"?). Hmm, let me think about the known solution:

I recall a solution where you sort blocks by y, and then for each block compute the number of blocks below it in its column, and then... Let me think about a different formulation:

For block i at (x, y), consider all blocks j with y_j < y_i (in any column) plus blocks in the same column... Hmm.

Let me think about the "resting" structure: Since each column's blocks fall to be contiguous from the bottom, consider the "global" picture: Sort all blocks by y. Hmm.

Let me think about when a block gets removed. Block i is removed at the removal event where its rank equals the removal index, i.e., the (r_i + 1)-th removal (0-indexed: removals are numbered 0..R-1; the k-th removal removes rank-k blocks from each column). So block i is removed at removal number r_i + 1, i.e., after r_i + 1 removals have occurred. Wait: the 0th removal removes rank-0 blocks; block with rank r is removed at removal number r. So block i survives until removal number r_i happens. So the number of removals that happen before block i's removal is r_i.

So: block i exists at time T+0.5 iff (number of removals that have occurred by time T+0.5, i.e., removals at times <= T) < r_i... wait, if the removal at time t = T removes block i (because r_i = k for that removal), then at time T+0.5 block i is gone. So block i exists at time T+0.5 iff the number of removals at times <= T is <= r_i. Hmm: if removals at times <= T number exactly k (removal indices 0..k-1), then block i (rank r_i) is removed iff r_i <= k-1, i.e., r_i < k. So block i exists iff k <= r_i.

So we need: for each query (T, A): compute k(T) = number of removals with time <= T, and compare with r_A.

So the main task: compute the removal times.

Number of removals R = min_x n_x (over columns with... if any column is empty, R = 0).

Removal times: Let's derive. Removal 0 happens at time t_0 = max_x y_{x,0} (the max over columns of the lowest block's y). Let me verify: at time t, before the move, block (x, y) is at row max(1, y-(t-1)). The bottom row is full iff for all x, there's a block at row 1, i.e., for all x, min y in column x... but careful: the lowest block in column x is at row 1 iff y_{x,0} - (t-1) <= 1, i.e., t >= y_{x,0}. So the bottom row is full at time t iff t >= max_x y_{x,0}. And it's the first time (since removal 0 hasn't happened). So t_0 = max_x y_{x,0}. ✓ (sample: max(1,2,2) = 2 ✓).

Now removal 1: after removal at time t_0, all blocks have shifted down by 1 (the removed ones are gone). The new lowest blocks are rank-1 blocks. But they need to fall to row 1. Hmm, but they might already be at row 1? No, at the moment of removal, the rank-1 block is at row 2 (if it was resting) or higher. After removal, it shifts to row 1? No! The removal only removes the bottom row; the blocks above don't shift down. The rule says blocks fall on subsequent time steps. So after the removal at time t_0, the move at time t_0 happens: blocks fall one cell.

Hmm, so at time t_0: remove bottom row, then move everything down 1. So the rank-1 block that was at row 2 moves to row 1 at time t_0 (if it wasn't blocked; but it's on top of a removed block so it's free).

So after the removal at time t_0 and the subsequent move, we need to compute when the next full row forms.

Let's think of it in terms of a general formula. Let's define for each block i: the "settled row" it would reach given k removals: row = r_i + 1 - k. And the falling: a block falls at 1 cell per time step but its target changes as removals happen (target decreases). Actually, removals effectively help the block descend faster (they remove the floor). Hmm, so a block whose target drops due to a removal effectively "falls" one more cell at the moment of removal? No — the target drops but the block position stays; then it will fall to the new target over the next steps. Hmm, that means removals delay the settling.

Hmm, wait. Let's reconsider: The removal doesn't shift blocks down; it just removes them. The blocks above then fall down over subsequent time steps. So the "level" concept: after k removals, the lowest surviving block in column x rests at row 1, the next at row 2, etc.

Let's think about the time when column x's rank-j block settles at row j+1-k after k removals.

Hmm, let's think about the sequence of events in the column. In column x, consider the sequence of blocks in order of rank. Consider "column x's timeline": The rank-0 block falls to row 1 at time y_{x,0} (it's at row 1 during the check phase at time t = y_{x,0}, having completed y_{x,0}-1 moves). Then it's removed at the first removal time >= y_{x,0}. Then rank-1 block continues falling...

This is getting complicated. Let me think about the structure: Let's define the removal times recursively. Let t_k be the k-th removal time. At time t_k, all columns have a block at row 1 before the move. Which block? In column x, the lowest surviving block, which is rank k (assuming column x has at least k+1 blocks and the rank-k block has fallen to row 1).

Hmm, but here's the thing: at time t_k, is it true that the block at row 1 in column x is the rank-k block? Yes, since ranks 0..k-1 have been removed. And it's at row 1 means it has fallen all the way.

So we need: for each column x, when does the rank-k block reach row 1?

Let's define f(x, k) = the earliest time at which the rank-k block in column x is at row 1 (during the check phase, i.e., after (t-1) moves and k removals have occurred at times <= t-1).

Hmm. Let's think about the falling dynamics within a column. Within a column, blocks fall one at a time and stack. The lowest block reaches row 1 and stays; the second rests on it at row 2; etc.

Consider column x with sorted y values y_0 < y_1 < ... < y_{n-1}. Initially they all fall. Consider a moment when no removals have occurred. Block j falls until it rests on top of block j-1 or the floor. Block 0 rests at row 1 at time (after moves) y_0 - 1 (if y_0 > 1). Block 1 rests at row 2 at time y_1 - 2 if y_1 > 2 and no collisions... Actually block 1 falls freely until it hits block 0 at row 2 (block 0 at row 1). Since block 0 reaches row 1 at time y_0-1 (in moves count) and block 1 is above it. Block 1's resting position at row 2 is reached when block 1 has descended to row 2, which takes y_1 - 2 moves; but also it can't pass block 0, which is fine since block 0 is at row 1 by then? Let's check: is it possible that block 1 would reach row 2 before block 0 reaches row 1? Block 1's position at time (m moves) is max(2, y_1 - m) if it never... hmm, block 1 can't go below 2 until block 0 moves. Since y_1 > y_0, block 1 needs at least y_1 - 2 moves to reach row 2, and block 0 reaches row 1 after y_0 - 1 <= y_1 - 2 moves? y_0 - 1 <= y_1 - 1 hmm: y_0 < y_1 so y_0 - 1 < y_1 - 1, but we need y_0 - 1 <= y_1 - 2, i.e., y_0 <= y_1 - 1, which is true since y_0 < y_1 (integers). Great. So in a column with no removals, block j rests at row j+1 at time (moves) max(0, y_j - (j+1)).

Now with removals: after removal, the blocks below are gone, so the block above keeps falling. The dynamics: block j in column x is removed at the removal time after it reaches row 1.

Let's define things in terms of a global timeline. Let me think of each column independently: the column's blocks are removed one by one (lowest first), and the falling continues.

Let me define g(x, k) = the time (in the global timeline) when the rank-k block in column x reaches row 1 and stays there (assuming no more removals affect it... but removals in other columns don't affect it). Actually the removal events in column x affect it: the rank-k block falls freely until it rests on the rank-(k-1) block (if still present) or reaches row 1.

Hmm. Let me think about the following simpler idea: since each column independently has its blocks fall, and the removal of the bottom row happens at times determined by all columns, maybe we can decouple.

Let's define the "column timeline": In column x, let's track the position of the lowest surviving block. It falls to row 1 and stays. Then when a global removal happens, it's removed, and then the next block starts falling from wherever it is.

Hmm, this is getting complicated. Let me think about the total structure:

Global removal times: t_0 < t_1 < ... < t_{R-1}, where R = min_x n_x.

At t_k, all columns have their rank-k block at row 1 (during the check phase). So t_k >= (time when rank-k block in each column reaches row 1).

Define for column x and rank k, the time D(x,k) = the number of moves needed for the rank-k block to reach row 1 (assuming removals 0..k-1 have already happened, and this is the earliest time it can be at row 1).

Hmm, but the timing of removals matters for how far the block has fallen by then.

Let's think about it differently: Let's consider the "unrolled" trajectory. Consider column x's blocks. Block rank k: it's removed at global removal time t_k. Before that, it has been falling. Let's track its position.

Total descent of block (x,k) by time t: it falls at 1 cell per time step, but it may be blocked. Hmm.

Alternative idea (I think this is the editorial approach): think of the "final" configuration in a transformed space. Let me think about "how many blocks must fall past a given point".

Let me try yet another angle: think of the process in reverse or think of an equivalent "sorting" formulation.

Hmm, let me recall: I'm fairly confident this is AtCoder ABC 268 F? Let me think... Actually I now strongly suspect this is ABC 268 E? No. Let me think about the problem "Blocks" ... 

Hmm, let me think about a known editorial approach for a similar problem: 

For each block i, define:
- cnt_i = number of blocks in the same column with smaller y (its rank).
- The block will be removed after cnt_i removals.
- We need the removal times.

Let me try to derive the removal times with a clean model.

Key insight attempt: Let's consider "absolute coordinates where each removal shifts the coordinate". Define for each block i a quantity: the number of blocks that are "below" it in a merged sense.

Let me try to think about what determines t_k. At time t_k, all columns have their rank-k block at row 1. The rank-k block of column x: it has been falling since time 0, but blocked by rank-(k-1) block until that's removed at time t_{k-1}, etc.

Let's compute the position of the rank-k block in column x over time. Hmm, but the position of rank-(k-1) block matters.

Simplification: since all blocks in a column fall and stack contiguously (once settled), the column looks like: a contiguous stack of blocks at rows 1..h (from the bottom), plus possibly some blocks higher up still falling. Hmm, but actually a column's blocks always form a configuration where the bottom part is contiguous.

Hmm, let's think about "column x's state" as a list of gaps... 

New idea: Let's think of the column as a sequence of "slots". Since blocks fall into the column and stack from the bottom, and the bottom block gets removed periodically, we can think of the column's stack as a queue.

Let me think about the total number of moves each block makes. Block (x, k) is removed at time t_k. It's at row 1 at time t_k during the check phase. Its position at check time t (with m = t-1 moves completed and k' removals) — ugh.

Let me try to find the pattern with the sample and small cases; maybe there's a neat formula.

Let me try a simpler approach: simulate the process abstractly using "levels" and the following claim:

Claim: The k-th removal happens at time t_k = max over columns x of (something like y_{x,k} - k + something)?

In sample 1: R = min(2, 2, 1) = 1, so only one removal (t_0 = 2). Not enough info.

Let's construct another example mentally: W=1? But W <= N and W >= 1. With W=1, the bottom row is just column 1. Then removal happens whenever a block is at row 1: each block gets removed immediately upon reaching row 1. Let's see: column 1 with blocks at y=1,2,3 (say blocks A,B,C). t=1: check row 1: block A at (1,1) → full → remove A. Then move: B (y=2) → row 1, C → row 2. t=2: check row 1: B at row 1 → remove B. Move: C → row 1. t=3: remove C. So removals at times 1, 2, 3, i.e., t_k = y_{x,k} where y_{x,k} = k+1. In this case, t_k = y_{x,k}.

Another example: W=1 with blocks at y=5,6. t=1..4: block at 5 falls to row 1 at time 5 (check phase at t=5: it has completed 4 moves, so it's at row 1). At t=5, check: row 1 has block → remove. So t_0 = 5 = y_{x,0}. Then block at y=6: at time 5 after removal it's at row 2, then move at t=5 brings it to row 1. At t=6 check: row 1 has it → remove. t_1 = 6. So t_k = y_{x,k}? Here y_{x,1} = 6 ✓.

Now W=2. Columns: col1 has y = [1, 5], col2 has y = [3, 4]. Ranks: col1: A(y=1,r=0), B(y=5,r=1); col2: C(y=3,r=0), D(y=4,r=1).

t=1: check row 1: A at (1,1). Not full. Move: A stays; B: below is (1,4) empty → falls to row 4; C: below (2,2) empty → moves to row 2; D: below (2,3) → C moved away, so D moves to row 3.
Now positions: A(1,1), B(1,4), C(2,2), D(2,3).
t=2: check row 1: only A → not full. Move: C→(2,1), D→(2,2). B→(1,3).
t=3: check row1: A(1,1), C(2,1) → full! Remove A, C. Then move: B→(1,2), D→(2,1).
So t_0 = 3 = max(y_{x,0}) = max(1, 3) = 3 ✓.
Now state: B(1,2), D(2,1). 
t=4: check row 1: D at (2,1); col 1 row 1 empty → not full. Move: B→(1,1); D stays.
t=5: check: B(1,1), D(2,1) → full → remove both. t_1 = 5.
Formula check: what's the rank-1 block's arrival time? B has y=5, initially falling; at t_0=3 it was at (1,3); after removal of A and the move, at (1,2) at t=3, then t=4 → (1,1). So it reached row 1 at t=4 (after 4 moves, 5 - 4 = 1 ✓). D: y=4, at t=3 it was at (2,2)→ after move (2,1) at t=3. So it's at row 1 at check time 4? Hmm, at t=4 check it has completed 3 moves: 4-3 = 1 → row 1 ✓. So D was at row 1 already at check time 4. So the removal at t=5 needs both: B arrives at row 1 at check time 5 (after 4 moves, at row 5-4 = 1) ✓.

So t_1 = 5. Interesting: B needed 4 moves (from 5 to 1) but no removal happened during its fall (removal at t=3 happened when B was at row 3, then the move at t=3 brought it to row 2 — wait, but the removal removed the block below it, so it continued falling; total moves 4 → row 1). Hmm, but does the removal "reset" anything? In this case B fell freely from y=5 the whole time: after m moves it's at row 5-m (until row 1). At m=4 it's at row 1, which is at check time t=5. ✓.

Now consider a case where a block is blocked and then the blocker is removed. E.g., W=1, blocks at y=2 and y=3 (blocks B1, B2). t=1: check row1: empty. Move: B1 (y=2) → row 1; B2 (y=3) → row 2. t=2: check row 1: B1 → remove. Move: B2 → row 1. t=3: check: B2 → remove. So t_0 = 2 = y_{1,0} ✓, t_1 = 3 = y_{1,1} ✓.

Now a case where the second block falls before the first is removed... W=2: col1: y=[1], col2: y=[5]. R=1. t_0 = max(1,5) = 5. At t=5, check row 1: col1's block is at row 1 (since t=1) ✓, col2's block at row 5-4=1 ✓. Remove both. Fine.

Now a trickier case: col1: y=[1, 10], col2: y=[2]. R = min(2,1) = 1. t_0 = max(1, 2) = 2. At t=2, col2's block (y=2) is at row 1 (after 1 move) ✓, col1's lowest at row 1 ✓. Remove both lowest. Then col1 has block at y=10, which is at row 10 - 2 = 8 at check time 3, etc. No more removals.

Another tricky case: where a higher block is blocked by a lower one that gets removed, and we need to compute when the higher block reaches row 1. E.g., W=2: col1: y=[1,2], col2: y=[5]. R=1. t_0 = max(1,5) = 5. Remove both bottom. Then col1's rank-1 block (y=2): it fell to row 1 at t=1 (check time 1, after 0 moves, y=1 → row 1) and was removed at t=5. The rank-1 block at y=2: at t=5 during the check, it has completed 4 moves: it fell to row 1 at some point? It's blocked by the rank-0 block at row 1 until that's removed at t=5. So at check time 5, it's at row 2. Then at t=5 it's removed along with the bottom row? No! The removal at t=5 removes blocks at row 1 only. The rank-1 block is at row 2, so it survives. Then the move at t=5: it falls to row 1. Then at t=6, check: row 1 has col1's block, but col2 is now empty → no more removals (R = min(2,1) = 1 ✓ consistent).

OK. Now let's find a general formula for t_k.

Let me think about the column as a queue with falling dynamics. Let's define, for column x, the trajectory of the lowest surviving block.

Alternative approach: Let's think about the "descent budget". Each block falls 1 cell per time step. A block (x,k) must reach row 1. Its total descent required: from y_{x,k} to 1, i.e., y_{x,k} - 1 cells. But it's blocked by the blocks below it, which are themselves falling and being removed.

Hmm, here's a thought: consider the column's blocks as a "conveyor". Let's define the process for column x: at time t, let the lowest surviving block be at row L(t). Then all blocks above are stacked... no, not necessarily stacked contiguously? Let's see: blocks fall at speed 1 and can't pass; so the configuration in a column is such that the blocks form a set where each block is either resting on the one below or in free fall. The gaps only occur above the lowest "chain".

Let me think about the state of column x as: the lowest block's position, and the positions of the others. Hmm.

Let's simplify: I claim that in column x, at any time, the blocks form a contiguous stack from some row, plus blocks above that are... hmm no.

Let's think about it more cleverly. Let's think about the "absolute" positions.

New idea: Let's use the "level" abstraction with timing. Define for block (x,k): it needs (y_{x,k} - 1) net descent? No...

Hmm, let's think about it as follows: The block (x,k) is blocked by block (x,k-1) which is blocked by ... down to (x,0). Consider the "chain". At the moment when block (x,k) starts falling freely all the way to row 1, that's when blocks (x,0..k-1) are all removed.

Hmm, let's think about the total time. I think there's a neat way: consider the sequence of "events" in column x: block (x,j) reaches row 1 at some time and is removed at the next global removal. 

Let me define T_k = time of k-th global removal. Then block (x,k) is removed at time T_k (assuming the column has enough blocks; and it's at row 1 at check time T_k).

Now, block (x,k+1) starts falling freely (unblocked from below) after time T_k. Where is it at time T_k? It's somewhere at row >= 2.

Let's define P(x,k) = position (row) of block (x,k) at check time T_k (just before the removal at T_k, at which point block (x,k) is at row 1 and gets removed). Hmm, block (x,k) is at row 1 at check time T_k.

For block (x,k+1): at check time T_k, it's at some row q >= 2. Then it falls freely (nothing below it after the removal at T_k, unless another block settles below it — but the blocks below it in the column are all removed... wait no: block (x,k) is removed at T_k, so at check time T_k + 1 (after the move at T_k) block (x, k+1) is at row q-1 if it moved. And there's nothing below it (all lower blocks in the column are removed, and no block from above can fall below it). So it falls freely until row 1: needs q-1 more moves, arriving at row 1 at check time T_k + q... let's see: at check time T_k it's at row q. After the move at time T_k, it's at row q-1. At check time T_k + s it's at row q - s (for s moves). It reaches row 1 when q - s = 1, s = q-1, so check time T_k + q - 1. So block (x,k+1) reaches row 1 at check time T_k + q_k where q_k = row of block (x,k+1) at check time T_k. Hmm, but this is the arrival time; it's removed at the next global removal >= that.

So: define A(x, k) = the check time when block (x,k) first reaches row 1 (and stays). Then T_{k} = max over x of A(x,k)? Is that right? The k-th removal happens when all columns have their rank-k block at row 1. So T_k = max_x A(x,k), provided A(x,k) is well-defined and the block is indeed at row 1 at that time (it is, since it stays at row 1 once it lands — nothing can lift it).

Hmm, but wait: there's a subtlety. The bottom row at check time T_k must be full: each column has a block at row 1. The lowest surviving block in column x is rank k, and it's at row 1 iff T_k >= A(x,k). So T_k = max_x A(x,k). ✓ (Assuming all columns have at least k+1 blocks.)

But we also need T_0 < T_1 < ... which should hold.

Now, recursively: A(x,0) = y_{x,0} (check time when the lowest block reaches row 1: at check time t it has completed t-1 moves, so it's at row y - (t-1); reaches row 1 when t-1 = y-1, t = y). ✓

And A(x,k) = T_{k-1} + (position of block (x,k) at check time T_{k-1}) - 1.

Hmm, but wait: is block (x,k) at check time T_{k-1} in free fall the whole time from time 0? Not necessarily: it was blocked by (x,k-1) which was itself blocked... Let's compute the position of block (x,k) at check time T_{k-1}.

Let's define the trajectory of block (x,k) up to time T_{k-1}. During [0, T_{k-1}], the blocks (x,0), ..., (x,k) all exist (removals 0..k-1 removed ranks 0..k-2 in columns... wait, removal j removes rank-j blocks. So before removal k-1 happens (at time T_{k-1}), blocks of ranks 0..k-2 have been removed. So at check time T_{k-1}, the lowest surviving block in column x is rank k-1 (at row 1, since T_{k-1} = max_x A(x,k-1) >= A(x,k-1)), and block (x,k) is above it.

So during the interval, blocks 0..k-2 have been removed at various times, and block k-1 is at row 1 (having landed at A(x,k-1) <= T_{k-1}).

Hmm, so block (x,k) sits on top of block (x,k-1) once it lands on it, i.e., once it reaches row 2. And block (x,k-1) reaches row 2 when? It rests at row 2 (on top of block k-2) at some time, or at row 1 after all lower ones removed.

This is getting recursive but let's think about it as: block (x,k) falls freely until it rests on the stack. Hmm.

Let's define things in terms of "the column's stack". Let's think about the column x's blocks and their landing.

Alternative approach: Let's think about a "cumulative" formulation. Consider the column x. Let's define the total descent of block (x,k) by time t as: it falls 1 per step but is blocked. The blocking structure: block (x,k) rests on the block below it in the column (or the floor).

Hmm, here's an idea: Let's define for column x, the "settle time" of each block in the absence of removals... but removals change things.

Let me think about the problem from the "number of blocks below" perspective:

Consider the moment T_k. At this time, removals 0..k-1 have happened, and blocks of ranks 0..k-1 are at row 1 in all columns (they'll be removed at T_k). 

What's the position of block (x,k) at time T_k? Hmm.

Let's think about the total "descent" available. In the interval [0, T_k], the block (x,k) makes at most T_k - 1 moves... Hmm, let's count: at check time T_k, it has completed T_k - 1 moves total (moves happen at times 1..T_k - 1 before check time T_k... wait, moves happen at times 1, 2, ..., and the check at time t happens after t-1 moves). So by check time T_k, the number of moves is T_k - 1. If the block fell freely the entire time, it'd be at row max(1, y_{x,k} - (T_k - 1)).

But it's blocked sometimes. When blocked, it "loses" potential descent. Hmm.

Let's think about the total: the block (x,k) is blocked by the blocks below it. The blocks below it (ranks 0..k-1) are being removed one at a time. 

Alternative idea: think of the column in terms of "slots" over time. Hmm.

Let me try to think about the sum: The block (x,k) starts at y_{x,k}. Its descent is limited by the block below. Let's think of the invariant: at any time, the number of blocks in the column strictly below block (x,k) plus its row... 

Hmm, let's define the column state as a multiset of blocks with positions. Since blocks can't pass each other and all fall at the same speed, the relative order is preserved and gaps only shrink.

Key: Let's define d_j(t) = row of block (x,j) at time t. Then d_j(t) >= d_{j+1}(t) + 1.

I think there's a cleaner way to think about the whole problem, which is the standard editorial approach. Let me recall harder.

I'm now fairly confident this is AtCoder ABC 268 F? Hmm, let me think about the constraints: N, Q up to 2e5, T up to 1e9, Y up to 1e9. The answer: binary search over queries with precomputed values.

Let me try to derive an efficient algorithm.

Approach: compute the removal times T_0 < T_1 < ... < T_{R-1}, where R = min_x n_x (or 0 if any column is empty). Then for a query (T, A): answer Yes iff (number of removals at times <= T) <= rank(A).

Now, how to compute T_k efficiently? R can be up to N (min over columns could be large if W=1... no wait, R = min_x n_x and sum n_x = N, so if W columns each have n_x blocks, min_x n_x <= N/W). So R <= N/W. And the total work would be O(sum over k of W) = O(N). 

So if we can compute T_k in O(W) time each, total O(N) which is fine. But we need A(x,k) which requires the position of block (x,k) at time T_{k-1}.

Let's figure out the position of block (x,k) at time T_{k-1}.

Hmm, let's think about the column's evolution. Let me define the column x's blocks in rank order: 0, 1, 2, .... Let's track the "profile". 

Observation: At any time t, in column x, consider the blocks that have "landed" (settled) — they form a contiguous stack from row 1? Hmm, is that true? A block lands when it can't fall further, which is when it's directly on top of another block or the floor. The blocks below it are either landed or in free fall. If a block below is in free fall, then the block above could still be in "free fall" too (moving together at speed 1, in contact but both falling). Hmm.

Let's think of a column as: the bottom part is a settled stack (contiguous from row 1, height h), and above it there might be blocks in free fall (possibly in contact chains).

Let me define: the "settled stack height" h(t) for column x. And the free-falling blocks above.

Hmm, let's think about a cleaner formulation: think of each block's position as determined by min(free-fall position, constraint from below).

Alternative: Let's think in terms of "the number of blocks below". 

Hmm, let's try to think about the whole problem in a different way that's known:

I recall a similar problem: "AGC 040 ...", hmm.

Let me look at this from the perspective of: what is the answer condition in terms of simple quantities?

Let me hypothesize: The answer for query (T, A) is "Yes" iff T < (some value) or ... Hmm.

Let's just try to carefully derive the removal time formula.

Let's define the process in column x. Let me define a variable: the position of the "front" (lowest surviving block).

Let me think about the timeline for column x with all blocks: y_0 < y_1 < ... < y_{n-1}.

Removal times in the global system: T_0 <= T_1 <= ... 

At time T_k, block (x,k) is at row 1 in every column x with n_x > k.

Let's compute the trajectory of block (x,k). Claim: Block (x,k) is at row 1 at check time T_k, and it starts free-falling to row 1 at some point after T_{k-1}.

Let's compute the position of block (x,k) at check time T_{k-1}: it's blocked by block (x,k-1) which is at row 1 at check time T_{k-1} (since T_{k-1} >= A(x,k-1)). So block (x,k) is at row >= 2.

Now, how do we compute its row at time T_{k-1}? Let's think about when block (x,k) "lands" on block (x,k-1) etc.

Hmm, here's a cleaner idea: consider the column x as a whole and think of the "stack" as a sequence of blocks sitting on the floor. Let's think about the moment when a block reaches row 1 in column x.

Let me think about the following simpler question: what's the position of block (x,k) at time T_{k-1}?

Alternative approach: Let's think about the entire system in terms of "total descent". Here's an idea: consider a "potential" — for each block, define the number of empty cells below it. Hmm.

Let me try small examples to find a pattern.

Example: W=2, col1: y=[1,2,3], col2: y=[10,11]. R = min(3,2) = 2.
Ranks: col1: A(1,r0), B(2,r1), C(3,r2). col2: D(10,r0), E(11,r1).
A(1,0) = 1 (T_0 = max over x of A(x,0) = max(1, 10) = 10).
A(2,0) = 10.
T_0 = 10.
Now positions at check time 10 (completed 9 moves): col1: A at row 1 (landed at t=1), B at row 2 (landed at t=2), C at row 3 (y=3, needs 2 moves, landed at t=3 → row 3). col2: D at row 1 (y=10, at check time 10 it's at row 10-9 = 1 ✓), E at row 2 (y=11 → 11-9 = 2 ✓).
At check time 10: remove A and D (row 1 blocks). Then move: B→row 1, C→row 2, E→row 1.
T_1 = max(A(1,1), A(2,1)) where A(1,1) = check time when block B reaches row 1 = 11 (it's at row 2 at check time 10, then moves to row 1 during the move at t=10, so at check time 11 it's at row 1). A(2,1) = block E is at row 1 at check time 11? At check time 10 it's at row 2, after the move at t=10 it's at row 1, so at check time 11 it's at row 1. Also, hmm, at check time 10 after the move — but the check at time 10 already passed. So E reaches row 1 at check time 11 too. So T_1 = 11.

Formula: A(x,k) = T_{k-1} + (row of block (x,k) at check time T_{k-1}) - 1. For (1,1): T_0 = 10, row of B at check time 10 is 2 → A(1,1) = 10 + 2 - 1 = 11 ✓. For (2,1): T_0 = 10, row of E at check time 10 is 2 → A(2,1) = 11 ✓.

Great, the recursion works. Now: how to compute the row of block (x,k) at check time T_{k-1}?

Let's think about the column's configuration over time. Let's define for column x, the "settled" configuration: at time t, consider the blocks in the column. Hmm.

Let me think about it this way: In column x, consider the blocks ranked 0..k. At check time T_{k-1}, blocks 0..k-2 have been removed, block k-1 is at row 1. Block k is at some row.

Let's compute the row of block (x,k) at check time T_{k-1}. Let's think about the history: block (x,k) falls freely unless blocked.

Let's define the column's "floor level" as a function of time: The blocks below block k form a chain. Let's think about the lowest block's row over time: it's 1 after it lands, and it decreases over time as removals happen (it gets removed and the next block starts falling).

Hmm, let's think about block (x,k)'s row as a function of t:

row_k(t) = max(1, min over the constraint from the block below).

Alternatively: let's think about the "column's stack" as a contiguous pile from the bottom. Claim: at any time, in column x, the blocks form a configuration where from the bottom, there's a contiguous stack of height h, and then possibly a gap, and then more blocks... Actually no: if there's a gap, the block above the gap is falling but the blocks above it are in contact or falling.

Hmm, let me think about the total "descent budget" differently:

Let's define for column x: at check time t, let the blocks be at rows r_0 < r_1 < ... The blocks fall at speed 1. The key quantity: the position of the lowest block, and the number of blocks.

Let's think about the "settling": Once a block lands on the stack, it stays until the block below is removed.

I think we can model the column as follows: think of a "cursor" that tracks how far the falling has progressed.

Let me think about the specific recursion we need: We need, for each k from 0 to R-1, and each column x: the row of block (x,k) at check time T_{k-1}. Then A(x,k) = T_{k-1} + row - 1, and T_k = max_x A(x,k).

Total work: O(R * W) = O(N) since R <= N/W... wait, R = min_x n_x, and sum_x n_x = N, so R <= N/W, hence R*W <= N. 

So we need an efficient way to compute, for each k, the rows of all blocks at time T_{k-1}.

Hmm, how about we think of the column's state as follows: Let's simulate all columns "level by level". For level k, we need the row of block (x,k) at time T_{k-1}.

Let's think about the structure: Let's define for column x, the sequence y_0 < y_1 < ... Let's think about the column as a "pipeline": block j can't fall below the position of block j-1 + 1.

Let me define the row of block j at time t as R_j(t). We know R_j(t) >= R_{j-1}(t) + 1 (if block j-1 exists) and R_j(t) >= 1.

Let's think about a simpler equivalent: consider the column's blocks as a sequence, and think of the "compression": Let's define the transformation: define z_j = y_j - j (the "initial gap-adjusted" position). Then blocks fall freely without blocking iff ... hmm. Actually with no removals, block j lands at row j+1 at time max(0, y_j - j - 1)+1 = max(1, y_j - j)... Let's define the arrival time (check time) of block j to row j+1 (no removals): a_j = max(1, y_j - j)? Let's verify: block j is at row y_j - (t-1) if free; it lands at row j+1 when y_j - (t-1) = j+1 → t = y_j - j. And it can't land before block j-1 lands at row j. Since z_j = y_j - j > y_{j-1} - (j-1) = z_{j-1} (as y_j > y_{j-1} → z_j >= z_{j-1}+1). So z_j >= z_{j-1} + 1, so block j reaches row j+1 no earlier than block j-1 reaching row j... Let's verify: block j-1 reaches row j at time z_{j-1} (check time), and block j reaches row j+1 at time z_j >= z_{j-1}+1 > z_{j-1} ✓. So with no removals, block j lands at row j+1 at check time z_j = y_j - j, and free-falls until then. And in fact the row of block j at check time t (no removals) is max(j+1, y_j - t + 1).

Now with removals, the block's target row decreases: after k removals, block j (j >= k) has target row j - k + 1. Hmm, so the target changes over time as removals happen.

Let's define the "target row" of block j at time t as: 1 + (number of blocks in the column with rank < j that still exist) = 1 + (j - (number of removals so far))... wait, blocks with rank < j that still exist are those with rank >= k where k = number of removals so far. So the number of existing blocks with rank < j is j - k (if j >= k). So the target row is j - k + 1. Yes.

So define for block j at check time t (with k removals done): target(t) = j - k(t) + 1. And the actual row is max(target(t), y_j - (t-1) - (extra descent from removals?)). Hmm no. The row is determined by physics: the block falls at speed 1 and stops at the target.

Let's think about it as: row_j(t) = max(target(t), y_j - (t-1) - (something))? Not exactly, because removals can happen while the block is in free fall, which effectively "adds" descent opportunities but the block still needs time to fall.

Hmm, here's the thing: the block's row is:
row_j(t) = max over "constraints": the block can't be higher than its free-fall position (y_j - (t-1)), and can't be lower than the target row (which depends on removals).

But the target row changes over time (decreases when removals happen). So row_j(t) = max(target(t), free_fall_position)? Is that valid? The block falls at speed 1 toward the target; if the target is above (lower value), the block just falls freely; if the target is below its free-fall position, it stops at the target. Since the target decreases over time (removals only decrease it), the row of the block is: row_j(t) = max(target(t), y_j - (t-1))? Let's check: suppose at time t the free-fall position is 5 and the target is 3; then the block is at 5 and continues falling. At time t' > t, free-fall is 5 - (t'-t), target still 3. Block at max(3, 5-(t'-t)) ✓. If a removal happens making the target 2, the block is still at 5 ✓ (max(2,5)=5). If the free-fall position drops below the target: max(target, free-fall) = target ✓ (it lands at the target).

But careful: is the block's row always >= the target? Yes, it can't be below the target.

And is it exactly the max? The issue: the block might be blocked by another block that is itself above its target... Hmm, but by induction, all blocks in the column satisfy row = max(their target, free fall). Let's double check with the ordering constraint: if block j-1 is at row r and block j at row r+1 minimum. Let's verify: row_{j-1} = max(target_{j-1}, y_{j-1}-(t-1)), row_j = max(target_j, y_j - (t-1)) where target_j = target_{j-1} + 1. Then row_j - row_{j-1} = max(T+1, F) - max(T, F) where T = target_{j-1}, F = min(y_{j-1}, y_j) - (t-1)... hmm, actually y_j > y_{j-1} so free-fall positions: F_j = y_j - (t-1) > F_{j-1} = y_{j-1} - (t-1). We need row_j >= row_{j-1} + 1: max(T+1, F_j) >= max(T, F_{j-1}) + 1. Since F_j >= F_{j-1} + 1 (y_j >= y_{j-1}+1), and T+1 = T+1. If max is T+1: T+1 >= max(T, F_{j-1})+1 iff T >= max(T, F_{j-1}) iff F_{j-1} <= T. Hmm, not always true. If F_{j-1} > T, then max(T, F_{j-1}) + 1 = F_{j-1} + 1 <= F_j <= max(T+1, F_j) ✓. OK so it works out: max(T+1, F_j) >= max(T, F_{j-1}) + 1. Case 1: F_{j-1} <= T: then max(T, F_{j-1}) + 1 = T+1 <= max(T+1, F_j) ✓. Case 2: F_{j-1} > T: max(T,F_{j-1})+1 = F_{j-1}+1 <= F_j <= max(T+1,F_j) ✓. 

So the formula row_j(t) = max(target_j(t), y_j - (t-1)) holds, where target_j(t) = j - k(t) + 1, with k(t) = number of removals with time <= t... careful with the timing of the check phase.

Hmm, wait. But there's a subtlety: at check time t, the removals that have happened are those at times <= t-1? Let's re-examine. At time t, the order is: (1) check bottom row and remove if full; (2) move blocks down. The query is at time T+0.5, i.e., after the move at time T. The "check time" I defined as t means "after (t-1) moves and removals at times <= t-1". Hmm, let me redefine cleanly.

Let's define state at "phase t" = the state during the check at time t (before the removal decision at time t). At this state, the number of completed moves is t-1, and the removals that have occurred are at times < t (i.e., <= t-1).

The row of block j at phase t: row_j(t) = max(target_j(t), y_j - (t-1)), where target_j(t) = j - k + 1 with k = number of removals at times <= t-1.

Hmm, careful: a removal at time t-1 removed the bottom row blocks; then the move at time t-1 happened. So at phase t, k = #{removals at times <= t-1}.

Hmm, and the formula row_j = max(target, free-fall) — but is the "free fall" y_j - (t-1) correct? The block has made t-1 moves, each reducing its row by 1 (if it could move). Yes, so free-fall row = max(1, y_j - (t-1)) but bounded below by target.

OK so now, the condition for the bottom row to be full at phase t: every column x has a block at row 1. The lowest surviving block in column x is the one with rank k (k = number of removals so far) — provided the column has more than k blocks; if the column has exactly k blocks (all removed), then the column is empty and the row can never be full again (and then R = k, the process ends).

So the bottom row is full at phase t iff (for all x with n_x > k: row of block (x,k) at phase t == 1) and (all columns have n_x > k).

row_{(x,k)}(t) = max(k - k + 1, y_{x,k} - (t-1)) = max(1, y_{x,k} - t + 1). This equals 1 iff y_{x,k} - t + 1 <= 1 iff t >= y_{x,k}.

Wait, that gives T_k = max_x y_{x,k}!? Let's check with the earlier example: W=2, col1: [1,2,3], col2: [10,11]. T_0 = max(y_{1,0}, y_{2,0}) = max(1, 10) = 10 ✓. T_1 = max(y_{1,1}, y_{2,1}) = max(2, 11) = 11 ✓. 

And sample 1: T_0 = max over columns of min y = max(1, 2, 2) = 2 ✓.

Hmm nice, that's a simple formula! But wait, I should double check the claim row_j(t) = max(target_j(t), y_j - (t-1)) more carefully, because the target depends on the number of removals, and I derived that the row formula holds. But there's a subtlety: the target could decrease over time, and the block would then need time to fall to the new target. The formula max(target, free-fall) handles this correctly since if target < free-fall row, the block is at the free-fall row (still falling), and if target >= free-fall row, the block is resting at the target. Hmm, but is the free-fall row y_j - (t-1) always achievable? The block might have been resting and then... no, once it rests it stays (until removal). Let's re-derive: the block's row decreases by 1 per move if it can move (i.e., if it's not resting on the target or another block). So the row is always >= max(target, y_j - (t-1))? Hmm, we need row >= y_j - (t-1) — that's the "can't fall faster than 1 per step" constraint. And row >= target. And we need to show that row = max of these two. 

The row is determined by the dynamics: the block moves down whenever possible. Let's define row_j(t) as the true row. We have row_j(t) >= row_j(t-1) - 1 (can fall at most 1) and row_j(t) >= target_j(t). Also, row_j(t) >= row_j(t-1) unless the block moves down.

Claim: row_j(t) = max(target_j(t), y_j - (t-1)) by induction. Base: t=1: row_j(1) = y_j (before any move at time 1), and max(target, y_j - 0) = max(j - 0 + 1, y_j) = y_j since y_j >= j+1? Is y_j >= j+1? y_j is the (j+1)-th smallest in a column of distinct positive integers, so y_j >= j+1 ✓. So max = y_j ✓.

Inductive step: suppose row_j(t-1) = max(target_j(t-1), y_j - (t-2)). We want row_j(t) = max(target_j(t), y_j - (t-1)).

The block moves down at time t (i.e., row decreases by 1) iff after the potential removal at time t, the cell below (row_j(t) - 1, before the move) is empty. Note the removal happens first, which may empty the cell below.

Hmm, so the dynamics: at time t: (a) if bottom row full, remove; (b) for each block bottom-to-top: if it's in the bottom row or there's a block below it, do nothing; else move down 1.

Note the "bottom to top" ordering matters: a block can move into the cell vacated by a block that moved earlier in the same step? No — moving bottom-to-top means the lower block moves first, and then the block above sees the cell below it is empty and also moves. So a chain of falling blocks all move down. Good, that's consistent with "free fall at speed 1".

So the block above moves down iff the cell below is empty after step (a) and the move of the block below (which has already happened). Hmm, the block below moves after being processed. So actually the processing order bottom-to-top: process block at row r (moves down if allowed), then block at row r+1: the cell below it is now empty (if the block at r moved), so it moves. So the whole falling chain moves.

OK so in the free-fall case, everything falls at speed 1 ✓.

So: row_j(t) = row_j^{pre}(t) - [cell below empty], where row_j^{pre}(t) = row_j(t-1) after the removal at time t.

Hmm, this is getting complicated but the formula seems plausible. Let's test on a tricky case: W=1, blocks at y=5 and y=6 (ranks 0 and 1). T_0 = max_x y_{x,0} = 5 ✓ (matches earlier). T_1 = y_{1,1} = 6 ✓ (earlier: removal at t=6 ✓). 

Another test: W=2: col1: [1, 10], col2: [2]. R = min(2,1) = 1. T_0 = max(1,2) = 2 ✓ (earlier computed 2 ✓). Then no more removals since col2 is empty after ✓.

Another test where the formula might break: consider a column where the rank-1 block is at a low y and it lands on the rank-0 block, then the rank-0 block is removed, and then the rank-1 block falls. Let's do W=2: col1: [1,2], col2: [3]. R = min(2,1)=1. T_0 = max(1,3) = 3. Let's simulate: 
t=1: check row1: (1,1) block A. Not full. Move: A stays (bottom row). B(y=2): below (1,1) occupied → stays. C(y=3): below (2,2) empty → moves to row 2.
t=2: check row 1: only A → not full. Move: C → row 1. B stays (A below).
t=3: check row1: A(1,1), C(2,1) → full → remove. Move: B (1,2) → (1,1).
So T_0 = 3 = max(1, 3) ✓. Then no more removals (col2 empty).

Now a case with 2 removals where a block is blocked for a long time: W=2: col1: [1, 20], col2: [5, 6]. R = 2. T_0 = max(1, 5) = 5. T_1 = max(20, 6) = 20.
Simulate roughly: col1: A at row 1 (from t=1), B at y=20 falls: at phase t, row = max(1, 20 - (t-1)) until it hits row 1 at t=20. col2: C at y=5: at phase t, row = max(1, 5-(t-1)) → at t=5 row = 1. D at y=6: row = max(row_C + 1, 6-(t-1)) = max(2, 7-t) → at t=5: max(2,2)=2; at t=6: max(2,1)=2 → rests at row 2 (on C) ✓. At t=5: remove A and C. Move: B → row 19 (20-4=16? let's compute: at phase 5, B has made 4 moves → row 16). Hmm wait, B at y=20: at phase t, row = 20 - (t-1) = 21 - t (if >= target). At phase 5: 16. D at phase 5: row 2 (resting on C). After removal of A and C at t=5: B is at row 16 (nothing below it now), D at row 2. Then move: B → 15, D → 1. t=6: check row 1: B? no (row 15). Col 1's row 1 is empty → not full. Move: D stays (bottom row). B → 14. ... B continues falling: at phase t, row = 16 - (t - 5) = 21 - t. B reaches row 1 at t = 20 ✓ = T_1 = max(20, 6) = 20 ✓ (D reached row 1 at t=6, long before).

So the formula T_k = max_x y_{x,k} seems right. Let me double check the derivation once more with the row formula:

At phase t, with k removals completed (removals at times < t... hmm, careful: if a removal occurs at time t itself (phase t is the check before that removal), then the removals completed are those at times <= t-1).

Let me redefine: let K(t) = number of removals that have occurred at times <= t. At phase t (the check at time t), the completed removals are those at times <= t-1, so K_phase(t) = K(t-1).

The bottom row is full at phase t iff for all columns x, the lowest surviving block is at row 1. The lowest surviving block in column x has rank K(t-1) (if it exists). Its target row = K - K + 1 = 1. Its free-fall row = y_{x,K(t-1)} - (t-1). So it's at row 1 iff y_{x,k} - (t-1) <= 1 iff t >= y_{x,k} + 1, where k = K(t-1).

Hmm! That gives T_k such that at phase T_k, k = K(T_k - 1) removals have been done, and T_k >= y_{x,k} for all x. Hmm, let me redo:

We want the smallest t such that at phase t, the bottom row is full, given that k removals have already happened (at times < t). The condition: t >= y_{x,k} for all x, i.e., t >= max_x y_{x,k}. And this is the (k)-th removal (0-indexed), since k removals happened before. So T_k = max_x y_{x,k}?? But we need T_k > T_{k-1}, i.e., max_x y_{x,k} > max_x y_{x,k-1}. Since y_{x,k} > y_{x,k-1} for all x, max over x is increasing ✓.

Hmm, but wait: there's an important subtlety. The block at rank k must actually be the lowest surviving block, i.e., it must exist. And also we need K(t-1) = k exactly, meaning that at phase t, exactly k removals have occurred. Since T_k = max_x y_{x,k} > T_{k-1} = max_x y_{x,k-1}, at phase T_k, the removals at times < T_k are exactly removals 0..k-1 (those at times T_0 < ... < T_{k-1} < T_k) ✓. So K(T_k - 1) = k ✓ consistent.

Also, the columns must all still have a block of rank k: R = min_x n_x, and we need k <= n_x - 1 for all x, i.e., k < R. So removals are for k = 0, 1, ..., R-1 where R = min_x n_x (if any column has 0 blocks, R = 0).

Hmm wait, but also we need to double check: what if a column has n_x blocks, and after R = min n_x removals, the other columns still have blocks. They never get removed (since some column is empty). Fine.

But hold on, I should double check the claim that the row of the lowest surviving block in column x equals max(1, y - (t-1)) — this assumed the free-fall formula. But what if the block landed earlier (say the column had a block at rank k that was resting on... no, it's the lowest, so nothing below it except removed blocks or the floor). Its target is 1 (after k removals, there are no surviving blocks below it in the column since all lower ranks were removed). Wait — is that right? The rank-k block: blocks with rank < k were removed. Yes. So target = 1, free-fall row = y_{x,k} - (t-1). So row = max(1, y_{x,k} - (t-1)) ✓ — but only if the block hasn't been removed... but it's the lowest surviving, so it hasn't been removed.

Hmm, but hold on: this reasoning has a flaw. The formula row_j(t) = max(target_j(t), y_j - (t-1)) assumed that the block falls freely from its initial position at speed 1. But this ignores that the block might have been "carried down" by removals... no, removals don't move blocks. And the free-fall position y_j - (t-1) is just the position if it fell without obstruction. The block can't fall faster than that. And the constraint from below is the target. So the row is the max. But wait, is it possible that the block is blocked by something that is NOT its target? E.g., a block below it that is above its own target. We showed by induction (the ordering argument) that this doesn't happen: row_{j} >= row_{j-1} + 1 always. Let me re-verify the induction with the actual dynamics rather than just the formula. 

Actually, I proved the formula is consistent with the ordering constraint, but I should verify the formula against the dynamics. Let me prove it properly:

Claim: For each column, at phase t, with k = K(t-1) removals done, the block with rank j (if it exists, i.e., j >= k) is at row max(j - k + 1, y_j - (t-1)).

Proof by induction on t. Base: t=1, k=0: max(j+1, y_j) = y_j since y_j >= j+1 ✓.

Inductive step: At phase t, the removal happens if the bottom row is full (which we handle separately — after the removal, k increases by 1 for the subsequent move). Then the move: each block moves down if the cell below is empty.

Let's denote the pre-move positions after the removal at phase t as: for block j (surviving), row_pre(j) = max(j - k' + 1, y_j - (t-1)) where k' is the count after the possible removal.

Hmm, careful: if the removal happens at time t, then the bottom row blocks (rank k) are removed, and the remaining blocks' targets decrease by 1: target for rank j is now j - (k+1) + 1 = j - k. So row_pre(j) = max(j - k, y_j - (t-1)) for j >= k+1.

Hmm, but this formula uses the induction hypothesis which says row = max(j - k + 1, y_j - (t-1)) — but the target has changed instantaneously. So the block's actual row right after the removal is still max(j - k + 1, y_j - (t-1)) (the removal doesn't move blocks). Then during the move, blocks fall if the cell below is empty.

Hmm OK so the induction needs care. Let me define things more carefully in terms of the actual dynamics.

Let's define, for the post-removal, pre-move state at phase t: the blocks' rows. Then the move. Then phase t+1.

Let me define S_j(t) = row of block j at phase t (before the removal check at time t). Let k(t) = number of removals at times < t... ugh, let me just say k(t) = K(t-1).

Let's just carefully verify the formula "row at phase t = max(j - k(t) + 1, y_j - (t-1))" using the transition.

At phase t: k = k(t) removals done. All blocks with rank < k are gone. Blocks with rank >= k exist (assume). Their rows: r_j = max(j - k + 1, y_j - (t-1)).

Now check: is the bottom row full? The lowest block (rank k) has row max(1, y_k - (t-1)) = 1 iff y_k <= t. (Assuming rank k exists in all columns; also need the free-fall bound... yes.)

Case A: the bottom row is full (all columns have rank-k block at row 1, and all columns nonempty with >= k+1 blocks). Then at time t, we remove all rank-k blocks. New state: blocks rank >= k+1 with rows r_j = max(j - k + 1, y_j - (t-1)). Then the move: block j moves down iff the cell below (r_j - 1) is empty.

For j = k+1: r_{k+1} = max(k+2, y_{k+1} - (t-1)). The cell below is r_{k+1} - 1. Since rank-k blocks were removed and rank k+1 is the lowest, the cell below is empty iff r_{k+1} > 1, which is true (r_{k+1} >= 2). So block k+1 moves down: new row = max(k+2, y_{k+1}-(t-1)) - 1 = max(k+1, y_{k+1} - t). And the formula for phase t+1 with k(t+1) = k+1 (removal at time t counted): row = max(j - (k+1) + 1, y_j - t) = max(k+1, y_{k+1} - t) ✓.

For j > k+1: the cell below is occupied iff block j-1 is at row r_j - 1 in the pre-move state. r_{j-1} = max(j - k + 1, y_{j-1} - (t-1)) and r_j = max(j-k+1, y_j - (t-1)). Since y_j > y_{j-1}, we have r_j >= r_{j-1} + 1: check: if r_j = j-k+1 then r_{j-1} <= j-k+1 hmm, r_{j-1} = max(j-k+1, y_{j-1}-(t-1)). If y_{j-1} - (t-1) > j-k+1 then r_{j-1} > r_j - ... let's see: r_j = max(j-k+1, y_j - (t-1)) >= max(j-k+1, y_{j-1} - (t-1) + 1) . Hmm, if r_{j-1} = y_{j-1} - (t-1) (i.e., it's the max), then r_j >= y_{j-1} - (t-1) + 1 = r_{j-1} + 1 ✓ (so the cell below block j is occupied by block j-1 iff r_j = r_{j-1}+1... hmm, not necessarily: r_j could be > r_{j-1}+1, in which case the cell below is empty).

OK let's carefully consider: block j moves down iff (r_j - 1) != r_{j-1} (the cell below is empty), i.e., iff r_j > r_{j-1} + 1.

Subcase: r_j = r_{j-1} + 1 → block j doesn't move; new row = r_j. We need to check the formula: new row should be max(j - k, y_j - t) [since k(t+1) = k+1 for case A... but wait, in case A the removal happened, so k(t+1) = k+1]. Formula: max(j - (k+1) + 1, y_j - t) = max(j - k, y_j - t). We need r_j = max(j-k, y_j - t). We have r_j = max(j-k+1, y_j - (t-1)) >= max(j-k+1, y_j - t + 1) >= max(j-k, y_j - t) hmm, need equality. Since r_j = r_{j-1} + 1 and r_{j-1} = max(j-k+1, y_{j-1} - (t-1)):
 - If r_j = j-k+1 (i.e., j-k+1 >= y_j - (t-1)): then new row = j-k+1. Formula says max(j-k, y_j - t). We have y_j - t <= j-k+1-1 = j-k (since y_j - (t-1) <= j-k+1 → y_j - t <= j-k). So formula = max(j-k, <= j-k) = j-k. But the actual new row is j-k+1. ✗ Contradiction!

Hmm. So the formula fails? Let's re-examine. If block j is resting on block j-1 (which is at row r_j - 1) and doesn't move, then its row stays r_j. But the formula after the removal says the target decreased by 1, so the target is now j-k, but the block is still at row j-k+1 (physically it can't teleport down). So the formula max(j-k, y_j - t) is wrong here — the block is at j-k+1.

Hmm, so the formula is wrong in this case. Let's re-examine: In case A, r_j = j-k+1 means block j was resting at row j-k+1 (the "target" before the removal), and block j-1 is at row j-k (or below?). Hmm, r_{j-1} = r_j - 1 = j-k. But the target for block j-1 before the removal was (j-1) - k + 1 = j-k ✓. So block j-1 is resting exactly at its target row j-k. And the removal at time t removes blocks at row 1 only. So block j-1 is not removed (unless j-1 = k, i.e., j = k+1).

So if j = k+1, then block j-1 = block k is at row 1 and was removed. Then block k+1 moves down ✓ (handled above).

If j > k+1: block j-1 is at row j-k >= 2, not removed, and block j rests on it, doesn't move. So the new row is r_j = j-k+1. But the formula says max(j-k, y_j - t).

Hmm, so we have a discrepancy. Let's take a concrete example: column with blocks at y = [1, 2] (ranks 0, 1), and suppose the bottom row is full at some time and removal occurs. Say W=1: blocks at y=1,2 in one column. t=1: check row 1: block 0 at (1,1) → full → remove block 0. Move: block 1 at y=2 → row 1. Phase 2: k=1, block 1's row = 1. Formula: max(j - k + 1, y_j - (t-1)) = max(1-1+1, 2-1) = max(1,1) = 1 ✓. Fine.

Let's construct the problematic case: we need a block j resting at row j-k+1 while another removal happens. Since the removal removes the block at row 1 in each column, and block j is at row j-k+1 >= 2 for j >= k+1... The issue arises when the removal happens at a time when block j is resting at its target. But wait — if the bottom row is full and removed, then all columns' rank-k blocks are removed. Block j (j > k+1) rests on block j-1 which rests on ... down to block k+1 which rests on block k (at row 1). Hmm, wait: if block j is at its target row j-k+1, that means the stack below is fully packed: block k at row 1, block k+1 at row 2, ..., block j at row j-k. Hmm, no: target of block j is j-k+1 (before removal). If block j is at row j-k+1 = its target, then blocks k, k+1, ..., j-1 occupy rows 1, 2, ..., j-k. So the stack is contiguous from row 1.

So in this scenario, after the removal of block k (at row 1), the stack shifts: block k+1 is now free to fall to row 1, block k+2 falls to row 2, etc. But they need time to fall! Block k+2 is at row 3 (j-k = 3 for j = k+2), and after the removal, it can fall to row 2 — it takes one move. So at phase t+1 (after the move at time t), block k+2 is at row 2 = j-k ✓ matches the formula max(j-k, y_j - t).

Oh wait, I made an error above. Let me redo: block j at row r_j = j-k+1 in the pre-move state at phase t. The cell below it (row j-k) is occupied by block j-1. Block j-1 processes first (bottom-to-top) and moves down if possible. Block j-1's row is j-k; the cell below it (j-k-1) is occupied by block j-2 unless j-1 = k... 

Hmm right, so if the stack is contiguous from row 1 (blocks k..j at rows 1..j-k), then after the removal of block k, the chain moves: block k+1 (at row 2) moves to row 1, block k+2 (at row 3) moves to row 2 (since block k+1 vacated row 2), etc. So all of them move down by 1, and block j moves to j-k ✓ = max(j-k, y_j - t) if y_j - t <= j-k. Hmm, we need y_j - t <= j - k: we know y_j - (t-1) <= j-k+1 → y_j - t <= j-k ✓. 

So my error was assuming block j-1 stays. In the contiguous stack case, the whole chain moves. So the formula holds. Let me redo the analysis more carefully.

General claim: at phase t (with k = K(t-1) removals done), the surviving blocks in column x with ranks >= k have rows r_j = max(j - k + 1, y_j - (t-1)).

Let's prove by induction. Base t=1, k=0: r_j = max(j+1, y_j) = y_j ✓ (all blocks at initial positions).

Inductive step: assume it holds at phase t. At phase t, removal occurs iff the bottom row is full. The rank-k block (if it exists in all columns) is at row max(1, y_k - (t-1)) = 1 iff t >= y_k.

Case A (removal occurs at time t): rank-k blocks removed. Remaining blocks j >= k+1 at rows r_j = max(j-k+1, y_j-(t-1)). Now the move: process blocks bottom-to-top. We need to determine which move.

Let's think about the structure of rows: r_j = max(j-k+1, y_j - (t-1)). Let F_j = y_j - (t-1) (free-fall row), which satisfies F_j >= F_{j-1} + 1. And T_j = j-k+1 (target), T_j = T_{j-1}+1.

r_j = max(T_j, F_j).

Block j moves down iff the cell below (r_j - 1) is empty. The cell below is occupied iff there's a block at row r_j - 1. Since rows are strictly increasing with rank (r_j >= r_{j-1} + 1 as shown), the block below block j, if any, is block j-1 at row r_{j-1} (or nothing if j-1 < k+1, i.e., j-1 is removed... hmm, block k is removed, so block k+1 has nothing below it).

So block j moves iff j = k+1 (nothing below since block k removed and r_{k+1} >= 2) or r_j > r_{j-1} + 1.

After the move, block j's new row: r_j - 1 if it moves, else r_j. And we want to show new row = max(j - k, F_j - 1) = max(T_j - 1, F_j - 1) [since k becomes k+1, new target T'_j = j - (k+1) + 1 = j-k = T_j - 1, and new free-fall F_j - 1 = y_j - t ✓].

So we need: new row = max(T_j - 1, F_j - 1) = max(T_j, F_j) - 1 = r_j - 1. So we need every surviving block to move down by 1! Is that true?

Block j moves iff j = k+1 or r_j > r_{j-1}+1. Hmm, if r_j = r_{j-1} + 1 and j > k+1, then block j does NOT move. But we just argued that in that case block j-1 moves (because the chain shifts). Wait: block j-1 moves iff it's not blocked: r_{j-1} - 1 empty. Hmm. Let's think: if r_j = r_{j-1} + 1, then block j-1 is directly below block j. Block j doesn't move only if block j-1 doesn't move out of the way. Hmm, but the processing order is bottom-to-top: block j-1 is processed before block j. If block j-1 moves down (vacating row r_{j-1}), then when block j is processed, the cell below it (row r_j - 1 = r_{j-1}) is empty, so block j moves down too!

Right! The bottom-to-top processing means the whole chain cascades. So block j moves iff the cell below is empty after the cascade. The cell below block j is empty iff either block j-1 doesn't exist (j = k+1) or block j-1 moves. By induction from the bottom: block k+1 always moves (nothing below, it's above row 1... well, r_{k+1} >= T_{k+1} = 2 > 1, so it's not in the bottom row, and the cell below is empty → moves). Then block k+2 moves iff r_{k+2} > r_{k+1} + 1 or block k+1 moves — block k+1 moves, so it vacates its row, so block k+2 moves iff the cell below it becomes empty, which it does (block k+1 moved away). Wait, but we need the cell below block k+2 to be exactly the cell vacated by block k+1, i.e., r_{k+1} = r_{k+2} - 1. If r_{k+2} > r_{k+1} + 1, the cell below is already empty, so it moves anyway. So in all cases, block k+2 moves. By induction, all blocks with rank >= k+1 move down by 1 ✓.

So in Case A, all surviving blocks move down by 1, giving new rows = r_j - 1 = max(T_j - 1, F_j - 1) = max(j-k, y_j - t) = max(j - k' + 1, y_j - (t+1-1)) with k' = k+1 ✓. Formula holds at phase t+1 ✓.

Case B (no removal at time t): k stays. Then blocks move iff the cell below is empty. Now no block is removed, so the lowest block (rank k) is at row max(1, y_k - (t-1)); if it's at row 1 it doesn't move (bottom row). Others: block j moves iff r_j > r_{j-1} + 1 (or if j = k, then it moves iff r_k > 1, i.e., it's in free fall).

Hmm, in this case, not all blocks move. Let's check the formula: we need new row = max(T_j, F_j - 1).

- If r_j = T_j >= F_j: block j is resting at its target. It doesn't move (the cell below is occupied by block j-1, which is also resting at its target T_j - 1 = r_{j-1}; and by the cascade, block j-1 doesn't move because... hmm, need to check the bottom of the chain). Let's think: block j resting at T_j means the stack below is contiguous: blocks k, ..., j at rows 1, ..., j-k. Hmm, is that right? r_j = T_j = j-k+1 and r_{j-1} = max(T_{j-1}, F_{j-1}) = max(j-k, F_{j-1}). If r_j = r_{j-1} + 1 then r_{j-1} = j-k = T_{j-1} ✓ (resting). If r_j > r_{j-1}+1, then the cell below block j is empty and block j would move. So in the case r_j = T_j and block j doesn't move, we have r_{j-1} = T_{j-1}, and recursively down to block k at row 1 = T_k. And block k at row 1 doesn't move (bottom row). So no one moves ✓ and the formula holds (new row = max(T_j, F_j - 1) = T_j since F_j <= T_j) ✓.

- If r_j = F_j > T_j: block j is in free fall. Does it move? The cell below: r_j - 1 vs r_{j-1}. We need to show it moves. Block j-1: r_{j-1} = max(T_{j-1}, F_{j-1}) <= max(T_j - 1, F_j - 1) = r_j - 1. So r_{j-1} <= r_j - 1. If r_{j-1} = r_j - 1, then block j-1 is directly below; does block j-1 move? Hmm, if block j-1 doesn't move, then block j is blocked. Hmm!

Let's check: r_{j-1} = r_j - 1 = F_j - 1. Since F_{j-1} <= F_j - 1: r_{j-1} = max(T_{j-1}, F_{j-1}). If T_{j-1} = r_{j-1} = F_j - 1: then block j-1 is resting at its target T_{j-1} = j-k. Is it blocked? It's blocked iff block j-2 is at row T_{j-1} - 1 = T_{j-2}, etc. Recursively, the chain down to block k. And block k is at row 1 (its target T_k = 1) or in free fall. If block k is at row 1, it doesn't move (bottom row) → so the chain doesn't move → block j doesn't move! But the formula says new row = max(T_j, F_j - 1) = F_j - 1 (since F_j > T_j), which is a decrease. ✗ Contradiction?

Hmm, let's construct such a case: we need block k at row 1 (resting at the bottom), block k+1 resting on it at row 2 = T_{k+1}, and block k+2 in free fall at row 3 = F_{k+2} = r_{k+1} + 1... but wait, if block k+2 is at row 3 and block k+1 is at row 2, then block k+2 is resting on block k+1 — it's in free fall in the sense that F_{k+2} = 3 = T_{k+2} = k+3-k+1 = 4? Hmm, T_{k+2} = (k+2) - k + 1 = 3. So F_{k+2} = 3 = T_{k+2}, not > T. Let me redo: we want r_j = F_j > T_j and r_{j-1} = T_{j-1} = r_j - 1 = F_j - 1, with block j-1 blocked (resting on a contiguous stack).

r_{j-1} = T_{j-1} = j-k means block j-1 is resting at its target. And r_j = F_j = j-k+1. So block j is at row j-k+1 and its target is T_j = j-k+1. So r_j = T_j, not > T_j. Contradiction — so this case can't happen. 

Let me redo the argument: Suppose r_j = F_j > T_j. We want to show block j moves. Consider the block below: if r_{j-1} < r_j - 1, the cell below is empty → moves ✓. If r_{j-1} = r_j - 1 = F_j - 1: since F_{j-1} <= F_j - 1 = r_{j-1} = max(T_{j-1}, F_{j-1}):
 - If r_{j-1} = F_{j-1}: then F_{j-1} = F_j - 1 and T_{j-1} <= F_j - 1. Then is block j-1 in free fall or resting? If F_{j-1} = T_{j-1}, hmm. We can recurse: either block j-1 moves (by induction), freeing the cell, or it's blocked by block j-2, etc. The recursion goes down to block k. Block k: r_k = max(T_k, F_k) = max(1, F_k). If F_k > 1 = T_k, then block k is in free fall and moves (cell below is the floor... wait, if block k is in free fall at row r_k > 1, then the cell below is empty (nothing below it since all lower ranks were removed) → it moves ✓). If r_k = 1 = T_k, then block k is at the bottom row → doesn't move. But then the chain is blocked. Let's see if that's consistent: r_k = 1 = T_k and r_j = F_j > T_j with the chain r_{i} = r_{i+1} - 1 for all intermediate... Let's compute: if block k is at row 1 and doesn't move, then block k+1 is blocked iff it's at row 2 with... hmm, block k+1 moves iff the cell below it (row r_{k+1}-1) is empty. The cell below is occupied iff block k is at row r_{k+1} - 1. Since block k is at row 1, block k+1 is blocked iff r_{k+1} = 2 = T_{k+1}. So if r_{k+1} > 2, block k+1 moves.
 
 So the chain is blocked from the bottom only if r_i = T_i for all i from k up to some point. Let's define: the chain is blocked at block j iff r_i = T_i for all i in [k, j] (contiguous stack from row 1). If r_j = F_j > T_j for some j, then block j is not resting, so the chain isn't fully packed, so some block below moves.

Let me redo this properly: Claim: in Case B (no removal at time t), a block j moves down iff r_j > T_j OR (r_j = T_j and it's not part of a fully-packed chain from the bottom)... 

Hmm, actually, let's simplify: the block j moves iff the cell below becomes empty after the cascade. Let's define M_j = 1 if block j moves. The cascade: process from the bottom. Block k moves iff r_k > 1 (it's the lowest, nothing below it). Block j (j > k) moves iff block j-1 moves OR r_j > r_{j-1} + 1 (cell below already empty).

So: M_k = [r_k > 1] = [F_k > 1] (since r_k = max(1, F_k)).
M_j = M_{j-1} OR (r_j > r_{j-1} + 1).

We want to show the new row = max(T_j, F_j - 1) = r_j - [M_j].

Let's compute r_j - r_{j-1}: r_j = max(T_j, F_j), r_{j-1} = max(T_{j-1}, F_{j-1}) with T_j = T_{j-1}+1, F_j >= F_{j-1}+1.
 r_j >= max(T_{j-1}+1, F_{j-1}+1) = r_{j-1} + 1 ✓ always.
 r_j = r_{j-1}+1 happens iff both maxes are "tight"... 

We want: r_j - [M_j] = max(T_j, F_j - 1).
Note max(T_j, F_j - 1) = r_j or r_j - 1: if F_j > T_j then max(T_j, F_j-1) is F_j - 1 = r_j - 1 (if F_j - 1 >= T_j, i.e., F_j > T_j ✓ so yes r_j = F_j and new = F_j - 1 = r_j - 1) → we need M_j = 1. If F_j <= T_j then r_j = T_j and max(T_j, F_j-1) = T_j (since F_j - 1 <= T_j - 1 < T_j) → need M_j = 0.

So we need: M_j = 1 iff F_j > T_j.

Case F_j > T_j (r_j = F_j > T_j): show M_j = 1.
Case F_j <= T_j (r_j = T_j): show M_j = 0.

For the second: suppose F_j <= T_j = r_j. Show M_j = 0. By induction downwards: M_j = M_{j-1} OR (r_j > r_{j-1}+1). If r_j > r_{j-1}+1: then r_{j-1} < r_j - 1 = T_j - 1 = T_{j-1} <= max(T_{j-1}, F_{j-1}) = r_{j-1}. Contradiction. So r_j = r_{j-1}+1, and we need M_{j-1} = 0. Also F_{j-1} <= F_j - 1 <= T_j - 1 = T_{j-1} ✓. So the same condition holds for j-1 → recurse down to k. At block k: M_k = [F_k > 1]; we need F_k <= T_k = 1 → F_k <= 1 → M_k = 0 ✓. Indeed the recursion carries F_{j-1} <= T_{j-1} down, and at the bottom F_k <= T_k = 1 → M_k = 0 ✓. 

For the first: F_j > T_j (r_j = F_j): show M_j = 1. Consider the smallest index i <= j such that F_i > T_i. (Exists since i=j works.) Hmm, we want to show M_j = 1. Let's take the largest index i <= j with F_i > T_i... Hmm, alternatively: M_j = M_{j-1} OR (r_j > r_{j-1}+1). If r_j > r_{j-1}+1, done. Else r_j = r_{j-1}+1 = F_j - 1 = r_{j-1}, so F_{j-1} <= F_j - 1 = r_{j-1} = max(T_{j-1}, F_{j-1}). Hmm, this gives F_{j-1} = r_{j-1} (if F_{j-1} > T_{j-1}) or T_{j-1} >= ... Let's see: r_{j-1} = max(T_{j-1}, F_{j-1}) and F_{j-1} <= r_{j-1}. If T_{j-1} = r_{j-1}: then F_{j-1} <= T_{j-1}, hmm, that's the "resting" case, and then M_{j-1} = 0 by the second claim, and r_j = r_{j-1}+1 so M_j = 0 too. But we assumed F_j > T_j! Contradiction? Let's check: F_j > T_j = T_{j-1} + 1 → F_j >= T_{j-1} + 2 → F_{j-1} <= F_j - 1, hmm that doesn't contradict F_{j-1} <= T_{j-1}. Hmm. But then r_{j-1} = T_{j-1} and r_j = F_j >= T_{j-1}+2 = r_{j-1} + 2 > r_{j-1}+1. So the case "r_j = r_{j-1}+1" requires F_j = r_j = r_{j-1}+1 = T_{j-1}+1 = T_j, contradicting F_j > T_j ✓. So if F_j > T_j, then r_j = F_j > T_{j-1}+1 >= r_{j-1}... hmm, r_{j-1} = max(T_{j-1}, F_{j-1}) <= max(T_{j-1}, F_j - 1) = max(T_{j-1}, F_j - 1). If F_j - 1 > T_{j-1}, then r_{j-1} <= F_j - 1 = r_j - 1, so r_j >= r_{j-1}+1, with equality possible. Hmm. So we need more care: if r_{j-1} = r_j - 1 = F_j - 1, then max(T_{j-1}, F_{j-1}) = F_j - 1, and F_{j-1} <= F_j - 1 ✓ possible with F_{j-1} = F_j - 1 or T_{j-1} = F_j - 1.
  - If T_{j-1} = F_j - 1: then r_{j-1} = T_{j-1}, F_{j-1} <= T_{j-1} = F_j - 1. Then by the second claim M_{j-1} = 0, and r_j = r_{j-1}+1 → M_j = 0. But we assumed F_j > T_j = T_{j-1}+1 = F_j, contradiction ✓. So this subcase is impossible.
  - So F_{j-1} = F_j - 1 (and r_{j-1} = F_{j-1} >= T_{j-1}). Then F_{j-1} > T_{j-1}? We have r_{j-1} = max(T_{j-1}, F_{j-1}) = F_{j-1} so F_{j-1} >= T_{j-1}. If F_{j-1} = T_{j-1}, then by the second claim M_{j-1} = 0 → M_j = 0. But then F_j = F_{j-1} + 1 = T_{j-1} + 1 = T_j, contradicting F_j > T_j ✓. So F_{j-1} > T_{j-1}, and we recurse: M_{j-1} = 1 by induction → M_j = 1 ✓.

Great, so the claim M_j = [F_j > T_j] holds, and the formula r_j^{new} = max(T_j, F_j - 1) holds in Case B with the same k. And in phase t+1 (no removal at t), k(t+1) = K(t) = k ✓, and new row should be max(j - k + 1, y_j - t) = max(T_j, F_j - 1) ✓.

So the formula is proven: at phase t, with k = K(t-1) removals done, surviving block j in column x is at row max(j - k + 1, y_{x,j} - (t-1)).

And the removal at time t occurs iff every column x has a block of rank k at row 1, i.e., for all x with n_x > k: y_{x,k} - (t-1) <= 1 → t >= y_{x,k}. And we need all columns to have a rank-k block: k < min_x n_x. Hmm, also if some column has no blocks at all (n_x = 0), then that column never has a block at row 1, so no removal ever.

Therefore: T_k = max_x y_{x,k} for k = 0, 1, ..., R-1 where R = min_x n_x (and if any n_x = 0, R = 0).

Wait, but I should double-check that T_k is indeed the (k)-th removal, i.e., that no removal happens between T_{k-1} and T_k. Since T_{k-1} = max_x y_{x,k-1} and the condition for the next removal is t >= max_x y_{x,k} = T_k. But careful: at phase t with T_{k-1} <= t < T_k, the number of removals K(t-1) = k (removals at times <= t-1, and T_{k-1} <= t-1 hmm, if t = T_{k-1} then K(t-1) = k-1). Anyway, at phases t > T_{k-1}, k = K(t-1) = k as long as t-1 >= T_{k-1}. The bottom row is full iff t >= max_x y_{x,k} = T_k. So the next removal after T_{k-1} is at T_k ✓ (as long as T_k > T_{k-1}, which holds since y_{x,k} > y_{x,k-1} for all x → max is strictly greater).

Hmm, one more check: after R removals, the columns with n_x = R become empty, and then the bottom row is never full again ✓ (K(t-1) = R and some column has no rank-R block). Actually more precisely, for k >= R, some column has n_x <= k, so no block of rank k exists there; if n_x < k, the column is empty → the row is never full; if n_x = k, the column's blocks are all removed → empty → never full. So no more removals ✓.

Hmm wait, one thing: is it possible that a column has n_x = k but the column is not "empty"? No: after k removals, ranks 0..k-1 removed, so if n_x = k, all its blocks are removed → empty ✓.

So now the algorithm:
1. For each column, sort the y-values.
2. R = min over columns with n_x >= 1 of n_x; if any column has n_x = 0, R = 0. Hmm, careful: W columns, some may have 0 blocks. If any column has 0 blocks → R = 0 (no removals ever).
3. Compute T_k = max_x y_{x,k} for k = 0..R-1.
4. For a query (T, A): let k = number of removals at times <= T = number of T_k <= T (k from 0 to R-1). Since T_k is increasing in k, we can binary search. Block A has rank r_A. Block A is removed at removal number r_A, i.e., at time T_{r_A} (if r_A <= R-1). It exists at time T+0.5 iff T_{r_A} > T or r_A >= R (never removed).

So the answer: Yes iff (r_A >= R) or (T_{r_A} > T).

Wow, that's simple! Let me double check with sample 1:
Blocks: 1:(1,1) col1 rank0; 2:(1,2) col1 rank1; 3:(2,2) col2 rank0; 4:(3,2) col3 rank0; 5:(2,3) col2 rank1.
Columns: col1: [1,2] (n=2), col2: [2,3] (n=2), col3: [2] (n=1). R = min(2,2,1) = 1. T_0 = max(1, 2, 2) = 2.
Queries:
1. T=1, A=1: rank 0, R=1 > 0 → T_0 = 2 > 1 → Yes ✓.
2. T=1, A=2: rank 1 >= R=1 → never removed → Yes ✓.
3. T=2, A=3: rank 0, T_0 = 2, not > 2 → No ✓.
4. T=2, A=5: rank 1 >= R → Yes ✓.
5. T=3, A=4: rank 0, T_0=2 <= 3 → No ✓.
6. T=3, A=5: rank 1 → Yes ✓.
All match!

Sample 2: 3 blocks, W=2: 1:(1,1), 2:(2,1), 3:(1,2).
Columns: col1: [1,2] (n=2), col2: [1] (n=1). R = 1. T_0 = max(1, 1) = 1.
Queries:
1. T=1, A=1: rank 0 → T_0 = 1 <= 1 → No ✓.
2. T=1, A=2: rank 0 (col2's only block) → T_0=1 <= 1 → No ✓.
3. T=1, A=3: col1 rank 1 >= R=1 → Yes ✓.
4. T=2, A=3: rank 1 → Yes ✓.
All match! 

So the solution is straightforward. But hold on — is the claim about ranks right? Let's double check the case where a column has multiple blocks and the ranks... Let me test a trickier scenario manually.

Test: W=2. col1: y=[1,2] (blocks A, B). col2: y=[3,4] (blocks C, D). R = min(2,2) = 2. T_0 = max(1,3) = 3, T_1 = max(2,4) = 4.
Simulate: 
t=1: check row 1: A at (1,1). Not full (col2 row 1 empty). Move: A stays (bottom row); B (y=2): below occupied → stays; C (y=3): below (2,2) empty → moves to row 2; D (y=4): below (2,3) now empty → moves to row 3.
State: A(1,1), B(1,2), C(2,2), D(2,3).
t=2: check row1: only A. Not full. Move: C→(2,1); D→(2,2); B stays; A stays.
State: A(1,1), B(1,2), C(2,1), D(2,2).
t=3: check row 1: A(1,1), C(2,1) → full → remove A, C. Move: B→(1,1), D→(2,1).
T_0 = 3 ✓. 
t=4: check row 1: B(1,1), D(2,1) → full → remove B, D ✓ T_1 = 4 ✓.

Great.

Another test: does a block ever get removed at the wrong time? Let's test the case where a column has a tall stack.

Test: W=1, blocks at y=1,2,3. R=1. T_0 = max(1) = 1. So only 1 removal! Let's simulate: t=1: check row 1: block at (1,1) → full (W=1) → remove. Move: next block (y=2) → row 1; (y=3) → row 2. t=2: check row 1: block at row 1 → full → remove! 

Uh oh. According to my formula, R = min_x n_x = 1 (only one column with 3 blocks → min = 3?). Wait, W=1, n_1 = 3, so R = min over columns = 3, not 1! I made an error: R = min_x n_x where the min is over all W columns. With W=1 and n_1=3, R = 3. OK so R = 3 here. T_0 = y_{1,0} = 1, T_1 = y_{1,1} = 2, T_2 = y_{1,2} = 3 ✓ matches the simulation (removals at times 1, 2, 3 ✓).

Good, I confused myself. R = min over all W columns of n_x.

Let me re-verify: with W=1 and blocks at y=1,2,3: T_0 = 1, T_1 = 2, T_2 = 3. Simulation: t=1 remove block at y=1; move: y=2 block → row 1, y=3 block → row 2. t=2: remove; move. t=3: remove ✓.

Now let's also double check the formula in a case with a "gap" scenario where a block falls a long way. W=2: col1: [1], col2: [1, 100]. R = min(1,2) = 1. T_0 = max(1, 1) = 1. So one removal at t=1, removing (1,1) and (2,1). Then no more removals (col1 empty). ✓ makes sense.

Another: W=2: col1: [1, 100], col2: [1, 2]. R = min(2,2) = 2. T_0 = max(1,1) = 1, T_1 = max(100, 2) = 100.
Simulate: t=1: check row1: (1,1) and (2,1) → full → remove. Move: col1's block at y=100 → row 99; col2's block at y=2 → row 1.
t=2..: col2 has one block at row 1 (from t=2 onwards). col1's block falls: at phase t, row = 100 - (t-1) = 101 - t. It reaches row 1 at t = 100 ✓. At phase 100: check row 1: col1's block at row 1 ✓, col2's block at row 1 ✓ → full → remove ✓ T_1 = 100 ✓.

The formula seems solid.

Edge cases:
- Some column empty (n_x = 0): R = 0 → no removals. Then all blocks exist forever. Answer Yes always. ✓ (per the formula, r_A >= R = 0 always → Yes).

Hmm wait, is that right? If a column is empty, the bottom row can never be full, so no blocks are ever removed, so all blocks exist at all times ✓.

- Blocks with the same y in different columns: fine.

Implementation:
- Read N, W.
- Group blocks by column: for each column, collect the y values sorted.
- R = min over columns of len(col) — but columns with no blocks give 0 → R = 0.
- For k in 0..R-1: T_k = max over columns with len > k of y_{x,k}. Compute efficiently: iterate k from 0 upward; for each k, we need max over columns of col[k]. We can do this by iterating k and looping over columns with len > k. Total work = sum over k of (number of columns with n_x > k) = sum_x min(n_x, R) <= N ✓.
- For each block i: rank r_i = index in its column's sorted list.
- For a query (T, A): if r_A >= R → Yes. Else → Yes iff T_{r_A} > T.

Wait, careful with the condition: block A is removed at removal number r_A, which happens at time T_{r_A} — but only if r_A <= R-1. If r_A >= R, the block is never removed.

Hmm, but actually if r_A <= R-1, then T_{r_A} exists ✓.

Let's double check the "exists at time T+0.5" condition: block A is removed during the removal at time T_{r_A} (which happens at the check phase of time T_{r_A}, before the move). At time T+0.5 (after the move at time T), block A is gone iff T >= T_{r_A}. So exists iff T < T_{r_A} ✓.

Implementation details:
- N, Q up to 2e5. Use sys.stdin for fast reading.
- Sorting: group by column. Use a list of lists, or sort all blocks by (x, y). Efficient: create arrays.

Let me write the code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx+=1
    W = int(data[idx]); idx+=1
    X = [0]*n
    Y = [0]*n
    cols = [[] for _ in range(W+1)]
    for i in range(n):
        x = int(data[idx]); idx+=1
        y = int(data[idx]); idx+=1
        X[i] = x
        Y[i] = y
        cols[x].append(y)
    # sort each column
    for x in range(1, W+1):
        cols[x].sort()
    # ranks
    rank = [0]*n
    for x in range(1, W+1):
        for r, y in enumerate(cols[x]):
            # need to know which block index has this y in this column
            pass
```

Better: sort indices by (x, y). Let's do: order = sorted(range(n), key=lambda i: (X[i], Y[i])). Then assign ranks: for consecutive groups with the same X, ranks are 0,1,2,....

Then column sizes: counts[x] = number of blocks in column x. R = min over x in 1..W of counts[x].

Then T_k for k in 0..R-1: T_k = max over columns x with counts[x] > k of (the (k)-th smallest y in column x).

Efficient computation: for each column x, the sorted list ys_x. For k from 0 to R-1: max over x with len(ys_x) > k of ys_x[k]. Since R = min len, all columns have len >= R, so for all k < R, all columns have len > k ✓. So T_k = max over all x of ys_x[k].

We can compute this with a loop: for k in range(R): T_k = max(ys_x[k] for x in 1..W). That's R*W <= N operations ✓ but in Python with generators might be slowish if R*W ~ 2e5 — that's fine.

Better approach: create a list of columns' sorted y-lists, then use `max(col[k] for col in cols if col)`. Since all cols have length >= R, we can do T = [max(c[k] for c in col_lists) for k in range(R)] — total operations R*W <= sum n_x = N ✓.

Hmm, but R*W <= N only if all columns are non-empty. R = min n_x, sum n_x = N, so R*W <= sum n_x = N ✓ always (since R <= n_x for each x, R*W <= sum_x n_x = N) ✓.

Alternatively, use a different approach: for each block, its rank r and its y. T_k = max y among blocks with rank exactly k. We can compute: create array rank_y[r] = max y over blocks with rank r. That's simpler! Just iterate over blocks: for block i with rank r_i and y_i: rankmax[r_i] = max(rankmax[r_i], y_i). Then T_k = rankmax[k] for k = 0..R-1 ✓. This is O(N) ✓.

So:
- Compute ranks.
- rankmax = [0]*maxrank, fill with max y per rank.
- R = min count.
- T_k = rankmax[k] for k < R (these are increasing).
- Query: if r_A >= R: Yes. Else: T_{r_A} > T → Yes else No.

Wait, we must double check: T_k = rankmax[k] where rankmax[k] = max over all blocks with rank k of their y. And I claimed T_k = max_x y_{x,k} ✓ same thing ✓.

And we need T_k for k <= R-1 only.

Let me also double check monotonicity: T_0 < T_1 < ... < T_{R-1}: yes since y_{x,k} > y_{x,k-1}.

But wait — we don't even need monotonicity for the query since we directly use r_A. We just need T_{r_A} > T. So no binary search needed! Great, super simple.

Hmm, but hold on. Let me re-verify the whole reasoning once more, particularly the claim "block with rank r is removed at removal number r". The k-th removal removes all blocks at row 1, which are the rank-k blocks in each column ✓ (given the row formula: rank-k block at row max(1, y-(t-1)) = 1 for t >= y_{x,k}).

Hmm, but here's a subtle thing: could a block be removed twice, or could a block at row 1 with rank > k exist? By the row formula, blocks with rank j > k have row >= max(j-k+1, ...) >= j-k+1 >= 2 ✓. So only rank-k blocks can be at row 1 ✓.

Now let me also double check the "if the entire bottom row is filled" condition when W columns include empty ones — handled ✓.

Hmm, one more consideration: the problem says at times t=1,2,...,10^100 the blocks are moved. So the process runs essentially forever. ✓.

Also, the queries ask about time T+0.5 for T up to 1e9.

Let me now also verify my claim with a random brute-force simulation mentally... Actually, let me write a brute force in my head for a small case to double check. Let's take W=2, col1: [2], col2: [1,2]. So blocks: A(1,2), B(2,1), C(2,2).
Ranks: A: col1 rank 0; B: col2 rank 0; C: col2 rank 1.
counts: col1: 1, col2: 2 → R = 1. T_0 = max over ranks... rankmax[0] = max(y of rank-0 blocks) = max(2, 1) = 2. So T_0 = 2.
Query: block A (rank 0): removed at T_0 = 2. So at T=1, exists; at T=2, gone. Block C (rank 1 >= R=1): never removed. Block B (rank 0): removed at 2.

Simulate: 
t=1: check row 1: (2,1) has B. col1 row1 empty → not full. Move: A(1,2): below (1,1) empty → moves to (1,1). B: bottom row → stays. C(2,2): below (2,1) occupied → stays.
State: A(1,1), B(2,1), C(2,2).
t=2: check row 1: A(1,1), B(2,1) → full → remove A, B ✓. Move: C → (2,1).
So A and B removed at time 2 ✓ = T_0 ✓. C remains forever ✓ (col1 is empty now, so bottom row never full again ✓).

The model works.

Let me consider one more potential subtlety: what if two blocks are at the same position? Not allowed ✓.

Another subtlety: the row formula assumed all blocks in a column are distinct in y ✓.

Let me now think again about whether the answer condition is right in an edge case: what if R = 0 (some column empty)? Then all blocks have rank >= 0 = R → Yes always ✓.

Now let me write the final code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1
    xs = [0]*n
    ys = [0]*n
    cnt = [0]*(W+2)
    for i in range(n):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        xs[i] = x
        ys[i] = y
        cnt[x] += 1
    # sort blocks by (x, y) and assign ranks
    order = sorted(range(n), key=lambda i: (xs[i], ys[i]))
    rank = [0]*n
    # group by column
    prev_x = -1
    r = 0
    for idx in order:
        x = xs[idx]
        if x != prev_x:
            r = 0
            prev_x = x
        rank[idx] = r
        r += 1
    R = min(cnt[1:W+1])  # careful with W
    ...
```

Hmm, cnt is a list of size W+2; cnt[1..W]. R = min(cnt[1:W+1]) ✓.

Then rankmax: for k in range(R): rankmax[k] = max y among blocks with rank k. Since ranks go from 0 to max n_x - 1, and R <= that, we can create an array of size (max count) or just size R.

```python
    rankmax = [0]*R
    for i in range(n):
        rk = rank[i]
        if rk < R and ys[i] > rankmax[rk]:
            rankmax[rk] = ys[i]
```

Then queries:
```python
    q = int(data[pos]); pos += 1
    out = []
    for _ in range(q):
        T = int(data[pos]); pos += 1
        A = int(data[pos])-1; pos += 1
        rk = rank[A]
        if rk >= R or T < rankmax[rk]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")
```

That's O(N + Q) plus the sort O(N log N) ✓.

Wait, one concern: is `sorted(range(n), key=lambda i: (xs[i], ys[i]))` fast enough for n=2e5? Yes.

Alternatively, avoid the sort: use a dict from (x,y) to rank... Actually we need ranks. Alternative approach: for each block i, rank_i = number of blocks j with x_j = x_i and y_j < y_i. We could compute via sorting. Let's just sort.

Actually, a faster way: create a list of (x*2e9 + y) encoded keys, sort... but let's keep it simple.

Hmm, but there's a subtlety in rank assignment with the grouping loop: `prev_x` starts at -1 and columns are processed in increasing x order ✓ (since sorted by x).

Let me double check R computation when W columns but cnt[x] for x in 1..W. All W columns must be considered ✓.

Let me now reconsider the problem statement once more to make sure about the timing semantics ("at time T+0.5"). We verified with the samples ✓.

One more consideration about the process: "For each remaining block, in order from bottom to top, perform the following: If the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing. Otherwise, move the block one cell downward." ✓ This is what I simulated.

Hmm, but there's an important subtlety I want to check: the "bottom row" here refers to row 1 always (the grid has 10^9 rows; the bottom row is row 1). ✓

Also: "If the entire bottom row is filled with blocks" — this means all W cells in row 1 are filled ✓.

Let me reconsider the proof once more for a potential issue: the claim that all surviving blocks in a column satisfy row = max(j - k + 1, y_j - (t-1)). I proved the inductive step for Case A and Case B. But there's one thing in Case A: I need the bottom row to be full for the removal, which requires all columns to have a rank-k block at row 1 ✓, and the formula gives rank-k block's row = max(1, y_{x,k} - (t-1)) ✓.

But also in Case A, I assumed that after the removal, ALL surviving blocks move down by 1. I showed this via the cascade: block k+1 always moves (nothing below it after removal of block k... wait, is that right? Block k+1's row is r_{k+1} = max(k+2, F_{k+1}) >= 2 > 1, so it's not in the bottom row, and there's nothing below it (block k removed) → the cell below is empty → it moves ✓). Then cascading ✓. But hold on: what if the column doesn't have a rank-k block? Then Case A doesn't apply for that column (the bottom row isn't full) ✓.

Also: in Case A, is it possible that some column has NO block at row 1 but its rank-k block... no. Case A requires all columns to have rank-k blocks at row 1.

Alright. Also I should double check Case A when a column's rank-k block is at row 1 — after removal, does any other block in that column exist below? No ✓.

I'm fairly confident. But let me do one more test with a "weird" configuration to be safe, maybe with a brute-force mental simulation.

Test: W=2. col1: [1,3,5], col2: [2,4]. counts: 3, 2 → R = 2. T_0 = max(1, 2) = 2. T_1 = max(3, 4) = 4.
Blocks: A(1,1,r0), B(1,3,r1), C(1,5,r2), D(2,2,r0), E(2,4,r1).
Predicted: A and D removed at t=2; B and E removed at t=4; C never removed (rank 2 >= R=2).

Simulate:
t=1: check row 1: A at (1,1) only → not full. Move: A stays (row 1). B(1,3): below (1,2) empty → moves to (1,2). C(1,5): below (1,4) empty → moves to (1,4). D(2,2): below (2,1) empty → moves to (2,1). E(2,4): below (2,3) empty → moves to (2,3).
State: A(1,1), B(1,2), C(1,4), D(2,1), E(2,3).
t=2: check row1: A(1,1), D(2,1) → full → remove A, D ✓. Move: B(1,2)→(1,1); C(1,4)→(1,3); E(2,3)→(2,2).
State: B(1,1), C(1,3), E(2,2).
t=3: check row 1: B(1,1); col2 row1 empty → not full. Move: C(1,3)→(1,2); E(2,2)→(2,1).
State: B(1,1), C(1,2), E(2,1).
t=4: check row 1: B(1,1), E(2,1) → full → remove B, E ✓ (T_1 = 4 ✓). Move: C(1,2)→(1,1).
Then no more removals (col2 empty) ✓. C survives ✓.

The formula predicted T_1 = 4 ✓ and B, E removed at t=4 ✓.

Now let me consider a case where the falling of a block above affects the timing... e.g., W=2, col1: [1, 2], col2: [1, 3]. R=2. T_0 = max(1,1)=1, T_1 = max(2,3)=3.
Blocks: A(1,1,r0), B(1,2,r1), C(2,1,r0), D(2,3,r1).
t=1: check row1: A(1,1), C(2,1) → full → remove A, C. Move: B(1,2)→(1,1); D(2,3)→(2,2).
t=2: check row1: B(1,1); col2 row1 empty → not full. Move: D(2,2)→(2,1).
t=3: check row1: B(1,1), D(2,1) → full → remove ✓ T_1=3 ✓.

Great.

Now let me consider a case that would break if the formula were wrong: a block that is blocked for a long time and then falls. E.g., W=2: col1: [1, 50], col2: [2, 3]. R = 2. T_0 = max(1, 2) = 2. T_1 = max(50, 3) = 50.
Blocks: A(1,1), B(1,50), C(2,2), D(2,3).
t=1: check row1: A only → not full. Move: A stays; B(1,50)→(1,49); C(2,2)→(2,1); D(2,3)→(2,2).
t=2: check row1: A(1,1), C(2,1) → full → remove. Move: B→(1,48); D(2,2)→(2,1).
t=3: check row1: col1 row1 empty → not full. Move: D stays (bottom row); B→(1,47).
... B falls: at phase t, row = max(1, 50 - (t-1)) = 51 - t. Reaches row 1 at t = 50 ✓ = T_1 ✓.

✓.

Now, what about a case where the block above is blocked and the block below is removed only later, and the block above must fall a long way? Covered by the general proof.

Let me also consider: what if a column has blocks but R is determined by another column with fewer blocks — fine.

I'm confident. Let me write the final code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1
    xs = [0]*n
    ys = [0]*n
    cnt = [0]*(W+1)
    for i in range(n):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        xs[i] = x
        ys[i] = y
        cnt[x] += 1
    # compute ranks
    order = sorted(range(n), key=lambda i: (xs[i], ys[i]))
    rank = [0]*n
    cur_x = -1
    r = 0
    for i in order:
        x = xs[i]
        if x != cur_x:
            cur_x = x
            r = 0
        rank[i] = r
        r += 1
    R = min(cnt[1:W+1])
    rankmax = [0]*R
    for i in range(n):
        rk = rank[i]
        if rk < R and ys[i] > rankmax[rk]:
            rankmax[rk] = ys[i]
    q = int(data[pos]); pos += 1
    out = []
    for _ in range(q):
        T = int(data[pos]); pos += 1
        A = int(data[pos]) - 1; pos += 1
        rk = rank[A]
        if rk >= R or T < rankmax[rk]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out))

main()
```

Edge: R could be 0 → rankmax = [] and all queries answer Yes ✓ (rk >= 0 = R always) ✓.

Output: print with newline at the end. Let's add "\n".

Let me also double check reading: input format N W then N lines, then Q, then Q lines ✓.

Performance: sorting 2e5 elements with a lambda key — acceptable. Could be faster with encoding: key = xs[i]*(10**9+1) + ys[i], sort a list of tuples... Let's do something a bit faster:

Combine into a single list of ints: key = x * 2_000_000_000 + y, then sort. Actually we need to recover i as well. Alternatively, sort pairs and then map. Let's do:

```python
pairs = sorted(zip(xs, ys))
# then assign ranks by iterating and tracking column changes
```
Then rank lookup by block: we need rank per original block index. We could build a dict from (x,y) → rank, or an array indexed by... Since (X_i,Y_i) are distinct, we can use a dict, but dict lookups for 2e5 queries are fine. Alternatively, sort indices with a key.

Actually simplest: keep a list of (x, y, i) triples? Let's do: 

```python
idx_sorted = sorted(range(n), key=xs.__getitem__)  # not enough, need y too
```

Let's just do: 
```python
order = sorted(range(n), key=lambda i: xs[i]*1000000001 + ys[i])
```
Hmm, ys up to 1e9, so multiplier 10^9+1 works: x*(10**9+1)+y. Max = 2e5 * 1e9 = 2e14, fine for Python ints. This key computation is fast-ish.

Alternatively, use a different rank computation: rank_i = number of blocks in the same column with smaller y. We could compute using a dict per column... The sort approach is fine.

Let me write it with the sorted key function using a list comprehension for speed:

```python
keys = [xs[i]*1000000001 + ys[i] for i in range(n)]
order = sorted(range(n), key=keys.__getitem__)
```

That's fine.

Actually, even simpler: I can avoid ranks entirely by a different formulation? We need, for each block, its rank. Sorting is the way.

Alternatively: build a dict mapping (x,y) → count of blocks below in the same column. Hmm, no.

Let me finalize.

One more check on the output format: "Print Q lines." ✓

Final code:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1
    xs = [0]*n
    ys = [0]*n
    cnt = [0]*(W+2)
    for i in range(n):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        xs[i] = x
        ys[i] = y
        cnt[x] += 1

    keys = [xs[i]*1000000001 + ys[i] for i in range(n)]
    order = sorted(range(n), key=keys.__getitem__)
    rank = [0]*n
    cur_x = -1
    r = 0
    for i in order:
        x = xs[i]
        if x != cur_x:
            cur_x = x
            r = 0
        rank[i] = r
        r += 1

    R = min(cnt[1:W+1])
    rankmax = [0]*R
    for i in range(n):
        rk = rank[i]
        if rk < R and ys[i] > rankmax[rk]:
            rankmax[rk] = ys[i]

    q = int(data[pos]); pos += 1
    out = []
    for _ in range(q):
        T = int(data[pos]); pos += 1
        A = int(data[pos]) - 1; pos += 1
        rk = rank[A]
        if rk >= R or T < rankmax[rk]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```

Wait, there's a potential issue with `cur_x = -1` and the first column being 1 — fine ✓.

Also potential issue: cnt has size W+2, indices 0..W+1, and we access cnt[x] for x in 1..W ✓.

I think this is correct. Let me reconsider one more time whether there might be an issue with the removal semantics when the bottom row is full but... hmm, what if the bottom row is full and gets removed, and then in the same time step the blocks move. Yes, handled.

Another potential subtlety: what if two removals happen "at the same time"? Not possible since times are discrete ✓.

Hmm, let me reconsider one more time the case where R removals happen and then some columns still have blocks. After R removals, all columns with n_x > R have blocks remaining, but at least one column is empty → bottom row never full → no more removals ✓. Blocks in that column: those with rank >= R survive forever ✓. Blocks in other columns with rank >= R: also survive forever ✓ (never removed since no more removals).

So the answer: block A survives iff rank_A >= R or T < T_{rank_A} ✓.

Let me just triple-check the condition "block A is removed at time T_{rank_A}" against the row formula: the rank-k block is removed at the first removal time t where all columns have a rank-k block at row 1. With k = rank_A <= R-1, all columns have at least R > k blocks, so all have a rank-k block ✓, and the removal is at T_k = max_x y_{x,k} ✓.

Done. Let me finalize.

Actually, let me reconsider whether the problem could have blocks that "never settle" etc. — no.

One more consideration: T_j can be up to 1e9 and Y up to 1e9 — no overflow issues in Python.

Final answer.
</thinking>

## Analysis

**Key insight:** Columns are independent for falling (blocks only move straight down). In a column, if we index blocks by *rank* `j` (number of blocks below them in the same column), then after `k` bottom-row removals:

- ranks `0..k-1` are gone,
- a rank-`j` block sits at row `max(j-k+1, y_j-(t-1))` at "phase t" (the check step at time `t`, after `t-1` moves).

This can be proven by induction (in free fall it descends exactly 1 per step; otherwise it rests on the target row; the bottom-to-top processing makes the whole chain cascade, so after a removal *every* surviving block drops by 1).

Hence a block sits in the bottom row (row 1) exactly when `t >= y_j`. The bottom row is full at time `t` (with `k` removals already done) iff **every** column has its rank-`k` block at row 1, i.e. `t >= max_x y_{x,k}`.

So the **k-th removal** happens at

```
T_k = max over all blocks with rank k of their y      (k = 0..R-1)
```

where `R = min_x (number of blocks in column x)` (if some column is empty, `R = 0` and nothing is ever removed — the bottom row can never be filled).

Therefore:
- Block `A` with rank `r`: if `r >= R` it is **never removed**.
- Otherwise it disappears exactly at time `T_r`.

Query `(T, A)` → answer **Yes** iff `rank_A >= R` or `T < T_{rank_A}`.

Computing ranks: sort blocks by `(x, y)`. Computing `T_k`: take max `y` per rank. Total `O(N log N + Q)`.

Verified on both samples (e.g. sample 1: columns sizes 2,2,1 → `R=1`, `T_0=2`, matching all 6 answers).

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1
    xs = [0]*n
    ys = [0]*n
    cnt = [0]*(W+2)
    for i in range(n):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        xs[i] = x
        ys[i] = y
        cnt[x] += 1

    # sort by (x, y) to assign ranks inside each column
    keys = [xs[i]*1000000001 + ys[i] for i in range(n)]
    order = sorted(range(n), key=keys.__getitem__)
    rank = [0]*n
    cur_x = -1
    r = 0
    for i in order:
        x = xs[i]
        if x != cur_x:
            cur_x = x
            r = 0
        rank[i] = r
        r += 1

    # R = minimum number of blocks per column (0 if some column is empty)
    R = min(cnt[1:W+1])

    # T_k = max y among blocks of rank k
    rankmax = [0]*R
    for i in range(n):
        rk = rank[i]
        if rk < R and ys[i] > rankmax[rk]:
            rankmax[rk] = ys[i]

    q = int(data[pos]); pos += 1
    out = []
    for _ in range(q):
        T = int(data[pos]); pos += 1
        A = int(data[pos]) - 1; pos += 1
        rk = rank[A]
        if rk >= R or T < rankmax[rk]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```