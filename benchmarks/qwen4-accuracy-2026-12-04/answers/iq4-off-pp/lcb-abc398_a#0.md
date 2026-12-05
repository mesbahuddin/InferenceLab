Looking at this problem, I need to find a palindrome string of length N using only `-` and `=` characters with exactly 1 or 2 `=` characters.

**Key observations:**
- **If N is odd**: A single `=` in the center works perfectly (e.g., N=7 → `---=---`). This gives exactly one `=` and is a palindrome.
- **If N is even**: A single `=` can't be placed symmetrically (no center character). So we need two adjacent `=` in the middle (e.g., N=4 → `-==-`). This pair is its own mirror, maintaining the palindrome property.

**Verification with samples:**
- N=4 (even): middle two positions are indices 1,2 → `-==-` ✓
- N=7 (odd): center position is index 3 → `---=---` ✓

```python
N = int(input())
if N % 2 == 1:
    s = '-' * (N // 2) + '=' + '-' * (N // 2)
else:
    s = '-' * (N // 2 - 1) + '==' + '-' * (N // 2 - 1)
print(s)
```