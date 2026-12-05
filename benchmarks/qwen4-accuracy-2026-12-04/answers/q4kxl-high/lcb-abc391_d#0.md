<thinking>
Let me think about this problem.

We have a grid with W columns, infinite rows. Blocks fall down. At each time step: if the bottom row (row 1) is completely filled with W blocks, remove them all. Then blocks fall down by 1 if the cell below is empty.

Classic sand/gravity problem. We need to determine, for a query (T, A), whether block A exists at time T+0.5.

Standard approach: process blocks in increasing order of Y. Maintain a "stack" of columns where we track the state. Actually let's think about the classic solution to this problem (AtCoder ABC 314 or similar... Actually this is ABC ... "Falling Blocks"?). Let me recall: This is AtCoder ABC 268 or... Hmm. Let me think: "There is a grid with 10^9 rows and W columns" — this is ABC 305 or... Let's just derive.

Let me think about the dynamics. Blocks fall down; a column has blocks stacking from the bottom. Key insight: consider the "shape" — for each column, the set of occupied cells. Initially blocks are at given positions. The falling process moves everything down until each block rests on the bottom row or on top of another block.

Standard modeling: Since blocks fall to the bottom, we can think of the final "settled" configuration. Let's think about column heights.

Let's think: process blocks in order of increasing Y. Consider a "profile" of the system. Actually, the standard solution:

Think of the state as a sequence of "segments". The key observation: after all blocks settle, the columns' filled counts... Hmm, but blocks are removed in batches when a full bottom row occurs.

Let me think more carefully about the mechanics.

Observation: Consider the process. Each step: first check if row 1 full → remove those W blocks (that removes the blocks and creates a hole of width W... no, actually removes W blocks from row 1, leaving row 1 empty, then everything falls by 1).

Hmm, actually if the entire bottom row is filled, remove all blocks in the bottom row, then all blocks fall one cell down. So the whole configuration shifts down by 1 (with row 1 now empty). Wait, but the blocks in row 1 are removed, so the number of blocks above decreases... Actually all remaining blocks fall by 1, and there's no compensation, so the whole stack loses one layer at the bottom each time a full row is cleared.

Hmm, let me think again: after removal, everything falls by 1 cell. So effectively, the entire stack moves down 1 and loses row 1. That means the configuration above just shifts down.

So the process is like: everything compacts to bottom. Let's think of the configuration as a "staircase" shape? No — gaps can exist? Let's see: after each move step, all blocks fall as far as possible... actually not fully; each step everything falls exactly one cell if possible.

Hmm, at time t+0.5, blocks that can fall have fallen. Let's simulate small cases.

Let me think of the structure: Since blocks only fall, and they fill from bottom, the occupied set in each column is contiguous? Initially blocks can be arbitrary positions (X_i, Y_i). E.g., block at (1,5) with nothing below: at time 1 it moves to (1,4), etc. So at intermediate times, blocks are in free-fall.

Hmm, but consider blocks at (1,5) and (1,2): the gap at rows 3,4 initially. At time 1: block at (1,5)→(1,4)? cell below (1,4) is empty, so yes it moves to (1,4). Block at (1,2): below is (1,1) empty, so moves to (1,1). So at time 1.5, blocks at rows 4 and 1. Gap exists.

So the general configuration is complex. But here's the trick: think of it in a "relative" way — the relative order of blocks in a column is preserved (they fall together, no passing). Also, blocks in different columns never interact except through the bottom-row-clearing rule which is global (all columns).

Key: The clearing rule depends on whether row 1 is entirely filled, i.e., every column has a block at the current bottom row.

Let's define things in terms of "time to settle" and the sequence of clears.

Alternative known approach: This is AtCoder ABC 316 ... hmm. Let me search memory: "grid with 10^9 rows and W columns, N blocks... query whether block A exists at time T+0.5". I believe this is ABC 314 F? No... Let me think it's "AGC"? Or "ABC 293 Ex"? Hmm.

Let's just solve it.

Let me think about the structure of the configuration over time.

Consider the columns. In each column, blocks fall. Let's think of the "free fall" idea: a block falls until it hits the bottom row or a block below it.

Claim: consider the state at time t. Blocks in the same column maintain their relative vertical order and their relative distance except when "compression" happens... Actually compression happens when a lower block stops (resting on bottom or on another block) and the upper block continues falling → distance shrinks.

Hmm, this seems complicated. Let's think of it differently.

Standard trick: Let's think of the "ground level". Let's define a function f(t) which is a step function describing the height profile... Hmm.

Alternative approach: think of the process reversed or think about the "final" answer.

Let me think about the total system. Let me think about when clears happen. Row 1 is full when all W columns have a block at the bottom row simultaneously.

Key insight: Blocks that are "settled" (resting) vs in free fall. Let's think about the moment when a block first can rest.

Hmm, let me think about a cleaner model. Let's consider the configuration as follows: For each column x, let's track a list of blocks (ordered by height). Blocks fall independently within a column, subject to collisions within the column.

Cross-column interaction only via the "full row" clearing.

Let's think about the timeline of events in a single column in isolation: In column x, blocks at heights Y_1 < Y_2 < ... < Y_k. They fall. The bottom block falls to row 1, then the next falls until it's at row 2, etc. Time for column x to fully settle: block j (j-th from bottom) lands at time... it needs to fall Y_j - j cells, taking Y_j - j steps. So the settling time for column x is S_x = max_j (Y_j - j) (for j = 1..k). After that, column x is stable: blocks at rows 1..k, no more movement (unless a global clear happens).

But a global clear shifts everything down and removes a row, and then blocks fall again. Hmm, but after a clear, the configuration in each column is "k blocks stacked with a gap"? Let's see: before the clear, all columns are settled with heights h_x (contiguous stacks? Not necessarily contiguous! A column may have blocks with gaps if... hmm, if column x has blocks that settled, they'd be contiguous from row 1? No: column x settled means each block rests on another. So the blocks in column x are at rows 1, 2, ..., k? Yes: settled means no block can fall, so the set of occupied cells in column x is such that each occupied cell is either row 1 or has an occupied cell below. Since blocks can't pass each other and there are k blocks, occupied rows must be exactly {1,...,k}.

But wait — a global clear happens only when row 1 is full, meaning all columns have a block at row 1, meaning all columns are settled (at least the bottom blocks... hmm, row 1 full means each column has a block at row 1). But other blocks in a column could still be falling. Hmm, but if row 1 is full at time t (before the move at step t+1)... Let's re-read:

"At times t=1,2,…, the blocks are moved according to the following rules:
- If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed.
- For each remaining block, in order from bottom to top: if the block is in the bottom row, or if there is a block immediately below it, do nothing; otherwise move one cell down."

So at each step: first clear (if row 1 full), then all blocks fall one cell (if possible).

Note: after the fall step, all blocks that can fall do fall by 1. But not necessarily fully settled.

Hmm, but here's an important observation: the "bottom row full" condition — after a fall step, does row 1 being full happen only if all columns are settled at the bottom? Not exactly, blocks in free fall can land at row 1.

Let's think about it as: the whole configuration translates? Let's consider a scenario: after a clear, row 1 is empty, and all blocks fall by 1. So relative to the row structure, everything shifts down by 1 and the bottom row loses its W blocks.

Hmm, let me think about the following invariant: at any time, define for each column x the count c_x(t) = number of blocks in column x at time t. And define the "bottom-most occupied row" for each column.

Let's think of the timeline: initially, blocks fall. The first time row 1 becomes full...

Actually, maybe there's a simpler characterization. Let me consider: define the process in terms of "levels". Let me think about the following potential function: for each column x, let b_x(t) = number of empty cells below the lowest block? Hmm.

Let me think about the key insight from editorial. I recall a problem "ABC 316 E"? Hmm. Let me think: I'm fairly confident this is AtCoder ABC 313 or ARC... The phrase "10^100" suggests the process ends? No, blocks never end (they keep falling? no, they settle). Hmm, "At times t=1,2,…,10^100" just to say "forever".

Let me think about the structure directly with careful simulation reasoning.

Let me define things in terms of each column: the blocks in column x fall; think of "time" as steps. The important thing: collisions within a column preserve relative order and the falling is like: the j-th block from bottom (in column x) can be at position p_j(t). The constraint: p_j(t) >= p_{j-1}(t) + 1 and p_j(t) >= 1.

Movement rule: p_j(t+1) = min(p_j(t) - 1, p_{j-1}(t+1) - 1)? Hmm, careful: the update is simultaneous-ish but "in order from bottom to top" — which makes it sequential: process bottom to top; block j moves down if cell below is empty at that moment. Since we process bottom-up, when we process block j, block j-1 has already moved (if it could). So block j moves down iff p_{j-1}(t+1) - 1 >= 1... wait no: block j moves down iff p_{j-1}(t+1) is not immediately... let me redo: block j moves down iff it's not in the bottom row and the cell below (p_j(t) - 1) is empty. The cell below is empty iff there's no block at p_j(t)-1. Block j-1 is at p_{j-1}(t+1) after moving. So condition: p_j(t) - 1 != p_{j-1}(t+1) and p_j(t)-1 >= 1 (not in bottom row means p_j(t) >= 2).

So p_j(t+1) = p_j(t) - 1 if p_j(t) >= 2 and (p_j(t)-1) is not occupied by block j-1's new position, and of course nothing else occupies it (blocks in the same column only).

Hmm, so with bottom-to-top processing: if block j-1 falls, then block j can also fall into the newly vacated cell (if block j-1 moved down by 1, and block j is directly above it...). Hmm, let's test: column with blocks at rows 2 and 4 (block A at 2, block B at 4). Initially (time 0). Step 1: A at 2: not bottom row (2 >= 2), cell below = 1, empty → A moves to 1. B at 4: cell below = 3, empty → B moves to 3. So at time 1: rows 1 and 3. Step 2: A at row 1: bottom row, stays. B at 3: cell below = 2, empty (A is at 1) → B moves to 2. At time 2: rows 1, 2. Settled. Good — so free-fall with compression: B takes Y_j - (index) steps.

So per-column, block j (j-th from bottom) reaches its final position (row j) at time Y_j - j... but is that affected by other columns? Only via global clears.

Now global clears: row 1 becomes full at some time when all columns have a block at row 1. Then at the next step, those W blocks are removed and everything falls by 1.

Hmm wait, careful: "If the entire bottom row is filled with blocks, then all blocks in the bottom row are removed." Then all remaining blocks fall. But do all remaining blocks fall? Only those with empty cell below. After removing row 1 blocks, row 1 is empty, so any block at row 2 will fall to row 1, then a block at row 3 falls to row 2, etc. Actually the processing is bottom-up so a whole stack moves down by 1. Yes: after the clear, all blocks fall by 1 (each block that was at row r >= 2 moves to r-1, since after removal, row 1 is empty and the chain works out: block at row 2 → row 1; block at row 3 → row 2, etc.). Wait, but what about gaps? A block at row 3 with a gap at row 2 falls to row 2, fine. So yes, all blocks shift down by 1.

But wait: could a clear happen when some blocks are in free fall (not settled)? Row 1 full requires all W columns to have a block at row 1. Suppose column 5 has a block at row 1 but another block of column 5 is still falling at row 10. Then the clear removes just the row-1 block. Then everything falls by 1. So the free-falling block continues to fall.

Hmm OK. So the dynamics: it's like a global "ground level" that shifts down over time? Let's define, for each column x, the number of blocks n_x, and think of it in terms of relative positions.

Alternative viewpoint: Since all blocks fall at the same rate (1 per step) unless blocked, and the blockage structure...

Let me think about "how many steps until column x settles": S_x = max_j (Y_j - j). Hmm, but with clears interleaved, it's more complex.

Let me think about the following: define the "level" of the system. Let me think about what happens after the first clear.

Let's think about it via a different lens: think of time as continuous and consider the "bottom" of each column's stack.

Hmm, let's think about this: at any time t, for column x, let's define d_x(t) = the number of "free cells" below the lowest block of column x... Actually let's think about each column's stack as rigid once settled.

Key claim attempt: The configuration at any time is: each column x has a set of blocks; define c_x(t) = number of blocks in column x still alive. The bottom block of column x is at row r_x(t). All blocks below... hmm.

Let me think about the process as follows: Define L(t) = "the row that is currently considered the bottom row of the settled structure"? Hmm, but different columns can have different bottom rows because of free fall differences.

Let's think about the first clear. Before any clear, blocks just fall within their columns. Column x settles at time S_x = max_j (Y_j - j), where j indexes blocks in column x from bottom. At settling, column x has blocks at rows 1..n_x.

The first clear happens at the first step t where (at the start of step t) row 1 is full. Row 1 of column x becomes full (has a block) at time = the time when the bottom block of column x lands at row 1. The bottom block of column x is at row Y_{min} initially and falls to row 1 at time Y_{min} (its own fall time). But wait — after landing at row 1 it stays. So column x has a block at row 1 from time T1_x = Y_min(x) onward (assuming no clears). Hmm, but the bottom block could be blocked by another block below it? No, it's the bottom block, so nothing below. It falls freely to row 1. So yes: column x first has a block at row 1 at time Y_min(x) = the minimum Y in column x.

But careful: if column x is empty (n_x = 0), row 1 can never be full. But W ≤ N and columns could be empty! If some column is empty, then no clear ever happens. Interesting.

So: if any column has no blocks, then no clears ever happen and the answer is: block A (in column X_A) exists at time T+0.5 iff it hasn't been... well, blocks never get removed, so answer is always Yes! Wait, unless... blocks never disappear in that case. Hmm, but is that right? Yes, without clears, all N blocks exist forever.

Hmm wait, but that can't be the full story because the sample has W=3 and all columns non-empty... Let me check sample 1: blocks: (1,1), (1,2), (2,2), (3,2), (2,3). Columns: col1 has blocks at rows 1,2; col2 at rows 2,3; col3 at row 2. All 3 columns non-empty.

Simulate: time 0: 
col1: rows 1,2 (blocks 1 and 2)
col2: rows 2,3 (blocks 3, 5)
col3: row 2 (block 4)

Step 1: no clear (row 1 has blocks only in col1 → not full). Fall: block1 at row1 stays; block2 at row2 → row1 (cell below empty); block3 at row2 → row1; block5 at row3 → row2; block4 at row2 → row1.
Time 1: col1: rows 1,2 (blocks 1,2); col2: rows 1,2 (blocks 3,5); col3: row1 (block 4).
Query 1 (T=1, block 1): Yes ✓. Query 2 (T=1, block2): Yes ✓.

Step 2: row 1 full? col1 row1 ✓, col2 row1 ✓, col3 row1 ✓ → full! Remove blocks 1, 2? No — remove the row-1 blocks: block 1 (col1 row1), block 3 (col2 row1), block 4 (col3 row1). Remaining: block 2 (col1 row2), block 5 (col2 row2). Then all fall by 1: block 2 → row 1, block 5 → row 1.
Time 2: col1: block 2 at row 1; col2: block 5 at row 1; col3: empty.
Query 3 (T=2, block 3): No ✓ (block 3 removed).

Step 3: row 1 full? col3 is empty → no. Fall: nothing moves (both at row 1).
Query 4 (T=2, block 5): Yes ✓.
Query 5 (T=3, block 4): No ✓.

Hmm, sample says query 4 (2 5) → Yes and query 5 (3 4) → No, query 6 (3 5) → Yes. ✓.

Sample 2: 3 blocks, W=2: col1: rows 1,2 (blocks 1,2), col2: row 1 (block 3). Both columns non-empty.
Time 0: col1 rows 1,2; col2 row1.
Query 1 (T=1, block1): simulate step 1: row 1 full? col1 row1 ✓, col2 row1 ✓ → full. Remove blocks 1 and 3. Remaining: block 2 at col1 row 2. Falls to row 1. Time 1: col1 row 1: block 2. Query says No ✓.
Query 2 (T=1, block 2): Yes ✓.
Query 3 (T=1, block 3): No ✓.
Query 4 (T=2, block 3): No ✓.

Hmm, so we need the general algorithm.

Let's think about the general structure. Observations:

1. Within a column, the relative order of blocks is preserved, and blocks in a column all "want" to fall.
2. Clears are global events.

Let me think about the state after each clear. Hmm.

Let's think about the following model: think of each column x as a "tower". Define the tower's blocks and the "gap structure".

Alternative approach: Let's think about the total "fall distance" and use the concept of "the bottom row index over time".

Idea: Let's define for each time t, and each column x, the position of the lowest block. Hmm.

Let me think about a cleaner abstraction: consider "the ground" as a moving thing. Actually, here's a thought: Let's define the process in terms of a global counter of how many rows have been "consumed" at the bottom.

Hmm, let me think about the case where all columns are non-empty and see how the clears proceed.

Let's define the state at time t: for each column x, the set of blocks with positions. Let's think about "settled" columns: a column is settled if its blocks occupy rows 1..n_x contiguously (with no free-fall blocks). Hmm, but blocks are added to the bottom as clears happen?

Hmm wait. Let me reconsider. After a clear, all blocks shift down by 1 and the row-1 blocks are gone. Then, blocks that were at rows 2.. settle at rows 1.. So after a clear, the configuration is shifted down by one row: what was rows 2,3,... becomes 1,2,....

Interesting! So if before the clear the configuration were "column x occupies rows a_x .. a_x + n_x - 1" contiguously... hmm.

Let me think about the first clear time: t_1 = the first time row 1 is full. Row 1 of column x gets a block at time Y_min(x) (the lowest block of column x falls freely to row 1, reaching row 1 at time Y_min(x)) — assuming no other block of column x is below it (it's the lowest) — yes free fall. So t_1 = max_x Y_min(x)? Wait, but is it possible that a column's blocks are not all free-falling to the bottom? The lowest block of column x falls freely to row 1 (nothing below it in that column). It reaches row 1 at time Y_min(x). So row 1 is full at time t_1 = max_x Y_min(x) — provided all columns are non-empty. Hmm, but hold on: could a block be at row 1 earlier and then... no, once at row 1 it stays (unless removed).

So the first clear happens at the start of step t_1 + 1, i.e., at time t_1 (state at time t_1 has row 1 full), and the clear occurs at step t_1+1. So at time t_1 + 0.5, row 1 is full and all blocks still exist.

After the clear: row-1 blocks (one per column, the lowest of each column, since each column has a block at row 1 — could a column have 2 blocks at row 1? No, one cell) are removed. Then all remaining blocks shift down 1.

So: after clear #1 (at step t_1+1): each column x has n_x - 1 blocks, and they're the original ones minus the lowest, at positions shifted down by 1.

Now the second phase: blocks fall again. Let's compute: after clear, column x's blocks are at positions p - 1 where p were positions just before the clear (rows >= 2). Then they fall further.

Hmm, let's think about this differently: the whole system is "shifting down" over time. Let's define a global offset.

Let me define: for column x, let the blocks be at heights Y_1^x < Y_2^x < ... < Y_{n_x}^x (sorted). Free fall: block j would be at Y_j^x - t at time t if unobstructed, and it's at least j (resting). So its position is max(j, Y_j^x - t) — as long as no clears.

With clears: each clear at time c (state at time c) removes a row-1 block from each column and shifts everything down by 1 — which is equivalent to... hmm, the shift down by 1 is the same as one more time step of falling. So after a clear, the effect is: blocks lose 1 (the lowest of each column), and the rest are shifted down by 1 = as if time advanced by 1 extra.

So effectively: define an "effective time" τ(t) = t + (number of clears so far). Then positions are given by: for column x, the j-th block from bottom among the remaining, at position max(j, Y - τ)? Hmm, need care because the removed blocks differ.

Let's formalize. Let's say at "time" t with k clears having occurred, the remaining blocks in column x are: the original blocks minus those removed. Which blocks get removed? At each clear, the lowest remaining block of each column is removed (since it's at row 1... but is it? The lowest remaining block might not be at row 1!).

Hmm, right: row 1 full requires each column to have a block at row 1. The block at row 1 in column x is its lowest remaining block, but only if that block has landed. So the clear requires all columns' lowest remaining blocks to have landed at row 1.

OK here's the model: Let's track, for column x, the number of removed blocks r_x (which will be the same for all columns at any clear? At each clear, exactly one block per column is removed, and all columns must have a block at row 1, so yes, at each clear each column loses exactly one block; hence r_x = r for all x, where r = number of clears so far).

So at the time of the r-th clear, each column x has n_x - r blocks remaining (the top ones, since the lowest r are removed).

Now, the question: at what times do clears happen, and what's the position of each block at a given time?

Let's define things in terms of "effective descent". Consider a block at column x, sorted position j (1-indexed from bottom) in the original column. Before any clear, its position is max(j, Y_j - t). After r clears, we want its position.

Let's think: after the first clear, the surviving blocks in column x are the original blocks j = 2..n_x. Before the clear (at time t_1), block j was at position max(j, Y_j - t_1). After removing the row-1 blocks and shifting down: block j (j>=2) is at max(j, Y_j - t_1) - 1. Then at times after, it falls further: at time t (t >= t_1+1), position = max(j-1, max(j, Y_j - t_1) - 1 - (t - t_1 - 1)) = max(j-1, Y_j - t_1 - 1 - t + t_1 + 1) = max(j-1, Y_j - t).

So after the first clear, block j (j >= 2) is at position max(j-1, Y_j - t). Nice.

Let's verify inductively: suppose after r clears, block j (with j > r, i.e., survived) is at position max(j - r, Y_j - t) for t >= t_r + 1 (where t_r is the time of the r-th clear). Then the next clear: when is row 1 full? Row 1 of column x gets a block when max(n_x - r, ...) hmm. The lowest surviving block in column x is block j = r+1, at position max(1, Y_{r+1} - t). It's at row 1 when Y_{r+1} - t <= 1, i.e., t >= Y_{r+1} - 1. So row 1 is full at time t_{r+1}' = max over x of (Y^{(x)}_{r+1} - 1) where Y^{(x)}_{r+1} is the (r+1)-th lowest block in column x (if column x has at least r+1 blocks; if not, no more clears).

Then at step t_{r+1}' + 1, the clear happens: each column loses its lowest surviving block, and everything shifts down by 1.

Check the formula after clear r+1: block j (j > r+1) before clear at time T = t_{r+1}' was at max(j - r, Y_j - T); after shift: max(j-r, Y_j - T) - 1. Then at time t >= T+1: position = max(j - r - 1, max(j-r, Y_j - T) - 1 - (t - T - 1)) = max(j - r - 1, Y_j - T - 1 - t + T + 1) = max(j - r - 1, Y_j - t). ✓.

Great, so the formula holds: after r clears, at time t (t >= t_r + 1), block j in column x (j > r) is at position max(j - r, Y_j - t). Hmm, but we need to be careful about the exact validity ranges, and about whether the "position" formula is correct given that the formula max(j-r, Y_j - t) assumes free fall from the shifted start. Let me double check with the example.

Sample 1: columns: col1: Y = [1,2] (blocks 1,2); col2: Y = [2,3] (blocks 3,5); col3: Y = [2] (block 4).

n = 2, 2, 1. r=0: block j at max(j, Y_j - t).
t_1 = max over columns of (Y_1^{(x)} - 0)? Hmm, from my derivation: row 1 is full at time t where all columns have a block at row 1: block j=1 in column x at position max(1, Y_1 - t) = 1 iff t >= Y_1 - 1. So t_1 = max_x (Y^{(x)}_1 - 1) + 1 = max_x Y_1^{(x)}. With Y_1 = 1, 2, 2 → t_1 = 2. ✓ (we computed clear at step 3, i.e., state at time 2 has row 1 full). Good.

So t_r' (the time row 1 is full for the r-th clear, 1-indexed) = max_x (Y^{(x)}_r - (r-1)) where Y^{(x)}_r is the r-th lowest block in column x. Let me recompute: from the induction, row 1 full at time t where max(r, Y_r - t) = 1 requires... hmm, position max(r, Y_r - t) = 1 iff r = 1 and Y_1 - t <= 1, i.e., t >= Y_1 - 1. Hmm, but after r-1 clears, the lowest surviving block is j = r, at position max(r - (r-1), Y_r - t) = max(1, Y_r - t) = 1 iff t >= Y_r - 1.

So the r-th clear happens when t >= max_x (Y^{(x)}_r - 1), i.e., at time T_r = max_x (Y^{(x)}_r - 1), and the clear occurs at step T_r + 1.

Hmm wait, but this requires Y^{(x)}_r to exist for all x (all columns have at least r blocks). If some column has fewer than r blocks, no more clears.

Let's double check with sample 1: r=1: Y^{(x)}_1 = 1, 2, 2 → T_1 = max(0,1,1) = 1?? But we computed the clear at step 3 (state at time 2). Contradiction. Let me recheck.

Hmm, I think I messed up. Let me redo: before any clear, block j in column x is at position max(j, Y_j - t) (this is for t >= 0; at t=0, position = max(j, Y_j) = Y_j since Y_j >= j... yes since Y_j >= j as blocks are distinct positive rows and j-th smallest is <= Y_j). Hmm, Y_j >= j always. So at t=0 the formula gives Y_j ✓.

Row 1 of column x has a block iff min over surviving blocks of position = 1. With r = 0: lowest block j=1 at max(1, Y_1 - t) = 1 iff Y_1 <= t + 1 iff t >= Y_1 - 1. For column 1: Y_1 = 1 → t >= 0. Column 2: Y_1 = 2 → t >= 1. Column 3: Y_1 = 2 → t >= 1. So t_1 = max = 1?? But we simulated: at time 1, col1 rows {1,2}, col2 rows {1,2}, col3 row {1}. So row 1 IS full at time 1! Indeed: at time 1, block 3 (col2) and block 4 (col3) are at row 1. So the clear occurs at step 2, not step 3!

Let me redo the simulation:
Time 1: col1: blocks 1 (row1), 2 (row2); col2: blocks 3 (row1), 5 (row2); col3: block 4 (row1).
Step 2: row 1 full → remove blocks 1, 3, 4. Remaining: block 2 (col1 row2), block 5 (col2 row2). They fall: block2 → row1, block5 → row1.
Time 2: col1 row1: block 2; col2 row1: block 5; col3: empty.

That matches what I had for time 2 (I made an error in the step numbering but the result at time 2 is the same). OK so T_1 = 1 and the clear is at step 2. Then query 3 is (T=2, block 3) → block 3 removed at step 2, so at time 2.5 it's gone → No ✓. Good.

So the formula: r-th clear happens at time T_r = max_x (Y^{(x)}_r - 1)?? Let me redo this with the induction properly.

After r-1 clears, at time t >= T_{r-1} + 1: block j (j > r-1, surviving) in column x is at position max(j - (r-1), Y_j - t).

The lowest surviving block is j = r, at position max(1, Y_r - t) = 1 iff t >= Y_r - 1.

Hmm, for sample: r=1, column 2: Y_1 = 2, so t >= 1. Column 1: Y_1 = 1 → t >= 0. So T_1 = 1. And formula max_x (Y^{(x)}_1 - 1) = max(0, 1, 1) = 1 ✓.

But then for r=1 we need the condition to be t >= T_0 = 0 too, and T_1 = 1 >= 0 ✓. Generally, T_r must be increasing: T_r = max_x (Y^{(x)}_r - 1), and Y^{(x)}_r > Y^{(x)}_{r-1}, so T_r >= T_{r-1} + 1? Since max_x Y^{(x)}_r >= max_x Y^{(x)}_{r-1} + 1 → T_r >= T_{r-1} ✓ (strictly T_r >= T_{r-1}, and since integers, T_r >= T_{r-1}... hmm we need T_r > T_{r-1}: max_x Y^{(x)}_r >= ... hmm, max over x of Y^{(x)}_r, each Y^{(x)}_r >= Y^{(x)}_{r-1} + 1, so max_x Y^{(x)}_r >= max_x (Y^{(x)}_{r-1} + 1)? No: max_x Y^{(x)}_r >= Y^{(x*)}_r for any specific x*, and Y^{(x*)}_r >= Y^{(x*)}_{r-1} + 1. Taking x* = argmax of Y^{(x)}_{r-1}: max_x Y^{(x)}_r >= Y^{(x*)}_{r-1} + 1 = max_x Y^{(x)}_{r-1} + 1. ✓ So T_r >= T_{r-1} + 1.)

Hmm OK but wait, I need to double check the claim "position = max(j - r, Y_j - t)" more carefully, particularly regarding whether the intermediate fall times work out (the block must be able to fall freely). The derivation used the induction with one clear; let me trust it but verify with a slightly more complex example later.

But there's a subtlety: the formula position = max(j - r, Y_j - t) holds for t >= T_r + 1 (after the r-th clear). For t in [T_{r-1}+1, T_r], we use position = max(j - (r-1), Y_j - t) with r-1 clears.

Also, we need: is the block alive? Block j in column x survives clears 1..r iff j > r, i.e., the number of clears so far r < j. So block A (with sorted index j in its column) is alive at time t iff the number of clears that have occurred by time t is < j.

Hmm, but also there's the possibility that the column runs out of blocks: if column x has n_x blocks, then after n_x - 1 clears... wait, at each clear, each non-empty column loses one block. If a column has fewer than r blocks... Let's define R = max number of clears possible = min_x n_x (the minimum count over all columns; if some column is empty, R = 0). Because after r clears, column x has n_x - r blocks, which must be >= 0 for all x, and a clear can happen only if all columns have at least 1 block. Actually the clear condition requires each column to have a block at row 1, so each column non-empty. So R = min_x n_x clears maximum. And the (r+1)-th clear happens iff all columns have >= r+1 blocks and T_{r+1} = max_x (Y^{(x)}_{r+1} - 1) is well-defined.

So: define for each column x (non-empty), the sorted list of Y's. Define the "clear times" C_r = max_x (Y^{(x)}_r - 1) for r = 1, ..., R where R = min_x n_x.

Then at time t, the number of completed clears is: number of r such that the clear at step C_r + 1 has already happened, i.e., C_r + 1 <= t, i.e., C_r < t. Hmm: the clear happens during step C_r + 1, which transforms state at time C_r into state at time C_r + 1. So at time t (i.e., t + 0.5), the number of clears that have occurred is #{r : C_r + 1 <= t} = #{r : C_r <= t - 1}.

Since C_r is increasing in r, this is just: the largest r with C_r <= t-1, i.e., r_max(t) = min(R, #{r: C_r <= t-1}).

Block A (with index j = rank of Y_A in its column, 1-indexed from bottom) is alive at time t iff r_max(t) < j, i.e., r_max(t) <= j - 1.

Hmm wait, but I should double check the claim about positions again — actually we only need aliveness, so we need the number of clears. But the number of clears depends on when row 1 is full, which depends on the positions... which we derived by induction. Let me double check the induction more carefully, particularly the case where a column has blocks that haven't settled.

Potential issue: the formula position = max(j - r, Y_j - t) might exceed reality? Let's test a potential issue: after a clear, a column's lowest surviving block might be "high up" (not yet at row 1) and thus the next clear is delayed. The induction handled that: T_r = max_x(Y^{(x)}_r - 1).

Hmm, wait. There's a subtlety in the induction step: I claimed after the r-th clear, positions are max(j-r, Y_j - t) for t >= T_r + 1. The derivation: at time T_r (state), block j is at max(j - (r-1), Y_j - T_r) — but this requires j > r-1 ✓ (j >= r since it survived clear r-1... hmm, block j survives clear r-1 iff j > r-1 i.e. j >= r). Then the clear removes the row-1 blocks: but which blocks are at row 1? Only the lowest surviving block of each column (j = r), provided it's at row 1 — which is guaranteed at time T_r by the definition of T_r (T_r >= Y^{(x)}_r - 1 for all x, so max(1, Y^{(x)}_r - T_r) = 1 ✓). Other blocks at row 1? A column could have another block at row 1? No, one cell one block. But could a block at row 1 be a non-lowest block? If block j = r is at row 1, no block below it in that column survives... but could a higher block be at row 1? No, they're above block r. OK so exactly one block per column at row 1 ✓.

Then shift down: block j → max(j - r + 1, Y_j - T_r) - 1. Then free fall for (t - T_r - 1) more steps, but capped: it falls until it reaches row (j - r): position = max(j - r, max(j-r+1, Y_j - T_r) - 1 - (t - T_r - 1)) = max(j - r, Y_j - T_r - 1 - t + T_r + 1) = max(j - r, Y_j - t) ✓ (since max(j-r+1, Y_j - T_r) - 1 - (t - T_r - 1) = max(j-r, Y_j - T_r) - t + T_r = max(j - r, Y_j - t)). ✓

Great, the formula holds. But one more check: free fall — does the block actually fall freely each step? The block below it in the column: block j-1 at position max(j-1-r, Y_{j-1} - t). We need block j's position > block j-1's position + 1... Actually free fall means block j moves down each step until it hits. Let's check: block j at position p = max(j-r, Y_j - t), block j-1 at q = max(j-1-r, Y_{j-1} - t). We need p - q >= 1, i.e., p > q. Since Y_j > Y_{j-1} (strictly, distinct positions and j > j-1 → Y_j > Y_{j-1}), and j - r > j - 1 - r:
- If p = j - r and q = j-1-r: p - q = 1 ✓.
- If p = j-r, q = Y_{j-1} - t: p - q = j - r - Y_{j-1} + t; hmm, we need >= 1. Since p = j - r <= Y_j - t (as p is the max... wait p = max so p >= Y_j - t). Hmm: if p = j - r, then j - r >= Y_j - t, so j - r - Y_{j-1} + t >= Y_j - Y_{j-1} >= 1 ✓.
- If p = Y_j - t and q = j-1-r: p - q = Y_j - t - j + 1 + r >= Y_j - Y_{j-1} >= 1 ✓ (since p = Y_j - t >= j - r).
- If both free: p - q = Y_j - Y_{j-1} >= 1 ✓.
Good, so blocks never collide, consistent.

Also, we need block j to fall one cell per step when above its resting position — that's the rule ✓, and when at rest at row j - r it stays ✓.

Hmm, but wait: there's an issue. The formula max(j-r, Y_j - t) is only valid for t >= T_r + 1, but what about within the interval? Let's re-examine: For t in [T_{r-1} + 1, T_r] the position is max(j - (r-1), Y_j - t) for j > r-1. That's from the induction. ✓. And at t = T_r, row 1 is full but the clear happens at the next step. So the state at time T_r + 0.5 is after r-1 clears (clear r happens at step T_r+1, i.e., between time T_r + 0.5 and T_r + 1).

Hmm, careful with the query semantics: "answer whether block A_j exists at time T_j+0.5". So the state is after T_j steps have been applied (steps 1..T_j). A clear scheduled at step C_r + 1 is applied at step C_r + 1. So at time T + 0.5, the number of clears applied = #{r : C_r + 1 <= T} = #{r : C_r < T} = #{r : C_r <= T - 1}. ✓ as I said.

Now, let me double check with sample 1: columns sorted: col1: [1,2]; col2: [2,3]; col3: [2]. R = min n_x = 1 (col3 has 1 block). So only 1 clear possible.

C_1 = max_x (Y^{(x)}_1 - 1) = max(1-1, 2-1, 2-1) = 1.

Query (T, A):
- Query 1: T=1, block 1: block 1 is col1, rank 1 (Y=1). Clears applied = #{r: C_r <= 0} = 0. Block 1 alive iff 0 < rank=1 → Yes ✓.
- Query 2: T=1, block 2: rank 2, clears=0 → Yes ✓.
- Query 3: T=2, block 3: col2 rank 1 (Y=2). Clears = #{r : C_r <= 1} = 1 (C_1 = 1 <= 1). Alive iff 1 < 1 → No ✓.
- Query 4: T=2, block 5: col2 rank 2 (Y=3). Clears = 1 < 2 → Yes ✓.
- Query 5: T=3, block 4: col3 rank 1. Clears = #{C_r <= 2} = 1. 1 < 1 false → No ✓.
- Query 6: T=3, block 5: rank 2 > 1 → Yes ✓.

Sample 1 fully verified.

Sample 2: col1: [1,2] (blocks 1,2), col2: [1] (block 3). R = min = 1. C_1 = max(1-1, 1-1) = 0.
- Query 1: T=1, block 1 (col1 rank 1): clears = #{C_r <= 0} = 1 (C_1 = 0 <= 0). 1 < 1 false → No ✓.
- Query 2: T=1, block 2 (col1 rank 2): 1 < 2 → Yes ✓.
- Query 3: T=1, block 3 (col2 rank 1): No ✓.
- Query 4: T=2, block 3: No ✓.

Sample 2 verified.

Now, edge cases:
- If some column is empty: R = 0, no clears ever, all blocks alive forever → all "Yes".
- If some column has 1 block: R = 1, only one clear possible (after that, that column is empty, so row 1 can't be full again).

Hmm wait, careful: after the clear, that column has 0 blocks. Then no more clears. But could there be a scenario where a column runs out and then... no, columns only lose blocks. ✓.

But hold on — what about the constraint that C_r must be defined and increasing, and that R = min_x n_x. Let's double check: the r-th clear requires all columns to have at least r blocks. If min n_x = R, then clears 1..R can happen (each requires all columns to have >= r blocks ✓ for r <= R). And after R clears, some column is empty, so no more.

But also: does the r-th clear actually happen for all r <= R? Yes, because time goes to infinity and T_r is finite (Y values <= 10^9).

So the algorithm:
1. Read blocks, group by column, sort Y ascending, assign rank.
2. If any column in 1..W is empty → answer all "Yes".
3. Else compute C_r = max_x (sorted_col_x[r-1] - 1) for r = 1..R, where R = min_x n_x. Note: total work = sum over columns of n_x <= N... but we only need the first R entries per column, and R <= n_x for all x. So sum over columns of min(R, n_x) = R * W <= N... wait, R*W <= sum n_x = N since R <= n_x for each x. So work is O(N) ✓.

Wait, careful: R = min_x n_x, so R * W <= sum_x n_x = N ✓. 

4. C_r is increasing in r (proved above). So for a query (T, A) with rank j: count of r <= R with C_r <= T-1. Binary search in the C array (which is sorted increasing), then answer Yes iff count < j.

Let me double-check the monotonicity proof: shown T_r >= T_{r-1} + 1 using the same argmax. Actually we showed max_x Y^{(x)}_r >= max_x Y^{(x)}_{r-1} + 1 hence C_r >= C_{r-1} + 1 ✓. Good, so C is strictly increasing → binary search works.

Hmm, but wait. I want to double check the whole model once more with a trickier example, especially the interaction where a column's blocks don't settle before another clear.

Let me construct: W=2. Column 1: blocks at rows 1, 100. Column 2: block at row 5.
Sorted: col1: [1, 100], col2: [5]. R = 1. C_1 = max(1-1, 5-1) = 4. So clear at step 5.

Simulate:
t=0: col1 rows {1,100}; col2 {5}.
Steps 1-4: col1: row 1 stays (block A at row 1); block B at 100 falls to 99, 98, ..., at t=4 B is at 96. col2: block C at 5 → falls to 4,3,2,1 at t=4.
t=4: col1 {1, 96}, col2 {1}. Row 1 full ✓ (T_1 = 4 ✓ since C_1 = 4 means state at time 4 has row 1 full).
Step 5: clear: remove block A (col1 row1) and C (col2 row1). Remaining: B at col1 row 96 → falls to 95.
t=5: col1 {95}, col2 {} . 

Formula: block B is col1 rank 2, after 1 clear: max(2-1, 100 - 5) = 95 ✓. 

Now a case where two clears happen: W=2. col1: [1, 2], col2: [1, 2]? Then R = 2. C_1 = max(0, 0) = 0, C_2 = max(2-1, 2-1) = 1.
Simulate: t=0: col1 {1,2}, col2 {1,2}. Row 1 full at t=0 → clear at step 1: remove both row-1 blocks; remaining: col1 {2}, col2 {2} → fall to row 1. t=1: col1{1}, col2{1}. Row 1 full → clear at step 2: remove both. t=2: everything empty.
Formula: after clear 1 (t >= C_1 + 1 = 1): block j (j>1) at max(j-1, Y_j - t): block at Y=2, j=2: max(1, 2-1) = 1 ✓ at t=1. Block j=1 removed ✓. After clear 2 (t >= C_2 + 1 = 2): blocks with j > 2 — none. ✓.

Another test: W=2, col1: [3], col2: [1,2]. R=1. C_1 = max(3-1, 1-1) = 2. So clear at step 3.
Simulate: t=0: col1{3}, col2{1,2}. 
Step 1: row1: col2 has block at row 1, col1 doesn't → not full. Fall: col1: 3→2; col2: block at 1 stays (bottom row), block at 2 → 1 (below is empty since block at row 1 is... wait, order: bottom to top. Block at row 1 is in the bottom row → do nothing. Block at row 2: cell below is row 1, occupied → do nothing. So col2 stays {1,2}.
t=1: col1 {2}, col2 {1,2}.
Step 2: row 1: col2 has block, col1 doesn't → not full. Fall: col1: 2→1. col2: {1,2} unchanged.
t=2: col1 {1}, col2 {1,2}. Row 1 full ✓.
Step 3: clear → remove col1's row-1 block and col2's row-1 block. Remaining: col2's block at row 2 → falls to row 1.
t=3: col1 {}, col2 {1}.
Formula: C_1 = 2, clear at step 3 ✓. Block col2 rank 2 (Y=2): after 1 clear: max(1, 2 - 3) = 1 ✓.

Great.

Now let me think about whether there might be an issue with the formula regarding "the block at row 1 must be the lowest surviving block of the column" — we established this ✓.

Hmm, but here's a subtle thing I want to re-examine: the initial phase. At t=0, the formula says block j is at max(j, Y_j) = Y_j ✓ (since Y_j >= j). And the fall is free. But is the free fall correct in the initial phase? Block j falls until it rests at row j, which takes Y_j - j steps. And the formula max(j, Y_j - t) reaches j at t = Y_j - j ✓. And the induction I did shows blocks don't collide ✓.

Hmm, but hold on. There's a subtlety about the bottom-to-top processing order and whether blocks in free-fall can "chain". Consider a column with blocks at rows 1 and 2 and 5. Block at 5 falls to 4,3,... At t=3: blocks at 1,2,2?? No: let's simulate: t=0: {1,2,5}. Step 1: bottom-up: block at 1: bottom row, stays. Block at 2: below is 1, occupied → stays. Block at 5: below 4 empty → moves to 4. t=1: {1,2,4}. So the upper block falls one per step until it rests on top: it reaches row 3 at t=2 ✓ (max(3, 5-2) = 3 ✓).

OK so within a column, the j-th block from the bottom falls one cell per step until it reaches row j (relative to the current stack). But is the "block below" always settled? What if block j-1 is still falling and block j is right above it... we showed they don't collide, and the dynamics: block j falls one cell per step (as long as the cell below is empty, which it is since block j-1 is at least 1 below). Hmm, but what if block j is at rest position j - r and block j-1 is still falling? Can that happen? Block j at rest position j-r means it's resting on block j-1 which must be at position j-r-1... hmm. Actually the formula max(j-r, Y_j - t) with the fact that Y_{j-1} < Y_j means block j-1's resting is reached earlier. Fine, consistent.

Wait, actually there's still a question about the bottom-to-top ordering and the case where a block below moves down and the block above follows in the same step. In my column formula, does that happen? If block j-1 is at position p and falls to p-1, then block j at p+1... its cell below is p, which is now empty (block j-1 moved) → so block j moves to p as well. That's consistent with the formula max(j-r, Y_j - t) if both are in free-fall: they both decrease by 1 ✓. Yes, consistent.

But here's the thing: what if block j-1 is at its resting position (j-1-r) and block j is at j-r+1? Then block j cannot move (block below occupied). ✓ Formula: block j stays at j-r ✓.

Alright, I'm fairly confident about the model. But let me reconsider one more time whether the clear condition could also involve... hmm, "If the entire bottom row is filled with blocks" — the bottom row is row 1, fixed. Yes.

Wait, but actually there's a subtlety: what if row 1 is full at time T but also... no. Fine.

Hmm, one more consideration: what if a column's blocks include a block that is at row 1 but the column's lowest surviving block hasn't landed? Impossible: the lowest surviving block is the one that lands first in that column.

Hmm, hold on. Actually wait. Let me reconsider: is it true that within a column, the lowest surviving block reaches row (1) first? The lowest surviving block is index j=r (after r-1 clears), at position max(1, Y_r - t). Yes, other blocks are above it. ✓

OK now, another important check: the initial condition Y_j >= j. Since blocks in a column are at distinct rows >= 1, the j-th smallest is >= j ✓.

Now let me also handle the case where W > number of distinct columns used (empty column) → answer all Yes. Note constraint says W <= N but columns can be empty.

Hmm, wait. Let me reconsider the problem statement: "There is a grid with 10^9 rows and W columns." and "1 <= X_i <= W". So all blocks are within the grid.

Also Y_i <= 10^9 and the grid has 10^9 rows — blocks never fall out of the grid (they fall down, so they stay within rows 1..10^9) ✓.

Now let's also double check: could a clear happen "simultaneously" with the removal making row 1 not full? No.

Let me now write the code.

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    idx = 0
    N = int(data[idx]); idx+=1
    W = int(data[idx]); idx+=1
    cols = [[] for _ in range(W)]
    xs = [0]*N
    ys = [0]*N
    rank = [0]*N
    for i in range(N):
        x = int(data[idx]); idx+=1
        y = int(data[idx]); idx+=1
        cols[x-1].append(y)
    # check empty columns
    for x in range(W):
        if not cols[x]:
            out = b"Yes\n" * int(data[idx])  # Q
            sys.stdout.write(...)
            return
    for x in range(W):
        cols[x].sort()
        # assign ranks: need to map block index to rank
    ...
```

Hmm, I need to assign ranks to blocks. Since blocks in a column are at distinct Y's, I can sort the list of (y, index) pairs per column.

Let me do: for each column, create list of (y, i), sort by y, then rank[i] = position+1.

Then compute R = min(len(cols[x])), and C[r] = max over x of (cols[x][r] - 1) for r in 0..R-1.

Efficient computation: since we need max over x of cols[x][r], we can build arrays. R*W <= N, so a loop over r and x is fine: total N operations. But in Python, that's fine (2*10^5).

Actually, computing it with lists: C = [max(col[r] for col in cols) - 1 for r in range(R)] — that's R*W <= N operations but with generator overhead; fine.

Alternatively, since each column is sorted, we could compute element-wise max. Let's just do:

```python
C = []
for r in range(R):
    m = cols[0][r]
    for x in range(1, W):
        if cols[x][r] > m:
            m = cols[x][r]
    C.append(m - 1)
```

That's R*W <= N = 2e5 operations. Fine.

Then for each query (T, A): j = rank[A]; k = number of r in [0, R-1] with C[r] <= T-1 = bisect_right(C, T-1); answer "Yes" if k < j else "No".

Wait, but I should double check: the number of clears applied at time T is #{r : C_r <= T - 1}. And since C is strictly increasing, bisect_right(C, T-1) gives that count ✓ (count of elements <= T-1).

Block A alive iff count < rank[A], i.e., count <= rank[A] - 1.

Let me double check: block A with rank j is removed at the j-th clear (it's the lowest surviving block after j-1 clears, and it gets removed at clear j). It's alive at time T+0.5 iff fewer than j clears have been applied, i.e., count <= j-1 ✓.

Now, edge case: R could be... at least 1 if all columns non-empty. Since W <= N and all W columns non-empty, R >= 1 ✓.

Let me also double check the empty-column case: if any column is empty, then row 1 can never be full → no clears → all blocks exist forever → all Yes.

Let me now also verify the model with a brute force mentally on a random small case... Actually, let me write a brute force in my head? Better: let me reason about a case with different column lengths and see.

Test: W=2, col1: [1, 3], col2: [2, 4]. R=2. C_1 = max(0, 1) = 1. C_2 = max(3-1, 4-1) = 3.
Blocks: col1: block a (Y=1, rank1), block b (Y=3, rank2); col2: block c (Y=2, rank1), block d (Y=4, rank2).

Simulate:
t=0: col1{1,3}, col2{2,4}. Row1: col1 has, col2 doesn't → no clear.
Step1: col1: a at row1 stays; b at 3 → 2. col2: c at 2 → 1; d at 4 → 3.
t=1: col1{1,2}, col2{1,3}. Row 1 full ✓ (C_1=1 ✓).
Step2: clear → remove a (col1 row1), c (col2 row1). Remaining: b at col1 row2 → 1; d at col2 row3 → 2.
t=2: col1{1: b}, col2{2: d}. 
Formula check: block b: rank 2, after 1 clear, t=2: max(2-1, 3-2) = 1 ✓. Block d: max(1, 4-2) = 2 ✓.
Step3: row1: col1 ✓, col2 ✗ → no clear. Fall: b stays at 1; d: 2→1.
t=3: col1{1: b}, col2{1: d}. Row 1 full ✓ (C_2 = 3 ✓).
Step4: clear → remove b and d. t=4: empty.
Formula: after 2 clears, blocks with rank > 2 — none ✓.

Queries: (T=1, block a): count = #{C_r <= 0} = 0 → 0 < rank 1 → Yes ✓ (a is alive at t=1 ✓).
(T=2, block a): count = #{C_r <= 1} = 1 → 1 < 1 false → No ✓.
(T=3, block b): count = 1 → 1 < 2 → Yes ✓.
(T=3, block d): Yes ✓. (T=4, block b): count = #{C_r <= 3} = 2 → No ✓.

The model works.

Now let me think again about whether there might be an issue when a column has blocks but the "bottom row full" condition could be satisfied with a block that is in free-fall passing through row 1... no, a block that reaches row 1 stops there.

Hmm, wait. Actually there's one more subtle thing: the problem says "For each remaining block, in order from bottom to top, perform the following: If the block is in the bottom row, or if there is a block in the cell immediately below it, do nothing." — the order matters if multiple blocks in a column could move. As discussed, bottom-to-top means the lower one moves first, then the upper one can follow into the vacated cell. Our formula assumes both fall simultaneously in free-fall, consistent ✓.

But hmm, what about a chain effect where the bottom-to-top order lets more blocks fall than my formula predicts? E.g., blocks at rows 2 and 3 in a column (with nothing below): Step 1: block at 2 → 1 (bottom row now occupied). Block at 3: below is 2, now empty → moves to 2. So {1, 2}. My formula: block ranks 1,2 with Y=2,3: max(1, 2-1)=1, max(2, 3-1)=2 ✓. Good.

Another: blocks at rows 1 and 2 and the bottom-to-top rule: block at 1 in bottom row → stays. Block at 2: below occupied → stays. ✓.

Alright. Now let's also handle potential huge values: T up to 1e9, C values up to 1e9 - fine in Python.

Now, one more consideration about reading input efficiently. N, Q up to 2e5. Use sys.stdin.buffer.read().split().

Let me write the final code:

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    pos = 0
    N = int(data[pos]); pos += 1
    W = int(data[pos]); pos += 1
    cols = [[] for _ in range(W)]
    xs = [0]*N
    ys = [0]*N
    rank = [0]*N
    for i in range(N):
        x = int(data[pos]); pos += 1
        y = int(data[pos]); pos += 1
        cols[x-1].append((y, i))
    Q = int(data[pos]); pos += 1
    
    # check empty
    for c in cols:
        if not c:
            sys.stdout.write("\n".join(["Yes"]*Q) + "\n")
            return
    
    R = min(len(c) for c in cols)
    C = [0]*R
    for c in cols:
        c.sort()
        for r in range(R):
            rank[c[r][1]] = r + 1
    for r in range(R):
        m = cols[0][r][0]
        for c in cols[1:]:
            v = c[r][0]
            if v > m:
                m = v
        C[r] = m - 1
    
    out = []
    for _ in range(Q):
        T = int(data[pos]); pos += 1
        A = int(data[pos-1]) # careful
        ...
```

Let me write it cleanly:

```python
    out = []
    for _ in range(Q):
        T = int(data[pos]); A = int(data[pos+1]); pos += 2
        j = rank[A]
        k = bisect_right(C, T-1)
        out.append("Yes" if k < j else "No")
    sys.stdout.write("\n".join(out) + "\n")
```

Complexity: rank assignment loop is sum over columns of R = R*W <= N ✓. The max computation similarly ✓. Queries O(log R) each ✓.

Actually, computing max per r: the inner loop over W columns for each r — R*W <= N = 2e5 ✓.

Hmm, but actually there might be an issue: R*W <= N only if all W columns non-empty (which we checked) ✓ since R <= len(col) for each column, so R*W <= sum len = N ✓.

Alternatively, a faster way: use a list of column Y-lists and compute via zip/transpose. But it's fine.

Let me reconsider performance: building cols with tuples, sorting W lists... total O(N log N) ✓.

One optimization: instead of tuples, use a flat encoding: y * (N+1) + i, then sort integers, then decode. But let's keep it simple; N=2e5 is small.

Actually, sorting tuples with N=2e5 total elements is fine.

Let me reconsider the empty-column early exit: need Q read before. Let me read Q first (after N lines of blocks) — order: N W, then N lines, then Q, then Q lines. ✓

Let me now write the final solution.

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); W = int(data[p+1]); p += 2
    cols = [[] for _ in range(W)]
    for i in range(N):
        x = int(data[p]); y = int(data[p+1]); p += 2
        cols[x-1].append(y * 200001 + i)   # encode; but Y can be up to 1e9, i up to 2e5
    Q = int(data[p]); p += 1
    out = []
    empty = False
    for c in cols:
        if not c:
            empty = True
            break
    if empty:
        sys.stdout.write("Yes\n" * Q)
        return
    ...
```

Encoding: y * 200001 + i where i < N <= 2e5, so use multiplier M = 200001 (or N+1). Sorting integers is faster. Then decode: i = v % M, y = v // M. Let me just use M = 1 << 18 (262144) and shift: v = (y << 18) | i. Then y = v >> 18, i = v & 262143. Since i < N <= 2e5 < 262144 ✓ and y >= 1 so no negative issues.

Let me write:

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    p = 0
    N = int(data[p]); W = int(data[p+1]); p += 2
    cols = [[] for _ in range(W)]
    for i in range(N):
        x = int(data[p]); y = int(data[p+1]); p += 2
        cols[x-1].append((y << 18) | i)
    Q = int(data[p]); p += 1
    for c in cols:
        if not c:
            sys.stdout.write("Yes\n" * Q)
            return
    for c in cols:
        c.sort()
    R = min(len(c) for c in cols)
    rank = [0]*N
    for c in cols:
        for r in range(R):
            rank[c[r] & 262143] = r + 1
    C = []
    col0 = cols[0]
    for r in range(R):
        m = col0[r] >> 18
        for c in cols[1:]:
            v = c[r] >> 18
            if v > m:
                m = v
        C.append(m - 1)
    res = []
    ap = res.append
    for _ in range(Q):
        T = int(data[p]); A = int(data[p+1]); p += 2
        if bisect_right(C, T-1) < rank[A]:
            ap("Yes")
        else:
            ap("No")
    sys.stdout.write("\n".join(res) + "\n")

main()
```

Hmm, `for c in cols[1:]` creates a slice each iteration — minor. Let me restructure: 

```python
    C = [0]*R
    for r in range(R):
        m = 0
        for c in cols:
            v = c[r] >> 18
            if v > m:
                m = v
        C[r] = m - 1
```

This is R*W <= 2e5 iterations ✓.

Actually, a potentially faster approach: since each column is sorted, we can compute for each r the max across columns by zipping. But let's keep simple.

Hmm, one concern: `min(len(c) for c in cols)` fine.

Another micro-optimization for queries: parse all ints at once. E.g., convert the query section with map(int, ...). Let's do:

```python
    qs = data[p:]
    # pairs
    for k in range(Q):
        T = int(qs[2*k]); A = int(qs[2*k+1])
```

That's fine, or use list(map(int, data[p:])) then iterate. Let's do that for speed:

```python
    arr = list(map(int, data[p:]))
    for k in range(0, 2*Q, 2):
        T = arr[k]; A = arr[k+1]
```

OK.

Let me reconsider whether the answer might need care about "at time T+0.5" when T is such that a clear occurs exactly... We covered: clears applied at times C_r + 1 <= T.

Hmm, let me reconsider one more time the possibility that the number of clears could differ due to the "row 1 full" check happening before the fall in each step. At step t: check row 1 full (based on state at time t-1), then clear, then fall. So state at time t = fall(clear(state at time t-1)) if row 1 was full in state t-1.

In my model: at state time T_r (row 1 full), the clear happens during step T_r+1 → state at time T_r+1 reflects the clear. So at time T+0.5, clears applied = #{r: C_r + 1 <= T} ✓ as computed.

Hmm, but careful: what if T_r + 1 == T_{r+1}? Then at state time T_r+1, row 1 is full again (T_{r+1} = T_r + 1), and the next clear happens at step T_r + 2. Consistent with the formula: clear r+1 applied when T >= C_{r+1} + 1 = T_{r+1}+1 ✓.

Good.

Now, another thought: is it possible that at time T_r, row 1 is full but ALSO... no issue.

Let me also consider: what if W columns but some column has blocks only appearing... all columns have blocks at time 0 (non-empty case). ✓

Let me also consider the case where the same column has Y values and R >= 1 but C[0] could be 0 → clear at step 1 → at time 1.5, one clear applied. Query with T=1: count = #{C_r <= 0} includes C_0 = 0 ✓.

I think we're good. Let me also think about whether the formula for C_r = max_x(Y^{(x)}_r - 1) is right in the case where a column's r-th block "rests" — e.g., a column whose blocks are all stacked at the bottom already. Example: col1: [1,2] with 2 blocks, col2: [1] with 1 block. R=1. C_0 = max(0, 0) = 0. After the clear at step 1: col1 has {2} → falls to row 1; col2 empty. So one clear, then col1 has a block at row 1 but col2 empty → no more clears ✓ (R=1).

Another test: col1: [1,2,3], col2: [1,2,3], W=2, R=3. C = [max(0,0), max(1,1), max(2,2)] = [0,1,2]. Clears at steps 1,2,3. Simulate: t=0: both columns {1,2,3}: row1 full → clear at step 1: remove both row-1 blocks, remaining {2,3} each → fall to {1,2}. t=1: {1,2} each. Row1 full → clear at step 2: remove → {2} each → falls to {1}. t=2: {1} each. Row1 full → clear at step 3: remove → empty. t=3: empty ✓. Matches C=[0,1,2] ✓ (clears at steps 1,2,3).

Great.

Now let me write the final code carefully.

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); W = int(data[1])
    cols = [[] for _ in range(W)]
    idx = 2
    for i in range(N):
        x = int(data[idx]); y = int(data[idx+1]); idx += 2
        cols[x-1].append((y << 18) | i)
    Q = int(data[idx]); idx += 1
    out = sys.stdout
    for c in cols:
        if not c:
            out.write("Yes\n" * Q)
            return
    for c in cols:
        c.sort()
    R = min(len(c) for c in cols)
    rank = [0]*N
    for c in cols:
        for r in range(R):
            rank[c[r] & 262143] = r + 1
    C = [0]*R
    for r in range(R):
        m = -1
        for c in cols:
            v = c[r] >> 18
            if v > m:
                m = v
        C[r] = m - 1
    res = []
    ap = res.append
    rest = data[idx:]
    for k in range(Q):
        T = int(rest[2*k]); A = int(rest[2*k+1])
        ap("Yes" if bisect_right(C, T - 1) < rank[A] else "No")
    out.write("\n".join(res) + "\n")

main()
```

Wait: careful with the shift 18 bits: i ranges 0..N-1 with N <= 2*10^5 = 200000 < 262144 = 2^18 ✓.

Edge: if Q lines... fine.

Hmm, one more consideration: the problem says "1 ≤ W ≤ N" so W <= N. And empty columns are possible when W < number of distinct X used... yes.

Let me double check the "Yes\n" * Q writing when Q lines — fine.

Let me reconsider the inner loops performance: `for r in range(R): for c in cols: ...` — R*W <= N = 2e5, so at most 2e5 iterations ✓. Rank assignment similar ✓.

Actually, we could speed up rank assignment: for each column, enumerate sorted list: `for r, v in enumerate(c[:R]): rank[v & mask] = r+1`. That's cleaner and avoids the range. Let me use that.

Similarly for C: use `for r in range(R): m = max(c[r] for c in cols) >> 18` — generator overhead but fine (2e5 total).

Let me finalize:

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); W = int(data[1])
    cols = [[] for _ in range(W)]
    idx = 2
    for i in range(N):
        x = int(data[idx]); y = int(data[idx+1]); idx += 2
        cols[x-1].append((y << 18) | i)
    Q = int(data[idx]); idx += 1
    for c in cols:
        if not c:
            sys.stdout.write("Yes\n" * Q)
            return
    for c in cols:
        c.sort()
    R = min(len(c) for c in cols)
    mask = (1 << 18) - 1
    rank = [0] * N
    for c in cols:
        r = 0
        for v in c[:R]:
            rank[v & mask] = r + 1
            r += 1
    C = [0] * R
    for r in range(R):
        m = 0
        for c in cols:
            v = c[r] >> 18
            if v > m:
                m = v
        C[r] = m - 1
    res = []
    ap = res.append
    for k in range(idx, idx + 2*Q, 2):
        T = int(data[k]); A = int(data[k+1])
        ap("Yes" if bisect_right(C, T - 1) < rank[A] else "No")
    sys.stdout.write("\n".join(res) + "\n")

main()
```

This looks good. Let me trace sample 1 through the code:
N=5, W=3. blocks: (1,1)→col0: (1<<18)|0; (1,2)→col0: (2<<18)|1; (2,2)→col1: (2<<18)|2; (3,2)→col2: (2<<18)|3; (2,3)→col1: (3<<18)|4.
col0 sorted: [(1<<18)|0, (2<<18)|1] → Y = [1,2]
col1 sorted: [(2<<18)|2, (3<<18)|4] → Y = [2,3]
col2 sorted: [(2<<18)|3] → Y = [2]
R = 1. rank: block0→1, block1→2, block2→1, block4→2, block3→1.
C[0] = max(1,2,2) - 1 = 1.
Queries: (1,1): bisect_right([1], 0) = 0 < rank[1]=1 → Yes ✓.
(1,2): bisect_right([1],0)=0 < 2 → Yes ✓.
(2,3): bisect_right([1],1)=1 < rank[3]=1? No → No ✓.
(2,5): 1 < rank[5]=2 → Yes ✓.
(3,4): bisect_right([1],2)=1 < rank[4]=1? No → No ✓.
(3,5): 1 < 2 → Yes ✓.
All ✓.

Now, hmm, let me reconsider whether there's a subtlety I'm missing about blocks falling out of the grid or the grid having exactly 10^9 rows — irrelevant.

Wait, I want to reconsider one thing: the problem says the grid has 10^9 rows. Blocks fall down. Rows are indexed from the bottom. So row 1 is the bottom. Fine.

Hmm, but one thing to double-check: is my claim about which blocks get removed at a clear correct when a column has multiple blocks and the lowest one is at row 1 — yes, only one block per column at row 1.

But hold on! What if a column's blocks are NOT contiguous and a block at row 1 belongs to... no, only the lowest surviving block can be at row 1.

Hmm, but wait: could there be a scenario where the lowest surviving block of a column is NOT at row 1 but another block of that column is at row 1? Impossible by ordering.

Now, let me reconsider a potential subtlety in the induction: I assumed that between clears, each block falls exactly one row per step until reaching max(j-r, Y_j - t). Let me re-derive from scratch for the interval after clear r:

At time T_r + 1 (after the clear at step T_r+1), block j is at position max(j-r+1, Y_j - T_r) - 1. For free fall to continue, each subsequent step reduces by 1 until reaching j - r. The formula max(j-r, Y_j - T_r) - 1 - (t - T_r - 1) = max(j-r, Y_j - t) ✓, valid while above j-r.

But: is it valid that the block reaches exactly j-r? At time t where Y_j - t = j - r, i.e., t = Y_j - j + r, the block stops ✓.

One more check: could the block reach below j-r? No.

OK. I'm also slightly worried about whether the clear time T_r is correct when the r-th block of some column rests at row 1 before... yes fine.

Let me also handle a potential edge: what if R = 0? That only happens if some column is empty, handled by early return. ✓

Let me also think about a potential subtle issue: the constraint "1 ≤ W ≤ N" but what if W > number of non-empty columns → early return "Yes" for all. ✓

Final code it is. Let me also consider reading performance with 2e5 blocks + 2e5 queries: fine.

One more improvement: avoid the per-query int() calls in a Python loop — it's 4e5 int conversions, fine.

I'll finalize.
</thinking>

## Analysis

**Key modeling insight.** Within a column, sort blocks by height: $Y^{(x)}_1 < Y^{(x)}_2 < \dots$. A block never passes another in its column, and each step every block falls exactly one cell unless blocked. So (before any clear) the $j$-th block from the bottom sits at $\max(j,\ Y^{(x)}_j - t)$.

**Clears.** A clear removes exactly the lowest surviving block of *every* column (that's the only one that can be on row 1) and shifts everything down one cell — which is equivalent to one extra unit of "fall time".

Induction: after $r$ clears, at time $t$ the $j$-th original block ($j>r$) is at $\max(j-r,\ Y^{(x)}_j-t)$. The lowest surviving block $j=r$ is on row 1 exactly when $t \ge Y^{(x)}_r - 1$, so

$$C_r=\max_x\big(Y^{(x)}_r-1\big)$$

is the time the row-1 becomes full, and clear $r$ is *executed* at step $C_r+1$. One can prove $C_1<C_2<\dots$, so the sequence is sorted (binary search). Clears stop after $R=\min_x n_x$ of them.

**Answer.** At time $T+0.5$ the number of executed clears is $\#\{r: C_r \le T-1\}$ (a prefix count via `bisect_right`). Block $A$ with rank $j$ in its column is removed exactly by clear $j$, so it exists iff `count < j`.

If any column is empty, row 1 can never be full ⇒ no clears ⇒ all answers are `Yes`.

Since $R\cdot W \le N$, computing all $C_r$ costs $O(N)$.

```python
import sys
from bisect import bisect_right

def main():
    data = sys.stdin.buffer.read().split()
    N = int(data[0]); W = int(data[1])
    cols = [[] for _ in range(W)]
    idx = 2
    for i in range(N):
        x = int(data[idx]); y = int(data[idx + 1]); idx += 2
        cols[x - 1].append((y << 18) | i)
    Q = int(data[idx]); idx += 1

    # if some column is empty -> row 1 can never be full -> no clears ever
    for c in cols:
        if not c:
            sys.stdout.write("Yes\n" * Q)
            return

    for c in cols:
        c.sort()

    R = min(len(c) for c in cols)
    mask = (1 << 18) - 1

    rank = [0] * N
    for c in cols:
        r = 0
        for v in c[:R]:
            rank[v & mask] = r + 1
            r += 1

    # C[r] = max over columns of (r-th lowest Y) - 1   (strictly increasing in r)
    C = [0] * R
    for r in range(R):
        m = 0
        for c in cols:
            v = c[r] >> 18
            if v > m:
                m = v
        C[r] = m - 1

    res = []
    ap = res.append
    br = bisect_right
    for k in range(idx, idx + 2 * Q, 2):
        T = int(data[k]); A = int(data[k + 1])
        if br(C, T - 1) < rank[A]:
            ap("Yes")
        else:
            ap("No")
    sys.stdout.write("\n".join(res) + "\n")

main()
```

**Verification on the samples**

Sample 1: columns $[1,2],[2,3],[2]$, $R=1$, $C=[1]$. Ranks: block1→1, block2→2, block3→1, block4→1, block5→2. Queries give Yes, Yes, No, Yes, No, Yes ✔

Sample 2: columns $[1,2],[1]$, $R=1$, $C=[0]$; ranks: 1→1, 2→2, 3→1 ⇒ No, Yes, No, No ✔