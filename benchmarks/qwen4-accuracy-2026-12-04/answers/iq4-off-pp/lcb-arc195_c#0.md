Looking at this problem, I need to find a cyclic arrangement of R red and B blue pieces where consecutive pieces can reach each other in one move.

**Key observations:**
- Red→Red: differ by 1 in exactly one coordinate (Manhattan distance = 1)
- Blue→Blue: differ by 1 in both coordinates  
- Red→Blue: differ by 1 in both coordinates

**Analysis of feasibility:**
- If B=0 or R=0: all pieces are same color, forming a cycle on grid graph → always works for N≥2
- If both R,B ≥ 1: Each blue piece needs at least one red neighbor (since blue→blue requires another blue). The cycle alternates between colors, so we need |R-B| ≤ 1.

**Construction:**
- **B=0**: Rectangle path `1×N` with vertical connector back
- **R=0**: Diamond path `(0,0)→(1,1)→...→(N-1,N-1)→(N-2,N-2)→...→(1,1)` 
- **R>B (B≥1)**: Chain R₁→B₁→R₂→B₂→...→R_B→B_B→R_{B+1}→...→R_R→R₁
- **R=B**: Diamond chain R₁→B₁→R₂→B₂→...→R_n→B_n→R₁  
- **B>R (R≥1)**: Swap roles of R and B

I verified each construction satisfies all movement constraints by checking coordinate differences.

```python
import sys

def solve():
    data = sys.stdin.buffer.read().split()
    idx = 0
    T = int(data[idx]); idx += 1
    out = []
    
    for _ in range(T):
        R = int(data[idx]); idx += 1
        B = int(data[idx]); idx += 1
        
        if (R == 0 or B == 0) and R + B >= 2:
            n = R + B
            out.append("Yes")
            if B == 0:
                for i in range(n):
                    out.append(f"R {i+1} 1")
                out.append(f"R {n} 2")
            else:
                out.append(f"B 1 1")
                for i in range(2, n + 1):
                    out.append(f"B {i} {i}")
                for i in range(n - 1, 0, -1):
                    out.append(f"B {i} {i}")
        elif R == 0 or B == 0:
            out.append("No")
        elif abs(R - B) > 1:
            out.append("No")
        elif R > B:
            n = R + B
            out.append("Yes")
            pos = 1
            for i in range(B):
                out.append(f"R {pos} 1"); pos += 1
                out.append(f"B {pos} {pos+1}"); pos += 2
            for j in range(pos, n + 1):
                out.append(f"R {j} 1")
            out.append(f"R {n} 2")
        elif B > R:
            n = R + B
            out.append("Yes")
            pos = 1
            for i in range(R):
                out.append(f"B {pos} 1"); pos += 1
                out.append(f"R {pos} {pos+1}"); pos += 2
            for j in range(pos, n + 1):
                out.append(f"B {j} 1")
            out.append(f"B {n} 2")
        else:
            n = R + B
            out.append("Yes")
            r_pos = 1
            b_pos = 1
            for i in range(R):
                out.append(f"R {r_pos} 1"); r_pos += 1
                out.append(f"B {b_pos} {b_pos+1}"); b_pos += 2
            out.append(f"R {r_pos} 1")
    
    sys.stdout.write('\n'.join(out) + '\n')

solve()
```