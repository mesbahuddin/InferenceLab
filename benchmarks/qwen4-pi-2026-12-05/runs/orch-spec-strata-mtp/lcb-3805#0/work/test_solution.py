import json, random, time
from solution import Solution


def brute(s: str) -> int:
    """Literally try every valid trade on t = '1' + s + '1' plus no-trade."""
    n = len(s)

    def count_ones_inner(t):
        return t[1:-1].count('1')  # augmented '1's don't count

    t0 = '1' + s + '1'
    best = count_ones_inner(t0)  # no trade

    def runs(t):
        # maximal runs as (char, start, end_exclusive)
        out = []
        i = 0
        while i < len(t):
            j = i
            while j < len(t) and t[j] == t[i]:
                j += 1
            out.append((t[i], i, j))
            i = j
        return out

    # first step: every maximal 1-block surrounded by 0s -> all 0s
    for c, i, j in runs(t0):
        if c == '1' and i > 0 and j < len(t0) and t0[i - 1] == '0' and t0[j] == '0':
            t1 = t0[:i] + '0' * (j - i) + t0[j:]
            # second step: every maximal 0-block surrounded by 1s -> all 1s
            for c2, a, b in runs(t1):
                if c2 == '0' and a > 0 and b < len(t1) and t1[a - 1] == '1' and t1[b] == '1':
                    t2 = t1[:a] + '1' * (b - a) + t1[b:]
                    best = max(best, count_ones_inner(t2))
            best = max(best, count_ones_inner(t1))  # degenerate: only first step done
    return best


def main():
    # 1) samples
    with open('samples/samples.json') as f:
        samples = json.load(f)
    sol = Solution()
    all_ok = True
    for k, tc in enumerate(samples):
        args = [json.loads(line) for line in tc['input'].strip().splitlines()]
        expected = json.loads(tc['output'])
        got = sol.maxActiveSectionsAfterTrade(*args)
        ok = got == expected
        all_ok &= ok
        print(f"sample {k}: input={args} expected={expected} got={got} {'PASS' if ok else 'FAIL'}")
    print(f"samples: {'ALL PASS' if all_ok else 'FAILURES'}\n")

    # 2) brute-force comparison on random strings
    random.seed(12345)
    fails = 0
    trials = 0
    for _ in range(5000):
        L = random.randint(1, 12)
        s = ''.join(random.choice('01') for _ in range(L))
        a, b = sol.maxActiveSectionsAfterTrade(s), brute(s)
        trials += 1
        if a != b:
            fails += 1
            print(f"MISMATCH s={s} solution={a} brute={b}")
    # also all strings of length <= 8 exhaustively
    for L in range(1, 9):
        for x in range(1 << L):
            s = format(x, f'0{L}b')
            a, b = sol.maxActiveSectionsAfterTrade(s), brute(s)
            trials += 1
            if a != b:
                fails += 1
                print(f"MISMATCH s={s} solution={a} brute={b}")
    print(f"brute-force: {trials} tests, {fails} mismatches -> {'ALL MATCH' if fails == 0 else 'FAIL'}\n")

    # 3) timing
    N = 100000
    rnd = ''.join(random.choice('01') for _ in range(N))
    alt = ''.join('01' * (N // 2 + 1))[:N]
    for name, t in (("random", rnd), ("alternating", alt)):
        st = time.perf_counter()
        r = sol.maxActiveSectionsAfterTrade(t)
        el = time.perf_counter() - st
        print(f"timing n={N} {name}: result={r} time={el*1000:.2f} ms {'OK' if el < 1.0 else 'TOO SLOW'}")


if __name__ == '__main__':
    main()