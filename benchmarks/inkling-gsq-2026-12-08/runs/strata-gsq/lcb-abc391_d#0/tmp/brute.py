import random

def simulate(N, W, blocks, T_max):
    # blocks: list of (x, y), 1-indexed
    cols = [[] for _ in range(W+1)]
    for idx,(x,y) in enumerate(blocks):
        cols[x].append((y, idx))
    for c in range(1, W+1):
        cols[c].sort(key=lambda t: t[0])
    state = [list(c) for c in cols]  # list per column of (y, idx)
    alive = [True]*N
    results = {}  # (time, idx) -> exists
    for t in range(1, T_max+1):
        # step
        # check bottom row full
        full = True
        for c in range(1, W+1):
            if len(state[c])==0 or state[c][0][0] != 1:
                full = False
                break
        if full:
            # remove row-1 blocks
            for c in range(1, W+1):
                y, idx = state[c].pop(0)
                alive[idx] = False
        # process bottom to top within each column
        for c in range(1, W+1):
            new_state = []
            for i, (y, idx) in enumerate(state[c]):
                # cell below: if i>0, row = state[c][i-1][0]-1? No: cell below is row y-1.
                # blocked if there is a block in the cell immediately below (same column, row y-1)
                # After movement of lower blocks this step, cell below may be empty.
                # Process bottom to top: lower blocks already moved.
                # Track current occupied rows
                pass
            # do proper simulation
            # simpler: compute new positions with stack logic
            new_rows = []
            for i, (y, idx) in enumerate(state[c]):
                below_empty = False
                # cell below: row y-1, is it occupied by a lower block's new position?
                # lower blocks moved this step; we compute sequentially
                # keep set of occupied rows in this column after processing upper ones removed later
                # Let's do with a fresh approach: we track occupied cells after each move
                # Simpler: iterate and track last known new row
                new_rows.append(y)  # placeholder
            # redo cleanly:
            occupied = set()
            # process bottom to top; lower blocks move first
            # but state only has current rows; need lower blocks' final rows
            # Let's track per column with a list of (y, idx) and process in order
            new_list = []
            occupied_rows = set()
            # We need cell below empty: check after lower moved
            # Do it iteratively: maintain list of final positions this step
            final_positions = []
            # iterate bottom to top; each block decides based on current cell below
            # cell below of block i is row y-1 in ORIGINAL state; but lower block may have moved
            # To be correct, use original state rows + tracking lower moves
            # Proper:
            state_rows = [y for y, idx in state[c]]
            final = []
            for i, (y, idx) in enumerate(state[c]):
                # cell below is row y-1
                cell_below_occupied = False
                # lower blocks (processed already this step): their final positions
                if i > 0:
                    # if any lower final position == y-1, occupied
                    if final and final[-1] == y-1:
                        cell_below_occupied = True
                # also blocks in same column processed this step... but lower blocks are i-1 which were finalized
                # bottom row case:
                if y == 1:
                    final.append(1)
                    continue
                if cell_below_occupied:
                    final.append(y)
                else:
                    # is cell below occupied by a higher? no, higher processed after
                    final.append(y-1)
            new_list = [(y, idx) for (y, idx), new_y in zip(state[c], final) for y in [new_y]]
            state[c] = new_list
        # record alive after step t
        for t2 in [t+1]:
            pass
        results[t] = list(alive)
    return results

def test_case(N, W, blocks, T_max):
    # brute force
    cols = [[] for _ in range(W+1)]
    for idx,(x,y) in enumerate(blocks):
        cols[x].append((y, idx))
    for c in range(1, W+1):
        cols[c].sort(key=lambda t: t[0])
    # reset alive
    alive_init = [True]*N
    # simulate
    state = [list(c) for c in cols]
    alive = [True]*N
    alive_at = {}  # (time, idx) -> exists
    for t in range(1, T_max+1):
        # check full row 1
        full = True
        for c in range(1, W+1):
            if len(state[c])==0:
                full = False; break
            if state[c][0][0] != 1:
                full = False; break
        if full:
            for c in range(1, W+1):
                y, idx = state[c].pop(0)
                alive[idx] = False
        # movement bottom to top
        new_state = []
        for c in range(1, W+1):
            col = state[c]
            final_rows = []
            new_col = []
            occupied = set()
            # process bottom to top
            for i, (y, idx) in enumerate(col):
                cell_below_row = y - 1
                # is cell_below occupied? after all lower moves this step
                # lower blocks processed already; their new positions in final_rows
                if i > 0 and final_rows and final_rows[i-1] == cell_below_row:
                    pass  # occupied
                below_occupied = False
                if i > 0 and final_rows and final_rows[i-1] == cell_below_row:
                    below_occupied = True
                if y == 1:
                    new_col.append((1, idx)); final_rows.append(1); continue
                if below_occupied:
                    new_col.append((y, idx)); final_rows.append(y); continue
                # block moves down
                new_col.append((y-1, idx)); final_rows.append(y-1)
            new_state.append(new_col)
        # fix state indexing (1..W)
        state = [None]*(W+1)
        for c in range(1, W+1):
            state[c] = new_state[c-1]
        # record
        for idx in range(N):
            alive_at[(t, idx)] = alive[idx] \
                # existence at time t (after step t): block removed during steps 1..t
                or alive[idx]
        # note alive[idx] is False after removal; need to preserve
        # Actually removal sets alive[idx]=False permanently; fine.
    # Actually simpler: existence at time t = block alive in state at time t
    # re-evaluate from state
    alive_at2 = {}
    for c in range(1, W+1):
        for y, idx in state[c]:
            alive_at2[(T_max, idx)] = True
    return state, alive_at

# Simpler: track existence by keeping alive flag
def simulate_track(N, W, blocks, T_max):
    cols = [[] for _ in range(W+1)]
    for idx,(x,y) in enumerate(blocks):
        cols[x].append((y, idx))
    for c in range(1, W+1):
        cols[c].sort(key=lambda t: t[0])
    state = [list(c) for c in cols]
    alive = [True]*N
    existence = {}
    existence[0] = dict(zip(range(N), alive))
    for t in range(1, T_max+1):
        # check full bottom row (row 1): every column nonempty and bottom block at row 1
        full = all(len(state[c])>0 and state[c][0][0]==1 for c in range(1,W+1))
        if full:
            # remove all row-1 blocks (bottom blocks)
            for c in range(1, W+1):
                y, idx = state[c].pop(0)
                alive[idx] = False
        # movement: bottom to top within each column
        for c in range(1, W+1):
            col = state[c]
            final = []
            new_col = []
            for i, (y, idx) in enumerate(col):
                # cell below: row y-1; is it occupied after lower moves this step?
                below_occupied = False
                if i > 0 and final[i-1] == y-1:
                    below_occupied = True
                if y == 1:
                    new_col.append((1, idx)); final.append(1); continue
                if below_occupied:
                    new_col.append((y, idx)); final.append(y); continue
                new_col.append((y-1, idx)); final.append(y-1)
            state[c] = new_col
    
