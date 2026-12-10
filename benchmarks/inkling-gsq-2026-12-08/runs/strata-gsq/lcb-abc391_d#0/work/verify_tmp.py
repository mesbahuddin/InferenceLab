import random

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
        full = all(len(state[c])>0 and state[c][0][0]==1 for c in range(1,W+1))
        if full:
            for c in range(1, W+1):
                y, idx = state[c].pop(0)
                alive[idx] = False
        for c in range(1, W+1):
            col = state[c]
            final = []
            new_col = []
            for i, (y, idx) in enumerate(col):
                below_occupied = False
                if i > 0 and final[i-1] == y-1:
                    below_occupied = True
                if y == 1:
                    new_col.append((1, idx)); final.append(1); continue
                if below_occupied:
                    new_col.append((y, idx)); final.append(y); continue
                new_col.append((y-1, idx)); final.append(y-1)
            state[c] = new_col
        existence[t] = dict(zip(range(N), alive))
    return existence

def brute_eval(N, W, blocks, queries):
    T_max = max(T for T,_ in queries)
    existence = simulate_track(N, W, blocks, T_max)
    answers = []
    for (T, A) in queries:
        answers.append('Yes' if existence[T][A-1] else 'No')
    return answers

def formula_eval(N, W, blocks, queries):
    cols = [[] for _ in range(W+1)]
    positions = {}
    k_c = {}
    for idx,(x,y) in enumerate(blocks):
        cols[x].append((y, idx))
    for c in range(1, W+1):
        cols[c].sort(key=lambda t: t[0])
        k_c[c] = len(cols[c])
        for i, (y, idx) in enumerate(cols[c]):
            positions[idx] = (i+1, c)
    min_k = min(k_c.values()) if k_c else 0
    if any(k_c[c]==0 for c in range(1,W+1)):
        min_k = 0
    g = {}
    for i in range(1, min_k+1):
        g[i] = max(cols[c][i-1][0] for c in range(1, W+1) if k_c[c] >= i)
    answers = []
    for (T, A) in queries:
        pos, c = positions[A-1]
        if pos > min_k:
            answers.append('Yes')
        else:
            answers.append('Yes' if T < g[pos] else 'No')
    return answers, k_c, min_k, g

random.seed(42)
fails = 0
for trial in range(500):
    W = random.randint(1, 5)
    N = random.randint(1, 25)
    blocks = []
    used = set()
    cnt = 0
    while cnt < N:
        x = random.randint(1, W)
        y = random.randint(1, 15)
        if (x,y) not in used:
            used.add((x,y))
            blocks.append((x,y))
            cnt += 1
    queries = []
    for _ in range(random.randint(1, 10)):
        T = random.randint(1, 30)
        A = random.randint(1, N)
        queries.append((T, A))
    a1, k_c, min_k, g = formula_eval(N, W, blocks, queries)
    a2 = brute_eval(N, W, blocks, queries)
    if a1 != a2:
        fails += 1
        print("MISMATCH trial", trial)
        print("N W", N, W)
        print("blocks", blocks)
        print("queries", queries)
        print("formula", a1)
        print("brute  ", a2)
        print("k_c", k_c, "min_k", min_k, "g", g)
print("fails", fails)
