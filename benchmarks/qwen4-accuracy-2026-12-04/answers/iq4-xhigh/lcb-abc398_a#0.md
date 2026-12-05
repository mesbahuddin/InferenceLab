<thinking>
If N is even, place "==" in the middle: N/2 - 1 dashes, "==", N/2 - 1 dashes... let's check N=4: "-==-": 1 dash, "==", 1 dash. N/2 = 2, so (N//2 - 1) dashes = 1, then "==", then 1 dash. Yes.

If N is odd, one "=" in the middle: (N//2) dashes, "=", (N//2) dashes. N=7: 3 dashes, "=", 3 dashes. Correct.

For N even, N>=2: works. N=1: odd, "-= -"? N=1: 0 dashes + "=" + 0 dashes = "=". Correct.

For N=2: (2//2 -1)=0 dashes, "==", 0 dashes = "==". Correct.

Edge: N even and N=2 works.

Output.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    if n % 2 == 0:
        k = n // 2 - 1
        print('-' * k + '==' + '-' * k)
    else:
        k = n // 2
        print('-' * k + '=' + '-' * k)

main()
```