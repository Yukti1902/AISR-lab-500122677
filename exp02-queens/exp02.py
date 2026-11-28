"""Experiment 2: eight queens, generate-and-test vs backtracking."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from itertools import permutations
from common import plt, save, dump

E = "exp02-queens"


def conflicts(board):
    n = len(board); bad = 0
    for i in range(n):
        for j in range(i + 1, n):
            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
                bad += 1
    return bad


def is_safe(board, col, row):
    for c in range(col):
        if board[c] == row or abs(board[c] - row) == abs(c - col):
            return False
    return True


def solve(n=8):
    sols, nodes = [], [0]

    def place(board, col):
        if col == n:
            sols.append(tuple(board)); return
        for row in range(n):
            nodes[0] += 1
            if is_safe(board, col, row):
                board[col] = row
                place(board, col + 1)
                board[col] = -1
    place([-1] * n, 0)
    return sols, nodes[0]


def fundamental(sols, n):
    def syms(b):
        pts = [(c, r) for c, r in enumerate(b)]
        out = []
        for k in range(8):
            q = []
            for c, r in pts:
                x, y = c, r
                for _ in range(k % 4):
                    x, y = y, n - 1 - x
                if k >= 4:
                    x = n - 1 - x
                q.append((x, y))
            bb = [0] * n
            for x, y in q:
                bb[x] = y
            out.append(tuple(bb))
        return out
    seen, fund = set(), []
    for s in sols:
        if s in seen:
            continue
        im = syms(s); fund.append((s, len(set(im)))); seen.update(im)
    return fund


rows = []
for n in range(4, 11):
    reps = 5 if n <= 8 else 1
    tb_list = []
    for _ in range(reps):
        t0 = time.perf_counter()
        s, nd = solve(n)
        tb_list.append(time.perf_counter() - t0)
    tb = min(tb_list)          # best of reps: least affected by OS noise
    tg_list = []
    for _ in range(reps):
        t0 = time.perf_counter()
        g = [p for p in permutations(range(n)) if conflicts(p) == 0]
        tg_list.append(time.perf_counter() - t0)
    assert len(g) == len(s)
    rows.append(dict(n=n, solutions=len(s), nodes=nd, t_backtrack=tb, t_generate=min(tg_list)))
    print(rows[-1])

s8, nd8 = solve(8)
fund = fundamental(s8, 8)
first = s8[0]

def draw_board(first, n=8):
    fig, a = plt.subplots(figsize=(4, 4))
    for r in range(n):
        for c in range(n):
            a.add_patch(plt.Rectangle((c, r), 1, 1, color="#e8e8e8" if (r + c) % 2 else "white"))
    for c, r in enumerate(first):
        a.text(c + 0.5, r + 0.5, "Q", ha="center", va="center", fontsize=14, weight="bold")
    a.set_xlim(0, n); a.set_ylim(n, 0); a.set_aspect("equal"); a.grid(False)
    a.set_xticks([i + 0.5 for i in range(n)]); a.set_xticklabels(range(n))
    a.set_yticks([i + 0.5 for i in range(n)]); a.set_yticklabels(range(n))
    a.set_xlabel("column index (variable)"); a.set_ylabel("row index (value)")
    return fig


def draw_runtime(rows):
    fig, b = plt.subplots(figsize=(7, 3.4))
    ns = [r["n"] for r in rows]
    b.semilogy(ns, [r["t_generate"] for r in rows], "s-", label="generate and test")
    b.semilogy(ns, [r["t_backtrack"] for r in rows], "o-", label="backtracking")
    b.set_xlabel("board size n (queens)"); b.set_ylabel("run time (s, log scale)"); b.legend()
    return fig


save(draw_board(first), E, "fig2_1_board.png")
save(draw_runtime(rows), E, "fig2_2_runtime.png")

dump(E, dict(rows=rows, first=first, n_fundamental=len(fund),
             fund_image_counts=[k for _, k in fund]))
print(first, len(fund), [k for _, k in fund])
