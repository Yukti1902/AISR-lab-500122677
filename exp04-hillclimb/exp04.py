"""Experiment 4: hill climbing, local optima and random restarts."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import plt, save, dump

E = "exp04-hillclimb"

xs = np.linspace(0, 10, 600)
fx = np.sin(xs) + 0.6 * np.sin(2.7 * xs) + 0.35 * np.sin(5.1 * xs) - 0.05 * (xs - 5) ** 2
locmax = [i for i in range(1, len(xs) - 1) if fx[i] > fx[i - 1] and fx[i] > fx[i + 1]]
fig, ax = plt.subplots(figsize=(8, 2.8))
ax.plot(xs, fx, lw=1.1, color="#1f3b73")
ax.plot(xs[locmax], fx[locmax], "o", mfc="none", mec="#c0392b", label="local maxima")
g = np.argmax(fx)
ax.plot(xs[g], fx[g], "*", ms=12, color="k", label="global maximum")
ax.set_xlabel("x (dimensionless)"); ax.set_ylabel("f(x) (dimensionless)"); ax.legend(loc="lower center", ncol=2)
save(fig, E, "fig4_1_landscape.png")


# 1-D hill climbing from a grid of starts: where does each start end?
def hc1d(i):
    while True:
        nb = [j for j in (i - 1, i + 1) if 0 <= j < len(xs)]
        j = max(nb, key=lambda k: fx[k])
        if fx[j] <= fx[i]:
            return i
        i = j


ends = [hc1d(i) for i in range(0, len(xs), 5)]
frac_global = float(np.mean([e == g for e in ends]))


def conflicts(board):
    n = len(board); bad = 0
    for i in range(n):
        for j in range(i + 1, n):
            if board[i] == board[j] or abs(board[i] - board[j]) == abs(i - j):
                bad += 1
    return bad


def hill_climb(n=8, seed=0):
    r = random.Random(seed)
    board = [r.randrange(n) for _ in range(n)]
    while True:
        current = conflicts(board)
        if current == 0:
            return True
        best, move = current, None
        for c in range(n):
            old = board[c]
            for row in range(n):
                if row == old:
                    continue
                board[c] = row
                v = conflicts(board)
                if v < best:
                    best, move = v, (c, row)
            board[c] = old
        if move is None:
            return False
        board[move[0]] = move[1]


def hill_climb_restarts(n=8, restarts=10, seed=0):
    for k in range(restarts):
        if hill_climb(n, seed=seed * 1000 + k):
            return True
    return False


trials = 200
plain_a = sum(hill_climb(8, seed=s) for s in range(trials)) / trials
plain_b = sum(hill_climb(8, seed=10_000 + s) for s in range(trials)) / trials
ks = [1, 2, 5, 10, 20]
meas = {k: sum(hill_climb_restarts(8, k, seed=1000 + s) for s in range(trials)) / trials for k in ks}
p = meas[1]
pred = {k: 1 - (1 - p) ** k for k in ks}
k99 = int(np.ceil(np.log(0.01) / np.log(1 - p)))
se = float(np.sqrt(p * (1 - p) / trials))

fig, ax = plt.subplots(figsize=(7, 3))
ax.plot(ks, [100 * meas[k] for k in ks], "o-", label=f"measured ({trials} trials per point)")
kk = np.arange(1, 21)
ax.plot(kk, 100 * (1 - (1 - p) ** kk), "--", color="k", lw=0.9, label=f"predicted $1-(1-p)^k$, p = {p:.3f}")
ax.set_xlabel("number of random restarts k"); ax.set_ylabel("success rate (%)"); ax.set_ylim(0, 102); ax.legend()
save(fig, E, "fig4_2_restarts.png")

R = dict(n_local_max=len(locmax), frac_starts_reaching_global=frac_global, plain_a=plain_a, plain_b=plain_b,
         meas=meas, pred=pred, p=p, k99=k99, se=se, trials=trials)
dump(E, R)
print(R)
