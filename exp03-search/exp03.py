"""Experiment 3: BFS and DFS on a carved maze."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import random
import numpy as np
from collections import deque
from common import plt, save, dump

E = "exp03-search"


def carve(h_cells=11, w_cells=17, seed=7):
    """Randomised-DFS carver. Grid is (2h+1) x (2w+1); every open cell is reachable."""
    H, W = 2 * h_cells + 1, 2 * w_cells + 1
    m = np.ones((H, W), dtype=int)
    rnd = random.Random(seed)
    stack = [(0, 0)]; seen = {(0, 0)}; m[1, 1] = 0
    while stack:
        r, c = stack[-1]
        nb = [(r + dr, c + dc) for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1))
              if 0 <= r + dr < h_cells and 0 <= c + dc < w_cells and (r + dr, c + dc) not in seen]
        if not nb:
            stack.pop(); continue
        nr, nc = rnd.choice(nb)
        m[2 * r + 1 + (nr - r), 2 * c + 1 + (nc - c)] = 0
        m[2 * nr + 1, 2 * nc + 1] = 0
        seen.add((nr, nc)); stack.append((nr, nc))
    # knock out a few extra walls so the maze has loops (BFS vs DFS then differ in path length)
    for _ in range(20):
        r, c = rnd.randrange(1, H - 1), rnd.randrange(1, W - 1)
        if m[r, c] == 1 and ((m[r - 1, c] == 0 and m[r + 1, c] == 0) or (m[r, c - 1] == 0 and m[r, c + 1] == 0)):
            m[r, c] = 0
    return m


maze = carve()
H, W = maze.shape
START, GOAL = (1, 1), (H - 2, W - 2)


def neighbours(cell):
    r, c = cell
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < H and 0 <= nc < W:          # bounds first
            if maze[nr, nc] == 0:                # then contents
                yield (nr, nc)


def search(start, goal, mode="bfs"):
    frontier = deque([start]); parent = {start: None}; order = {}
    peak = 1
    sizes = []                                  # frontier size after each expansion
    while frontier:
        node = frontier.popleft() if mode == "bfs" else frontier.pop()   # the only difference
        if node in order:
            continue
        order[node] = len(order)
        if node == goal:
            break
        for nxt in neighbours(node):
            if nxt not in parent:
                parent[nxt] = node; frontier.append(nxt)
        peak = max(peak, len(frontier))
        sizes.append(len(frontier))
    search.sizes = sizes
    path, cur = [], goal
    if goal in parent:
        while cur is not None:
            path.append(cur); cur = parent[cur]
    return order, path[::-1], peak


def valid(path):
    ok_adj = all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(path, path[1:]))
    ok_wall = all(maze[r, c] == 0 for r, c in path)
    return ok_adj and ok_wall and path[0] == START and path[-1] == GOAL


R = dict(H=H, W=W, open=int((maze == 0).sum()))
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
for ax, mode in zip(axes, ["bfs", "dfs"]):
    order, path, peak = search(START, GOAL, mode)
    R[mode] = dict(expanded=len(order), path_len=len(path), steps=len(path) - 1,
                   valid=valid(path), peak_frontier=peak)
    grid = np.full(maze.shape, np.nan)
    for (r, c), k in order.items():
        grid[r, c] = k
    ax.imshow(maze, cmap="binary")
    im = ax.imshow(grid, cmap="viridis", alpha=0.85)
    ax.plot([c for _, c in path], [r for r, _ in path], lw=1.6, color="#c0392b")
    ax.set_title(f"{mode.upper()}: {len(order)} expanded, path {len(path)} cells", fontsize=10)
    ax.set_xlabel("column index (cells)"); ax.set_ylabel("row index (cells)"); ax.grid(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.03); cb.set_label("expansion order (step)")
save(fig, E, "fig3_1_bfs_dfs.png")

fig, ax = plt.subplots(figsize=(8, 2.8))
for mode, col in (("bfs", "#1f3b73"), ("dfs", "#c0392b")):
    search(START, GOAL, mode)
    ax.plot(range(1, len(search.sizes) + 1), search.sizes, lw=1.1, color=col, label=mode.upper())
    R[mode]["mean_frontier"] = float(np.mean(search.sizes))
ax.set_xlabel("expansion step"); ax.set_ylabel("frontier size (cells)"); ax.legend()
save(fig, E, "fig3_2_frontier.png")

# second goal placement: shows the DFS advantage is not general
GOAL2 = (H - 2, 1)
o_b, p_b, _ = search(START, GOAL2, "bfs"); o_d, p_d, _ = search(START, GOAL2, "dfs")
R["goal2"] = dict(goal=GOAL2, bfs=(len(o_b), len(p_b)), dfs=(len(o_d), len(p_d)))
dump(E, R)
print(R)
