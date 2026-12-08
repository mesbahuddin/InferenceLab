def main():
    s = input().strip()
    # Embed S into the infinite pattern "ioioio..." greedily (earliest positions).
    # p = next pattern slot; each char of S occupies the earliest slot >= p matching it.
    p = 0
    for c in s:
        expected = 'i' if p % 2 == 0 else 'o'
        if c != expected:
            p += 1  # skip one slot (that slot must be an inserted character)
        p += 1      # place char c here
    # Resulting string length must be even and at least p
    n = p
    if n % 2 == 1:
        n += 1
    print(n - len(s))

main()