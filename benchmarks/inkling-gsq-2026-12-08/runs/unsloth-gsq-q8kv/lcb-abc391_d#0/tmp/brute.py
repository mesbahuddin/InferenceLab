import sys, random

def brute(N, W, X, Y, queries):
    # state: dict (x, y) -> block_id ; block rows
    # represent blocks list of (x,y)
    rows = [[X[i], Y[i]] for i in range(N)]
    # existence boolean
    alive = [True]*N
    # current row per block
    cur_y = Y[:]
    cur_x = X[:]
    res = []
    for (Tj, Aj) in queries:
        # simulate steps 1..Tj from initial? Too slow if T large; but for small test T small
        # we instead simulate fully here
        pass
    return res

def brute_full(N, W, X, Y, queries):
    cur_x = X[:]
    cur_y = Y[:]
    alive = [True]*N
    # max T among queries
    maxT = max(T for T,A in queries)
    # answer storage
    answers = {}
    # need current state each step; we simulate step by step and record answers
    results = [None]*len(queries)
    for j,(Tj,Aj) in enumerate(queries):
        results[j] = None
    # simulate
    # To handle queries, simulate step by step and check state at T+0.5
    # state after step t is available at t
    # track remaining times
    pending = {}
    for j,(Tj,Aj) in enumerate(queries):
        pending.setdefault(Tj, []).append((j, Aj))
    for step in range(1, maxT+1):
        # removal check: bottom row full?
        bottom = {}
        for i in range(N):
            if alive[i] and cur_y[i] == 1:
                bottom[cur_x[i]] = True
        full = all(cur_x[i] for i in range(N) for _ in [0])  # placeholder
        full = all(c in bottom for c in range(1, W+1))
        if full:
            # remove all blocks at row 1
            for i in range(N):
                if alive[i] and cur_y[i] == 1:
                    alive[i] = False
        # move phase: process blocks bottom to top
        order = sorted([i for i in range(N) if alive[i]], key=lambda i: (cur_y[i], cur_x[i]))
        # new positions
        new_y = {}
        occupied = set((cur_x[i], cur_y[i]) for i in range(N) if alive[i])
        for i in order:
            # cell below
            x, y = cur_x[i], cur_y[i]
            if y == 1:
                continue
            below = (x, y-1)
            if below not in occupied:
                new_y[i] = y-1
                # update occupied: remove own cell, add new cell
                # careful: occupied includes own cell; cell below must be checked BEFORE any move of this block
                # but lower blocks already moved; their cells updated
                occupied.discard((x,y))
                occupied.add((x, y-1))
                cur_y[i] = y-1
            else:
                occupied.discard((x,y))
                occupied.add((x,y))
        # handle row 1 stay
        for i in range(N):
            if alive[i] and cur_y[i] == 1:
                pass
        # after move phase, record answers for step == Tj
        if step in pending:
            for j, Aj in pending[step]:
                ai = Aj
                answers_flag = alive[ai]
                results[j] = answers_flag
    out = []
    for j,(Tj,Aj) in enumerate(queries):
        out.append("Yes" if results[j] else "No")
    return out

if __name__ == "__main__":
    random.seed(0)
    ok = True
    for trial in range(200):
        W = random.randint(1, 4)
        N = random.randint(1, 12)
        # generate valid distinct cells
        cells = set()
        X = []; Y = []
        while len(X) < N:
            x = random.randint(1, W)
            y = random.randint(1, 8)
            if (x,y) not in cells:
                cells.add((x,y))
                X.append(x); Y.append(y)
        Q = random.randint(1, 8)
        queries = [(random.randint(1, 12), random.randint(0, N-1)) for _ in range(Q)]
        res_brute = brute_full(N, W, X, Y, queries)
        # call solution via subprocess? simpler: reimplement solution logic inline
        # inline solution logic
        columns = [[] for _ in range(W+1)]
        for i in range(N):
            columns[X[i]].append((Y[i], i))
        m_col = [0]*(W+1)
        index = [0]*N
        for c in range(1, W+1):
            lst = columns[c]
            lst.sort(key=lambda p: p[0])
            m_col[c] = len(lst)
            for pos, (y, i) in enumerate(lst, start=1):
                index[i] = pos
        E = W
        for c in range(1, W+1):
            if m_col[c] < E: E = m_col[c]
        M = [0]*(E+1)
        for i in range(N):
            idx = index[i]
            if idx <= E and Y[i] > M[idx]: M[idx] = Y[i]
        t = [0]*(E+1)
        for k in range(1, E+1):
            t[k] = max(M[k], t[k-1]+1)
        out = []
        for (Tj, Aj) in queries:
            idx = index[Aj]
            if idx > E:
                out.append(True)
            elif Tj < t[idx]:
                out.append(True)
            else:
                out.append(False)
        res_sol = ["Yes" if v else "No" for v in out]
        if res_brute != res_sol:
            ok = False
            print("MISMATCH", N, W, X, Y, queries)
            print(" brute:", res_brute)
            print(" sol  :", res_sol)
            break
    print("ALL OK" if ok else "FAILED")
