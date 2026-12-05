<thinking>
We need to simulate the Tetris-like falling process.

Standard approach: For each column, sort blocks by Y. Think of blocks falling. Key insight: a block disappears when the row it lands in... Actually let's think.

Classic problem: AtCoder ABC ... "Tetris" ... Let me think.

Blocks fall down. A block at (X, Y) falls until it hits the bottom or another block. But blocks stack per column and the removal happens when a full row exists.

Key observation: consider each column separately. Within column X, sort blocks by Y increasing: b_1 < b_2 < ... The blocks in the same column maintain their relative order (they never pass each other). Block b_1 (lowest) in column X falls to the bottom. Block i in column X ends up at position (number of empty slots below in its column stack)... Actually since blocks in a column never pass each other, at the end the column has some number of blocks stacked at the bottom.

But rows are cleared when full. Hmm, but blocks in the same column at different heights — the lower block falls first, and the upper block falls onto it.

Let's think: for a column, blocks sorted ascending Y: y_1 < y_2 < ... < y_k. After settling, they'd occupy positions 1..k if no clearing. But clearing happens when the whole row is filled.

Standard solution approach for this problem (AtCoder ABC 253 F? no). Let me recall: This is ABC 259 or "AtCoder Beginner Contest 258 ... " Hmm. Actually it's "AGC/ABC" problem "Block Fall". Let me just think from scratch.

Observation: A block is removed exactly when the row it's sitting on becomes full. Let's think about what happens over time.

Consider the process. Since each step blocks fall one row, the whole configuration is essentially determined by a "filling order". Think of it like: the bottom row fills up with blocks; the time at which column x contributes its j-th lowest block to the bottom-most unfilled row...

Actually let's think of it this way: the process fills rows from bottom up. Row 1 gets filled by the lowest blocks of each column, in some order (the order in which they arrive). When row 1 is complete, all blocks in row 1 are removed simultaneously and everything above falls one row.

Hmm, but actually not exactly — while row 1 is filling, blocks above are falling. The blocks above a column's lowest block fall onto... Let's think again.

Let's simulate mentally: Column x has blocks at heights. The lowest block in column x falls to row 1 at time... it takes y_x time steps roughly. But other blocks in that column fall above it.

Since blocks in a column can't pass each other and they all fall at the same rate, at time t the configuration of column x is: let the blocks be at sorted positions. Actually the fall dynamics: all blocks fall simultaneously until blocked. So within a column, the blocks form a contiguous stack? Not necessarily contiguous — a gap can exist if... no, if there's a gap below a block, the block above falls too, but it stops when hitting a block. So blocks in a column: consider the set of positions. Blocks fall one at a time per step (each moves down 1 if not supported). The lowest block in column x falls to the bottom or onto another block. Then the next lowest falls onto it (on top of the first), then etc. So the column's blocks accumulate contiguously from the bottom, until a row gets cleared.

Wait but blocks from other columns can land in the column? No — blocks only move vertically. So each column's blocks are independent, except for the clearing rule.

So: column x has k_x blocks. They stack from the bottom: after all fall (in relative order), block i (i-th lowest originally) sits at height = (number of blocks below it that are still present) + 1... but rows may be cleared in between.

Hmm, but here's the thing: rows get cleared when full. When row 1 is cleared, the blocks in row 1 are removed, and everything above shifts down by 1.

So the process is: The rows fill up one at a time from bottom. Each column provides its blocks in order of increasing original Y. Column x's i-th block (i-th lowest) sits at the i-th row from bottom of that column's stack — but with the row clearing, once a row is cleared, positions shift.

Let's think about it as: think of a global counter. Hmm.

Let me think about the timeline. Consider the "virtual" arrangement: for each column, we have an infinite list of blocks ordered by Y. The blocks fill rows in order: row 1 gets one block from each column at some times. The times at which column x's blocks land: block i in column x lands at row i (relative to the current unfilled region) at some time.

Actually, here's a cleaner model: The clearing happens when a row is full. Since all columns' blocks stack contiguously from the bottom, after enough time, row 1 has a block from every column? No wait — column x's stack is contiguous from the bottom, meaning column x has blocks at rows 1..k. So the block from column x at row 1 exists as long as row 1 hasn't been cleared.

Hmm, but blocks arrive at different times. Let me think: at time t, column x has its lowest m_x(t) blocks present (those that have arrived). Actually all blocks with original Y ≤ ... hmm, a block at (x, Y) takes Y steps to reach row 1 if nothing below. So block i in column x arrives at row 1 at time = max(y_i, arrival considering stacking).

Actually since blocks fall one row per time step and blocks in the same column can't pass, block i (i-th lowest) in column x cannot be below block j for j<i. The lowest block reaches row 1 at time y_1. The second block reaches row 2 at time max(y_2, ...). Hmm, actually the second block: it falls at rate 1 and stops when it's on top of block 1. Since it starts above block 1 and both fall at rate 1, it maintains its gap. If block 1 stops at time y_1 at row 1, block 2 continues falling and reaches row 2 at time y_2 (if y_2 > y_1) — but if there's a gap in between it falls freely. Since y_2 > y_1, block 2 stops at row 2 at time max(y_2, y_1 + 1)? Hmm, actually block 2 at height y_2 falls; it needs to reach height 2 which takes y_2 - 2 steps unless blocked. It's blocked only by block 1 which is below. So block 2 stops at time y_2 - 2 (reaching row 2) unless block 1 is still above... no. Let's think: block 2 can't be lower than block 1. Block 1 reaches row 1 at time y_1. Block 2 needs to reach row 2, so needs at least... it's fine, block 2 reaches row 2 at time y_2 - 2 if it isn't delayed by block 1 being at row 2 (i.e., block 1 hasn't moved out of the way). Since block 1 falls first (it's below), block 1 is always at or below. Hmm, block 1 stops at row 1 (bottom) at time y_1, or stops on top of another block.

OK but with clearing, things get complicated. Let's think of the overall structure differently.

Key insight (I recall this problem now): This is AtCoder ABC 262 E? no... Let me think it's "ABC 263 F"? Hmm. Let me just derive.

Claim: The rows fill in order 1, 2, 3, ..., and row r is completed at some time. Blocks are indexed by a global order. Let's define for each column x the sorted list of Y's. The blocks in column x occupy rows 1, 2, 3, ... in that order (bottom to top), i.e., block i is at row i (in the current "uncleared" frame) at the moment it lands, and it stays there until the row it's in is cleared.

Hmm wait, that's only true if no clearing happens in between. Let's think about when clearing happens. Row 1 is cleared when all W columns have a block at row 1. Column x has a block at row 1 from the time its first block lands (time y_{x,1}) until row 1 is cleared.

Hmm, but that's not right either: column x's first block lands at row 1 at time y_{x,1}... wait, it takes y_{x,1} steps to go from row y to row 1, so it lands at time y_{x,1} (position after t = y_{x,1} steps is row 1? Let's define: at time t+0.5, block at (x,Y) with no obstacles is at row Y - t. So it's at row 1 when t = Y-1, i.e., at time Y-1+0.5. Hmm, at time t = Y-1+0.5, position is Y - (Y-1) = 1. Yes. So block reaches row 1 at time Y-1+0.5 if unobstructed.

But the query at time T+0.5 asks about block A. Let's be careful: at time T + 0.5, block A at original (X, Y) unobstructed is at row Y - T (if Y - T ≥ 1). If Y - T ≤ 0 then it has already been removed or... hmm.

Now here's the thing about clearing: When row 1 is cleared, all blocks shift down by one. So effectively, the "ground level" rises? No, blocks shift down, so the block that was at row 2 is now at row 1.

Alternative view: think of the process as filling a "staircase". Let me define a global ordering: the i-th block to land overall. Hmm.

Let's think about it more concretely with a model: Let's define for each column x a sequence of blocks sorted by Y: y_{x,1} < y_{x,2} < ... The block j in column x is "level j" in that column. Claim: block j in column x sits at height j (from the bottom of the currently existing stack) — i.e., there are exactly j-1 blocks of column x below it. This is maintained because blocks fall and stack.

Now, the row-clearing: a row is cleared when every column has a block in it. Row r is cleared when each column has at least r blocks in its stack that haven't been removed. Since removal removes the bottom row entirely and everything above shifts, we can think in terms of "columns have heights h_x(t)".

Let me think about the total structure: define the sorted list of all blocks by Y. Actually here's a nice way to think: Consider the process where we repeatedly: take the minimum "arrival time" among the next-needed block for each column...

Hmm, let me think about the actual dynamics precisely. Let h_x(t) = height of column x's stack (number of blocks) at time t+0.5. Blocks in column x are at rows 1..h_x. When h_x increases, a new block arrives at row h_x.

The arrival: block j of column x arrives at row j at time = ? It falls from Y and can be blocked by blocks below. Since it's on top of the stack of column x, it stops when it's on top of h = j-1 blocks, i.e., at row j. Its natural falling position at time t is Y - t. So it arrives at time max over... Actually it can't fall faster than rate 1 and it stops at row j. It stops at row j when either (a) it has naturally fallen to row j (time t = Y - j), provided no obstruction (obstruction means it can't go below row j, which is guaranteed since it lands on the stack), or (b) the stack below it is still growing and pushes it... no, the stack grows from below, pushing... no, blocks below don't push; the falling block just lands on top.

Hmm, but the stack could grow while the block is falling? Consider column with two blocks at Y=10 and Y=5. The lower one lands at row 1 at time 9+0.5. The upper one: starts at 10, falls; at time 9.5 the lower one is at row 1, upper one at row 5. It continues falling to row 2, arriving at time 10 - 2 = 8 + 0.5. Fine.

Now consider a case where the stack is tall because of the clearing/shift dynamics. Hmm, the stack never grows except by blocks arriving.

But wait — when row 1 is cleared, the stack shrinks by 1 for all columns (blocks shift down). Then a block above may fall into row 1... but all blocks shift down together, so if h_x becomes 0, nothing. Hmm, all columns with h_x ≥ 1 lose their bottom block.

OK here's the thing: row 1 is cleared when all columns have a block at row 1, i.e., h_x ≥ 1 for all x, and then all bottom blocks are removed simultaneously. So the clearing is a global event.

Let me reconsider: the row is cleared at the moment the last column gets its block into row 1. So: row 1 cleared at time T_1 + 0.5 where T_1 = max over x of (time when column x first gets a block at row 1).

Column x first gets a block at row 1 at time y_{x,1} - 1 + 0.5 (if the first block falls freely to row 1; it does since nothing below). Wait, but it could be blocked? Nothing below it, and it's the lowest. So yes, time = y_{x,1} - 1 (integer time index), i.e., at time (y_{x,1}-1) + 0.5.

Hmm, careful: "At times t=1,2,...: remove full bottom rows; then blocks fall." So at time step t: first remove, then fall. The state at t+0.5 is after t steps... Let's define state S_t = configuration at time t+0.5. S_0 = initial. Transition: S_{t+1} = fall(remove(S_t)).

Block at row Y in S_0 falls freely, so in S_t (t ≤ Y-1) it's at row Y-t; in S_{Y-1} it's at row 1; at S_{Y-1} → S_Y: remove first — if row 1 is full, block is removed; else it stays at row 1 (no fall since blocked by floor). So block first reaches row 1 at S_{Y-1}.

Query: does block A exist at time T+0.5, i.e., in S_T.

Row 1 becomes full at some step: row 1 is full in S_t if every column has a block at row 1. Column x has a block at row 1 in S_t iff t ≥ y_{x,1} - 1 (its lowest block has arrived) and no removal has happened yet... Let's define t_1 = max_x (y_{x,1} - 1). At S_{t_1}, row 1 is full → at S_{t_1+1}, row 1 removed. Hmm, careful: the removal happens at the beginning of step t. So at S_{t_1} (after t_1 steps) row 1 is full (just filled). Then step t_1+1: remove row 1 (all blocks in it), then fall. So S_{t_1+1} has no blocks in row 1 (those from the initial round), and the stacks are shifted.

Hmm OK, this is getting complex but let's formalize with a recursive structure.

Let me define the process in terms of "rounds". Actually, I recall a similar problem: AtCoder ABC "Blocks" — the solution: think of each column's blocks as a sorted list; the answer is determined by counting how many blocks remain in the column, using a "merge" process.

Let me think about it differently: Let's consider the sequence of "removal events". Let's think of a global "priority queue" approach:

Alternative approach: think of it as each block having a "land time". The blocks land in rows 1, 2, 3, ... Row r is full when all columns have contributed r blocks. Actually not exactly — since clearing removes the bottom row and shifts, the "level" structure: after clearing, column x's stack is h_x - 1 (if h_x ≥ 1). Then more blocks of column x can arrive at row h_x (new).

Hmm, let's define things carefully: Let's track for each column the number of blocks that have "arrived" (i.e., been placed in the stack, at their level) — call it c_x. And also track a global "offset" that decreases as rows are cleared.

Let's think: at any time, column x's stack consists of some set of blocks. Which blocks? The claim is: it's the last c_x blocks of column x's list (the top-most ones present? no...). Hmm. Blocks only get removed when in a full bottom row, so the removed block is the bottom-most of the column. So column x always has a contiguous suffix... no, a contiguous prefix of its remaining list: the bottom blocks are the ones with smallest Y among those not yet removed. So the column's stack = first c_x remaining blocks in Y-order (the lowest ones), where "removed" ones are the top ones... no wait, removal removes the lowest one first!

Hmm, removal removes the bottom row, i.e., the lowest remaining block in that column. So over time, blocks get removed from the bottom up. So the stack consists of the blocks that are still present: initially all. The lowest ones get removed first (when rows are cleared). So at any time, the stack = a suffix of the original sorted list? No: initially the stack is all blocks sorted y_1 < y_2 < ... The bottom block (y_1) is removed when row 1 is cleared. Then the stack is y_2, ..., y_k, and y_2 becomes the bottom. So yes, the stack is always the set of blocks that haven't been removed, and removals happen from the bottom (lowest Y) upward. But new blocks arrive at the top... no! Blocks arrive at the stack; the stack is contiguous from row 1 up to h_x, and all blocks in the column are in the stack (they all eventually fall). Hmm, but do they? A block high up falls freely until it hits the stack. So yes all blocks of a column eventually join the stack, and the stack is contiguous.

So the stack of column x at time S_t is always: all blocks of column x, minus those removed. Removed ones are the lowest-Y ones. So the stack = {blocks of column x with Y > some threshold}. And it's stacked contiguously from row 1 up.

Wait, that's not right either — a block that hasn't arrived yet (still falling) is not part of the stack but is above it. Fine.

So: column x's stack from bottom: the remaining blocks in increasing Y order, occupying rows 1..h_x where h_x = number of remaining blocks (minus those still in flight, but the ones in flight are above anyway).

Hmm, so the removal threshold: when row r is cleared, each column removes its block at row r (if it has one, i.e., h_x ≥ r).

Let's now think about the sequence of events. Let me define the "level" process: Let's think about when each row is cleared.

Row 1 cleared after t_1 = max_x (y_{x,1} - 1) steps... but wait: is that right? Column x gets its lowest block into row 1 at S_{y_{x,1}-1}. But could a block be removed from row 1 before? No, removal happens only when full. So row 1 becomes full at S_{t_1} where t_1 = max_x(y_{x,1}) - 1. Then at step t_1+1: removal of row 1 happens.

Then after removal, each column with h_x ≥ 1 loses its bottom block. Then blocks fall. Then column x needs new blocks: the next block in its list arrives at row 1 (if h_x became 0) or... hmm.

Let me reconsider: after clearing row 1 at step t_1+1 (removal), then falling. Column x had stack h_x (some blocks). After removal it has h_x - 1. The next block of column x (still in flight) continues falling and lands on top: at row h_x - 1 + 1 = h_x? Hmm, but it's falling at rate 1 so it arrives at time = max(current time, when it naturally reaches that row).

Hmm, this is getting complicated, but here's a cleaner way to think about it:

Think of the "global timeline" as a sequence of block placements. Let's define the order in which blocks land at each "level".

Alternative known solution: I recall this problem is AtCoder ABC 273 or ARC... Let me think about "T + 0.5" and "10^100". Hmm.

Let me try to search memory: "grid with 10^9 rows and W columns, N blocks, blocks removed if bottom row full" — This is AtCoder Beginner Contest 262 F? Hmm. Or maybe it's ABC 271 G? I think it's "ARC 139 B"? Not sure. Let me just solve it.

Let me think about the structure more carefully with a simulation-based reasoning.

Key simplification: Let's think of the process as filling a "staircase" of columns. Define for column x the list of Y values sorted. Consider the following: the whole process is equivalent to: we process "rows" from bottom to top. In each "generation", we take one block from each column (the next one in the list) — no, hmm, because columns have different heights.

Let's think about the "diagonal" structure. Let me define, for the current phase (between clears), the "base level" B (number of cleared rows below). Column x's stack occupies rows 1..h_x. Row 1 is cleared when all columns have h_x ≥ 1.

Hmm, here's a cleaner idea: think of each block as having an "arrival time" and the stack positions. Let's compute, for each block, whether it survives forever or is removed, and at what time.

Let me think about the "phase" structure: Phase 1: all blocks start falling. Column x's i-th block (sorted Y) reaches its "natural" resting position (row i, if nothing removed yet) at time (y_{x,i} - i) + 0.5? Because it needs to fall (y_{x,i} - i) rows to be at row i... but it can be delayed by blocks below? No, blocks below are also falling at the same rate and are always below. Hmm, but they can be stopped by the floor or by the removal.

Let's think again: within a column, blocks fall together and stack. If no removals ever happen, block i of column x ends at row i, arriving at time max(y_{x,1}, ...) hmm. Since blocks can't pass each other and the bottom is at row 1, block i arrives at row i at time = max_{j ≤ i} (y_{x,j} - (i - j))... Let's compute: block i must be at row i, and block j ≤ i must be at row ≥ j... no, block j must be at row ≤ i - (i - j) = j. Hmm, block j is below block i, so row(block j) ≤ row(block i) - (i-j) = j. And block j falls from y_j at rate 1: row_j(t) = max(y_j - t, position determined by stacking). So block i is at row i when t ≥ max_j (y_j - (i - (i - j)))? Let me define: block i at row i requires block j to be at row ≤ j for all j ≤ i (they're stacked contiguously). Since block j is at row max stuff... The constraint is: row_i(t) ≥ ... Let's use the standard "queue" formula: row_i(t) = max_{j ≥ i} (y_j - (j - i)) capped by ... hmm, no. Blocks fall and are blocked by what's below. Let me think of it as: block i is blocked at row i if blocks 1..i-1 are all stacked at rows 1..i-1 (contiguous, full). So block i arrives at row i at time = max over j ≤ i of (time when block j arrives at row j) + (i - j). And time when block j arrives at row j, assuming no removals, T_j = max_{k ≤ j}(y_k - (j - k))... Actually T_j = max_{k≤j} (y_k - (j-k))? Let's verify with j=1: T_1 = y_1 - 1 (arrives at row 1 at time index y_1 - 1, meaning at S_{y_1-1} it's at row 1). Hmm, with the formula for j=1: y_1 - (1-1) = y_1. That's off by one. Let me define T_j = time index at which block j first is at row j. Free fall: block k at row r at time index t = y_k - r. Block k reaches row k at time index y_k - k. So T_j = max_{k ≤ j} (y_k - k + (j - k))? No.

Block j is at row j once it lands on the stack of j-1 blocks. It lands at row j at time = max(fall time to reach row j, ...). It can only be blocked by blocks below. So T_j = max(T_1 + (j-1), T_2 + (j-2), ..., T_{j-1} + 1, y_j - j). Hmm, since block k must be at row k, and block j is (j-k) above it at minimum... Actually block j is at row ≥ T_j's value... Let me just say: block j at row j at time T_j where T_j = max_{k≤j} (T_k + (j-k)) with T_k meaning block k is at row k at time T_k and block j must be at least (j-k) above block k, so T_j ≥ T_k + (j-k). Yes: T_j = max_{k ≤ j}(T_k + j - k). With T_k = y_k - k for free fall... check: T_j = max_{k≤j}(y_k - k + j - k)? That's wrong.

Hmm, let's recompute: if block k is at row k at time T_k and block j is above it, then at time T_k, block j is at row ≥ k+... no, block j is at row > row_k = k, i.e., at row ≥ k+1. Then it continues falling, so it reaches row j at time T_k + (j - (k+1)) = T_k + j - k - 1. Hmm. Let me instead directly compute: block j free-falls to row j at time index y_j - j. If block j-1 is at row j-1 at time T_{j-1}, then block j must be at row ≥ j at all times after... no, block j is above block j-1 always. So block j is at row ≥ j always. It's at row j when it lands. It lands at row j at time max(y_j - j, ...) — since it can never go below row j (blocked by block j-1 which is at row ≤ j-1), it lands at row j at time y_j - j... but wait, block j-1 must be at row j-1 by then? If block j-1 is still falling (above row j-1), block j is above it, so block j can't reach row j. Hmm, but block j falls at rate 1 and block j-1 falls at rate 1, so their relative distance is constant until one stops. Block j-1 stops at row j-1 at time T_{j-1} = ... circular.

Let's define it properly: Let's think of the column as a "conveyor": the blocks fall and stop when they hit the floor or a stopped block. This is like a 1D traffic. The lowest block stops at row 1 at time y_1 - 1 (free fall from y_1 to row 1). The second block stops when it hits the floor (at row 1, time y_2 - 1) or when it hits block 1 which is at row 1 at time y_1 - 1 — but block 1 is below, so block 2 hits it when block 2 would be at row 2. Block 2 free-falls to row 2 at time y_2 - 2. If y_2 - 2 ≥ y_1 - 1 then block 1 has already stopped at row 1, so block 2 stops at row 2 at time y_2 - 2. If y_2 - 2 < y_1 - 1, then block 1 is still falling (it's below block 2, both falling), block 2 falls freely to row 2? No! Block 2 can be at row 2 only if block 1 is at row 1 or below. If block 1 is still above row 1 at time y_2-2, then block 2 can't be at row 2. Block 2 falls freely at rate 1 maintaining distance to block 1, until block 1 stops at row 1 at time y_1-1, at which point block 2 is at row 1 + (y_2 - y_1) = y_2 - y_1 + 1. Then block 2 continues falling until it reaches row 2, taking y_2 - y_1 + 1 - 2 = y_2 - y_1 - 1 more steps, so it arrives at time y_1 - 1 + y_2 - y_1 - 1 = y_2 - 2. Same answer! OK so T_2 = y_2 - 2 in general (given block 1 stops at row 1 at y_1 - 1, no removals). Hmm interesting, so with no removals, T_j = y_j - j. Let's verify with the constraint: block j at row j at time y_j - j requires block j-1 to be at row j-1 at time ≤ y_j - j... T_{j-1} = y_{j-1} - (j-1) ≤ y_j - j ⟺ y_{j-1} ≤ y_j - 1 ✓. And by induction all blocks below are packed. But wait, I need to double check whether block j could be delayed. Consider y_1 = 5, y_2 = 6. T_1 = 4 (block 1 at row 1 at S_4). Block 2 at S_4 is at row 6-4 = 2. Then at S_5, block 1 stays at row 1 (blocked by floor), block 2 falls to row 1? No — block 2 is at row 2 which is directly above block 1 at row 1, so block 2 stays at row 2. So T_2 = 4? y_2 - 2 = 4 ✓. Great.

Another: y_1 = 5, y_2 = 100. T_1 = 4, block 2 at S_4 is at row 96, falls to row 2 at S_98 = 100-2 ✓.

OK so with no removals, block i of column x is at row i at time index y_i - i (where y_i is its Y and i its rank). Good, simple.

Now with removals: When row 1 is cleared (all columns have h ≥ 1), blocks shift down. Then the "levels" all shift.

Let's now think about the whole process globally. Let me define: after the first clear (row 1 removed at step t_1+1 where t_1 = max_x (y_{x,1} - 1)), the stacks shift down by 1 and each column now needs a new block at row 1 (if it has more blocks).

Hmm, I think there's a neat way: think of the process as a sequence of "levels" and the global ordering of block arrivals at each level. Let's define the process in terms of "the r-th row from the bottom of the current configuration".

Alternative approach: think of the "wavefront". Let's consider the total number of blocks that have been removed by time t. Hmm.

Let me think about the classic solution to this problem. I'm fairly confident this is AtCoder ABC 274 F? Hmm no. Let's think: "N blocks, W columns, queries T_j A_j, answer Yes/No" — I believe this is ABC 259 E? no.

Let me try to think of the intended solution: 

Idea: For each column, sort blocks by Y. Then, consider a global sorted merge. Define an "effective time" for each block. The key insight: block (x, y) with rank i in its column: it survives to be at some row, and it's removed if the row it lands in gets cleared. Hmm.

Alternatively: think of the "final" state of the process at time T. The question asks about block A at time T+0.5, so we need the state at time T.

Let me think about the process as follows: it's like Tetris where the board is filled from bottom. Actually here's a thought: consider each column's blocks sorted. Now merge all columns' blocks by their "arrival rank". The global order in which rows fill: Row 1 fills with one block from each column — but the order in which they arrive matters only for the last one.

Let me define: For the r-th "generation" (r-th row from the bottom in the original, non-shifted sense)... hmm.

Let me try to think about it as: the stack of column x at time S_t consists of blocks; the bottom of the stack is at row 1. Consider "level ℓ" of column x = its ℓ-th block from the bottom of the remaining stack. Hmm.

Let's think about it as a merge process where we track "how many rows have been cleared" globally: let R(t) = number of rows cleared by time t (all rows cleared simultaneously across columns, since a clear removes the entire bottom row of all columns at once). So R(t) is a global counter. Column x's stack has blocks with Y-values > (the removed ones). The removed blocks of column x are its lowest (count) blocks. Let d_x(t) = number of blocks of column x removed by time t. Then column x's stack (at time t) = blocks of column x with rank > d_x(t), and the stack height h_x(t) = (number of that column's blocks with rank > d_x) minus (number still in flight above).

Hmm, but the important thing: is d_x the same for all columns? Not necessarily, but rows are cleared globally: when row r (current) is cleared, every column with h_x ≥ r loses a block. So if h_x ≥ r for all x, then all columns lose a block, so d_x increases by 1 for all x. If some column has h_x < r, then... but the row is only cleared when it's full, which requires h_x ≥ r for all x. So yes! When a clear happens, ALL columns lose exactly one block (those with h_x ≥ 1... wait, all columns have h_x ≥ r ≥ 1 since the row is full). Hmm, but the row being full means every column has a block in that row. So d_x increases by 1 for all columns with at least one remaining block. Since all columns have a block at row r, all columns with remaining blocks lose one. Columns with no remaining blocks (all removed) don't lose. Hmm. But note if column x has all its blocks removed, h_x = 0 and it has no block in row r, contradicting the row being full. So all columns still have blocks. Therefore every clear removes exactly one block from each column!

So d_x(t) = d(t) for all x, same number of removals. Great, this simplifies enormously.

So at time t, each column x has lost its lowest d(t) blocks. The remaining blocks of column x: ranks d+1, ..., k_x. Their stack positions: rows 1, 2, ..., but some are still in flight.

Now, when is the next row cleared? After a clear, the stacks shift down: column x's remaining blocks now occupy rows 1..(h_x - 1) plus in-flight ones. Then the blocks in flight fall to fill in. The row that is now row 1 (after the shift) becomes full when all columns have a block at row 1.

Hmm, let's think about the "level" structure: After d clears, column x's next block to arrive at row 1 is rank d+1. When does it arrive at row 1? Its Y is y_{x,d+1}, and it needs to fall to row 1, which is blocked by nothing (if h_x = 0) or by the stack.

Hmm, let's define things recursively. Let's define for column x the "arrival time of rank-i block at row i" in a world with no removals: a_{x,i} = y_{x,i} - i (time index). With removals, the column's stack is shorter, so blocks land lower, i.e., earlier. Specifically, after d removals, block of rank d+1 lands at row 1 instead of row d+1, so it lands earlier by d.

But there's a subtlety: the block can't arrive before its previous-rank block, etc. Let's think about the column as a pipeline: the blocks of column x arrive at rows 1, 2, 3, ... in order. Block of rank i arrives at row (i - d(t)) where d(t) is the number of clears so far... but d(t) changes over time, which affects arrival times.

Hmm, let's think about it as: the column's blocks arrive at "slots" 1, 2, 3, ... relative to the bottom of the stack. And clears remove slot 1 (the whole bottom row across all columns).

Let me define for each column a sequence of "slot-filling times": column x fills slot 1 at time A_{x,1}, slot 2 at time A_{x,2}, etc. Each slot fill happens at a time determined by: it can't be earlier than the previous slot fill + 1 (block i can only reach row i after block i-1 is at row i-1... actually block i can reach row i only after block i-1 is at row i-1: yes since block i is above block i-1). And it can't be earlier than free-fall time: the block of rank i has Y = y_i; it needs to fall from y_i to row (i - d) where d is the number of clears that happened before it arrives. Since d only decreases the fall distance... Hmm, but d depends on the arrival.

Let's think about when the clears happen: A clear of row 1 happens when all columns have a block at row 1. So the time of the (d+1)-th clear = max_x A_{x,d+1}.

Now the arrival times: A_{x,i} = ?

Case: consider column x. Its blocks fall. Suppose d clears have happened. Then the column has d fewer blocks below it. Block of rank i: it lands at row (i - d') where d' is the number of clears at the time of landing. But actually blocks below it: the stack. Hmm.

Let me think about the "pipeline" view. Let's think of column x's slots. Slot s of column x is filled at time A_{x,s}. The constraint A_{x,s} ≥ A_{x,s-1} + 1 (blocks can't occupy slot s before slot s-1 is filled — actually slot s is filled by block rank s... hmm, is it? Slot s is filled by the block that lands there. Since blocks arrive in rank order and land in slot order, slot s gets rank-s block? Only if no blocks are "skipped". Since a block is removed when in row 1 during a clear, and it's the bottom-most... yes, the blocks land in slot order: rank 1 → slot 1, rank 2 → slot 2, etc. So slot s of column x is filled by the rank-s block of column x.)

Now, when does the rank-s block land in slot s? It falls from Y_{x,s} and lands when either (a) it has fallen enough (natural fall to row s: time index y_{x,s} - s) or (b) it's blocked by the stack below (i.e., slots 1..s-1 are filled and it can't go lower). Wait, blocked means it's resting on top of slot s-1's block. But it lands in slot s at the time when the block at slot s-1... hmm.

Actually if slots 1..s-1 are filled at times A_1 ≤ ... ≤ A_{s-1} and slot s-1 was filled at A_{s-1}, then the rank-s block can be at slot s at time ≥ A_{s-1} + 1? Hmm, no: at time A_{s-1} the block in slot s-1 has just landed; block of rank s is right above it at slot s. So yes, if the block of rank s falls freely and would reach slot s at time t ≥ A_{s-1} then it lands at slot s at time max(t, A_{s-1})? Hmm, but if A_{s-1} > t then the block of rank s was pushed down earlier by... no, blocks are never pushed up. Blocks fall at rate 1 and stop when supported. Let's define the position function properly.

Position of rank-s block of column x at time index t: p(t) = max over ... Standard: p(t) = max( s , max_{u ≤ t} ( ... ) ). Hmm. Let's think: the block's position is determined by: it falls at rate 1 from its start, but cannot go below the "obstacle" which is the stack top.

Let's think about the obstacle: at time t, the stack of column x occupies rows 1..(number of blocks currently resting in the stack). If the rank-s block is above the stack, then it falls freely from y_s. It stops when it reaches the top of the stack (row h+1) where h = stack height, or when it reaches its rank-implied minimum... 

Alternatively: p(t) = max( s, y_s - t, max over u ≤ t of (stacktop(u) + 1 - (t - u)) )? That's messy.

Hmm. Let's think about the simpler question: when does the rank-s block reach slot s? 

Claim: The rank-s block reaches slot s at time A_{x,s} = max( y_{x,s} - s, A_{x,s-1} ) where A_{x,0} = 0? Let's test: with no clears and no other columns: y = [5, 100]. A_1 = max(5-1, 0) = 4 ✓. A_2 = max(100-2, 4) = 98 ✓. Another: y=[5,6]: A_1 = 4, A_2 = max(6-2, 4) = 4 ✓ (matches earlier analysis). Another: y=[10, 11]: A_1 = 9, A_2 = max(11-2, 9) = 9. Check: block 1 at row 10 falls to row 1 at t=9; block 2 at row 11 is at row 2 at t=9 — it's directly above block 1, so it rests at row 2 at t=9 ✓.

Now with clears: suppose column x's slot 1 was cleared at time t (removed), so now the block of rank 2 becomes the bottom. It should reach slot 1. Its position at time t: it was at row 2 (say it just landed). After the clear (removal at step t+1), it falls to row 1 at step t+1? The removal happens then blocks fall in the same step. So at S_{t+1} it's at row 1. Hmm, so A_{x,2} (arrival at slot 1... in the new frame) — I'm mixing frames.

Let's reformulate with the global counter: define the rank-s block of column x arrives at "slot s" (i.e., s-th from bottom of the stack, where the bottom row is the row that will be cleared next) at time A_{x,s}. The clear of the current bottom row happens at time = max_x A_{x,1} over columns that have a rank-1 block... but every column has a rank-1 block initially. So the first clear time C_1 = max_x A_{x,1} = max_x (y_{x,1} - 1).

After the clear at C_1 (removal happens at step C_1 + 1, hmm let's define C_1 = the time index at which the bottom row is full; the removal happens during step C_1+1 and after the fall the state is S_{C_1+1}).

Hmm, so at S_{C_1+1}, the previously slot-2 block is now at slot 1 (if it exists). So A_{x,2} (arrival at slot 1 in the new frame) — but the block might not have been at slot 2 yet at time C_1. Hmm, if A_{x,2} ≤ C_1 then the block of rank 2 is already at slot 2 at time C_1 and immediately moves to slot 1 at S_{C_1+1}. So in the new frame, it's at slot 1 at time C_1 + 1.

Hmm, so the times in the new frame: define A'_{x,2} = time when rank-2 block of column x is at slot 1 in the post-clear frame = max(C_1 + 1, A_{x,2}) if the block exists... but also the falling constraint. Hmm, since A_{x,2} ≥ A_{x,1} but could be less than C_1 (if other columns are slower). In that case the rank-2 block is at slot 2 already at time C_1, and moves to slot 1 at time C_1+1 (falls one row due to the removal). So A'_{x,2} = max(C_1+1, A_{x,2}).

Then the second clear happens when all columns have a block at slot 1, i.e., at time C_2 = max_x A'_{x,2}. Then the third level, etc.

This suggests a general framework: Let's define, for each column x, the arrival time of its rank-i block at slot (i - d) after d clears, in the frame after d clears. Define B_{x,i}^{(d)}... too complex. Let's think about the structure:

Actually, let's think of it as a global "level" process. Here's a cleaner formulation:

Think of the sequence of slots in the "unrolled" sense: For column x, define the sequence of times t_{x,1} ≤ t_{x,2} ≤ ... at which its blocks land at slots 1, 2, 3, ... relative to a moving origin. Hmm.

Alternative clean formulation: The clear times C_1 < C_2 < ... are global. Between clear times, blocks fall. Let's define the "effective fall start" — hmm.

Let me think about it as follows. Consider a block b of column x with rank i and Y value y. In the "no-clear" world, it would reach row i at time y - i. In the real world, d clears have happened by then, each clear lowering it by 1. So it reaches "slot (i - d)" earlier. But d depends on when it lands... circular but monotone. Let's think: it reaches slot s = i - d at time = max(y - i + d?, ...). Hmm: in the real world, the block lands on a stack of height i-1-d (i.e., slots 1..i-1-d filled), so it lands at row i-d at time = max(natural fall to row i-d, arrival of the (i-1-d)-th block + ...). Natural fall to row i-d takes y - (i-d) steps. So time = max(y - i + d, ...). So more clears → lands earlier (larger d → earlier? y - i + d is larger for larger d, meaning later. Hmm that's wrong). Wait: it lands at row i-d. Natural fall from y to row i-d takes y - (i - d) = y - i + d steps. But with clears, it falls further in total... Hmm, let's re-examine. With more clears, the block is lower (smaller row index) when it lands, so it falls more, taking more time? No — the clears also remove blocks, and the block keeps falling during that... Hmm, but the block's position is continuous; a clear doesn't teleport the block down. The clear removes the bottom block and then everything above falls one row. So the block falls one extra row (at the clear step). So effectively, with d clears, the block's landing time is unchanged from the no-clear world? No...

Let's think: in the no-clear world, block of rank i lands at row i at time y-i. In the real world with d clears, the block lands at slot i-d, i.e., d rows lower. To go d rows lower it needs d more steps of falling, but it can't start earlier. So it takes at least as long: y - i + d steps? But the clears happen at specific times, and the block falls one row per step regardless. Hmm, so actually the block's trajectory is the same until it's blocked. With clears, it's blocked later (lower), so it keeps falling longer. So the landing time is later: y - i + d? Hmm, but that contradicts intuition that the stack clears and makes room...

Wait no. The block falls at rate 1 always (unless blocked). Its position at time t is (max over constraints). If not blocked, its position is y - t. It's blocked when the stack below is full. In the real world with clears, the stack below is shorter, so it's blocked later, meaning it's at a lower row when it lands, but at the same "time" if the fall is free. Hmm: it lands at row i-d at time t where y - t = i - d, i.e., t = y - i + d. So yes, later in absolute time index. But in terms of "slots", it landed at slot i-d which is d lower.

Hmm OK. But here's the thing: the clears are caused by all columns filling their bottom rows, and clearing means the blocks shift down. The important thing is the sequence of clear times.

Let's re-derive: Let C_d = time index at which the d-th clear happens (i.e., at state S_{C_d}, row 1 is full; the removal occurs during step C_d + 1). Hmm, I realize the removal occurs at the start of the next step. Let me define instead: K_d = the time index (state) at which row 1 is not yet full but will be cleared in the next step... ugh. Let's just define:

State S_t. At S_t, row 1 may be full. The next state S_{t+1} = fall(remove(S_t)).

Define C_1 = the smallest t such that at S_t row 1 is full. Then S_{C_1 + 1} has the bottom row cleared.

We computed C_1 = max_x (y_{x,1} - 1) where y_{x,1} is the min Y in column x.

Now, in S_{C_1+1}: all columns' blocks shifted down by one (those columns that had blocks in row 1). Then blocks fall.

Hmm, I want a formula. Let's think about column x's trajectory over time. Define f_x(t) = the "bottom-most unfilled slot index"? Hmm.

New approach: let's think about the total picture as a "merge" of columns into a global timeline.

Let's define for each column x a pointer p_x = the rank of the next block to be placed in the column's stack (initially 1). And a global "row level" counter... 

Hmm, let me think about the structure of the answer differently. The query: does block A exist at S_T? Block A is at (X_A, Y_A) with rank i_A in column X_A. It exists at S_T iff it hasn't been removed yet, i.e., iff the number of clears before time T is < (number of blocks of column X_A below it that... ) hmm. Since removals remove the bottom blocks of each column: block of rank i is removed at the i-th clear (the clear that removes slot 1 when it's the bottom block... wait no.

Careful: a block of rank i in column x is at slot (i - d) after d clears — it is removed at the (d+1)-th clear if it's at slot 1, i.e., i - d = 1, i.e., d = i-1. So block of rank i is removed at the i-th clear. So block of rank i exists at S_T iff the number of clears that have completed by time T is < i. 

Hmm, but "cleared by time T": the i-th clear removes blocks during step C_i + 1, resulting in S_{C_i+1} without those blocks. So block of rank i exists at S_T iff T ≤ C_i (if the i-th clear happens at all, i.e., i-th clear time exists). Wait: at S_{C_i}, the row is full but blocks not yet removed, so the rank-i block is still there. At S_{C_i+1} it's gone. So block of rank i exists at S_T iff T ≤ C_i.

Hmm, but this assumes the block has arrived at the stack. Actually if the block is still in flight (above the stack), it's still "existing" as a block in the grid. The question asks whether block A exists at time T+0.5, wherever it is. So yes, block A exists at S_T iff it hasn't been removed. So the answer is Yes iff T ≤ C_{i_A} where i_A is the rank of A in its column (rank by Y among the column's blocks), where C_i = ∞ if the i-th clear never happens (e.g., column x runs out of blocks and can't fill the bottom row).

Wait, but we need the bottom row to be fillable: the clear requires all W columns to have a block in the bottom row. If a column runs out of blocks (all its blocks removed and no more), then no more clears. So C_i is defined only while every column has enough blocks: column x can support at most k_x clears. So C_i exists iff i ≤ min_x k_x.

So the answer: block A of rank i in column x exists at S_T iff i ≤ min_x k_x and T ≤ C_i.

Hmm wait, is that right? Let's double check with the "block exists" definition — a block that has been removed doesn't exist. Yes.

Now we need to compute C_i for i = 1, ..., min k_x. Let's figure out the recurrence.

Let's think about the process again. Let's define the state after d clears. Hmm, let's think about the "profile".

Let me think about column x's slot-filling times in the post-clear frames. Let's define: after d clears, column x's stack top... hmm. Let me think about the following invariant: at any time, column x's stack has some blocks, and the "next block to land at slot 1" is rank d+1.

Let's define, for column x and slot-level s (in the frame after d = s-1 clears... no).

OK here's another way to think about it. Let's think of the timeline of clears C_1 < C_2 < ... and think about column x's block landings.

Between clear d and clear d+1: after the d-th clear, all columns' stacks shifted down. Then blocks fall until all columns have a block at slot 1 (bottom row full), which is C_{d+1}.

Key question: for column x, when does its rank-(d+1) block reach slot 1?

Let's define G_{x,d+1} = the time at which the rank-(d+1) block of column x reaches slot 1 (the bottom row) — assuming it exists. Then C_{d+1} = max_x G_{x,d+1}.

Now, how to compute G_{x,d+1}? The block falls and lands on the stack. Let's think about the column's blocks: rank d+1 lands at slot 1 only if the stack is empty (height 0). Hmm! That's a strong condition: slot 1 is the bottom row; the rank-(d+1) block lands at slot 1 only when the column's stack is empty. Because after d clears, all blocks of rank ≤ d have been removed, and the stack consists of blocks of rank > d that have landed. If the stack is non-empty, the next block lands on top of it.

So the process: after the d-th clear, the stack of column x contains blocks of rank > d that landed but the bottom row... hmm wait. Let's re-think.

After the d-th clear: every column lost its slot-1 block. So each column's stack lost its bottom block. Column x's stack now = blocks of rank > d+1... no. Let's carefully track.

Let's say at time C_d, column x's stack has blocks at slots 1..h with ranks r_1 < r_2 < ... < r_h (consecutive ranks: the remaining blocks of column x, but some may be in flight). The rank-r_1 block is at slot 1. It gets removed at the d-th clear. Then the stack shifts down.

Hmm, I realize the column's stack after d clears = remaining blocks of ranks > d... but which ones have landed vs. in flight doesn't matter for slot occupancy: the stack = blocks that have landed. A block of rank r > d lands at slot (r - d) if all slots below are filled. Actually, hmm, no: the block lands on top of the current stack, and the stack height is exactly the number of landed blocks with rank > d... 

Hmm wait. Is the stack always contiguous from slot 1? Yes, since blocks fall and stack up. And the stack = all landed blocks with rank > d. So slot s of the stack is occupied by rank (d + s) block, provided it has landed. So the block of rank r lands at slot r - d, and it's the (r-d)-th block of the column since the d-th clear.

So the order of landing: rank d+1 → slot 1, rank d+2 → slot 2, etc.

Now: the timing. Let's define for column x, the "landing time" of each rank r: L_{x,r} = time index at which rank-r block lands at slot (r - d) where d is the number of clears before that landing.

Constraint 1: free fall: it can't be at slot s = r - d before time (its Y) - s steps from the start? Hmm, in absolute terms: the block starts at row y_r at S_0 and falls at rate 1: at time t its position is ≤ y_r - t (can't be lower than free fall). To be at slot s at time t, need y_r - t ≥ s... no: position ≥ free-fall position: pos(t) ≥ ... hmm, pos decreases over time; free fall gives pos_ff(t) = y_r - t (until it hits 1 or a block). Since it's blocked, pos(t) ≥ max(1, pos_ff)? No: it stops early (at a higher row) when blocked, so pos(t) ≥ pos_ff(t). To be at slot s at time t, we need pos(t) = s, which requires s ≥ pos_ff(t) = y_r - t, i.e., t ≥ y_r - s. Also it requires the slot s to be "reachable": the blocks below must be landed.

Also, the landing is forced: it lands at slot s as soon as it's possible, i.e., at time max(y_r - s, time when slot s becomes available = landing time of the block at slot s-1). Hmm, but also it must be that it's not blocked by the slot s-1 block that isn't there yet — yes exactly: it can be at slot s only if the block at slot s-1 is there (or the floor for s=1).

Wait, but that's not quite it either: the block might reach slot s earlier and rest there while slot s-1's block arrives later? No: if slot s-1's block hasn't landed, the block would fall past slot s down to slot s-1... but slot s-1 must be filled first. Hmm, actually the block below it (rank r-1) is at slot s-1 or hasn't landed. Since rank r-1 landed before rank r (they're in the same column and can't pass), if rank r-1 hasn't landed then rank r hasn't landed either. So rank r lands at slot s at the earliest when slot s-1 is filled, i.e., at time L_{x,r-1} (or the floor for s = 1).

Hmm, but actually rank r could be at slot s before rank r-1 lands?? No, they'd have to be adjacent. If rank r-1 is in flight above and rank r lands at slot s < ... it's impossible for rank r to be below rank r-1. So rank r lands at slot s only after rank r-1 landed at slot s-1. And at the moment rank r-1 lands at slot s-1, rank r is exactly at slot s (touching above) if it has fallen that far; otherwise it's above and continues falling.

So L_{x,r} = max(y_r - s, L_{x,r-1}), where s = r - d and d is the number of clears before L_{x,r}. Hmm, and for s=1, L_{x,r-1} term is dropped (floor): L_{x,1} = y_1 - 1 = A.

Hmm, but there's a subtlety: L_{x,r-1} might be in a different "d frame". E.g., rank r-1 landed before the (d)-th clear, and rank r lands after. Then the constraint is different. Let's define things in absolute terms:

L_{x,r} = max(y_r - (r - d_r), L_{x,r-1}) where d_r = number of clears before L_{x,r}. Hmm. Since clears happen globally and each clear shifts everything down.

Hmm, alternatively let's think in absolute positions. Let's define the "ground level": after d clears, the bottom row of the grid is still row 1 (blocks shift down but the grid's row 1 is still row 1; the blocks just move down within the grid). So absolute rows: the stack occupies rows 1..h.

So actually the absolute frame is fine: column x's stack after d clears has blocks of ranks > d at rows 1, 2, ... and the block of rank r lands at row (r - d) at time L_{x,r}.

Let me re-derive with the absolute frame: the block of rank r falls from y_r; it stops at row (r - d) when d clears have happened by then. The free-fall time to reach row (r-d) is y_r - (r - d) steps. So L_{x,r} ≥ y_r - r + d. And L_{x,r} ≥ L_{x,r-1} (it can't land before the block below). Hmm, but if L_{x,r-1} happened before the d-th clear, then the block below at that time was at a different row.

Hmm, let's think about it more carefully: at time L_{x,r-1}, rank r-1 lands at row (r-1-d'). At time L_{x,r}, rank r lands at row r - d. If d = d' (no clear in between), then row(r-d) = row(r-1-d')+1, and the constraint L_{x,r} ≥ L_{x,r-1} + 1? Hmm, that's for the case where the block r is right on top and lands. Hmm, actually if rank r-1 lands at row q at time t, then rank r is at row q+1 at time t (it's resting on it, assuming it has fallen that far) — but it could still be higher. So L_{x,r} ≥ t, and L_{x,r} = max(free fall time to row q+1, t)? Hmm.

Hmm, let's think about the free fall more carefully: rank r block's position at time t is p_r(t) = max over: it falls at rate 1 from y_r, but can't pass the block below: p_r(t) ≥ p_{r-1}(t) + 1, and can't go below the floor: p_r(t) ≥ 1... These give p_r(t) ≥ max_{s ≤ r}(p_s^{floor-ish}...). Hmm.

Let's take a step back and think about the structure of the intended solution, since the direct simulation might be complex. Let me reconsider.

Insight attempt: Let's think about what happens in terms of "levels". I'll hypothesize the following clean model:

Consider all N blocks. For each column, sort by Y. Now think of a "global merge": Consider the sequence of times when clears happen: C_1 < C_2 < ... < C_M where M = min_x k_x. And the answer to a query (T, block of rank i) is Yes iff i ≤ M and T ≤ C_i.

Now compute C_i. The d-th clear: the bottom row becomes full at C_d, meaning every column has a block at row 1 at time C_d. Column x's block at row 1 at time C_d is its rank-(d+1) block. So C_d = max_x L_{x,d+1} where L_{x,d+1} = time when column x's rank-(d+1) block lands at row 1.

Now, when does column x's rank-(d+1) block land at row 1? It lands at row 1 when the column's stack is empty (height 0) and it falls to the bottom. The column's stack is empty at some time, then this block falls from its position to row 1.

Hmm, alternatively: the rank-(d+1) block lands at row 1 at time = max(free-fall-to-row-1 from a delayed start, ...). Let's think about when column x's stack becomes empty.

Hmm, here's another thought: maybe there's a neat way to think of it as: the block of rank r in column x lands at row (r - d) at time max(y_r - r + d, previous landing time + 1)? Let's test the "+1".

Hmm, let's carefully consider: rank r block lands at row q. The block below (rank r-1) landed at row q-1 earlier (or it lands at row q-1 later? no, it lands earlier since it's below). At the moment rank r-1 lands at row q-1 (time t_0), rank r is at row ≥ q. If rank r is already at row q at time t_0, then it lands at t_0. Otherwise it's above row q and falls to reach row q at some later time. Since both fall at rate 1 and rank r-1 is stopped, rank r falls freely until it hits. So L_{x,r} = max(t_0, free-fall-to-row-q time considering it might have been blocked earlier...).

I think the cleanest way: p_r(t) = max_{s ≤ r} (something). Let's use the standard formula for such "stacking fall" systems: the position of rank-r block at time t is

p_r(t) = max( y_r - t, max_{s<r} (p_s(t') + 1 + (t - t')) ) hmm complicated.

Let's think differently: since all blocks in a column fall at the same rate and are blocked by the ones below, the column behaves like a queue: the bottom block stops at the floor or on the block below the stack... within a column, the stack bottom is always at row 1 (if non-empty). So the column is a stack of blocks from row 1 up.

Since we established the landing times, let's just directly compute using the recursive relation and see if it's consistent:

L_{x,r} = max(y_r - (r - d_r), L_{x,r-1}^{eff}) where... 

Let's define things with a cleaner recursive scheme where we process clears one at a time:

Let's think of the column's blocks landing sequence. Let me define t_r = L_{x,r} (landing time of rank-r block at its final resting row at that time). And let's track the row it lands at.

Claim: t_r = max(y_r - (r - d_r), t_{r-1}), where d_r = number of clears before t_r. Hmm, but if t_{r-1} is much earlier than t_r, and clears happened in between, then...

Let's consider: t_{r-1} = landing of rank r-1. Then rank r falls and lands at row (rank_r_row). Between t_{r-1} and t_r, the block r falls freely (unblocked, since the block below is stopped and it will eventually land). Hmm, but the block below might also fall later (if the stack shifts). Ugh.

Let's simplify with the observation: the block r lands at row (r - d_r). Free fall: from y_r, it takes y_r - (r - d_r) steps to reach that row. But it can't reach it before the block below lands. Also, the "effective start" — since the block falls at rate 1 the whole time, its position at time t is max over constraints. I'll claim:

t_r = max(y_r - (r - d_r), t_{r-1}) when d_r = d_{r-1} (no clear between them). Actually if d_r > d_{r-1}, i.e., some clears happened between t_{r-1} and t_r, then hmm.

Let's consider the case where the column's stack becomes empty. E.g., column x with 2 blocks at Y = 1, 2 (k=2). Column y with 2 blocks at Y=1,2. W=2. Then C_1 = max(1-1, 2-1)? Let's compute: column 1: rank-1 block at Y=1 lands at row 1 at time 0 (S_0). Wait y=1 means it's at row 1 initially. So L_{1,1} = 0 (time index 0: S_0 has it at row 1). Hmm, y_r - 1 = 0 ✓. Column 2: rank 1 at Y=1: L = 0. So C_1 = 0: at S_0, row 1 is full (both blocks at row 1). At S_1: both removed, stacks empty. Then rank-2 blocks (at Y=2 initially) fall: at S_1 they're at row 1. So row 1 is full at S_1, so C_2 = 1. At S_2: removed. No more blocks. M = 2.

So for a query about block at Y=2 in column 1 (rank 2): exists at S_T iff T ≤ C_2 = 1. So at S_1 yes, at S_2 no. Correct: at S_1, the rank-2 block is at row 1 (row is full but not yet cleared).

Now with the formula C_d = max_x L_{x,d+1}: L_{x,2} = 1 for both columns ✓. And L_{x,2} = ? Using the formula max(y_2 - (2 - 1), t_1) = max(2 - 1, 0) = 1 ✓. 

Now let's test a case with a clear between landings. Column A: Y = [1, 10]. Column B: Y = [5]. W = 2, M = min(2, 1) = 1. So only C_1 = max(1-1, 5-1) = 4. So all blocks of both columns exist for T ≤ 4 (since M=1, only rank-1 blocks can be removed at the 1st clear). Block A rank 2 (Y=10) exists at T ≤ ∞? Since M=1 means only 1 clear happens; rank-2 block is removed at the 2nd clear which never happens. So yes for all T. Fine, queries for it always Yes.

Now a case where the column's blocks land at different times across clears. Column A: Y = [1, 2]. Column B: Y = [1, 100]. C_1 = max(0, 0) = 0. At S_1, both rank-1 blocks removed. Now column A's rank-2 block (Y=2) at S_1 is at row 1. Column B's rank-2 block (Y=100) at S_1 is at row 99. So row 1 full at S_1 → C_2 = 1. At S_2, column A's rank-2 removed; column B's rank-2 at row 98. Then column B has no more blocks (k=2), and column A has no more. So M = min(2,2) = 2. C_2 = 1: column A rank-2 removed at S_2, column B rank-2 removed at S_2. ✓. And using formula: L_{A,2} = 1, L_{B,2} = max(100 - 1, L_{B,1}=0) = 99. But C_2 = max(L_{A,2}, L_{B,2}) = 99?? But actually the 2nd clear requires ALL columns to have a block at row 1, and column B's rank-2 block is at row 98 at S_2 and never reaches row 1 (since column B has no more blocks after). So no 2nd clear happens. Right — the clear requires every column to have a block in row 1, and if a column has run out, no clear. So M = min_x k_x = 2 here, but the 2nd clear would need column B's rank-2 block at row 1, which happens at L_{B,2} = 99. So C_2 = 99? Let's check: at S_99, column B's rank-2 block is at row 100 - 99 = 1 ✓, and column A's stack is empty. Is row 1 full at S_99? Row 1 needs a block in EVERY column. Column A has no blocks left (both removed). So row 1 is not full → no 2nd clear. So M = 1, not min k_x = 2. Hmm! So M is not simply min k_x.

So M depends on whether the columns can refill row 1 in sync. Hmm. So M = the largest d such that C_d exists, where C_d = max_x L_{x,d+1} requires that at time C_d, every column x has a block at row 1, which requires column x to have at least d+1 blocks AND the rank-(d+1) block to have landed at row 1 (which requires the column's stack to be empty at that time, etc.).

Hmm OK. But actually the question is about a specific block existing at time T; we need C_i for i up to the rank of the queried block. So we need to compute C_i correctly, at least for the relevant range.

Let's think about the process more carefully. Let me reconsider.

Let me reconsider the structure: after the d-th clear, each column's stack is empty or not? Let's see: after the d-th clear, every column had a block at row 1 which got removed. But the column might have more blocks above. So the stack might be non-empty.

Hmm, so the process isn't simply "each column refills row 1". Let's reconsider.

Let me re-examine: for the (d+1)-th clear, every column needs a block at row 1 at time C_{d+1}. Column x's block at row 1: it's the bottom-most block of column x's stack, which has rank d+1 (since ranks ≤ d have been removed). But the block of rank d+1 might be high up (in flight) or already landed at a higher slot.

Hmm, so my claim that "the block of rank r is removed at the r-th clear" — let's re-verify: at the r-th clear, the removed blocks are those at row 1. Column x's bottom-most block has rank (d+1) where d = number of previous clears = r-1, so rank r. ✓ (as long as column x has a block of rank r, i.e., r ≤ k_x).

So block of rank r is removed at the r-th clear, and exists at S_T iff (r-th clear exists) and T ≤ C_r. Good, that part holds.

Now: we need C_r = time at which all columns have a block at row 1, for the r-th time.

Column x's block at row 1 at time C_r: it's the rank-r block of column x, and it must have landed at row 1. The rank-r block lands at row 1 when the column's stack is empty (all blocks of rank < r removed AND none of rank ≥ r landed yet... well, the rank-r block is the next to land). Hmm: the stack of column x consists of landed blocks with rank > (number of clears). If the stack is empty, then the next block to land goes to row 1.

So the timing: rank-r block of column x lands at row 1 at time L_{x,r}^{(1)} = the time when it lands at row 1. But this only happens if the stack is empty when it lands. The stack becomes empty after the (r-1)-th clear, when all landed blocks of ranks ≤ r-1 have been removed... but wait, blocks of rank ≥ r might have landed already at higher slots! Can a block of rank r land before the rank-(r-1) block? No, they can't pass. So blocks of rank ≥ r are all above or in flight. So after the (r-1)-th clear (which removes the rank-(r-1) block, the bottom one), the stack might still contain blocks of rank ≥ r? No — the stack contains blocks of ranks r, r+1, ... only if they've landed, but they can only land after the lower ones land. At the time of the (r-1)-th clear, the bottom block is rank r-1, so ranks ≥ r haven't landed yet (they're above or in flight). Wait, they could have landed at slots above rank r-1's slot. Hmm: the stack at the time of the (r-1)th clear has blocks at slots 1..h with ranks (d+1)..(d+h) where d = r-2 (number of previous clears)... 

Let me re-set: at time C_{r-1} (the (r-1)-th clear time), each column has a block at row 1. That block is the rank-(r-1) block. So column x's stack has blocks with ranks r-1, r, ... (some in flight). After the clear, the rank-(r-1) block is removed, and the rest shift down: ranks r, r+1, ... occupy slots 1, 2, ... So after the (r-1)-th clear, the rank-r block (if landed) is now at slot 1! And if it's in flight, it will fall to slot 1.

Oh wait, so I was wrong earlier: the rank-r block might already be landed at slot 2 at time C_{r-1} and then shift to slot 1 immediately at the clear step. So the (r)-th clear time C_r = max_x (time when column x's rank-r block is at row 1) = max_x max(C_{r-1} + 1, L'_{x,r}) where L'_{x,r} = the time when the rank-r block of column x falls to row (r - d) naturally.

Hmm OK. So let's define more carefully. Let's define the column x's "free-fall landing time" for each rank r: the time at which the rank-r block, falling freely (no obstacles below, i.e., stack empty below it), would reach row 1. That's not well-defined since the stack isn't empty.

Let's define it in terms of the pipeline: the column x's blocks land at rows 1, 2, 3, ... in rank order. Let's define the landing time of the rank-r block as ℓ_{x,r} and the row it lands at as ρ_{x,r}. We have ρ_{x,r} = r - d(ℓ_{x,r}) where d(t) = number of clears before time t.

Alternative approach: think of the column as a "delay chain". Let's think of the following: consider the sequence of blocks in column x and think of the "time when the k-th block from the bottom of the remaining stack lands at row 1". Hmm.

Let me think about the structure of clears: The clears happen at times C_1 < C_2 < .... After the d-th clear, all columns' stacks shift down by 1 and blocks fall. 

Let's think about what determines C_{d+1}: the max over columns of the time when column x's rank-(d+1) block is at row 1.

For column x: the rank-(d+1) block. Before the (d+1)-th clear, at time C_d, this block is at row ≥ 2 (since the rank-d block is at row 1). After the clear (removal at step C_d + 1), it shifts to row ≥ 1.

Let's think about the column x's block positions over time. Since the block falls at rate 1 and can only be blocked by blocks below, and the blocks below are removed at clears...

New idea: let's think of the column x as having a "virtual floor" that descends? No, the floor is row 1 always. Hmm.

Let's think about it as: at time t, the block of rank r in column x is at row:
p_r(t) = max( 1, max over "obstacle constraints" ).

Let's think about the constraint from the removals: a block can't be below the "current bottom rank". Specifically, at time t, if d(t) clears have happened, then all blocks of rank ≤ d(t) have been removed (at times ≤ t), and blocks of rank > d(t) are all at rows ≥ 1. So the minimum possible row for rank r is 1 if r > d(t).

The binding constraints: block r can't be at row q at time t if there's a block of rank r' < r that is "above" it... 

Let's think about it via the "no-pass" constraint: p_r(t) ≥ p_{r-1}(t) + 1 ≥ ... So p_r(t) ≥ max_{s ≤ r}(p_s^{natural}) hmm.

OK here's a cleaner idea: think of the column's blocks as a sequence and the stack as filling from the bottom. The stack of column x at time t: blocks with ranks in (d(t), ...] that have landed. The landing rule: a block falls at rate 1 until it lands on the stack (row = current stack height + 1) or reaches row 1 (empty stack).

Let's just simulate the column! For column x with k_x blocks, we can compute the landing times if we know the clear times (which are global). Conversely, clear times depend on columns. So we need an iterative/global approach.

Let's think about the whole thing as a global simulation with a priority queue. Hmm, but with N up to 2e5 and up to min k_x clears, maybe it's feasible to simulate.

Alternative: think about the problem from the perspective of "for each column, compute the landing time of each block into row 1", considering the global sync.

Let me look at the structure: Let's define the "row-1 arrival times" for column x: a_{x,1} < a_{x,2} < a_{x,3} < ... where a_{x,j} = time when column x's rank-j block is at row 1.

Claim: a_{x,j} = max(C_{j-1} + 1, (something related to free fall))? Let's think.

At time C_{j-1}, the rank-(j-1) block is at row 1 for every column. So rank-j block is at row ≥ 2. After the (j-1)-th clear at step C_{j-1}+1, the rank-j block is at row ≥ 1.

Consider column x's rank-j block. Its free-fall position at time t: y - t. It lands at row 1 when it has fallen enough and nothing is below.

Let's define u_{x,j} = the time when the rank-j block of column x would be at row 1 if it fell freely the whole time (never blocked): u_{x,j} = y_{x,j} - 1. But it's blocked by the blocks below. Hmm, but those get removed at clears...

Hmm, let's think about the specific structure: the column's blocks are all above the stack. Consider the moment when the stack of column x is empty and stays empty until the next block arrives. Then the next block (rank j) falls freely from its position at that time.

Let me think about the case where a column has blocks spread far apart vs. packed.

I think the key realization: Let's define for each column the sequence of "arrival at row 1" times. Let's think about the constraint: the rank-j block can be at row 1 at time t only if the rank-(j-1) block was removed (at the (j-1)-th clear, i.e., t ≥ C_{j-1}+1) — and also the rank-(j-1) block must have been at row 1 at time C_{j-1} which requires... 

I think the following recursive model works:

Let's define the "state" of column x as: the rank of the next block to land, plus the position of the next block, plus the current stack height. Hmm, complex.

Let me try yet another angle: think about the entire system as a "diagonal wavefront" in the (column, rank) grid. 

Alternative: Let's think about the problem in terms of a global "potential" function. Let's define for each block a value V = Y (its initial row). Consider the "diagonal" transform: for column x rank r, the value is Y_{x,r} - r (the free-fall time to reach slot r). Hmm.

Let's think about the "no-clear" world: rank r lands at row r at time y - r. With clears... 

Insight: In the real world, a block lands at row (r - d) at time L. Consider the mapping: the block's position over time is exactly the same as in the no-clear world until it lands! Because the clear only removes blocks from the bottom, which doesn't affect the falling block's trajectory except it removes the obstacle. Hmm, so the falling block continues falling past where it would have landed in the no-clear world. So its trajectory is: p(t) = y - t (free fall) until blocked. In the real world, the block is blocked at row (r - d) instead of row r. So it lands later. Specifically, the block of rank r lands when its position reaches (r - d). Free fall: y - t = r - d → t = y - r + d. But also it can't land before the block below lands. And also, the block below might be removed, etc.

Hmm, so L_{x,r} ≥ y_{x,r} - r + d where d = number of clears before L. This is a fixed point. Let's think: if d clears happen before the block lands, then L = y - r + d. But d depends on L. Since C_1 < C_2 < ... and each C_d is a max over columns of L_{x,d}, we have consistency issues.

Let's hypothesize: L_{x,r} = max(y_{x,r} - r + d, L_{x,r-1} + 1)? or max(y_{x,r} - r + d, L_{x,r-1})?

Let's test with the earlier example: Column A: Y=[1,2], Column B: Y=[1,100]. C_1 = 0. L_{A,1} = 0, L_{B,1} = 0. At S_1: rank-1 blocks removed. L_{A,2}: y=2, r=2, d=1 → 2-2+1 = 1. Also ≥ L_{A,1} = 0. So L_{A,2} = 1 ✓ (it's at row 1 at S_1). L_{B,2} = 100 - 2 + 1 = 99 ✓.

C_2 = max(1, 99) = 99, but as we discussed, column A has no blocks left, so row 1 isn't full at S_99 → no 2nd clear. So the clear requires that the column actually HAS the rank-r block. So C_r exists iff for all x, k_x ≥ r AND ... hmm, no: even if all columns have rank-r blocks, we need them all to be at row 1 simultaneously, which happens at time max_x L_{x,r}, but we need each column's rank-r block to still be "at row 1" — but columns might have multiple blocks at row 1? No, only one block per column per row. Hmm, but the issue: at time C_r = max_x L_{x,r}, is column x' (with smaller L_{x',r}) still having its rank-r block at row 1? It could have landed at row 1 at L_{x',r} and then... it stays at row 1 until the clear (nothing removes it before). But could it be that the column's rank-r block landed at row 1, and then a later block of the same column lands and pushes... no, blocks don't get pushed up. So once at row 1, the block stays at row 1 until the clear. 

But wait: the earlier issue was that column A had no rank-3 block. In the example, C_2 requires column A's rank-2 block at row 1 and column B's rank-2 block at row 1 at the same time, at time 99. Column A's rank-2 block was removed at the 2nd clear... which hasn't happened. Hmm, in my example: at S_1, rank-1 blocks are removed. At S_2, is there another clear? Row 1 at S_1: both rank-1 blocks were there, so row 1 was full at S_1 → C_1 = 0. Wait I said C_1 = 0 (at S_0, row 1 is full with both columns' Y=1 blocks). Then at S_1 they're removed. Column A's rank-2 block (Y=2) falls to row 1 at S_1. Column B's rank-2 block (Y=100) is at row 99 at S_1. So row 1 at S_1: column A has a block, column B doesn't. So C_2 would be when column B's rank-2 block reaches row 1: at S_99. At S_99, column A has nothing at row 1 (its rank-2 block was removed? No! The 2nd clear hasn't happened, so column A's rank-2 block is still at row 1 since S_1). 

Oh! I made an error. Column A's rank-2 block landed at row 1 at S_1 and stays there (it can't be removed since row 1 isn't full). So at S_99, row 1 has column A's block (rank 2) and column B's block (rank 2) → row 1 full → C_2 = 99. So the 2nd clear happens at S_100, removing both rank-2 blocks. So M = 2 = min k_x. Great, my earlier reasoning was wrong.

OK so C_r = max_x L_{x,r} where L_{x,r} = time when column x's rank-r block reaches row 1, provided it exists (r ≤ k_x). And C_r exists iff min_x k_x ≥ r. So M = min_x k_x. 

So the answer: block A with rank r in its column exists at S_T iff T ≤ C_r. And C_r = max over columns of L_{x,r}.

Now we need L_{x,r} for all columns and ranks. Hmm, that's up to N values total (sum of k_x = N). 

So we need to compute, for each column and each rank, the time at which that block reaches row 1.

Let's derive the formula for L_{x,r}.

Let's think about column x's dynamics. Let's define the sequence L_{x,1} < L_{x,2} < ... (strictly? L_{x,r+1} > L_{x,r} since the rank-(r+1) block is above and must be above the removed rank-r block; at the earliest it's at row 1 at time L_{x,r}+1).

Relation: L_{x,r} ≥ L_{x,r-1} + 1. And L_{x,r} ≥ y_{x,r} - r + d where d = number of clears before L_{x,r}? Hmm, let's re-derive.

Hmm, let's think about the position of the rank-r block over time. Let's think about the "obstacle": the stack of column x. Let h(t) = stack height at time t. The rank-r block lands at row h+1 at some time... 

Let's think about the free-fall: The block's position at time t is p_r(t) = max(r - d(t)?? , y_r - t, ...). Hmm, here's a thought: p_r(t) = max(y_r - t, L_{x,r-1} + 1 - (t - L_{x,r-1}))? That's just max(y_r - t, r'... ). Hmm.

Let's think again: the constraint "the rank-r block can't be below the rank-(r-1) block" gives p_r(t) ≥ p_{r-1}(t) + 1. By induction, p_r(t) ≥ max_{s ≤ r}(p_s(t) + (r - s)). And p_s(t) ≥ 1 always. Hmm, this gives p_r(t) ≥ 1 + (r - s) for any landed s... 

Let's use the "max over lower envelope" formula. For a falling particle blocked by obstacles that themselves fall: p_r(t) = max over s ≤ r of (start position of s minus t) combined with... Since all blocks fall at rate 1 until blocked, the standard formula for "stack of falling particles" is:

p_r(t) = max( y_r - t, max_{s < r} (p_s(t_s^*) + 1) ) hmm.

Let's think about it concretely: the block of rank r falls freely; it stops when it lands. Once it lands at row q at time t, it stays at row q until the block below is removed (at a clear), then it falls again.

So the trajectory: p_r(t) = min over the "landing constraints". Let's define the landing time of rank r: ℓ_r, landing row q_r. Then:
- For t < ℓ_r: p_r(t) = max(y_r - t, [constraints from below]).
- At t = ℓ_r: p = q_r.

The constraint from below: p_r(t) ≥ p_{r-1}(t) + 1. And p_{r-1}(t) is the position of the block below.

Let's just think about what determines when the rank-r block lands. It lands when p_r(t) would exceed the stack top. Specifically, it lands at row (stack height + 1) at the first time when free-fall would take it below that row.

Alternatively: it lands at row q at time t where q = (number of landed blocks below it) + 1, and t = max(y_r - q, ℓ_{r-1}) — where ℓ_{r-1} is the landing time of rank r-1 (since rank r can't land before rank r-1 lands... is that right? rank r lands at row q, which requires rank r-1 to be at row q-1, which requires rank r-1 to have landed at q-1 or be there... rank r-1 lands at row q-1 at time ℓ_{r-1}; then rank r can land at row q at time ≥ ℓ_{r-1}).

Hmm, but careful: rank r-1 might land at a row lower than q-1 first? No, rank r-1 lands once and stays (until removed). Hmm, but rank r-1 could land at row q-1, then be removed... no, removals happen from the bottom.

Hmm, I think there's a subtlety: rank r-1 lands at row q' at time ℓ. Then rank r lands at row q'+1 at time ≥ ℓ. Then if a clear removes rank r-1 (it's at row 1... only if q'=1), then rank r falls to row q'... 

OK let's carefully build the model for a single column, given the global clear times.

Actually, let's simplify: I claim that in a column, the blocks land at rows 1, 2, 3, ... in rank order and each block stays at its row until removed by a clear. Let's verify: rank 1 lands at row 1 at time L_1 (free fall from y_1 to row 1: time y_1 - 1). Rank 2 lands at row 2 at time max(y_2 - 2, L_1)? Since it's blocked by rank 1 at row 1. Then rank 3 at row 3 at time max(y_3 - 3, L_2), etc. So L_r = max(y_r - r, L_{r-1}).

Now when a clear happens: the bottom block (rank d+1 at row 1) is removed and everything shifts down by 1. So now rank d+2 is at row 1, rank d+3 at row 2, etc. But then blocks above might fall further if there are gaps.

Hmm, in the "no clear" model, after rank r lands at row r, is the stack contiguous from row 1 to row r? Yes: ranks 1..r occupy rows 1..r. So no gaps. After a clear removes rank 1, ranks 2..r+1 (landed) occupy rows 1..r. Still contiguous. Then the next block (rank r+2) lands at row r+1.

So: the column's stack is always contiguous from row 1 to h, and blocks land at row h+1.

So the model: given the global clear times, the column's landing times satisfy:
- L_r = max(y_r - ρ_r, L_{r-1} or 0 if ρ_r = 1) where ρ_r = landing row of rank r = (r - d) where d = number of clears before L_r.

Hmm, so L_r = max(y_r - (r - d_r), L_{r-1} if ρ_{r-1} = ρ_r - 1 else ...). Hmm.

Wait: the constraint "L_r ≥ L_{r-1}" — is that always the binding one? If rank r-1 lands at row q at time ℓ, then rank r lands at row q+1 at time ≥ ℓ. And free-fall to row q+1 is at time y_r - q - 1. So L_r = max(y_r - q - 1, ℓ) where q is the landing row of rank r-1. Since q = (r-1) - d_{r-1} and the landing row of rank r is q+1 = r - d_{r-1} + 1, but if a clear happens before rank r lands, then d increases and the landing row decreases. So L_r = max(y_r - (r - d_r), L_{r-1}) with the caveat that if a clear happens between L_{r-1} and L_r, then the constraint changes...

Let's think: suppose rank r-1 lands at row q at time ℓ. If a clear happens at time c (ℓ ≤ c < L_r), removing the bottom block, then rank r-1 (if it was at row 1) is removed and rank r shifts down. Hmm, rank r-1 at row q ≥ 1; if q = 1 then it's removed at the clear and then rank r falls to row 1... 

Ugh, let's simplify: if rank r-1 lands at row q ≥ 2 and then a clear happens, rank r-1 shifts to row q-1. Then rank r (above it) is at row ≥ q. Then rank r falls to land at row q (if it's above q)... 

OK let me think about the whole thing as follows: define for column x, the function P_x(t) = the row of the "top of the stack"... 

Alternatively, let's think about a totally different, cleaner formulation of the entire process:

**Clean formulation**: Consider the "unrolled" timeline. Let's think of the process as: the bottom row fills up. Let's think of each column's blocks in rank order and define the arrival time of rank-j block at row 1 as a_{x,j}. We want a_{x,j}.

Observation: The rank-j block of column x is at row 1 at time a_{x,j}, and a_{x,j} = C_{j-1} + 1 + (extra fall time)? Hmm, no: the block could be at row 1 already before the clear (as in my example where column A's rank-2 block waited at row 1 from S_1 while column B caught up).

Hmm right. So a_{x,j} = the time when the rank-j block first reaches row 1.

Let's define things per column and think about when the column's stack is empty. The stack of column x becomes empty at time = ? After the (j-1)-th clear, the rank-(j-1) block is removed. If the column has no other landed blocks (all higher ranks are in flight), the stack becomes empty. Then the next block falls to row 1.

Let's define e_{x,j} = the time at which column x's stack becomes empty for the j-th time (i.e., after the (j-1)-th clear, if no other blocks are landed). Hmm.

Let me think about it as: a_{x,j} = max(C_{j-1} + 1, f_{x,j}) where f_{x,j} = the time when the rank-j block naturally falls to row 1 given it started falling from its position... 

Hmm, here's the thing: the rank-j block's trajectory is determined by when it's blocked. It's blocked when the stack below it is full. Since the stack below it consists of ranks < j, and those get removed at clears.

Let's think about the "free fall" scenario: if column x's stack is always empty when a block arrives, then each block falls freely from y to row 1, taking y - 1 steps, and a_{x,j} = max(C_{j-1}+1, y_{x,j} - 1)? No — free fall from y_{x,j} reaches row 1 at time y_{x,j} - 1 regardless of when it starts falling. It starts falling at S_0! So it reaches row 1 at time y_{x,j} - 1 unless blocked. So a_{x,j} ≥ y_{x,j} - 1 and a_{x,j} ≥ C_{j-1} + 1 (needs the previous block removed... well, needs the previous block to not be at row 1).

Hmm, so a_{x,j} = max(y_{x,j} - 1, something)? But it can be delayed by blocks below.

Let's think about the delay: the rank-j block is blocked by the rank-(j-1) block. So a_{x,j} ≥ (time when rank-(j-1) block is removed) + 1? The rank-(j-1) block is removed at the (j-1)-th clear (step C_{j-1}+1) and then falls; at S_{C_{j-1}+1} it's removed and the remaining blocks fall one row. So the rank-j block is at row 1 at the earliest at S_{C_{j-1}+1}. Combined with free fall: a_{x,j} ≥ max(y_{x,j} - 1, C_{j-1} + 1).

Hmm, but is that achievable? What if the rank-j block is delayed by an intermediate block? The only blocks below rank j are ranks < j, and they're all removed before... Let's see: at time C_{j-1}+1, ranks 1..j-1 are all removed (each at its clear). So the stack below rank j is empty at that time, unless some block of rank ≥ j has landed. But blocks of rank ≥ j can't land below rank j... they land above. So at time C_{j-1}+1, the stack of column x consists of blocks of ranks ≥ j that had landed. But wait — could a block of rank j+1 land before rank j? No, they can't pass. So no blocks of rank ≥ j have landed... unless rank j itself landed at row 1 earlier and stays.

Hmm, so at time C_{j-1}+1 (just after the (j-1)-th clear and the fall), column x's stack is empty except possibly rank j (which may be at row 1 if it landed there earlier) — no wait, if rank j landed earlier at row 1, then rank j is at row 1 and the stack has 1 block. Hmm, but that means a_{x,j} ≤ C_{j-1}. Right.

So: a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1) if the block hasn't reached row 1 before, else a_{x,j} = (earlier time it reached row 1).

Hmm, let's think recursively: define a_{x,j} = time when rank-j block of column x first reaches row 1. 

Claim: a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1) — but only if the block "wasn't already at row 1 earlier". But if it reached row 1 earlier, then a_{x,j} < C_{j-1}+1. Hmm, when could the rank-j block reach row 1 before the (j-1)-th clear? It requires ranks < j to all be removed, i.e., (j-1) clears to have happened, i.e., time ≥ C_{j-1}. Contradiction with "before C_{j-1}+1"? Hmm, at time C_{j-1}, rank-(j-1) is at row 1 (not yet removed). So rank j can't be at row 1 before C_{j-1}+1. But it could be at row 1 exactly at C_{j-1}+1 (falling in the same step as the removal). So a_{x,j} ≥ C_{j-1}+1 always. And a_{x,j} ≥ y_{x,j} - 1 (free fall). And the claim is a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1).

Hmm wait, but is the free-fall bound right? The rank-j block is blocked from below by ranks < j, which are present until their clears. Since ranks 1..j-1 are removed at clears 1..j-1, and the last one (rank j-1) is removed at step C_{j-1}+1, the rank-j block is free to fall after that. But before that, it might be resting at some row. Its position at time t (for t ≤ C_{j-1}) is ≥ its "resting" position. So its free fall is: it falls from y_{x,j} at rate 1 and is blocked at row (number of landed blocks below + 1). Since it can't go below row 2 before C_{j-1}+1 (as rank j-1 is at row 1 at C_{j-1})... hmm, so the free-fall bound y_{x,j} - 1 might not be achievable if it's blocked earlier — but blocking only makes it higher, not lower. So a_{x,j} ≥ y_{x,j} - 1 holds (it can't be at row 1 before free fall would get it there). And it can't be at row 1 before C_{j-1}+1.

But is a_{x,j} = max(y_{x,j}-1, C_{j-1}+1)? We need: at time max(...), the block is at row 1. Suppose y_{x,j} - 1 > C_{j-1}+1: then the block free-falls to row 1 at time y_{x,j}-1 — but is it blocked? It's blocked by blocks below it, which are at rows 1..(h). For it to be blocked from reaching row 1, there must be a block at row 1 below it... but at time ≥ C_{j-1}+1, the stack below rank j: hmm, rank j-1 was removed at step C_{j-1}+1, and higher ranks haven't landed (can't pass rank j). So the stack below rank j is empty after C_{j-1}+1 (except blocks of rank ≥ j+1 haven't landed). So rank j falls freely from its position at time C_{j-1}+1 to row 1. Its position at time C_{j-1}+1 is max(y_{x,j} - (C_{j-1}+1), 2)... then it falls to row 1 at time max(y_{x,j}-1, C_{j-1}+1). ✓.

Suppose y_{x,j} - 1 ≤ C_{j-1}+1: then the block would have free-fallen to row 1 before, but was blocked (by rank j-1 at row 1 etc.), and after the clear at C_{j-1}+1 it falls one row (or more if needed) — at S_{C_{j-1}+1}, the removal happens then blocks fall one row. The rank-j block was at row ≥ 2 at S_{C_{j-1}}, and free-fall says it's at row ≥ ... hmm, if y_{x,j} - (C_{j-1}+1) ≤ 1, i.e., the block has free-fallen past row 1, then it's blocked at row 2 (by rank j-1 at row 1) at S_{C_{j-1}}, and at S_{C_{j-1}+1} it falls to row 1 ✓. But hold on: what if there are multiple blocks below it that are at rows 2, 3, ... at S_{C_{j-1}}? At S_{C_{j-1}}, the stack is ranks 1..(something) at rows 1..h. Rank j-1 is at row 1?? That contradicts: the block at row 1 is rank (d+1) = rank j (since d = j-1 clears happened, so ranks 1..j-1 removed, and the bottom block is rank j). 

Oh wait, I need to re-index. Let me redo: at time C_d (the d-th clear time), the bottom block of each column has rank d+1. So at C_{j-1}, the bottom block has rank j. So rank j is at row 1 at time C_{j-1}! So a_{x,j} ≤ C_{j-1}.

Hmm! Let's recheck with the earlier example: column A Y=[1,2], column B Y=[1,100]. C_1 = 0. a_{A,2} = 1 (rank 2 reaches row 1 at S_1). And C_1 = 0, so a_{A,2} = C_1 + 1 = 1 ✓. And a_{B,2} = 99. Free fall: y - 1 = 99 ✓, C_1 + 1 = 1. max = 99 ✓.

So at time C_{j-1}, the rank-j block is at row 1 already! Because the bottom block at C_{j-1} has rank j (all ranks ≤ j-1 removed). Wait, is that right? At time C_{j-1}, d = j-1 clears have happened (the (j-1)-th clear time is C_{j-1}, and at state S_{C_{j-1}}, the row is full but not yet removed). Hmm! The (j-1)-th clear removes blocks at step C_{j-1}+1, not before. So at S_{C_{j-1}}, ranks 1..j-2 have been removed and rank j-1 is at row 1 (not yet removed). So the bottom block at S_{C_{j-1}} has rank j-1, not j. Then at S_{C_{j-1}+1}, rank j-1 is removed and everything shifts down, so the new bottom is rank j (if it exists and has landed... it's at row 2 or falls to row 1 in the same step).

OK so: at S_{C_{j-1}+1}, the rank-(j-1) blocks are removed and blocks shift down + fall. So a_{x,j} ≥ C_{j-1}+1 ✓ and a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1)?? Hmm, but hold on: at S_{C_{j-1}+1}, is the rank-j block necessarily at row 1? It's at row ≥ 1 and free fall says it's at row ≥ max(1, y_{x,j} - (C_{j-1}+1)). If y_{x,j} - (C_{j-1}+1) ≤ 1 then free fall gives no constraint beyond row 1. But the block might be at row 3 at S_{C_{j-1}} because it's blocked by rank j-1 at row 2? Hmm, but the stack is contiguous: the blocks below rank j are ranks 1..j-1 at rows 1..j-1 (contiguous), so rank j is at row j at S_{C_{j-1}} (if it's in the stack) — but wait, the stack height at S_{C_{j-1}} might be larger than j-1 if ranks > j landed... no, they can't land below rank j... hmm, they can't land before rank j lands, and rank j is at row j at S_{C_{j-1}} meaning ranks 1..j are in the stack at rows 1..j. So the stack height ≥ j.

So at S_{C_{j-1}}, rank j is at row ≥ j. Then at S_{C_{j-1}+1}: rank j-1 removed, rank j shifts to row j-1, then falls... Hmm, wait, but all blocks shift down by 1 and then fall. Actually the shift-down + fall: the whole column's blocks fall by one row (in one step) since the bottom block is removed. So rank j goes from row j to row j-1 (if it's not free-falling faster). Hmm, but actually blocks in the stack fall only one row in one step (they're contiguous). And a block in flight also falls one row. So the column's blocks all fall one row in the step. So rank j at row j-1 after the step.

Hmm, so a_{x,j} = C_{j-1} + 1 only if rank j was at row 2 at S_{C_{j-1}}? That's not generally true!

Let me redo. At S_{C_{j-1}}, the column's stack has ranks j-1, j, ..., in rows 1, 2, ...? Only if ranks ≥ j have landed. Hmm, but rank j lands at row (stack height + 1) etc. Let's think: at S_{C_{j-1}}, the stack has blocks with ranks j-1, j, j+1, ..., contiguous from row 1 (some may still be in flight above). Rank j-1 is at row 1 (it's the bottom). Rank j is at row 2 if it has landed, else in flight above.

Hmm, so is rank j at row 2 at S_{C_{j-1}}? Not necessarily. E.g., column x with blocks at Y = [5, 100] and another column with blocks at Y = [5, 6]: C_1 = 4 (both columns' rank-1 blocks reach row 1 at time 4). At S_4, column x: rank 1 at row 1, rank 2 (Y=100) at row 96. Column y: rank 1 at row 1, rank 2 (Y=6) at row 2. So C_1 = 4. At S_5: rank-1 blocks removed; column x's rank 2 falls to row 95; column y's rank 2 falls to row 1. So C_2 = 95 (when column x's rank-2 block reaches row 1: y=100, at S_t it's at row 100 - t... let's compute: at S_5 it's at row 95, so at S_99 it's at row 1. Hmm: 100 - 99 = 1 ✓. So C_2 = 99 = y - 1 ✓ (free fall).

So a_{x,j} = max(C_{j-1} + 1, y_{x,j} - 1)? In this example: a_{x,2} = max(5, 99) = 99 ✓. a_{y,2} = max(5, 5) = 5 ✓.

But wait, I need to double check the claim that rank j is at row ≥ 2 at S_{C_{j-1}} and after the clear it can be at row 1 immediately only if it was at row 2. Let me reconsider: at S_{C_{j-1}}, rank j is at row q ≥ 2 (or in flight). At S_{C_{j-1}+1}, the removal happens (rank j-1 removed), then all blocks fall one row: rank j at row q-1. But it may also be that rank j is free-falling and its position is y_j - t which might be higher than q-1... no, position can only be higher than free fall (blocked). Hmm, the position after the step: it falls one row minimum. So at S_{C_{j-1}+1}, rank j is at row ≤ q - 1 + ... hmm, it falls one row: position = min(previous position where previous includes... ). Let's think: the block falls one row in this step (if not blocked below). It's blocked below if the block below is present. After the removal, the block below (rank j-1) is gone, so rank j falls to row q-1 at least. Hmm, but if q is large (rank j in flight at row 50), then after the step it's at row 49, and continues falling freely. So a_{x,j} = the time it free-falls to row 1 = max(y_j - 1, time when it's no longer blocked). It's no longer blocked once rank j-1 is removed AND there's nothing else below... but rank j is the lowest remaining block, so nothing else is below it. So it's unblocked after the (j-1)-th clear. So a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1)? Hmm, but "unblocked after the (j-1)-th clear" — at S_{C_{j-1}+1} the block is at row q-1 where q ≥ 2, so it's at row ≥ 1 and free-falls to row 1 at time max(y_j - 1, C_{j-1}+1 + (q - 2))? Hmm, no: free fall means it's at row max(y_j - t, current row - (t - current time)). Since it's unblocked, it falls freely: it will reach row 1 at time = max(y_j - 1, ...). Hmm, let's see: at time t_0 = C_{j-1}+1 it's at row q-1. It falls at rate 1. It reaches row 1 at time t_0 + (q-2) if that's ≤ y_j - 1 (i.e., free fall would have taken it lower). Hmm, actually: its position at time t is max(q - 1 - (t - t_0), y_j - t) — no! Its position is ≥ free fall position, and it falls at rate 1 at most... it falls exactly at rate 1 when unblocked. So p(t) = (q-1) - (t - t_0) for t ≥ t_0, until it reaches 1. So it reaches row 1 at t_0 + q - 2. But free fall says p(t) ≥ y_j - t; if q - 1 - (t - t_0) < y_j - t for some t, then it's actually blocked (contradiction). Since the block is unblocked, p(t) = max(y_j - t, ...). Hmm, I'm confusing myself.

Let's reconsider: the block is unblocked (nothing below it), so it falls at rate 1 the whole time from the beginning: p(t) = y_j - t until it hits row 1 (or a block). Since nothing below it after the clear, it falls freely from the start: p(t) = y_j - t, reaching row 1 at t = y_j - 1. But before the (j-1)-th clear, it was blocked by blocks below. So its position is higher than free fall. After the clear at C_{j-1}+1, it's at row q-1 where q-1 ≥ y_j - (C_{j-1}+1) (since position ≥ free fall). Then it falls at rate 1 to row 1, reaching row 1 at time (C_{j-1}+1) + (q-1) - 1 = C_{j-1} + q - 1.

Hmm, so a_{x,j} = C_{j-1} + q - 1 where q = position of rank j at S_{C_{j-1}}. But also a_{x,j} ≥ y_j - 1. Note that q - 1 ≥ y_j - (C_{j-1}+1), so C_{j-1} + q - 1 ≥ y_j. Hmm, that gives a ≥ y_j > y_j - 1, contradiction with the earlier claim a = max(y-1, C+1)?

Let's recheck with the example: column x Y=[5,100], column y Y=[5,6]. C_1 = 4. At S_4, column x: rank 1 at row 1, rank 2 at row 96 (y=100, free fall: 100-4=96 ✓ blocked? no, it's in free fall above). So q = 96. Then a_{x,2} = C_1 + q - 1 = 4 + 95 = 99 ✓ = y - 1 = 99 ✓. Good, consistent (since it was in free fall, q - 1 = 95 = y_2 - (C_1+1) exactly).

Another example: column x Y=[5, 6], column y Y=[5, 100]. C_1 = 4. At S_4: column x rank 2 at row 2 (6-4=2 ✓). Column y rank 2 at row 96. C_2 = max over columns of when rank-2 reaches row 1: column x: at S_5 (after removal of rank 1 at step 5), rank 2 falls to row 1 ✓ so a_{x,2} = 5 = C_1+1 ✓. Column y: a_{y,2} = 99. So C_2 = 99. Then M = 2, and blocks exist for T ≤ C_2 for both rank-2 blocks.

Hmm wait, but column x's rank-2 block is at row 1 from S_5 to S_99, that's fine.

So a_{x,j} = max(C_{j-1} + 1 + (q_{x,j} - 2), y_{x,j} - 1) where q is the position at S_{C_{j-1}}. Hmm, but q_{x,j} itself: at S_{C_{j-1}}, where is the rank-j block? It's blocked by the stack below (ranks < j that haven't been removed, i.e., only rank j-1 at row 1 and possibly others? At S_{C_{j-1}}, ranks 1..j-2 have been removed and rank j-1 is at row 1. So the stack below rank j is just rank j-1 at row 1 (plus maybe others? no). Hmm, so rank j is at row 2 if it's landed, or in free fall above.

Wait, that's not right either: at S_{C_{j-1}}, the removed blocks are ranks 1..j-2 — but they were removed at different times (clears 1..j-2). And the stack is contiguous from row 1: the bottom is rank j-1 at row 1. Are there blocks above rank j-1 in the stack? Those would be ranks ≥ j, but they can't have landed before rank j lands, and rank j hasn't landed (it's at row 2 at the earliest, which would mean it landed). Hmm, if rank j landed at row 2 at some earlier time, then the stack is ranks j-1, j at rows 1, 2. Then rank j+1 could land at row 3, etc. So the stack at S_{C_{j-1}} = ranks j-1, j, j+1, ..., contiguous.

So the rank-j block at S_{C_{j-1}} is at row 2 if it has landed, or higher (in flight). And it can't be blocked (nothing between it and rank j-1 at row 1... hmm, actually if it's in flight, it's above row 2 and there's nothing between it and the stack). So its position is max(2, y_j - (C_{j-1}))? Since free fall from y_j: at time C_{j-1}, free-fall position = y_j - C_{j-1}. And it's blocked at row 2 (can't go below 2 since rank j-1 is at row 1). So position = max(2, y_j - C_{j-1}) ✓.

Then at S_{C_{j-1}+1}: rank j-1 removed, rank j falls to row max(1, y_j - (C_{j-1}+1)). Then it's unblocked, so it stays in free fall: a_{x,j} = max(C_{j-1}+1, y_j - 1).

Hmm, but this contradicts the formula a = C_{j-1} + q - 1 when q > 2: C_{j-1} + q - 1 = C_{j-1} + max(2, y_j - C_{j-1}) - 1 = max(C_{j-1}+1, y_j - 1) ✓. Great, consistent.

So a_{x,j} = max(C_{j-1} + 1, y_{x,j} - 1).

Hmm, that's surprisingly simple! But wait, I need to double check the claim that at S_{C_{j-1}}, the rank-j block is at position max(2, y_j - C_{j-1}), i.e., it's blocked only by rank j-1. Is it possible that rank j is blocked by something else? The blocks below rank j are ranks < j. Ranks 1..j-2 have been removed (at clears 1..j-2, all before time C_{j-2} < C_{j-1}). So only rank j-1 remains below. And rank j-1 is at row 1 at S_{C_{j-1}} (it's the bottom block). So yes, rank j is at row ≥ 2 and at most... it falls freely from y_j (it's never blocked above; it's blocked only by rank j-1 which is at row 1 — hmm, wait: rank j-1 is at row 1 only from time a_{x,j-1} onwards. Before that, rank j-1 is higher, and rank j is above it, at a distance. So rank j's position before a_{x,j-1} is just free fall y_j - t. Then at a_{x,j-1}, rank j-1 stops at row 1, so rank j is at row (y_j - y_{j-1}) + 1 at that time... and continues to fall (it's above the floor with nothing below... it falls until it reaches row 2 where rank j-1 is). So rank j lands at row 2 at time max(y_j - 2, a_{x,j-1}).

Hmm, so if rank j lands at row 2 before C_{j-1}, it's at row 2 at S_{C_{j-1}} ✓ (consistent with max(2, y_j - C_{j-1}) since y_j - C_{j-1} ≤ 2 in that case).

Hmm, wait: rank j lands at row 2 at time max(y_j-2, a_{x,j-1}), and a_{x,j-1} ≤ C_{j-1}. So at time C_{j-1}, rank j is at row max(2, y_j - C_{j-1})? If y_j - C_{j-1} > 2, then rank j hasn't landed at row 2 yet (since it would need time y_j - 2 ≥ ... hmm, it lands at max(y_j-2, a_{j-1}); if y_j - 2 > C_{j-1} ≥ a_{j-1}, then it lands at y_j - 2 > C_{j-1}, so at time C_{j-1} it's still in flight at row y_j - C_{j-1} > 2 ✓). If y_j - 2 ≤ C_{j-1}: then it landed at row 2 at time max(y_j-2, a_{j-1}) ≤ C_{j-1} ✓ and is at row 2 at S_{C_{j-1}} ✓. And y_j - C_{j-1} ≤ 2 so max(2, ·) = 2 ✓. 

So a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1).

Hold on, but there's an issue: this assumes that between S_{C_{j-1}} and the fall, the rank-j block isn't blocked. After rank j-1 is removed at step C_{j-1}+1, rank j is unblocked ✓.

But hmm, wait. There's another subtlety: what if rank j-1 hasn't been removed because... no, all clears remove one block from each column.

But here's a subtlety I glossed over: I claimed the block of rank j lands at row 2 at time max(y_j - 2, a_{x,j-1}). But actually the landing might be at row 2 earlier if rank j-1 is at row 1... yes that's what a_{x,j-1} is. OK.

Hmm, but wait. I should double check the case where the column's blocks are such that rank j lands at row 2, then rank j+1 lands at row 3, etc. Then at S_{C_{j-1}}, the stack has ranks j-1, j at rows 1, 2 and the rank-(j+1) block is in flight above. That's consistent.

Now, also I should double check: is C_{j-1} defined as the (j-1)-th clear time, and does the (j-1)-th clear require all columns to have rank-(j-1) blocks? Yes: C_d = max_x a_{x,d}.

So we have the recursion:
- C_0 = 0? Let's define C_0 = -1? Hmm: a_{x,1} = max(y_{x,1} - 1, C_0 + 1) where C_0 = -1 gives a_{x,1} = y_{x,1} - 1 ✓. Or just define a_{x,1} = y_{x,1} - 1 directly.
- a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1) for j ≥ 2.
- C_j = max_x a_{x,j}, for j ≤ min_x k_x.

Let's verify with sample 1:
5 blocks, W=3.
Blocks: (1,1), (1,2), (2,2), (3,2), (2,3).
Columns: col1: Y = [1,2] (k=2); col2: Y=[2,3] (k=2); col3: Y=[2] (k=1).
min k = 1. So only C_1 exists; M = 1.

a_{1,1} = 0, a_{2,1} = 1, a_{3,1} = 1. C_1 = max = 1.

Queries:
1. T=1, A=1: block 1 is (1,1), rank 1 in col 1. Exists iff T ≤ C_1 = 1 → 1 ≤ 1 ✓ Yes.
2. T=1, A=2: block 2 = (1,2), rank 2. M = 1 so rank 2 is never removed → Yes ✓.
3. T=2, A=3: block 3 = (2,2), rank 1 in col 2. T ≤ C_1 = 1? 2 > 1 → No ✓.
4. T=2, A=5: block 5 = (2,3), rank 2 → Yes ✓.
5. T=3, A=4: block 4 = (3,2), rank 1 in col 3 → 3 ≤ 1? No ✓.
6. T=3, A=5: block 5 rank 2 → Yes ✓.

All match Sample 1! 

Let's verify sample 2: 3 blocks, W=2: (1,1), (2,1), (1,2).
Col1: Y=[1,2] (k=2); col2: Y=[1] (k=1). min k = 1.
a_{1,1} = 0, a_{2,1} = 0 → C_1 = 0.
Queries:
1. T=1, A=1: block (1,1) rank 1: T ≤ C_1 = 0? 1 > 0 → No ✓.
2. T=1, A=2: block (2,1) rank 1: No ✓.
3. T=1, A=3: block (1,2) rank 2: M=1, so never removed → Yes ✓.
4. T=2, A=3: Yes ✓.

All match!

Hmm, but wait. I should double-check the reasoning more carefully, especially the claim that all columns lose exactly one block per clear and the rank-removal correspondence. And the formula a_{x,j} = max(y_{x,j}-1, C_{j-1}+1).

Let me test with a slightly more complex scenario by mental simulation. Let's do: W=2, col1: Y=[1,2,3], col2: Y=[1,2,3]. min k = 3.
a_{1,1} = 0, a_{2,1} = 0 → C_1 = 0.
a_{1,2} = max(2-1, 0+1) = 1; a_{2,2} = max(1, 1) = 1 → C_2 = 1.
a_{1,3} = max(3-1, 1+1) = 2; a_{2,3} = 2 → C_3 = 2.
So blocks: col1 rank1 removed after C_1=0 (at S_1), rank2 removed after C_2=1 (at S_2), rank3 removed at S_3.

Simulation: S_0: col1: rows 1,2,3; col2: rows 1,2,3. Row 1 full at S_0 → at S_1, removed, and blocks fall: col1 rank2 (Y=2) now at row 1, rank3 at row 2; col2 same. Row 1 full at S_1 → at S_2: removed, rank3 at row 1. Row 1 full at S_2 → at S_3: removed. ✓ Matches.

Another test: W=2, col1: Y=[1, 5], col2: Y=[3, 4].
a_{1,1} = 0, a_{2,1} = 2 → C_1 = 2.
a_{1,2} = max(5-1, 3) = 4; a_{2,2} = max(3, 3) = 3 → C_2 = 4.
Simulation: S_0: col1 has blocks at rows 1, 5; col2 at rows 3,4. Row 1: col1 has, col2 doesn't. Blocks fall: S_1: col1: rows 0→1... let's track: col1: block A at row 1 (Y=1) stays; block B (Y=5) at row 4. col2: rows 2, 3. S_2: col1: A at 1, B at 3; col2: rows 1, 2. Now row 1 full → C_1 = 2 ✓. S_3: remove row 1 (col1's A, col2's lower block). Then fall: col1: B at row 2; col2: upper block at row 1. Row 1: col2 yes, col1 no. S_4: col1: B falls to row 1 ✓ (a_{1,2} = 4 ✓). Row 1 full → C_2 = 4 ✓. Great.

Now, one more check on the tricky part: the claim that a block of rank j is removed at the j-th clear and thus exists at S_T iff T ≤ C_j. Let's double check the case where a column runs out of blocks: e.g., W=2, col1: Y=[1,2], col2: Y=[1,2]. Then min k = 2. C_1 = 0, a_{1,2} = max(1, 1) = 1, a_{2,2} = 1 → C_2 = 1. So rank-2 blocks exist for T ≤ 1 ✓ (matches my earlier analysis).

Another: W=2, col1: Y=[1], col2: Y=[1]. min k = 1. M = 1. C_1 = 0. Rank-1 blocks removed at S_1. After that, no blocks. ✓.

Another test: W=3, col1: Y=[1,2], col2: Y=[1,100], col3: Y=[2]. 
a_{1,1}=0, a_{2,1}=0, a_{3,1}=1 → C_1 = 1.
a_{1,2} = max(2-1, 2) = 2; a_{2,2} = max(99, 2) = 99; a_{3,2}: doesn't exist (k_3 = 1). So C_2 doesn't exist (col3 has no rank-2 block, so M = 1).
Hmm, but wait: is that right? At S_2, all rank-1 blocks are removed. col1's rank-2 (Y=2) is at row 1 at S_2 (a_{1,2} = max(1, 2) = 2). col2's rank-2 at row 99-ish. col3 has no blocks left. So row 1 is never full again → M = 1 ✓. Good, M = min k_x = 1 ✓.

Now let's think about whether the formula a_{x,j} = max(y-1, C_{j-1}+1) can fail. Potential issue: what if a column's rank-j block lands at row 2 at a time after C_{j-1}? We showed position at S_{C_{j-1}} = max(2, y_j - C_{j-1}), so if y_j - C_{j-1} > 2, it's in flight, and it lands at row 2 at time y_j - 2 > C_{j-1}. But at that time, is the block below it (rank j-1) at row 1? Rank j-1 was removed at step C_{j-1}+1! So at time y_j - 2 > C_{j-1}, the rank-j block falls past row 2 down to row 1 (nothing below it). Hmm! So my formula "it lands at row 2 at time y_j - 2" is wrong in that case; it actually continues to row 1. So a_{x,j} = ... let's see: at S_{C_{j-1}+1}, rank j is at row max(1, y_j - C_{j-1} - 1) and then free-falls to row 1 at time max(C_{j-1}+1, y_j - 1) ✓ consistent with the formula.

Wait, but there's an issue: what if the column has blocks of rank > j that have landed at rows above? They can't land below rank j. Fine.

Another potential issue: what if rank j-1 is NOT removed at the (j-1)-th clear? We claimed each clear removes exactly one block from each column. Yes, since the row is full means every column has a block there.

Hmm, but here's a subtle thing: what if a column has fewer than j-1 blocks... then C_{j-1} doesn't exist. Right, we only consider j ≤ min k.

Another subtlety: What about blocks in flight above the grid? The grid has 10^9 rows and Y ≤ 10^9, T ≤ 10^9. Since blocks never go up, no issue.

Another subtlety: the claim "position of rank-j at S_{C_{j-1}} is max(2, y_j - C_{j-1})" assumes rank j-1 is at row 1 at S_{C_{j-1}} — yes, it's the bottom block. And rank j is above it with nothing in between (blocks between would be ranks in (j-1, j), none). ✓

But hmm, one more: what if rank j-1 lands at row 1 at time a_{x,j-1} = y_{j-1} - 1 which might be > C_{j-1}?? No: a_{x,j-1} ≤ C_{j-1} by definition (C_{j-1} = max over columns). ✓ And the rank-j block lands at row 2 at time max(y_j - 2, a_{x,j-1}) — this holds only if it's blocked by rank j-1 which is at row 1 from a_{x,j-1}. But if y_j - 2 > C_{j-1} ≥ a_{x,j-1}, then rank j-1 is removed before rank j reaches row 2. So the position formula at S_{C_{j-1}} is right (max(2, y_j - C_{j-1})) since it's ≥ 2 always after a_{x,j-1}... hmm, actually before a_{x,j-1}, rank j is at y_j - t which could be > 2 or... at t = C_{j-1} ≥ a_{x,j-1}, rank j-1 is at row 1, so rank j is at ≥ 2. And rank j is at max(2, y_j - C_{j-1}) since it fell freely (never blocked, since the only thing below is rank j-1 which is at row 1 or below). ✓

Great, the formula holds. So the algorithm:

1. Group blocks by column, sort each column's Y values ascending. Rank i in column x = index+1.
2. M = min over columns of k_x (number of blocks). Actually, columns not present in input? W ≤ N and each column... hmm, is every column guaranteed to have at least one block? W ≤ N but it says 1 ≤ X_i ≤ W. It's possible that some column has no blocks! Then M = 0 and no block is ever removed (row 1 can never be full). Let's handle that: if any column has 0 blocks, then M = 0, and all queries are Yes.

Hmm wait, if a column has no blocks, then row 1 is never full, so no blocks are ever removed → all answers Yes. Let's handle k_x = 0 → M = 0.

3. Compute C_j iteratively: C_1 = max_x a_{x,1} where a_{x,1} = y_{x,1} - 1. Then for j ≥ 2: a_{x,j} = max(y_{x,j} - 1, C_{j-1} + 1), C_j = max_x a_{x,j}.

Note: C_j is non-decreasing? a_{x,j} = max(y-1, C_{j-1}+1) ≥ C_{j-1}+1 > C_{j-1}. So C_j ≥ C_{j-1}+1 ✓ strictly increasing.

4. For query (T, A): let x = column of A, j = rank of A in column x (i.e., its position in the sorted list). Answer Yes iff j > M... wait: block of rank j is removed at the j-th clear, which exists iff j ≤ M. So: if j ≤ M: Yes iff T ≤ C_j. Else: Yes.

Hmm, careful: M = min_x k_x. But also M should be capped by... Let's double check that the j-th clear happens for all j ≤ min k_x. The recursion: a_{x,j} = max(y_{x,j}-1, C_{j-1}+1) is finite as long as the rank-j block exists. And C_j = max_x a_{x,j}. For the j-th clear to happen, we need all columns to have a rank-j block at row 1 at time C_j. Each column x with k_x ≥ j has a_{x,j} ≤ C_j finite. So yes, the j-th clear happens iff min_x k_x ≥ j ✓.

So compute C_j for j = 1..M, but M could be up to min k_x which is up to N/W... Actually M = min k_x ≤ N/W roughly, but could be up to N (if W=1). Since sum k_x = N and there are W columns, min k_x ≤ N/W. Computing C_j for j=1..M costs O(M * W) ≤ O(N). Fine.

Actually, we only need C_j for the ranks queried. But computing all up to M is O(N) total anyway (M*W ≤ sum k_x = N). Good.

Wait, M*W ≤ N? M = min k_x, so M*W ≤ sum_x k_x = N ✓.

Hmm, but careful with columns that have no blocks: then M=0 and we compute nothing.

Let me double check the query semantics once more: "answer whether block A_j exists at time T_j+0.5". State S_T is at time T+0.5? Let's re-derive the timeline: At time 0, initial config. At times t=1,2,..., the move happens. So at time T+0.5, the state is after T moves = S_T ✓.

And the removal of the rank-j block happens at move number C_j + 1 (since the row is full at S_{C_j}). So at S_{C_j}, the block is present (row full but not yet cleared). So exists at S_T iff T ≤ C_j ✓ (matches sample 1 query 3: block 3 is (2,2), rank 1 in col 2; a_{2,1} = y-1 = 1; C_1 = max(0, 1, 1) = 1; T=2 > 1 → No ✓).

Now let's also double-check the rank computation: rank of block in its column = number of blocks in the column with smaller Y, plus 1. Since all positions are distinct ✓.

Let me now also sanity check a trickier scenario to make sure the "one block per column per clear" and "a_{x,j} = max(y-1, C_{j-1}+1)" hold.

Scenario: W=2, col1: Y=[1,2,3,4], col2: Y=[1,2,3,4].
a_{1,1}=0, a_{2,1}=0, C_1=0.
a_{.,2} = max(1, 1) = 1 both, C_2 = 1.
a_{.,3} = max(2, 2) = 2, C_3 = 2.
a_{.,4} = max(3,3) = 3, C_4 = 3.
Simulation: S_0: both columns full at rows 1-4. Row 1 full → S_1: remove, fall: rows 1-3. Row 1 full → S_2: rows 1-2. → S_3: row 1. → S_4: empty. ✓ Matches C_4=3: rank-4 blocks exist for T ≤ 3 ✓ (at S_3 they're at row 1, removed at S_4).

Scenario: W=2, col1: Y=[1,2], col2: Y=[1,2,3]. min k = 2. M=2.
a_{1,1}=0, a_{2,1}=0, C_1=0.
a_{1,2}=max(1,1)=1, a_{2,2}=max(1,1)=1, C_2=1.
So rank-2 blocks exist for T ≤ 1. Rank-3 block of col2 exists forever (M=2, rank 3 > M).
Simulation: S_0: col1 rows 1,2; col2 rows 1,2,3. Row 1 full → S_1: remove row1, fall: col1: rank2 at row 1; col2: rank2 at row1, rank3 at row2. Row 1 full at S_1 → S_2: remove, col2: rank3 at row 1. Now row 1: col1 has nothing → not full. So M=2 ✓ and C_2 = 1 ✓ (rank-2 blocks removed at S_2).

Great.

Another scenario to test the formula's subtlety: W=2, col1: Y=[5, 6], col2: Y=[5, 100]. Did that: C_1=4, C_2 = max(max(5,5), max(99,5)) = 99. Let's verify by simulation: S_4: col1: A(Y=5) at row1, B(Y=6) at row 2; col2: C(Y=5) at row1, D(Y=100) at row 96. Row 1 full → C_1 = 4 ✓. S_5: remove A and C; fall: col1: B at row 1; col2: D at row 95. Row 1: col1 yes, col2 no. B stays at row 1 (nothing below, it's at row 1). D falls freely. D reaches row 1 at time t where 100 - t = 1 → t = 99. But wait, is D blocked? Nothing below it in col2. So at S_99, D at row 1 ✓, row 1 full → C_2 = 99 ✓. Formula: a_{2,2} = max(100-1, C_1+1) = max(99, 5) = 99 ✓. a_{1,2} = max(6-1, 5) = 5 ✓.

Now let me consider a potential edge case in the formula: what if a column's rank-j block is still very high and the rank-(j-1) block is removed, but there might be blocks of rank > j in the stack? Impossible as argued.

Another edge: what if two blocks in the same column have the same Y? Not possible (distinct positions).

Another: what if W columns but the input doesn't include some column? Then M = 0, all Yes. Let's handle: k_x = 0 for some x → M = 0 → all queries Yes.

Now let's write the code:

```python
import sys
def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    n = int(data[idx]); idx+=1
    w = int(data[idx]); idx+=1
    cols = [[] for _ in range(w+1)]
    blockcol = [0]*(n+1)
    for i in range(1, n+1):
        x = int(data[idx]); idx+=1
        y = int(data[idx]); idx+=1
        cols[x].append(y)
        blockcol[i] = x
    for x in range(1, w+1):
        cols[x].sort()
    q = int(data[idx]); idx+=1
    # compute M
    M = min(len(cols[x]) for x in range(1, w+1))
    # compute C_j for j=1..M
    C = [0]*(M+2)
    # a_{x,1} = y-1
    prev = -1  # C_0 = -1
    # We'll compute iteratively
    # C[1] = max over x of (cols[x][0]-1)
    # then C[j] = max over x of max(cols[x][j-1]-1, C[j-1]+1)
    #        = max( max_x (cols[x][j-1]-1), C[j-1]+1 )
    for j in range(1, M+1):
        m = 0  # max of (y-1)
        for x in range(1, w+1):
            v = cols[x][j-1] - 1
            if v > m: m = v
        if j == 1:
            C[1] = m
        else:
            C[j] = max(m, C[j-1]+1)
    out = []
    for _ in range(q):
        t = int(data[idx]); idx+=1
        a = int(data[idx]); idx+=1
        x = blockcol[a]
        # rank
        j = bisect.bisect_left(cols[x], Y[a]) + 1
        ...
```

We need Y for each block to compute rank. Let's store ys[i]. Then rank = bisect_left(cols[x], ys[i]) + 1 (since positions distinct, bisect_left gives the index).

Then answer: if j > M: Yes. else: Yes iff t <= C[j].

Complexity: the loop for computing C is O(M*W) ≤ O(N) ✓. Queries O(Q log N) ✓.

Hmm wait, M*W: M = min k_x. sum k_x = N over W columns. min k_x * W ≤ sum k_x = N ✓. So O(N) = 2e5 operations for the C loop. Fine.

But hold on — is M = min k_x correct in all cases? What if a column has k_x blocks but they can't all reach row 1 in sync? We showed a_{x,j} = max(y-1, C_{j-1}+1) is always finite and defined for j ≤ k_x, so all clears happen up to M ✓.

Hmm, but wait. I want to double check one thing: the claim that all columns lose exactly one block at each clear, hence rank-j block removed at j-th clear. Suppose column x has k_x = 1 block and M = 1: after the 1st clear, column x is empty. Fine.

Let me also double check the assumption that a clear requires the ENTIRE bottom row (all W columns) to be filled. Yes: "If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed."

Now, one more consideration: the falling order "For each remaining block, in order from bottom to top". Standard Tetris-like: process bottom to top, each block falls 1 if the cell below is empty. Hmm, "If the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing. Otherwise, move the block one cell downward." Processing bottom-to-top: block at row r moves to row r-1 if row r-1 is empty. Processing bottom to top means the lowest block moves first into the empty cell, then the block above it sees the cell below now occupied → doesn't move. So actually only the lowest block of each contiguous group moves?! Hmm! That's different from all blocks falling simultaneously.

Wait, let's re-read: "For each remaining block, in order from bottom to top, perform the following: If the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing. Otherwise, move the block one cell downward."

Processing bottom to top: consider a column with blocks at rows 5 and 10, and rows 1-4 empty. Process bottom-to-top: block at row 5: cell below (row 4) is empty → moves to row 4. Then block at row 10: cell below (row 9) empty → moves to row 9. So both move one row. OK fine — since we process bottom to top, each block moves into the cell below, which was vacated in the same step? Let's see: block at row 5 moves to row 4. Then block at row 6 (if exists): cell below is row 5, which is now empty (the block moved from 5 to 4) → so it moves to row 5 ✓. So all blocks in a contiguous group move down by one ✓. Same as simultaneous. Good.

But note: within a column only. And in a row, blocks are independent. Fine.

So my model holds: everything falls one row per step (where unblocked).

Hmm, but one thing: the removal happens before the fall, and both in the same time step. ✓ as modeled.

Let me reconsider the very first step: at time t=1 (step 1), first check if the bottom row is full (at S_0), remove, then fall. ✓ consistent.

Now, let me reconsider the definition of C_1 = max_x a_{x,1} where a_{x,1} = y_{x,1} - 1: the state S_{C_1} has row 1 full ✓ and it's the first such state? We need to ensure row 1 isn't full earlier — it becomes full exactly at max ✓.

Now let's also double-check the claim "the block of rank j is at row 1 for the first time at a_{x,j} = max(y_{x,j}-1, C_{j-1}+1)". We need also that rank j can't be at row 1 before C_{j-1}+1: at S_{C_{j-1}}, the bottom block of column x is rank j-1 (assuming j-1 ≥ 1). For j=1: a_{x,1} = y_{x,1}-1, no constraint from clears ✓ (nothing below).

For j ≥ 2: at S_t for t ≤ C_{j-1}, has rank j-1 been removed? Rank j-1 is removed at step C_{j-1}+1. So for t ≤ C_{j-1}, rank j-1 is present. But is it present at row 1? Rank j-1 could be in flight. Hmm, in any case, rank j is above rank j-1, so rank j is at row ≥ 2 as long as rank j-1 is at row ≥ 1 ✓. So rank j can't be at row 1 before S_{C_{j-1}+1} ✓.

But hold on: is it possible that at some time t < C_{j-1}, rank j-1 has been removed by a different mechanism? No.

Also: could the rank-j block be removed early? Only if it's at row 1 during a clear. Since it's at row 1 only from a_{x,j} ≥ C_{j-1}+1, and the j-th clear is at step C_j + 1 where C_j ≥ a_{x,j}, so it's removed at the j-th clear at the earliest ✓. Could it be removed at an earlier clear? It would have to be at row 1 at that clear time. Clears d < j happen at times C_d < C_{j-1}, and at S_{C_d}, rank j is not at row 1 (since rank j-1 ≥ ... hmm, for d < j-1, rank j-1 might not be at row 1 but rank j-1 is above... anyway rank j is above rank (d+1) which is at row 1 at time C_d for d ≤ j-1. Hmm, for d < j-1, the bottom block at S_{C_d} is rank d+1 ≤ j-1 < j, so rank j is above it, at row ≥ 2 ✓. So not removed at earlier clears ✓.

Great, the model is solid.

Wait, one more consideration: the problem says the grid has 10^9 rows, and Y_i ≤ 10^9. A block at row Y falls; no issue with going out of bounds.

Hmm, but there's a subtle thing: "1 ≤ X_i ≤ W" and W ≤ N. Some columns might be empty. Handled.

Let me now write the final code.

```python
import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    w = int(data[pos]); pos += 1
    cols = [[] for _ in range(w + 1)]
    bx = [0] * (n + 1)
    by = [0] * (n + 1)
    for i in range(1, n + 1):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        bx[i] = x
        by[i] = y
        cols[x].append(y)
    for x in range(1, w + 1):
        cols[x].sort()
    M = min(len(cols[x]) for x in range(1, w + 1))
    C = [0] * (M + 2)
    for j in range(1, M + 1):
        m = -1
        for x in range(1, w + 1):
            v = cols[x][j-1] - 1
            if v > m:
                m = v
        if j == 1:
            C[j] = m
        else:
            cj1 = C[j-1] + 1
            C[j] = m if m > cj1 else cj1
    q = int(data[pos]); pos += 1
    out = []
    for _ in range(q):
        t = int(data[pos]); pos += 1
        a = int(data[pos]); pos += 1
        x = bx[a]
        r = bisect_left(cols[x], by[a]) + 1
        if r > M or t <= C[r]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```

The C computation loop is O(M*W) which is ≤ O(N) ✓ but the inner loop with Python's overhead: M*W ≤ 2e5, fine.

Hmm, but wait: M = min len(cols[x]) — computing this is O(W) which could be 2e5, fine.

Hmm, but there's a subtle issue with computing C: it's O(M*W) but M*W ≤ N only if min k_x * W ≤ sum k_x, which is true ✓.

Actually hold on: is min_x k_x * W ≤ sum_x k_x? Yes since each k_x ≥ min. ✓

Let me reconsider performance: reading 2e5 blocks and 2e5 queries with sys.stdin.buffer.read().split() is fine.

One more consideration about the rank: bisect_left(cols[x], by[a]) gives the index of by[a] in the sorted list of column x's Y's (unique), so rank = index+1 ✓.

Let me double check sample 1 again with the code logic:
cols: col1 = [1,2], col2 = [2,3], col3 = [2]. M = 1.
j=1: m = max(1-1, 2-1, 2-1) = 1. C[1] = 1.
Query (1,1): block 1 = (1,1): x=1, r = bisect_left([1,2],1)+1 = 1. r ≤ M=1, t=1 ≤ C[1]=1 → Yes ✓.
Query (1,2): block 2 = (1,2): r = 2 > M → Yes ✓.
Query (2,3): block 3 = (2,2): x=2, r=1 ≤ 1, t=2 > 1 → No ✓.
Query (2,5): block 5 = (2,3): x=2, r=2 > 1 → Yes ✓.
Query (3,4): block 4 = (3,2): x=3, r=1, t=3 > 1 → No ✓.
Query (3,5): r=2 → Yes ✓.

Output matches.

Let me think about whether there might be an issue with the "M" definition when some column has blocks but a clear can't proceed... Already discussed, fine.

Hmm, one more scenario to be extra careful. Let's consider W=2, col1: Y = [1, 3], col2: Y = [2, 4].
a_{1,1} = 0, a_{2,1} = 1 → C_1 = 1.
a_{1,2} = max(3-1, C_1+1=2) = 2; a_{2,2} = max(4-1, 2) = 3 → C_2 = 3.
M = 2.
Simulation: S_0: col1: rows 1,3; col2: rows 2,4. Row1: col1 only.
S_1: col1: rows 1 (stays? block at row 1: it's in the bottom row, does nothing) → stays at row 1; block at row 3 → row 2. col2: row 2→1, row 4→3. So S_1: col1: rows 1,2; col2: rows 1,3. Row 1 full → C_1 = 1 ✓.
S_2: remove row 1 blocks: col1's rank-1 (Y=1), col2's rank-1 (Y=2). Then fall: col1: block at row 2 → row 1. col2: row 3 → row 2. S_2: col1: row 1; col2: row 2. Row 1: col1 yes, col2 no.
S_3: col2's block (Y=4) at row 2 → row 1. S_3: col1: row1, col2: row1 → full → C_2 = 3 ✓.
Formula says C_2 = 3 ✓. 

Now let me also verify a_{1,2} = 2: column 1's rank-2 block (Y=3) reaches row 1 at S_2 ✓ (simulation shows at S_2 col1's block is at row 1) ✓. And a_{2,2} = 3: col2's rank-2 (Y=4) at row 1 at S_3 ✓.

The model is verified.

Edge case: what if M = 0 (some empty column)? Then the loop for j doesn't execute, C = [0]*2, and all queries have r ≥ 1 > M = 0 → Yes ✓.

I think we're good. Let me also handle potential reading issues.

One more potential performance concern: `min(len(cols[x]) for x in range(1, w+1))` with w up to 2e5 → fine.

Final code below.
</thinking>

## Analysis

**Key observations:**

1. Blocks only move vertically, so columns are independent (except for the clearing rule). Within a column, blocks never pass each other, so they stack contiguously from row 1 upward.

2. A row is cleared only when **every** column has a block in it ⇒ **every clear removes exactly one block from every column** (its bottom-most remaining one).

3. Hence, if block $A$ has rank $r$ in its column (sorted by $Y$ ascending), it is exactly the block removed at the $r$-th clear. It exists at time $T+0.5$ (state $S_T$) iff $T \le C_r$, where $C_r$ is the time the $r$-th row becomes full (removal happens on the *next* step).

4. Let $a_{x,j}$ = first time column $x$'s rank-$j$ block sits in row 1. Then
 - $a_{x,1} = Y_{x,1}-1$ (free fall),
 - for $j\ge 2$: the block can't reach row 1 before the previous clear finishes, i.e. $\ge C_{j-1}+1$, and after that block it falls freely ⇒ $a_{x,j} = \max(Y_{x,j}-1,\; C_{j-1}+1)$.
 - $C_j = \max_x a_{x,j}$, and $C_j$ exists iff every column has $\ge j$ blocks, so $M=\min_x k_x$.

(Verification: with $C_0=-1$, sample 1 gives $C_1=1$, matching all six answers; sample 2 gives $C_1=0$, matching all four.)

Cost of computing all $C_j$ is $O(M\cdot W)\le O(N)$ since $M\cdot W\le\sum_x k_x=N$.

```python
import sys
from bisect import bisect_left

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    n = int(data[pos]); pos += 1
    w = int(data[pos]); pos += 1
    cols = [[] for _ in range(w + 1)]
    bx = [0] * (n + 1)
    by = [0] * (n + 1)
    for i in range(1, n + 1):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        bx[i] = x
        by[i] = y
        cols[x].append(y)
    for x in range(1, w + 1):
        cols[x].sort()

    # M = minimum number of blocks in any column (0 if some column empty)
    M = len(cols[1])
    for x in range(2, w + 1):
        lx = len(cols[x])
        if lx < M:
            M = lx

    # C[j] = time row j becomes full (state index); exists for j <= M
    C = [0] * (M + 2)
    for j in range(1, M + 1):
        m = -1
        for x in range(1, w + 1):
            v = cols[x][j - 1] - 1
            if v > m:
                m = v
        if j == 1:
            C[1] = m
        else:
            cand = C[j - 1] + 1
            C[j] = m if m > cand else cand

    q = int(data[pos]); pos += 1
    out = []
    for _ in range(q):
        t = int(data[pos]); pos += 1
        a = int(data[pos]); pos += 1
        x = bx[a]
        r = bisect_left(cols[x], by[a]) + 1
        if r > M or t <= C[r]:
            out.append("Yes")
        else:
            out.append("No")
    sys.stdout.write("\n".join(out) + "\n")

main()
```