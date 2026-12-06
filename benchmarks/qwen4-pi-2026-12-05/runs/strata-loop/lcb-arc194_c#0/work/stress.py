import random
from brute import brute
from incr import solve

def stress(seed, trials, nmax, crange, label):
    random.seed(seed)
    mm = 0
    for _ in range(trials):
        n = random.randint(1, nmax)
        A = [random.randint(0, 1) for _ in range(n)]
        B = [random.randint(0, 1) for _ in range(n)]
        if crange == 'equal':
            C = [7]*n
        elif crange == 'pair':
            C = [random.choice([1, 1000000]) for _ in range(n)]
        elif crange == 'geom':
            C = [random.choice([1,2,4,8,16,32,64]) for _ in range(n)]
        else:
            C = [random.randint(crange[0], crange[1]) for _ in range(n)]
        b = brute(n, A, B, C)
        f = solve(n, A, B, C)
        if b != f:
            mm += 1
            if mm <= 5:
                print(f"  MISMATCH[{label}]", n, A, B, C, "brute:", b, "solve:", f)
    print(f"{label}: {mm} mismatches / {trials}")

stress(101, 250, 10, 'equal', 'all-equal C')
stress(102, 250, 10, 'pair', 'bimodal C')
stress(103, 250, 10, 'geom', 'geometric C')
stress(104, 250, 11, (1, 10**6), 'wide C')
stress(105, 200, 12, (1, 5), 'ties n<=12')
stress(106, 150, 13, (1, 3), 'heavy ties n<=13')