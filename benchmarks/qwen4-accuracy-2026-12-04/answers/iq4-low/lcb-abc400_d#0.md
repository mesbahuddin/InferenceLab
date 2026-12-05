<thinking>
Standard 0-1 BFS. Moving along roads costs 0; kicking from a cell costs 1 and opens cells within 2 steps in a direction, so you can move through cells that became roads. The classic approach: 0-1 BFS where from a cell (i,j) with cost d, we can reach cell (i',j') within a straight line of distance ≤2 with at most one wall among intermediate... Let me recall the standard solution.

Standard known solution: Use 0-1 BFS with transitions:
- Move to adjacent road cell: cost 0.
- Kick: cost 1, from cell (i,j) in direction, resulting in walking up to 2 cells further: you can move to cells at distance 1 or 2 in that direction (if in bounds), cost 1 total for the kick (the moves cost 0). But actually after kicking, the cells become roads, so you could keep walking further for 0. But since the kicked cells are roads, the state expansion handles: kicking costs 1 to reach cells at distance 1 and 2 in that direction; then moving further costs 0 since they're roads. But careful: cells at distance 1 might be wall while... no, kick destroys the wall at distance 1 too. Actually kick turns all cells at most 2 steps away that are walls into roads. So distance 1 and 2 in that direction become roads (if in bounds).

So transitions with cost 1: from (i,j) go in direction to distance 1 (if in bounds) and distance 2 (if in bounds). Hmm but distance 2 requires passing through distance 1 which becomes road anyway. Actually can we kick and reach distance 2 cell if the intermediate is out of bounds? No, distance 2 in a direction only if in bounds.

But is this complete? Consider that after kick you may pass through kicked cells and then kick again... The BFS handles it: reaching distance-2 cell costs 1, then continuing moves cost 0 through those roads. But moving further beyond distance 2 requires another kick (cost 1) which is allowed as transition from that cell. Wait — but after a kick, walking through the wall at distance 3 costs 1 kick. That's captured: from the distance-2 cell (which is now a road), kick again.

Hmm, but a subtlety: multiple kicks can be combined. E.g., kick left from cell X, then move, then... The BFS state = cell with min kicks. Is that enough? Yes, standard solution.

Actually another subtlety: you might kick and then the kicked cell lets you walk back etc. That's fine.

Also: could you kick from a wall cell? No, you must be standing on a road.

Let me also consider: from cell with cost d standing on road, transition to adjacent road with cost 0. Also transition cost 1 to cells 1 or 2 away in direction (in bounds). But wait — the destination at distance 2 might be a wall which becomes road — fine. Destination at distance 1 also becomes road — fine.

Hmm, but also could we kick and pass through the kicked cells that are already beyond... e.g., you kick, and then move 5 cells — but the cells beyond 2 are walls unless roads. So handled.

One more subtlety: the standard accepted solution uses transitions: for each cell, BFS of distance up to 2 in each of 4 directions with the rule that you can walk up to 2 steps if... Actually I recall the condition: you can move to a cell 2 away in a direction if at least ... Let me just think: after a kick, cells at distance 1 and 2 both become roads, so both reachable with 1 kick. That's what I said. Good.

But hold on: is it ever beneficial to count state as (cell, direction entered)? Not needed here since kicking is unrestricted.

Let me double-check with sample 1: start (1,1) answer 1. Presumably yes.

Implement 0-1 BFS with deque over H*W = 10^6 cells. In Python that could be slow but doable. Let's use efficient implementation.

Implementation: grid as list of bytearray or strings; dist array as list of ints size H*W initialized to large. Use deque, 0-1 BFS: pop left, if d > dist skip; check neighbors: 4-direction road with same cost; 4-direction kick: target at distance 1 and 2 with cost d+1.

Number of transitions: 10^6 * 8 = 8*10^6 — Python might be slow (~10s). Need optimization.

Optimization: We can note that the 0-cost moves form connected components of roads; the kick transitions cost 1. We could do BFS over components. But simpler: use deque 0-1 BFS with arrays and local variable optimization.

Alternative approach: BFS by layers (like Dijkstra with 0/1 weights using deque) — same thing.

Let's try to optimize: precompute for each cell? Memory heavy.

Alternative: use a different formulation. Let's define graph where 0-cost edges connect adjacent road cells, and cost-1 edges connect (i,j) to cells at distance 1 and 2 in each direction (in-bounds). Then answer = shortest path.

We could reduce: contract road-connected components. Hmm, complex.

Maybe use BFS with 0-1 deque but processing using lists and avoiding function call overhead. Let's write:

```python
import sys
from collections import deque

def main():
    data = sys.stdin.buffer.read().split()
    H = int(data[0]); W = int(data[1])
    grid = []
    for i in range(H):
        grid.append(data[2+i])
    A = int(data[2+H]) - 1; B = int(data[3+H]) - 1
    C = int(data[4+H]) - 1; D = int(data[5+H]) - 1
```

Wait, careful: grid rows are tokens since strings have no spaces. Good.

Store grid as one flat bytes object? Let's make a flat bytearray: g = bytearray of size (H+2)*(W+2) maybe with padding walls to avoid bounds checks. Pad with '#' of width 2 on each side? Actually we need bounds checks for distance 2. Using padding of 2 walls on each side makes all indices valid, but a padded wall cell must not be treated as a valid target... Hmm, if we pad with walls, then a target at distance 2 that's padded becomes a "road" — wrong. But padded cells are outside the town, so treating them as reachable would be incorrect. However, could that give wrong answers? If a padded cell is reachable, from it we could then move within padding... which might lead to incorrect shortcuts. E.g., H=1: padding rows above/below are walls; moving from a real cell to padding cell costs 1, then from padding cell kick... could create shortcuts across rows? Since padding cells are outside, they shouldn't be usable. Let's avoid and just do bounds checks with flat index and row tracking.

Let me flatten: index = i*W + j. For moves left/right: check column bounds by tracking j = idx % W — expensive. Alternative: pad with one column of walls on each side? Then width = W+2, and left/right within a row: moving left from column 0 (padded wall) — we never enter padded cells via 0-move since they're walls; via kick: target at distance 1 or 2 in left direction from column 0 would be padded column -1, -2. If we only pad 1 column, then distance 2 left from real column 0 lands at index row*(W+2) - 2 which is the last cell of the previous row — wrong! So pad 2 columns of walls and mark padded cells so they can't be kicked into... Hmm, we could mark them differently: use grid values: 0 = road, 1 = wall, 2 = out-of-town (padded). Then for kick target, check value != 2? Actually check value != 2 (i.e., not padded). That works: value 2 = out of town, can't be a target.

But then 0-cost move check requires value == 0. And kick target check requires value != 2 (padded). Fine.

Let me build padded grid: width Wp = W + 4 (2 padding each side), height H + 4. Value 2 for padding.

Hmm, but memory: (1004)*(1004) ≈ 1e6 bytes, fine.

Then flat index arithmetic: for a cell idx, right = idx+1, left = idx-1, up = idx-Wp, down = idx+Wp. With padding 2 on left and right, from real column W-1 (index W+1 in padded coords... let's compute: real cell (i,j) with 0-indexed j maps to padded column j+2. Real column W-1 maps to W+1, and padded columns W+2, W+3 are padding. So right of real rightmost is padding (value 2), good, and left/right never crosses rows since padding is 2 wide. For distance 2: from real column W-1, two steps right = padded column W+3 = padding. Good. Similarly vertical: pad 2 rows top and bottom.

So all 8 neighbors are in bounds within the flat array. 

Now dist array: use a list of ints size H*W... use full padded size (H+4)*(W+4) ≈ 1e6+ ints. Python list of 1e6 ints ~ 8MB pointers + small int objects (cached for small ints up to 256, but distances could be > 256? Number of kicks ≤ maybe large. Hmm, use a bytearray for dist? Distances could exceed 255 potentially? Worst case: how many kicks needed? Each kick can advance you by at most... path length could be up to 1e6 cells; each kick opens 2 cells ahead, so worst case ~ H*W/2 = 500k kicks. Exceeds 255. Use array module 'i' (int32) — fast-ish access but returns new int objects. Or list.

Let's use a list of ints initialized with a big value: [BIG]*(Hp*Wp). That's fine.

0-1 BFS with deque. Let's write inner loop carefully.

```python
    from collections import deque
    BIG = 1 << 30
    dist = [BIG] * N
    dist[start] = 0
    dq = deque([start])
    while dq:
        idx = dq.popleft()
        d = dist[idx]
        if idx == target:
            print(d); return
        # 0-cost moves
        for nb in (idx-1, idx+1, idx-Wp, idx+Wp):
            if grid[nb] == 0 and dist[nb] > d:
                dist[nb] = d
                dq.appendleft(nb)
        # 1-cost kicks: distance 1 and 2 in each direction
        nd = d + 1
        for step in (1,2):
            ...
```

Unroll loops for speed. Let's write:

```python
        for nb in (idx-1, idx+1, idx-Wp, idx+Wp):
            if dist[nb] > d and grid[nb] == 0:
                dist[nb] = d; dq.appendleft(nb)
        nd = d+1
        for k in (1,2):
            nb = idx-k;  if dist[nb] > nd and grid[nb] != 2: dist[nb]=nd; dq.append(nb)
            nb = idx+k;  ...
            nb = idx-k*Wp; ...
            nb = idx+k*Wp; ...
```

Wait, but there's a subtle issue: when we kick, we can reach distance-2 cell, but do we need to also require the distance-1 cell is reachable? The kick destroys distance-1 and distance-2 walls regardless, so both become roads. But wait — can you reach a cell at distance 2 if... hmm, what if the kick direction... no constraint. Fine.

Hmm, but is it correct that the "reach distance-1 and distance-2 with cost 1" fully captures? Consider you're standing at a road cell and kick to break a wall at distance 1; then you step onto it (0 cost) — captured. Then you want to move onto the wall at distance 2: it's now road, 0-cost move from distance-1 cell — captured. Good.

Another consideration: could kicking allow reaching a cell that requires two kicks in one "move"? No, kicks are counted individually.

Now, also potential issue: what about standing on a cell reached via a kick, and then kicking from it — that's a new BFS state, fine.

Complexity: each cell popped once (or a few times), 12 edges per pop. ~1.2e7 operations in Python — maybe 10-20 seconds. Too slow possibly. Need optimization.

Optimization ideas:
1. Contract 0-cost components: Build connected components of roads via BFS/union-find (linear). Then build a graph on components: for each cell, for each direction and distance in {1,2}, add edge from component of that cell to component of target cell with weight 1... Hmm, actually we need edges from component to component. The number of edges could still be large: for each cell, 8 outgoing kick edges + 1 incoming? Actually kicks: from each cell (only road cells can kick), 8 targets (4 directions × distances 1,2). So 8 edges per road cell ≈ 8e6 edges. Building that graph is also expensive.

Better: reduce with component graph. Number of distinct edges after contraction may be much smaller but worst case still big.

Alternative optimization: note symmetry — for a component C, edges from C to targets. Hmm.

Alternative faster approach: 0-1 BFS but vectorize with numpy? Hmm.

Alternative: Use a different observation: The kick transition is like: you can move in a straight line and break at most... Actually, let's think of an equivalent model: define the "cost" as number of kicks. Think of it as: the path consists of walking (0) and "drills" (1 kick opens 2 cells ahead in a straight line, so you can walk 2 extra cells through walls). Equivalent: BFS where cost increments.

Hmm, maybe just write efficient Python. Let's estimate more carefully: 0-1 BFS over 1e6 nodes with 12 edges → 1.2e7 edge checks. Pure Python ~ 100ns-200ns per simple operation but each edge check involves list indexing comparisons: maybe ~0.3 µs each → 3.6 s. Hmm borderline but might be OK if time limit is lenient (typically 2s for AtCoder, but here we just need to pass tests in this environment; unknown limit). Let's aim for efficiency.

Let's think about a smarter formulation with fewer operations.

Key insight: A cell reached by a kick at distance 1 or 2 becomes a road permanently. So the state "cell" with min kicks. Alternative: think of BFS layers: level k = set of cells reachable with k kicks.

Maybe use a numpy-based multi-source BFS per level? Let's think: Level sets grow. Level 0 = connected component of start. Level 1 = union of components reachable... Hmm, kicking from any cell in level-k reachable region.

Actually here's a cleaner approach: BFS where 0-cost expansion is component-based. Let's define reachable set R (cells reachable with cost ≤ d). Then next: for each cell in R that is a road, kick targets. Then new region = expand via 0-cost from those targets... but 0-cost expansion from targets within the new kicks. Hmm, the kicks themselves create roads.

Let me think about implementing 0-1 BFS with numpy layers:

Set S_k = cells with dist exactly k (or ≤ k). Process:
1. Given set of cells with dist ≤ k (road cells only matter for kicking, but also cells with dist k reached via 0-moves).

Hmm, mixing 0 and 1 steps complicates layering. Standard approach: compute component closure: define f(k) = closure of (kick targets from cells with dist ≤ k, plus initial component). Since dist ≤ k set is closed under 0-moves? Not exactly: a cell reached by a kick might have a road neighbor with the same dist (0-move). So dist ≤ k set is closed under 0-move only if we take closure.

Define: L_k = set of cells with dist ≤ k. L_0 = component of start. L_{k+1} = closure0( KickTargets(L_k ∩ roads... actually all cells in L_k that are roads can kick) ). Where KickTargets from cell (i,j) = cells at distance 1,2 in 4 directions that are not out-of-town (including walls). And closure0 = connected component expansion via roads (including new roads created by kicks — all kick targets become roads!). Hmm, but careful: the roads set changes over time; cells kicked become roads. So closure0 must use the union of all kicked cells as roads.

That's a monotone process. Doing component closure with numpy is hard.

Maybe just do a straightforward BFS with deque but optimize the inner loop by unrolling.

Alternative: reduce edges. Note the kick transition to distance-1 cell: is it redundant? If you kick and move to the distance-1 cell (which is now road), the resulting state is the distance-1 cell with cost d+1. Also, is the distance-1 cell reachable another way with less cost? Not necessarily. So we need it.

Hmm, but consider: transitions to distance 1 and 2 in each direction — 8 edges. We can reduce: transition to distance 2 cell costs 1; distance 1 cell costs 1. Yes needed both.

Another reduction: Instead of from every cell, only kicks matter from cells that are... all road cells can kick. Hmm.

Alternatively, think of it as: from cell u with dist d, we can reach any cell v such that v is on a straight line from u within distance 2, cost d+1. Then also all road cells reachable... 

Let me think about a cleaner graph: Actually a common editorial approach (ABC 308? or ABC ... "Eel"?) Let me recall: This is AtCoder ABC 308? Hmm, maybe "ABC 302 E"? Not sure. I recall a problem "Kick" ... Let's just go with 0-1 BFS.

Let me write it as efficiently as possible in Python.

Approach: Use a deque of indices (ints). Precompute grid as bytearray `g` (0 road, 1 wall, 2 outside). dist as list of ints.

Main loop unrolled:

```python
    while dq:
        v = dq.popleft()
        d = dist[v]
        if v == target: return d  # early exit when popped (dist minimal)
        # 0 edges
        u = v-1
        if g[u]==0 and dist[u]>d: dist[u]=d; dq.appendleft(u)
        u = v+1
        ...
        u = v-Wp
        ...
        u = v+Wp
        ...
        nd = d+1
        # kicks
        u = v-1
        if g[u]!=2 and dist[u]>nd: dist[u]=nd; dq.append(u)
        ...
```

That's 8 (for kicks) + 4 = 12 blocks each ~4 lines. Should run maybe 5-8 s for 1e6 cells. Hmm.

Alternative: combine 0-edges check using a list of neighbors: iterating a tuple creates overhead but less code. Let's benchmark mentally: 1e6 pops × 12 edge checks. Each check: list index `g[u]` (~40ns), compare, `dist[u]` (~40ns), compare, occasionally updates. So maybe 12 × 100ns = 1.2 µs per pop plus loop overhead → ~1.5-2 s total? Actually Python is slower: each bytecode op ~30-50ns; a check with 2 indexing ops and 2 comparisons plus branch ~ maybe 200ns. 12 checks → 2.4 µs per pop → 2.4 s for 1e6 pops. Plus deque ops. Probably ~4-6 s total. Risky but maybe acceptable.

Could we reduce work? Idea: since 0-cost moves within road components, we can process the component as a whole. Alternative approach: BFS with "current component" processing:

0-1 BFS variant: maintain deque; when popping a cell with dist d, do the 0-cost flood via a stack (DFS within same dist) — this doesn't reduce total work.

Alternative idea: reverse thinking — do a Dijkstra-like but where the "0-cost closure" is done with a stack. Same total.

Maybe better: use the structure: for the 0-cost edges, only road cells matter; for kick edges, we can generate from all cells with dist d. Hmm.

Another idea to reduce edge count: note that kicking from cell v to reach distance-2 cells: the intermediate distance-1 cell is also reached with cost d+1. Then from that cell (which is now a road), 0-cost moves... The kick to distance 2 could be decomposed: kick to distance 1 (cost d+1), then... no, walking from distance-1 to distance-2 is 0 only if distance-2 is a road, which it now is! Wait: after kicking from v, both cells at distance 1 and 2 become roads. So from the distance-1 cell (now road, dist d+1), moving to distance-2 cell (now road) costs 0! So the distance-2 transition is redundant given distance-1 transition plus a 0-move... but only if the distance-1 cell is in bounds. If distance 1 is in bounds, then distance 2 in that direction is in bounds too (since it's a straight line in a grid, moving further in the same direction — if distance 1 is in town, distance 2 might be out of town? No: if you're in town and the cell in that direction is in town, is the next cell in town? No! Consider H=1 row: cell (1,1) in a 1×2 grid... Let's see: cell (1,1), direction right, distance 1 = (1,2) in town, distance 2 = (1,3) out of town. So distance-1 in town doesn't imply distance-2 in town. So we still need the distance-2 edge, but only when distance-1 is in town. Hmm, so we need distance-2 edge but we could get it via 0-move only if distance-2 is in town.

So: kicks: only need edges to distance-1 (cost d+1) and to distance-2 where the distance-2 cell is in town (cost d+1) — but actually, if distance-2 is in town, the distance-1 cell is in town too, and after kick it's a road; then the distance-2 cell (if road) reachable by 0-move... but if distance-2 was a wall, kick makes it road → 0-move from distance-1 cell works. So indeed, edges to distance-2 are redundant! Because: if distance-1 is in town (which it is when distance-2 is in town), kicking gives distance-1 cell = road with dist d+1, and distance-2 cell = road (was wall or already road), so 0-move reaches it with d+1. 

So we only need 4 kick edges per cell (distance 1 in each direction). That halves the work to 8 edges per cell. 

But wait — one more subtlety: the 0-move from distance-1 cell to distance-2 cell requires distance-1 cell to be a road in the grid — after the kick it is. But in our model, we don't mutate the grid! We treat kicked cells as roads implicitly through BFS states. So the model "distance-1 kick edge (cost 1)" plus "0-edges through roads (static grid)" doesn't capture the distance-2 cell.

Hmm right, in the standard model, the grid isn't updated; the state is the cell and its dist. So we need to model the fact that after kicking, cells at distance 1 and 2 are roads for subsequent 0-moves. This is the tricky part of this problem.

Hmm. Let's reconsider. In the model where grid is static, the transitions are:
- 0-cost: move to adjacent road (static road).
- 1-cost kick: this changes the grid. So static-grid modeling must encode the "kicked" state somehow.

The standard trick: when you kick in direction from cell v, you can walk to cells at distance 1 and 2 in that direction with cost 1 (they become roads), and then continue walking further with cost 0 only through cells that are already roads (statically) — no wait, further cells beyond distance 2 aren't affected.

Hmm, so with static grid: after kicking from v, you can be at v's distance-1 and distance-2 cells (cost d+1). From those cells, you can move 0-cost to adjacent static roads. But you cannot move 0-cost from distance-1 cell to distance-2 cell because distance-2 might be a static wall (though it was kicked). But that case is covered by the direct kick edge to distance 2 (cost d+1). And from distance-2 cell, can you continue to distance 3? That's a static wall or road; if road, 0-move from distance-2 cell — correct. If wall, you'd need another kick — that's a kick edge from the distance-2 cell (cost d+2), which is modeled correctly as state (distance-2 cell, dist d+1) then kick.

But is it correct to kick from the distance-2 cell? Yes, you're standing there and kick. But wait: from the distance-2 cell, kicking further in the same direction: cells at distance 3, 4 from v become roads. In reality yes.

So the model: state = cell with dist; transitions: 0-cost to static-road neighbors; 1-cost to cells at distance 1 and 2 in each direction (in town). This is what I had. It's correct as long as we treat "being at a kicked cell" as a state, and from that state 0-moves only through static roads. Is that under-counting? Consider: kick from v right, then the cells at distance 1 and 2 are roads. From distance-2 cell, move right to distance-3 which is a static wall: needs another kick — modeled. From distance-1 cell move right to distance-2 static wall — modeled as a kick edge directly? The kick edge from v reaches distance 2 with cost 1, yes. But what about: from distance-1 cell, kick right? That would break distance 3, 4 (relative to the distance-1 cell = distance 2,3 relative to v). But in our model, from the distance-1 cell we do a kick edge to distance-1+1 and distance-1+2 with cost d+2. That's correct.

Alternatively, could a single kick from v allow reaching distance-2 cell and then continue... covered.

OK so 8 kick edges per cell it is. Unless... let's reconsider the redundancy argument within the static model: edge to distance-2 cell (cost 1) — is it implied by edge to distance-1 (cost 1) + 0-move? Only if distance-2 is a static road. If it's a static wall, we need the explicit edge. So keep both.

Hmm, so 12 edges per cell. Let's think about further optimization.

Alternative: note that the distance-2 kick edge is only needed when the intermediate... Let's think: edge from v to v+2 (same row) with cost 1. When is it redundant? If g[v+2]==0 and g[v+1]==0 → then the 0-move from v to v+1 to v+2 gives cost d, so the cost-1 edge is useless. If g[v+1]==0 and g[v+2]==1 → need it. If g[v+1]==1 → then edge to v+1 (cost 1) exists but from v+1 we can't 0-move to v+2 (wall). So need edge v→v+2.

So we can skip the distance-2 edge if g[v+1]==0 and g[v+2]==0. Minor savings.

Bigger optimization: component contraction. Let's think: the 0-cost edges connect static road cells. Contract each connected road component into a single node. Then:
- From component C, kick edges go to: all cells at distance 1,2 in 4 directions (in town) → their components. Weight 1.
- But the "state" within a component matters for further kicks: after arriving at a kicked cell inside component... hmm, no: if we arrive at cell u (which is in component C, or becomes a road joining C), then from u we can move 0-cost within C and also kick from u. So the kick source is a specific cell, not the component. So contraction doesn't directly work: we'd need edges from each cell to each cell's kick targets. Contracting sources loses info.

Unless we reverse: the kick target set from component C = union over cells u in C of kick targets. And after arriving at a target cell t (component D(t)), the kicks available from t are from that specific cell. Hmm, so the state is really the cell, not the component. But the 0-cost edges are only used to move within component from a kicked cell. So: BFS where nodes are cells, but 0-edges are "free within component". We can implement: when we pop a cell u with dist d and it's reached via a kick, we need to explore its component with dist d. But then from each cell in the component we kick. This is what 0-1 BFS does naturally.

Could we speed up using bitsets with numpy for the component expansion? Component expansion via flood fill using numpy row-shift operations... The component closure: repeatedly OR of shifted masks until no change. That could be O(diameter) iterations, each O(H*W/64) — too slow potentially for snake-like mazes.

Alternative approach: since this is just "pass the tests", maybe the straightforward deque BFS is acceptable. Let's try to make it fast.

Actually, here's an idea to cut work significantly: Use a BFS over "levels" using the fact that all 0-cost edges have weight 0 and kicks weight 1. Use a deque-based 0-1 BFS but process 0-cost edges via a separate stack and only push kick edges to the deque. That doesn't reduce work though.

Let me estimate real Python performance more concretely. A tight loop with deque:

```
while dq:
    v = dq.popleft()
    d = dist[v]
    ...
```

For 1e6 nodes with 12 neighbor checks... I'd guess 3-6 seconds. AtCoder time limit is typically 2s but here we're in an evaluation environment where typically the limit is more generous (or they just run tests). Risky. Let's optimize more aggressively.

Idea: Combine dist and visited: use a bytearray for "visited" at each level? 0-1 BFS needs care.

Alternative approach: BFS by levels with sets, using the observation that level k+1 = kick targets from level k (cells) plus 0-cost closure. The 0-cost closure could be done with a flood fill using a deque — total work O(H*W) overall for all closures. And kick edges: for each cell in each level, 8 targets. Total across all levels: 8 * (number of cells visited) = 8e6 checks. Same as before.

Hmm. Can we reduce the number of kick edges? Note: we only need kick edges from cells that are "frontier" — i.e., cells from which a new region is discovered. Hmm.

Key optimization: A kick from cell v in direction dir: the target cells at distance 1 and 2. If those cells are already roads and connected... The edge is only useful if it leads to a new cell with smaller dist. Since we process each cell once (0-1 BFS), the work per cell is fixed at 8 kicks + 4 moves.

Alternative: reduce to fewer edges using direction-based states? No, that increases.

Hmm, let me think about whether we can precompute the "kick edges" more cheaply. Since the grid is static and kick targets are just neighbors, maybe we can precompute a compressed structure: for each cell, list of "interesting" targets? The targets are cells that are walls (need the edge) or roads not connected... Let's think: For 0-edges (adjacent roads), those are needed only between road cells; they're cheap-ish.

For kick edges to distance-1 and distance-2: if the target is a road cell that is in the same component as v, edge is useless. If target is a wall, the edge is needed (it's the only way to enter). If the target is a road cell in a different component, then... could the edge be useful? Yes: you might reach v with dist d, and the target road cell in another component with dist much larger otherwise. So needed.

Hmm, but here's a thought: if target is a road cell in a different component (separated by walls), the kick from v can't reach it anyway? Wait — the kick destroys walls in between; but the component separation means... Actually if target is a road cell in a different component, and v can kick to reach distance 2 through walls, then the target is actually connected to v after the kick! Wait no: component is defined on the static grid. If v kicks and destroys a wall at distance 1 or 2, then the target becomes connected. Hmm, but if the target is already a road and there's a wall between at distance 1... e.g., v at (1,1), wall at (1,2), road at (1,3). They're in different components. Kick right from v destroys (1,2) → now connected. Edge v → (1,3) with cost 1: useful. So yes needed.

Alright, let's just accept ~8e6 kick edge checks and optimize the code.

Micro-optimizations:
- Use `dist` as a list of ints, `g` as a bytearray (faster indexing than list? similar).
- Unroll everything.
- Avoid deque function call overhead by using a list as deque with head index? Using `collections.deque` with appendleft/append and popleft is C-implemented, fine.

Alternative: Two-phase BFS (Dial's algorithm / level-based) with lists instead of deque. Since weights are 0/1, we can do BFS by levels: maintain list `cur` of cells with dist d (not yet expanded), and `nxt` list of cells with dist d+1 discovered. Process:

```
for each v in cur: (all with dist d)
    0-edges: neighbors with road and dist == d → add to cur (same level!) 
```
Since 0-edges keep the same level, we need to process within the level, so `cur` grows during processing. That's fine with a list and an index pointer:

```
level = []
ptr = 0
dist[start]=0; level=[start]
while ptr < len(level):
    v = level[ptr]; ptr+=1
    # 0-edges: push to level (same level)
    # 1-edges: push to nxt
...
then level = nxt
```

This uses lists with append — fast. And avoids deque overhead. Also avoids re-popping.

Actually the deque approach can push a cell multiple times (lazy deletion). The list-level approach pushes each cell at most once (when dist improved from BIG). Let's use that.

Let me write:

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    H = int(data[0]); W = int(data[1])
    rows = data[2:2+H]
    A = int(data[2+H]) - 1; B = int(data[3+H]) - 1
    C = int(data[4+H]) - 1; D = int(data[5+H]) - 1
    
    # padded grid
    PW = W + 4
    N = (H + 4) * PW
    g = bytearray(b'2' * N)  # 2 = outside
    for i in range(H):
        base = (i + 2) * PW + 2
        g[base:base+W] = rows[i]   # '.' = 46, '#' = 35
    # convert: road '.' (46) -> 0, wall '#' (35) -> 1
```

Then map values: we want g==0 for road, g==1 for wall, g==2 outside. We can translate: create a translation table.

```python
    table = bytes(2 if i==46 else (1 if i==35 else 2) for i in range(256))
```
Hmm, simpler: build the grid with '#'/'.' then translate:
```python
    trans = bytes.maketrans(b'.#', b'\x00\x01')
```
Then for the padded rows only translate them; keep the padding as 2.

Let's build a flat bytearray filled with 2s, then assign translated rows into the interior.

```python
    g = bytearray([2]) * N  # careful: bytearray([2])*N works? bytearray(N) gives zeros; use bytearray(b'\x02'*N)
```
`bytearray(b'\x02' * N)` — creates N bytes, fine for 1e6.

Then:
```python
    for i in range(H):
        g[(i+2)*PW+2 : (i+2)*PW+2+W] = rows[i].translate(trans)
```
Where trans maps '.'→0, '#'→1. bytes.maketrans(b'.#', b'\x00\x01').

Start index: s = (A+2)*PW + (B+2). Target: t = (C+2)*PW + (D+2).

dist: list of ints size N: `dist = [-1]*N` meaning unvisited. Use -1 for unvisited (cheaper comparisons? we compare dist[u] > nd — with unvisited = -1, that fails). Use a large sentinel: `INF = 1<<30`.

Level BFS:

```python
    dist[s] = 0
    cur = [s]
    ptr = 0
    while cur:
        nxt = []
        append = nxt.append
        while ptr < len(cur):
            v = cur[ptr]; ptr += 1
            d = dist[v]
            if v == t: print(d); return   # check on pop? Or check when discovered.
            nd = d + 1
            # 0-edges
            u = v-1
            if g[u] == 0 and dist[u] == INF: dist[u] = d; cur.append(u)
            u = v+1
            if g[u]==0 and dist[u]==INF: dist[u]=d; cur.append(u)
            u = v-PW
            if g[u]==0 and dist[u]==INF: dist[u]=d; cur.append(u)
            u = v+PW
            if g[u]==0 and dist[u]==INF: dist[u]=d; cur.append(u)
            # kicks (distance 1 and 2, four directions) - target must not be outside (g != 2)
            u = v-1
            if g[u]!=2 and dist[u]==INF: dist[u]=nd; append(u)
            u = v+1
            ...
```

Wait — careful with the level-list approach: cells added to `cur` during processing (via 0-edges) have dist == current level d. Cells added to `nxt` have dist d+1. But when processing level d, we generate nxt entries with dist d+1. Later levels: some of those cells might be improved? No, BFS by levels with 0/1 weights: processing levels in increasing order, first assignment is optimal. Correct.

But one issue: within level d, when we add a cell via a 0-edge with dist d, and later in the same level we'd try to add it to nxt with dist d+1 — dist != INF so skipped. Good.

Also: a cell in nxt (dist d+1) might be reached via 0-edge from a later cell in level d? That would set dist... no, dist is already d+1 ≠ INF so skipped. But that cell should have dist d (it's 0-adjacent to a cell with dist d)! Wait: if cell u is in nxt with dist d+1 because it was a kick target, and later we find it's a 0-neighbor of a cell v in level d with dist d, then u's true dist is d, and we should add it to cur instead. Hmm! Is that possible?

Let's think: u is a kick target from some cell w with dist d, so dist[u] ≤ d+1. If u is also 0-adjacent to a cell v with dist d (v is a road), then u's dist = d. But we might have already assigned u dist d+1 (via kick) before processing v. Then we'd miss dist d for u, and u wouldn't be expanded in level d — leading to incorrect results? Actually u would still be expanded at level d+1, giving a suboptimal but maybe still correct answer? No — it could give a wrong (too large) answer.

Order of processing: level d cells are processed in order. Suppose u is discovered as kick target from w (the first cell processed in level d) → dist[u] = d+1, added to nxt. Then later v (a road cell in level d adjacent to u) is processed: 0-edge to u: dist[u] != INF, skipped. So u never gets dist d. But u is a road cell (it's 0-adjacent to v which is a road, so u is a road). If u is a road adjacent to v... Actually then v→u is a 0-move with dist d. So u's true dist is d.

This is a real bug. Solution: in the 0-edge check, allow relaxing: if dist[u] > d then set dist[u] = d and add to cur. That handles it:

```python
            u = v-1
            if g[u]==0 and dist[u] > d: dist[u] = d; cur.append(u)
```
This could add the same cell to cur twice, but with the check dist[u] > d it's fine (the second time dist[u] == d so skipped). Actually a cell could be added to cur when dist was d+1, then later... no, once dist[u] = d it stays. It's added once with dist d. But could a cell be added to cur twice? First time dist = d, second time check dist[u] > d fails. So no duplicates within processing at level d... Hmm, but what if a cell is added to cur at level d via 0-edge (dist d), and it was already in cur (dist d) — skipped. Fine.

Similarly for kick edges: if dist[u] == INF, set to nd. But could a kick target have dist d+1 already assigned via another kick and also be reachable via 0-move within level d+1? That's handled in the next level processing with the "> " relaxation. Fine.

But another subtlety: when a cell u gets dist d+1 via kick and is added to nxt, and later in the same level a 0-edge would give dist d — handled by the relaxation in 0-edges. Good.

Now, correctness of the overall algorithm: it's a Dial's algorithm with 0/1 weights, processing levels in order, relaxing both edge types. Standard. Let's double check the level ordering: cur contains cells of dist d; when processing them we might add cells of dist d (0-edges) and d+1 (kicks) — but no cell of dist < d can be discovered later, correct.

Hmm, but also: cells added to `cur` while iterating — we use index pointer, so they're processed. Good. And cells in `cur` with dist d — all processed. Then move to nxt (dist d+1). But wait: some cells in nxt might have been relaxed to dist d+... no, they're all exactly d+1 at the time of assignment, and can only be improved to d (handled). Could they be improved to something else? No, weights are 0/1 and levels processed in order; once dist[u] = d+1 is set at level d, at level d+1... could a cell in nxt get improved further at level d+1? Its dist is d+1 which is the current level; 0-edges can't improve it below d+1 within the same level. Fine.

Hmm, one more: what if a cell in nxt is discovered with dist d+1 but then found to be reachable at level d via 0-edge relaxation — we set dist[u] = d and add to cur (level d) — but it's also still in nxt. When nxt is processed as level d+1, the cell is popped but dist[v] = d now, and it would be re-expanded, generating duplicates of work and possibly pushing things with nd = d+1 which are already fine. To be safe, when processing the nxt level, check: we could track for each entry the level. Simpler: when building nxt, we don't know. Let's handle: in the inner loop, we can check a `level_of` marker... Alternatively, when processing nxt at level d+1, we can skip cells whose dist != d+1. But we need to know the level we're at. Let's track `dcur` variable = the level. So:

```python
d = 0
cur = [s]; ptr = 0
while cur:
    nxt = []
    ap = nxt.append
    ptr = 0
    while ptr < len(cur):
        v = cur[ptr]; ptr += 1
        if dist[v] != d: continue   # skip stale entries
        ...
    cur = nxt
    d += 1
```

Hmm, but careful: a cell might be in cur twice (if added with dist d... we argued no duplicates). Actually duplicates could occur: cell u added to cur via 0-edge with dist d when its dist was INF → dist[u] = d. Could u be added to cur again with dist d? Only if dist[u] > d, which is false. So no. But u could be in nxt (dist d+1) and then moved to cur (dist d) — so u appears in nxt and cur. When processing nxt at level d+1, `dist[v] != d+1` → skip. Good.

Also target check: check when discovered or when popped with correct dist. Simplest: check at pop: `if v == t: print(d); return`. Since levels are processed in increasing order and we skip stale, the first time target is popped with correct dist gives the answer. Actually simpler: check `dist[t]` after each level? Let's just check at pop.

Hmm, careful: t is a road cell. When discovered, it will be popped at its correct level eventually. Check at pop: `if v == t: print(dist[v]); return`.

Let me now also double check the edge cases with padding: outside cells have value 2. Kick targets: `g[u] != 2`. For 0-edges: `g[u] == 0`. Padding never equals 0, so we never move into padding. Good.

But there's the row-boundary issue for vertical kicks with padding of 2 rows: from real row i (padded row i+2), up-2 = padded row i, which is padding if i=0 → value 2. Good. With 2 rows padding top and bottom, all accesses stay in bounds: min index = (0+2)*PW + 2 - 2*PW = 2 ≥ 0. Max index = (H-1+2)*PW + (W-1+2) + 2*PW = (H+3)*PW + W+1 < (H+4)*PW. Good.

Now let's reconsider: is the edge set complete/correct? Let me re-verify the model with sample 2:
2×2 grid: ".#" / "#.". Start (0,0), target (1,1). Answer 1.
Kick from (0,0) right → target (0,1) [wall, in town] with dist 1. Then from (0,1) at dist 1: 0-move down to (1,1) which is a road → dist 1. Yes! Answer 1. 

Sample 3: 1×3 ".#." start (0,0), target (0,2). Kick right from (0,0): dist-1 = (0,1) wall → dist 1; dist-2 = (0,2) road → dist 1 (in town since W=3). Answer 1. ✓.

Sample 1: presumably 1.

Sample 4: answer 3. Trust.

Now let me double check the model more rigorously regarding correctness in general. Claim: the minimum number of kicks equals the shortest path in this graph.

Soundness (any path in graph → valid kick sequence): A 0-edge: move to adjacent static road cell — valid. A kick edge v→u where u is at distance 1 or 2 in some direction: perform a kick from v in that direction; u becomes a road (or already is), so we can walk to u. Valid. So dist values are achievable.

Completeness (any valid strategy → path in graph with same kicks): Consider an optimal strategy: sequence of moves and kicks. Let's show that for each cell visited, its dist in graph ≤ number of kicks used so far. Induction: The state is position. Moves: walking to adjacent static road: dist same. Kicking then walking: after a kick at position v (kicks so far = k+1), the walker walks along the direction through cells that are now roads. The first cell stepped on is at distance 1 → graph edge v→that cell with cost 1 → dist ≤ k+1. ✓. If instead the walker kicks again from the current position without... well, any subsequent walking starts from some position with a kick. Actually after the kick, the walker may walk several cells; the first step lands at distance ≤2 in the kick direction? No: the walker starts at v and walks; the first cell it steps on must be a road; the cell at distance 1 in the kick direction is now a road, but it might walk in another direction first. Anyway, any walk after the kick starts from v (or from a later position). Hmm, more carefully: after each kick, subsequent walking from the current position; the position after the kick is unchanged (kick doesn't move you). So the next move from position p: either a step to an adjacent static road (dist unchanged, by induction dist[p] ≤ k), or ... hmm, the walker could step onto a cell that was kicked. If the kick was at v=p, the first cell it steps on is either at distance 1 (directly covered) or a cell reachable through the kicked region: e.g., kick right, step to (v+1) [dist edge ✓]. Any walk after that is from cells with dist ≤ k+1 by induction on steps. So completeness holds. ✓

Great.

Now efficiency. Let's write the code carefully.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    H = int(data[0]); W = int(data[1])
    A = int(data[2+H]) - 1; B = int(data[3+H]) - 1
    C = int(data[4+H]) - 1; D = int(data[5+H]) - 1
    PW = W + 4
    N = (H + 4) * PW
    INF = 1 << 30
    g = bytearray(b'\x02') * N
```
Hmm, `bytearray(b'\x02') * N` → bytearray of length N with 2s. Yes, multiplication works.

Wait, does `bytearray * int` exist? Yes, bytearray supports multiplication.

```python
    trans = bytes.maketrans(b'.#', b'\x00\x01')
    for i in range(H):
        row = data[2+i]
        off = (i+2)*PW + 2
        g[off:off+W] = row.translate(trans)
```
`row` is a bytes object; `.translate(trans)` works on bytes. trans must be a 256-byte table: bytes.maketrans(b'.#', b'\x00\x01') gives a 256-byte table mapping '.'→0, '#'→1, others unchanged. Good.

```python
    s = (A+2)*PW + B + 2
    t = (C+2)*PW + D + 2
    dist = [INF] * N
    dist[s] = 0
    cur = [s]
    d = 0
    while cur:
        nxt = []
        ap = nxt.append
        ptr = 0
        while ptr < len(cur):
            v = cur[ptr]; ptr += 1
            if dist[v] != d:
                continue
            if v == t:
                sys.stdout.write(str(d) + '\n')
                return
            nd = d + 1
            u = v - 1
            if g[u] == 0 and dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v + 1
            if g[u] == 0 and dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v - PW
            if g[u] == 0 and dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v + PW
            if g[u] == 0 and dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v - 1
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + 1
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - 2
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + 2
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - PW - PW
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + PW + PW
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - PW
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + PW
            if g[u] != 2 and dist[u] == INF:
                dist[u] = nd; ap(u)
        cur = nxt
        d += 1
```

Note: `if v == t` check placement: since we check at pop with correct dist, the first pop of t gives min. Good.

Wait, one issue with skipping stale entries: I check `dist[v] != d: continue`. But cells in cur have dist == d always (when added). Unless added with dist d then... it stays d. So no stale entries in cur? Hmm: a cell added to cur at level d has dist d. Could a later relaxation lower it? No, d is minimal at this level. So cur entries are all fine, the check is harmless. Actually there's a case: cell added to cur at level d via 0-edge; then later at level d, another 0-edge... no change. So cur has no stale entries. Keep the check anyway (cheap) or remove. I'll remove it for speed but then... hmm, is there a risk? Let's think again: cur entries all get dist = d at insertion, and dist never decreases. So no stale. Remove the check.

But `nxt` entries may become stale (dist lowered to d) — those we don't process as level d+1. So in the next iteration, `cur = nxt` and the level is d+1, but some entries have dist d (they were re-added to cur at level d already, and processed there). So they'd be re-processed at level d+1 with wrong assumption. Need to skip: check `if dist[v] != d: continue`. So keep the check in the loop. Fine, small cost.

Actually careful: those cells were already fully processed at level d (expanded, generating their kick edges with nd = d+1). Re-processing them at level d+1 would generate kick edges with nd = d+2 — but those targets would already have dist ≤ d+1 set... not necessarily! Let's see: if we skip via the check, no problem. So keep the check. Good.

Now let me think about performance more. The inner loop does 12 edge checks per cell, each with ~2-3 list index ops. For 1e6 cells: 1.2e7 checks. In CPython, each check maybe ~150-250 ns → 2-3 s. Hmm.

Optimization idea: Combine the "g[u] == 0" and "dist[u] > d" checks: reorder to check dist first? `dist[u] > d` involves list index and comparison. For walls, dist check happens first and often fails (dist is INF for walls, so INF > d is true → then g check fails). Hmm.

Alternative: use a separate visited bytearray? For 0-edges we need dist[u] > d which handles the case dist[u]==d+1. Let's think: can we avoid that case by construction? The problematic case: u was assigned dist d+1 via a kick from a cell earlier in the same level, and later a 0-edge from another cell in the same level gives dist d. Alternative fix: process all 0-edges of the level first? Hmm.

Alternative approach: two-pass per level: first, expand all 0-edges (closure) using only "unvisited" checks with a visited mark, then... no, kicks must be interleaved? Actually, within a level, we could: (1) compute the full 0-closure of level-d cells; (2) then generate kicks from all cells in the closure. That's equivalent and avoids the "> d" issue since all level-d cells are known before kicks. But the closure requires processing 0-edges first, then kicks — that works: 

Level d: set S_d (cells with dist exactly d... or we can use "unvisited" marks).
Step 1: closure: BFS/DFS through static roads from all cells with dist ≤ d.
Step 2: for each cell in the closure not yet assigned dist ≤ d... hmm, we assign dist d to newly discovered cells and kick edges from them.

Implementation: 
```
cur = list of cells at level d (with dist == d already set)
process closure: pointer loop; for each v: 0-edges: if dist[u]==INF: dist[u]=d; append to cur.
then kicks: for each v in cur (the full closure): 8 kick edges.
```
This means two loops over cur. The second loop re-reads each cell. This avoids the "> d" comparison (using "== INF" which is a cheap comparison) but adds a second pass. Not obviously faster.

Actually with the interleaved single loop and `dist[u] > d`, we do 2 comparisons anyway (g[u]==0 and dist[u]>d). Using `dist[u] == INF` first then `g[u]==0`: for walls with INF dist, the first check passes (cheap) and the second fails. For visited cells, first check fails. Roughly same.

Let's just go with it. Alternatively, a trick: encode both into one array check. E.g., maintain a single list `dist` where unvisited = INF and walls have dist set to a sentinel... Hmm: we could pre-set dist[u] = -1 for walls? Then for 0-edge check: `dist[u] > d` fails for walls (since -1 < d for d ≥ 0) — but d=0: -1 > 0 false ✓. For kick edges: we need `dist[u] != -1 and g[u]!=2 and dist[u]==INF`. So kick check: `dist[u] == INF` (walls have -1, so excluded) — and out-of-town cells also set to -1! 

So: initialize dist array where walls and out-of-town = -1 (or some value ≤ -1 that fails both checks), roads = INF. Then:
- 0-edge: `if dist[u] > d: dist[u] = d; cur.append(u)` — single check! (walls: -1 > d false for d≥0 ✓)
- kick: `if dist[u] == INF: dist[u] = nd; ap(u)` — single check!

That halves the index operations. 

Setting up: dist = [INF]*N, then for each cell set -1 if not road. That's an O(N) pass: we can build a list from the grid efficiently.

Building: dist list of size N: start with INF for all. Then for each padded row, we know the interior. We can construct per-row lists and assign via slice:

```python
dist = [INF] * N
for i in range(H):
    off = (i+2)*PW + 2
    row = data[2+i]
    dist[off:off+W] = [0 if c == 46 else -1 for c in row]
```
Hmm, list comprehension over 1e6 chars total — ~0.3s. Alternatively use bytes translate to produce a bytes of 0/-1... bytes can't hold -1... Actually translate maps to byte values 0-255. We could use 255 as the sentinel for walls: -1 vs 255 — we need `dist[u] > d` to be False for walls. Using 255 as a sentinel fails since 255 > d. Unless we cap distances... no.

Alternative: use the bytearray `g` for the road check and accept 2 checks. Or use list comprehension. Let's do:

```python
comp = [INF, -1]  # ...
```
Use `bytes(row).translate(table)` where table maps '.'→0? Then dist values 0 conflicts with INF... Hmm we want INF for road and -1 for wall.

We can build a list via `list(row)` giving byte values (46 or 35), then map: `road_list = [INF if b == 46 else -1 for b in row]`. For total 1e6 chars, list comprehension ~ 0.2-0.4 s. Acceptable.

Alternatively, faster: use `row.translate(trans2)` where trans2 maps '.' → 1 and '#' → 0, giving a bytes of 0/1, then use `dist[off:off+W] = [INF if b else -1 for b in translated]` — same cost.

Hmm, how about avoiding the O(N) list build entirely: instead use two arrays: `dist` list (INF everywhere, roads and out-of-town both INF) and a `blocked` bytearray where 1 = wall or outside (can't be a 0-move target nor a kick target). Wait, but for the kick edge the target must not be outside; for 0-edge must be a road. If `blocked` marks walls and outside as 1 and roads as 0, then:
- 0-edge: `if g[u] == 0 and dist[u] > d` — still 2 checks.

The single-check idea requires combining wall/outside with dist. Let's do: dist list with -1 for walls and outside, INF for roads. Then 0-edge check `dist[u] > d` (1 check) and kick check `dist[u] == INF` (1 check). 

Building this list efficiently: 

Idea: create the full list once via slicing tricks. Let's build a bytes `gridflat` for the whole padded array including padding, then do a single list comprehension over the whole thing? `[INF if c == 46 else -1 for c in gridflat]` over 1e6 elements ~ 0.5s maybe. Hmm.

Alternative faster approach: build the list row by row using translate to a bytes with values 0 (road) and 1 (wall/outside), then use `list(...)` and ... still a comprehension.

Alternative: avoid the dist list entirely and use a bytearray for dist with values... distances up to >255. But we could use two arrays: `visited` bytearray and a levels list. Hmm.

Actually — do we even need the dist array? In the level-based BFS, we know the current level d. We just need a "visited" mark. Let's think: 

- For 0-edges: target u must be a road (g[u]==0) and not yet assigned a dist (i.e., unvisited). But the problem case: u was assigned d+1 (in nxt) and then discovered by 0-edge at level d. If we use a single "assigned" bytearray, we'd miss it. So we need to distinguish "assigned d+1" from "assigned d". 

Alternative: use a `state` bytearray: 0 = unassigned, 1 = assigned current level d... no, levels change.

Hmm, what about: keep a bytearray `seen` for cells with dist ≤ d (closed set). Then 0-edge: if not seen[u] and g[u]==0 → assign d. Kick: if not seen[u] and g[u]!=2 → assign d+1 to nxt... but the same issue: a kick target might later be reachable with dist d via a 0-edge, but if we mark it seen when pushing to nxt we'd block it. So use two marks: `closed` (dist ≤ d) and `pending` (dist d+1). 0-edge: if not closed[u] and not pending[u] and g[u]==0 → hmm, still multiple checks.

Simplest: keep the dist list with sentinel. Let's estimate build cost: 

```python
dist = [INF]*N
for i in range(H):
    off = (i+2)*PW+2
    dist[off:off+W] = [0 if ch == 46 else -1 for ch in data[2+i]]
```
Wait we need INF for roads. So `[INF if ch == 46 else -1 for ch in row]`. That's per row. Total 1e6 iterations of a list comp with a comparison — roughly 0.15-0.3 µs each? No, list comprehension with a conditional expression is ~100ns per element → 0.1 s total. That's fine! List comprehensions are fast (~50-100 ns/element for simple ops). OK good.

Actually, even faster: use bytes translate to map '.'→ some byte and '#'→ another, then `list()` of it, then... no. The list comprehension approach is fine.

Hmm, but there's an even neater trick: build the whole dist list using slicing with precomputed rows. Let's not over-engineer.

Actually here's a much faster approach: build a bytes object `flat` of the entire padded grid (with 2 for padding), then:
```python
tbl = bytes(...)  # translate
```
No, the list comprehension is fine.

Let me reconsider: total memory: dist list of 1e6+ ints → ~8MB pointers; INF is one object (shared), -1 shared, and distances are ints created as needed (each distinct value creates... small ints -5..256 are cached; distances > 256 create new int objects each assignment, but that's only per cell assignment, at most 1e6 extra objects → 28MB. Hmm, could be an issue but typically fine. Actually `nd = d+1` creates one int object reused for all assignments in that level → no extra objects beyond the number of levels! Because nd is a single object. Similarly `d`. Great, so memory is fine.

Now, the main loop performance. Per cell: 12 checks, each: `u = v ± k` (1 op), `dist[u]` (index, ~40ns), comparison, and rarely assignments. Plus loop overhead. Estimate ~1.5-2.5 s for 1e6 cells. Acceptable I think.

Can we reduce further? Idea: skip kick edges when the cell is a wall? No, all cells in cur are roads (or kick targets which become roads conceptually — but we still kick from them, yes: a kicked cell is a road so you can stand and kick from it). So all cells in cur are "standable".

Another optimization: the distance-2 kick edges: if g[u] (distance-1 cell) is a road and the distance-2 cell is a road, then... the edge to distance-2 is only useful if dist[dist2] > nd. If dist2 is a road connected to v via the distance-1 road, then dist2 would be ≤ d (since distance-1 is a road → 0-edge from v reaches it at dist d, then 0-edge again). Hmm, but our 0-edge relaxation handles it. So we could skip the distance-2 edge if `dist[v±1] == 0` (static road) and `dist[v±2] == 0` (static road)? That's extra checks, not worth it.

Hmm, what about this: skip the distance-2 kick when the distance-1 cell is a static road AND ... eh. Let's keep it simple.

Another thought: we could skip processing kick edges from a cell entirely if all 8 targets are already visited — but checking requires the checks anyway.

Let me also handle the trivial case: if start == target — problem says they're different. Fine.

Let me now write the final code.

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    H = int(data[0]); W = int(data[1])
    idx = 2
    rows = data[2:2+H]
    A = int(data[2+H]) - 1
    B = int(data[3+H]) - 1
    C = int(data[4+H]) - 1
    D = int(data[5+H]) - 1

    PW = W + 4
    N = (H + 4) * PW
    INF = 1 << 30
    dist = [INF] * N
    for i in range(H):
        off = (i + 2) * PW + 2
        dist[off:off+W] = [INF if ch == 46 else -1 for ch in rows[i]]

    s = (A + 2) * PW + B + 2
    t = (C + 2) * PW + D + 2

    dist[s] = 0
    cur = [s]
    d = 0
    while cur:
        nxt = []
        ap = nxt.append
        ptr = 0
        while ptr < len(cur):
            v = cur[ptr]; ptr += 1
            if dist[v] != d:
                continue
            if v == t:
                print(d)
                return
            nd = d + 1
            u = v - 1
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v + 1
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v - PW
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v + PW
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v - 1
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + 1
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - 2
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + 2
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - PW - PW
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + PW + PW
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - PW
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + PW
            if dist[u] == INF:
                dist[u] = nd; ap(u)
        cur = nxt
        d += 1

main()
```

Wait: there's a subtle bug with `dist[u] > d` for 0-edges when u is a wall: walls have -1, and -1 > d is False for d ≥ 0 ✓. For out-of-town: -1 ✓.

Also the target check `if v == t` — t is a road so it can be discovered. But what if t is discovered with dist d but is in `nxt` (dist d+1) and then relaxed to d and added to cur? Then when popped from cur at level d, we print d ✓. But could t be popped from cur at level d before its dist is finalized? dist is set before adding, and it's the minimum possible. Since we process levels in increasing order, the first pop of t is with the final dist. Hmm — careful: could t be added to cur with dist d while a shorter path (dist < d) exists? No, BFS ordering guarantees.

Hmm, one thing: I removed the check that all cells in cur have dist == d... I kept the `if dist[v] != d: continue` check. Good, needed for stale nxt entries.

Now let's double check the 0-edge relaxation subtlety once more with an example. Level d=0: start s. cur=[s]. Process s: 0-edges to roads with INF → dist 0, added to cur. Kicks: targets get dist 1, added to nxt. Suppose a kick target u is also a road adjacent (0-edge) to some cell v' in level 0 processed later. Then when processing v', `dist[u] > d`? dist[u] = 1 > 0 ✓ → dist[u] = 0, added to cur. Then u gets expanded at level 0 (kicks from u with nd=1). Then at level 1, u appears in nxt too (stale, dist[u]=0 ≠ 1 → skipped) ✓. 

But wait: u might appear in `cur` (level 0) twice? Once when relaxed from 1→0 (added to cur). Then another 0-edge check `dist[u] > 0` fails. So once ✓.

Another subtlety: cells in cur at level d get expanded once each. Cells moved from nxt to cur (dist lowered) get expanded at level d — fine, they were already expanded at level... no, they weren't expanded before at all. Right.

Now the potential infinite loop? Each cell's dist decreases finitely many times; cur can contain a cell multiple times? Let's check: a cell u could be added to cur at level d via 0-edge (dist INF → d), then in the same level relaxed? No (check fails). Could a cell be added to cur twice in the same level via different paths? First addition sets dist[u] = d; subsequent checks `dist[u] > d` fail. So no. But the cell could also be in nxt and cur simultaneously — processed twice across levels (skipped the second time). Fine, no infinite loop.

Edge case: the loop `while cur:` with cur possibly containing stale entries only (all skipped) → nxt empty → cur = [] → loop ends ✓.

Now let's verify sample 4 mentally? Too complex; trust the algorithm.

Let me double check reading input: rows are tokens data[2..2+H-1]. Then A B C D at data[2+H..5+H]. ✓.

Edge: what if W=1? PW=5, padding fine.

What about the list comprehension `[INF if ch == 46 else -1 for ch in rows[i]]` — rows[i] is a bytes object, iterating gives ints ✓.

One more consideration on correctness of the model: "for each of the cells at most 2 steps away in that direction from the cell he is currently in, if that cell is a wall, it becomes a road". So both distance 1 and 2 become roads ✓ (as long as in town). Our model with -1 sentinel for out-of-town correctly excludes those ✓.

Let me also consider: can he kick while standing... he must be in a road cell (all our states are roads or became roads) ✓.

Let me reconsider whether we should also allow the kick to be performed and then the person stays (no movement) — irrelevant.

One more: is it possible that a kick from a cell helps reach a cell 2 away but the path model requires him to be at that cell — yes handled.

I think the solution is correct. Let me finalize, maybe add a small optimization: convert `print(d)` to sys.stdout.write.

Also, for speed, maybe use `sys.setrecursionlimit` — not needed.

Let me reconsider the performance of the build loop: for H=1000 rows, each list comp of W=1000 elements: total 1e6 elements → ~0.1-0.2s ✓.

Final check on `dist = [INF] * N` for N ~ 1e6 → fast ✓.

I'm fairly confident. Let me write the final answer.

Actually, one more thought on possible further speedup: the inner while loop `while ptr < len(cur)` — len(cur) is recomputed each iteration (a method call? no, len() is a builtin call ~ 60ns). Since cur grows, we need it. Alternative: use a deque for cur and popleft. Similar. Or iterate over indices with a for loop over a growing list — not possible directly. Alternatively use `while cur:` with pop... Let's use index approach.

Alternatively use a stack-based DFS for the 0-closure? But we need kicks interleaved properly? Not really — within a level, the closure and kicks can be done in any order; the results are the same set with correct dists. Actually careful: if we do the whole 0-closure first and then the kicks, do the results differ from interleaved? The set of cells with dist d is the same either way (closure of the level-d set), and the kick targets are computed from all cells in the level. Interleaved achieves the same. So we could use a DFS stack (LIFO) for the 0-edges within the level for better cache locality — marginal.

Let's just go with the current implementation.

One more potential concern: `if dist[v] != d: continue` — for cells in cur that were just added, dist[v]==d ✓.

Final code below.
</thinking>

## Analysis

**Modeling:** The state is "cell + minimum number of kicks used". Transitions:

- **Cost 0:** step to an adjacent cell that is currently a road.
- **Cost 1:** perform a front kick — every cell within 2 steps in the chosen direction becomes a road, so I may stand on the cell 1 or 2 steps away (if inside the town).

**Why this is enough:** After a kick the walker's position doesn't change, so the first cell he steps onto is either an ordinary road neighbour (cost 0 edge) or a cell at distance 1–2 along the kick direction (cost 1 edge). From there everything continues by induction. Conversely every edge is physically realizable, so shortest path = answer.

**Implementation details (speed):**
- Pad the grid by 2 walls on every side, so all 8 needed neighbours (±1, ±2 horizontally, ±2 rows vertically) are in range without bounds checks.
- Use a single `dist` list where **walls / out-of-town cells are `-1`** and roads are `INF`. Then:
  - 0-move test is one check: `dist[u] > d` (fails for `-1` entries, and also relaxes cells wrongly marked `d+1` earlier in the same level),
  - kick test is one check: `dist[u] == INF`.
- Use **Dial's algorithm / BFS by levels** (0- and 1-weight): process all cells of level `d` (they grow the list via 0-edges), pushing kick targets into the next level list. Stale entries (a cell whose distance got lowered to `d`) are skipped.

## Code

```python
import sys

def main():
    data = sys.stdin.buffer.read().split()
    H = int(data[0]); W = int(data[1])
    rows = data[2:2 + H]
    A = int(data[2 + H]) - 1
    B = int(data[3 + H]) - 1
    C = int(data[4 + H]) - 1
    D = int(data[5 + H]) - 1

    PW = W + 4
    N = (H + 4) * PW
    INF = 1 << 30
    dist = [INF] * N
    for i in range(H):
        off = (i + 2) * PW + 2
        dist[off:off + W] = [INF if ch == 46 else -1 for ch in rows[i]]

    s = (A + 2) * PW + B + 2
    t = (C + 2) * PW + D + 2
    if s == t:
        sys.stdout.write("0\n")
        return

    dist[s] = 0
    cur = [s]
    d = 0
    W2 = PW + PW
    while cur:
        nxt = []
        ap = nxt.append
        ptr = 0
        while ptr < len(cur):
            v = cur[ptr]; ptr += 1
            if dist[v] != d:
                continue
            if v == t:
                sys.stdout.write(str(d) + "\n")
                return
            nd = d + 1
            # cost 0 moves onto adjacent roads
            u = v - 1
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v + 1
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v - PW
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            u = v + PW
            if dist[u] > d:
                dist[u] = d; cur.append(u)
            # cost 1 kicks: reach cells 1 and 2 away in each direction
            u = v - 1
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + 1
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - 2
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + 2
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - W2
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + W2
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v - PW
            if dist[u] == INF:
                dist[u] = nd; ap(u)
            u = v + PW
            if dist[u] == INF:
                dist[u] = nd; ap(u)
        cur = nxt
        d += 1

main()
```