import sys

def main():
    data = sys.stdin.buffer.read().split()
    n = int(data[0]); m = int(data[1])
    A = data[2:2 + n]
    B = data[2 + n:2 + n + m]

    # Count subsequences of A equal to B, capped at 2 (dp[j] = min(count, 2)).
    # dp[j] = number of ways (capped) to match B[0..j-1] with a prefix of A.
    # armed[v]: list of j in 1..m-1 with real dp[j-1] >= 1 and dp[j] < 2,
    # i.e. j will be updated by every future occurrence of value v.
    # Each armed j is processed at most twice (0->1, then 1->capped 2 -> removed),
    # except j == m which triggers "Yes" as soon as it reaches 2.
    dp = [0] * (m + 1)
    dp[0] = 1
    armed = {}
    if m >= 1:
        armed.setdefault(B[0], []).append(1)  # dp[0] = 1

    out = sys.stdout
    for x in A:
        lst = armed.get(x)
        if not lst:
            continue
        # snapshot old values (an element may be used only once per embedding)
        olds = {}
        for j in lst:
            olds[j] = dp[j]
        for j in lst[:]:
            prev = olds[j - 1] if (j - 1) in olds else dp[j - 1]
            val = olds[j] + prev
            if j == m:
                if val >= 2:
                    out.write("Yes\n")
                    return
                dp[j] = val
            else:
                if olds[j] == 0 and val >= 1:
                    # dp[j] first becomes nonzero: arm j+1 (value B[j])
                    dp[j] = val if val < 2 else 2
                    if j + 1 <= m:
                        armed.setdefault(B[j], []).append(j + 1)
                elif val >= 2:
                    # capped: future updates are pointless, remove from armed
                    dp[j] = 2
                    lst.remove(j)
                else:
                    dp[j] = val  # stays 1
    out.write("No\n")

main()