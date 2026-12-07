from math import comb
W,H,L,R,D,U = 3,3,1,2,1,2
def f(a,b): return comb(a+b+2,a+1)-1 if a>=0 and b>=0 else 0
def G(dx,dy): return comb(dx+dy+2,dx+1)-1

# count full-grid paths touching hole, per first hole point, by direct DP:
# For each hole point p, count paths whose FIRST hole point is p:
#   = (# paths ending at pred, avoiding nothing needed) * suffix, but only if pred outside hole.
# Instead do full DP: cnt[x][y] = # full-grid paths ending at (x,y) whose first hole point is (x,y)... 
# paths ending at (x,y) with first hole point exactly (x,y):
# if (x,y) in hole: (f[x-1][y] if x>0 and (x-1,y) not in hole) + (f[x][y-1] if y>0 and (x,y-1) not in hole) + (1 if start allowed? start at hole point itself: yes in full grid, path could start at (x,y): then first hole point is (x,y) too!)
first = {}
full = {}
for x in range(W+1):
    for y in range(H+1):
        full[(x,y)] = 1 + (full[(x-1,y)] if x else 0) + (full[(x,y-1)] if y else 0)
        inhole = L<=x<=R and D<=y<=U
        if inhole:
            v = 1  # path starting at (x,y) itself
            if x and not (L<=x-1<=R and D<=y<=U): v += full[(x-1,y)]
            if y and not (L<=x<=R and D<=y-1<=U): v += full[(x,y-1)]
            first[(x,y)] = v
        else:
            first[(x,y)] = 0
tot = sum(first.values())
print("DP first-hole total:", tot)
# formula per point:
S1 = sum(f(L-1,y)*G(W-L,H-y) for y in range(D,U+1) if L>=1)
S2 = sum(f(x,D-1)*G(R-x,H-D) for x in range(L,R+1) if D>=1)
S3 = sum(G(W-x,H-y) for x in range(L,R+1) for y in range(D,U+1))
print("S1+S2+S3 =", S1+S2+S3)
# per point breakdown: for hole point (x,y): contribution should be:
#  left entry: x==L: f(x-1,y)*G(W-x, H-y)
#  bottom entry: y==D: f(x,D-1)*G(R... wait G(W-x? for bottom entry at (x,D): suffix from (x,D): G(W-x, H-D)!
