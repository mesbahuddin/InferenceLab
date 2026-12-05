<thinking>
N=1: "-". N=2: "--". For even N>2: "-==-...-==" wait, N even: middle two '=' → '-'*(N//2-1) + '==' + '-'*(N//2-1). For odd N: '-'*(N//2) + '=' + '-'*(N//2).

Check N=4: '-'*1 + '==' + '-'*1 = "-==-". Good. N=7: '---' + '=' + '---'. Good.
</thinking>

```python
import sys

def main():
    n = int(sys.stdin.read().split()[0])
    if n == 1:
        print("-")
    elif n == 2:
        print("--")
    elif n % 2 == 0:
        k = n // 2
        print("-" * (k - 1) + "==" + "-" * (k - 1))
    else:
        k = n // 2
        print("-" * k + "=" + "-" * k)

main()
```