<thinking>
Simple.
</thinking>

```python
import sys

def main():
    s = sys.stdin.readline().strip()
    print(''.join(c for c in s if c == '2'))

main()
```