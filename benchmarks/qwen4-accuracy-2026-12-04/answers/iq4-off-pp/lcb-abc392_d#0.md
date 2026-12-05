Looking at this problem, I need to find the maximum probability that two randomly chosen dice show the same number when rolled together.

**Key Insight:** For two dice i and j, the probability they match is:
$$P(i,j) = \sum_{v} \frac{count_i(v)}{K_i} \cdot \frac{count_j(v)}{K_j}$$

This equals $\frac{1}{K_i K_j} \sum_v count_i(v) \cdot count_j(v)$, which is a dot product of frequency vectors divided by $K_i \cdot K_j$.

**Approach:** Since N ≤ 100, I can check all pairs. I'll represent each die's face counts as a dictionary and compute the dot product efficiently.

**Verification with Sample 1:**
- Die 1: {1:1, 2:1, 3:1}, Die 2: {1:1, 2:2}
- Dot product = 1×1 + 1×2 = 3, Probability = 3/(3×4) = 1/4... wait let me recheck.
- Actually die 2 has faces [1,2,2,1], so {1:2, 2:2}. Dot product = 1×2 + 1×2 + 1×0 = 4, Probability = 4/(3×4) = 1/3 ✓

**Verification with Sample 2:**
- Die 1: {1:4}, Die 2: {2:4}, Die 3: {1:2, 2:1}
- Pair (1,3): dot = 4×2 = 8, prob = 8/(5×3) = 8/15 ≈ 0.533
- Wait, die 1 is [1,1,1,1,1] → {1:5}, so pair(1,3): dot = 5×2 = 10, prob = 10/(5×3) = 2/3 ≈ 0.667 ✓

```python
import sys
from collections import Counter

def solve():
    input_data = sys.stdin.read().split()
    idx = 0
    N = int(input_data[idx]); idx += 1
    
    dice_faces = []
    for i in range(N):
        K = int(input_data[idx]); idx += 1
        faces = [int(input_data[idx + j]) for j in range(K)]
        idx += K
        cnt = Counter(faces)
        dice_faces.append(cnt)
    
    max_prob = 0.0
    
    for i in range(N):
        for j in range(i + 1, N):
            # Compute dot product of frequency counts
            dot = 0
            ci, cj = dice_faces[i], dice_faces[j]
            # Iterate over the smaller dictionary
            if len(ci) < len(cj):
                for v, c in ci.items():
                    if v in cj:
                        dot += c * cj[v]
            else:
                for v, c in cj.items():
                    if v in ci:
                        dot += c * ci[v]
            
            Ki = sum(ci.values())
            Kj = sum(cj.values())
            prob = dot / (Ki * Kj)
            max_prob = max(max_prob, prob)
    
    print(f"{max_prob:.15f}")

solve()
```