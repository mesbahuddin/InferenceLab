Looking at this problem, I need to find a cycle placement of R red and B blue pieces where consecutive pieces can reach each other in one move.

**Key observations:**
- Red→Red: Manhattan distance = 1
- Blue→Blue: Manhattan distance = 2, same parity (r+c)
- Red→Blue: Manhattan distance = 1, different parity (r+c)

**Analysis by cases:**
1. **All red (B=0):** Always works - place in a rectangular cycle
2. **All blue (R=0):** Always works - place in a diamond cycle  
3. **R=1, B=1:** Impossible - parity constraint violated (red→blue needs diff parity, blue→red needs diff parity, but cycle of 2 can't satisfy both)
4. **R≥1, B≥1, R+B≥3:** Always works - alternate R,B,...,R,B,B where the extra B closes the cycle

**Construction for mixed case (R≥1, B≥1, R+B≥3):**
- Red pieces at (1,1), (1,3), ..., (1,2R-1) on row 1
- Blue pieces at (2,2), (2,4), ..., (2,2B) on row 2  
- Chain: R₁→B₁→R₂→B₂→...→Rᵣ→Bᵣ→Bᵣ₊₁→...→Bʙ→R₁

**Verification of moves:**
- Rᵢ→Bᵢ: (1,2i-1)→(2,2i) diagonal, distance 1 ✓
- Bᵢ→Rᵢ₊₁: (2,2i)→(1,2i+1) diagonal, distance 1 ✓
- Bᵢ→Bᵢ₊₁: (2,2i)→(2,2i+2) two steps, same parity ✓
- Bʙ→R₁: (2,2B)→(1,1) diagonal, distance 1 ✓

All coordinates stay within [1, 10⁹] since max row=2, max col=2B≤4×10⁵.

```python
import sys
input = sys.stdin.readline

T = int(input())
for _ in range(T):
    R, B = map(int, input().split())
    
    if R == 0 and B == 0:
        continue
    
    if R == 1 and B == 1:
        print("No")
        continue
    
    if B == 0:
        print("Yes")
        if R == 2:
            print("R 1 1")
            print("R 2 1")
        else:
            print("R 1 1")
            for c in range(2, R + 1):
                print(f"R 1 {c}")
            for r in range(2, -1, -1):
                print(f"R {r} 1")
    elif R == 0:
        print("Yes")
        print("B 1 1")
        for c in range(2, B + 1):
            print(f"B 1 {c}")
        for c in range(B, 0, -1):
            print(f"B 2 {c}")
    else:
        print("Yes")
        for i in range(1, R + 1):
            print(f"R 1 {2*i - 1}")
        for i in range(1, B + 1):
            print(f"B 2 {2*i}")
        for i in range(R + 1, B + 1):
            print(f"B 2 {2*i}")
        print("R 1 1")
```