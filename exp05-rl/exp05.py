"""Experiment 5: tabular Q-learning on a grid world."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from common import plt, save, dump

E = "exp05-rl"
H, W = 5, 7
WALLS = {(1, 2), (2, 2), (3, 2), (1, 4), (2, 4)}
GOAL, PIT, START = (0, W - 1), (2, W - 1), (H - 1, 0)
A = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ARROW = ["↑", "↓", "←", "→"]


def step(s, a):
    r, c = s; dr, dc = A[a]; nr, nc = r + dr, c + dc
    if not (0 <= nr < H and 0 <= nc < W) or (nr, nc) in WALLS:
        nr, nc = r, c
    ns = (nr, nc)
    if ns == GOAL: return ns, +10.0, True
    if ns == PIT: return ns, -10.0, True
    return ns, -0.1, False


def train(eps, episodes=600, alpha=0.5, gamma=0.95, seed=0):
    rng = np.random.default_rng(seed)
    Q = np.zeros((H, W, 4)); curve = []; first_goal = None
    for ep in range(episodes):
        s, total = START, 0.0
        for _ in range(120):
            a = rng.integers(4) if rng.random() < eps else int(np.argmax(Q[s[0], s[1]]))
            ns, r, done = step(s, a)
            total += r
            Q[s[0], s[1], a] += alpha * (r + gamma * np.max(Q[ns[0], ns[1]]) * (not done) - Q[s[0], s[1], a])
            s = ns
            if done: break
        if s == GOAL and first_goal is None:
            first_goal = ep
        curve.append(total)
    return Q, np.array(curve), first_goal


def greedy_return(Q):
    s, tot = START, 0.0
    for _ in range(120):
        s, r, d = step(s, int(np.argmax(Q[s[0], s[1]]))); tot += r
        if d: break
    return tot, s == GOAL


def smooth(v, k=25):
    return np.convolve(v, np.ones(k) / k, mode="valid")


R = {"rows": []}
fig, ax = plt.subplots(figsize=(8, 3))
policies = {}
for eps in (0.01, 0.10, 0.20, 0.50):
    Q, curve, fg = train(eps)
    policies[eps] = np.argmax(Q, axis=2)
    gr, ok = greedy_return(Q)
    ep9 = int(np.argmax(smooth(curve) > 7.0)) + 24 if np.any(smooth(curve) > 7.0) else None
    R["rows"].append(dict(eps=eps, last100=float(curve[-100:].mean()), first100=float(curve[:100].mean()),
                          greedy_return=gr, greedy_reaches_goal=ok, first_goal_episode=fg, ep_smooth_above_7=ep9))
    ax.plot(np.arange(24, 600), smooth(curve), lw=1.1, label=f"ε = {eps}")
ax.set_xlabel("episode"); ax.set_ylabel("return per episode\n(25-episode mean, reward units)")
ax.legend(loc="lower right")
save(fig, E, "fig5_1_learning_curves.png")

open_cells = [(r, c) for r in range(H) for c in range(W) if (r, c) not in WALLS | {GOAL, PIT}]
agree = np.mean([policies[0.2][rc] == policies[0.5][rc] for rc in open_cells])
R["policy_agreement_0p1_vs_0p5"] = float(np.mean([policies[0.1][rc] == policies[0.5][rc] for rc in open_cells]))
R["policy_agreement_0p2_vs_0p5"] = float(agree)

pol = policies[0.20]
fig, ax = plt.subplots(figsize=(5.6, 4))
for r in range(H):
    for c in range(W):
        col = "white"
        if (r, c) in WALLS: col = "#888888"
        elif (r, c) == GOAL: col = "#b7e4c7"
        elif (r, c) == PIT: col = "#e5989b"
        ax.add_patch(plt.Rectangle((c, r), 1, 1, facecolor=col, edgecolor="k", lw=0.6))
        if (r, c) == GOAL: ax.text(c + .5, r + .5, "+10", ha="center", va="center")
        elif (r, c) == PIT: ax.text(c + .5, r + .5, "−10", ha="center", va="center")
        elif (r, c) not in WALLS: ax.text(c + .5, r + .5, ARROW[pol[r, c]], ha="center", va="center", fontsize=15)
ax.add_patch(plt.Rectangle((START[1] + .08, START[0] + .08), .84, .84, fill=False, lw=2, ec="#1f3b73"))
ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect("equal"); ax.grid(False)
ax.set_xticks(np.arange(W) + .5); ax.set_xticklabels(range(W)); ax.set_yticks(np.arange(H) + .5); ax.set_yticklabels(range(H))
ax.set_xlabel("column (cells)"); ax.set_ylabel("row (cells)")
save(fig, E, "fig5_2_policy.png")
R["policy_grid"] = [[("#" if (r, c) in WALLS else "G" if (r, c) == GOAL else "P" if (r, c) == PIT else ARROW[pol[r, c]])
                     for c in range(W)] for r in range(H)]
dump(E, R)
print(R)
