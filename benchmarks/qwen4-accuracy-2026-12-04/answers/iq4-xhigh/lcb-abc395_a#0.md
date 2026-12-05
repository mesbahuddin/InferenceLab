<thinking>
Simple.
</thinking>

```python
import sys

def main():
    data = sys.stdin.read().split()
    n = int(data[0])
    a = list(map(int, data[1:1+n]))
    print("Yes" if all(a[i] < a[i+1] for i in range(n-1)) else "No")

main()
```