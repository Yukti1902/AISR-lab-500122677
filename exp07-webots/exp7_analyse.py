"""Experiment 7: metrics, tables and figures from the runs made by exp7_runs.py.

    python exp7_analyse.py          (needs numpy and matplotlib)

Metrics follow analysis/metrics.py of the repository: path = sum of step lengths (m);
mean speed = path / duration (m/s); stuck % = share of sample intervals slower than
1 cm/s; coverage = share of a 16 x 16 grid visited by any robot (swarm: [-0.8, 0.8] m,
10 cm cells; pioneer: [-4, 4] m, 50 cm cells).
Writes analysis/exp7_figs/*.png and analysis/exp7_figs/exp7_tables.md.
"""
import csv
import glob
import os
import re
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "analysis", "runs")
OUT = os.path.join(HERE, "analysis", "exp7_figs")
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"savefig.dpi": 200, "font.size": 10, "axes.grid": True, "grid.alpha": 0.3})
GRID = {"swarm": (0.8, 0.10), "pioneer": (4.0, 0.50)}
md = []


def load(path):
    data = defaultdict(list)
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            data[row["robot"]].append((float(row["t"]), float(row["x"]), float(row["y"])))
    return data


def metrics(data, world):
    half, cell = GRID[world]
    n = int(round(2 * half / cell))
    visited = set()
    per = {}
    for robot, s in data.items():
        a = np.array(s)
        d = np.hypot(np.diff(a[:, 1]), np.diff(a[:, 2]))
        dt = np.diff(a[:, 0])
        ok = dt > 0
        path = float(d.sum())
        dur = float(a[-1, 0] - a[0, 0])
        stuck = 100.0 * float(np.mean(d[ok] / dt[ok] < 0.01)) if ok.any() else 0.0
        per[robot] = dict(path=path, speed=path / dur if dur > 0 else 0.0, stuck=stuck)
        ix = np.clip(((a[:, 1] + half) / cell).astype(int), 0, n - 1)
        iy = np.clip(((a[:, 2] + half) / cell).astype(int), 0, n - 1)
        visited.update(zip(ix.tolist(), iy.tolist()))
    cov = 100.0 * len(visited) / (n * n)
    return per, cov


def collect():
    res = defaultdict(list)                      # setting -> list of run dicts
    for path in sorted(glob.glob(os.path.join(RUNS, "*_r[0-9]*.csv"))):
        name = os.path.basename(path)[:-4]
        m = re.fullmatch(r"(swarm|pioneer)_(.+)_r(\d+)", name)
        if not m:
            continue
        world, setting, r = m.group(1), m.group(2), int(m.group(3))
        per, cov = metrics(load(path), world)
        res[(world, setting)].append(dict(run=r, file=path, per=per, cov=cov,
                                          path=np.mean([v["path"] for v in per.values()]),
                                          speed=np.mean([v["speed"] for v in per.values()]),
                                          stuck=np.mean([v["stuck"] for v in per.values()]),
                                          worst=max(v["stuck"] for v in per.values())))
    return res


def ms(v, d=2):
    v = np.asarray(v, float)
    return f"{v.mean():.{d}f} ± {v.std(ddof=1):.{d}f}" if v.size > 1 else f"{v.mean():.{d}f}"


def table(title, head, rows):
    out = [f"**{title}**", "", "| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(map(str, r)) + " |" for r in rows]
    print("\n" + "\n".join(out)); md.extend(out + [""])


def pretty(setting):
    return setting.replace("-", " = ", 1) if setting != "default" else "default"


res = collect()
if not res:
    raise SystemExit(f"No runs found in {RUNS}. Run exp7_runs.py first.")

# ---------------- Table 7.1: swarm default vs cruise = 0.9 (per run and mean ± SD)
rows = []
for setting in ("default", "cruise-0.9"):
    runs = sorted(res.get(("swarm", setting), []), key=lambda r: r["run"])
    for r in runs:
        rows.append([pretty(setting), r["run"], f"{r['path']:.2f}", f"{r['speed']:.4f}",
                     f"{r['stuck']:.1f} (worst {r['worst']:.1f})", f"{r['cov']:.0f}"])
    if runs:
        rows.append([f"{pretty(setting)}: mean ± SD", "-", ms([r["path"] for r in runs]), ms([r["speed"] for r in runs], 4),
                     ms([r["stuck"] for r in runs], 1) + f" (worst {ms([r['worst'] for r in runs], 1)})", ms([r["cov"] for r in runs], 1)])
table("Table 7.1 e-puck swarm, 5 robots, 120 s (path, speed, stuck = mean over robots)",
      ["Setting", "Run", "Path (m)", "Mean speed (m/s)", "Stuck (%)", "Coverage (%)"], rows)

# ---------------- Table 7.2: pioneer
rows = []
for setting in ("default", "bubble-0.15", "bubble-0.9"):
    runs = sorted(res.get(("pioneer", setting), []), key=lambda r: r["run"])
    if runs:
        rows.append([pretty(setting), len(runs), ms([r["path"] for r in runs], 1), ms([r["stuck"] for r in runs], 1),
                     ms([r["cov"] for r in runs], 1)])
table("Table 7.2 Pioneer 3-DX with lidar, 180 s (mean ± SD over runs)",
      ["Setting", "Runs", "Path (m)", "Stuck (%)", "Coverage (%)"], rows)

# ---------------- Exercise 1: cruise sweep
cruise = []
for setting, runs in res.items():
    if setting[0] == "swarm" and (setting[1] == "default" or setting[1].startswith("cruise-")):
        c = 0.5 if setting[1] == "default" else float(setting[1].split("-")[1])
        cruise.append((c, runs))
cruise.sort()
if len(cruise) >= 3:
    rows = [[f"{c:.1f}" + (" (default)" if c == 0.5 else ""), len(r), ms([x["path"] for x in r]), ms([x["cov"] for x in r], 1),
             ms([x["worst"] for x in r], 1)] for c, r in cruise]
    table("Exercise 1: speed vs. safety (swarm, 120 s, mean ± SD over runs)",
          ["cruise", "Runs", "Mean path per robot (m)", "Coverage (%)", "Worst-robot stuck (%)"], rows)
    cs = np.array([c for c, _ in cruise])
    cov_m = np.array([np.mean([x["cov"] for x in r]) for _, r in cruise]); cov_s = np.array([np.std([x["cov"] for x in r], ddof=1) if len(r) > 1 else 0 for _, r in cruise])
    wst_m = np.array([np.mean([x["worst"] for x in r]) for _, r in cruise]); wst_s = np.array([np.std([x["worst"] for x in r], ddof=1) if len(r) > 1 else 0 for _, r in cruise])
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.errorbar(cs, cov_m, yerr=cov_s, fmt="o-", capsize=3, color="#1f3b73", label="coverage of arena")
    ax.errorbar(cs, wst_m, yerr=wst_s, fmt="s--", capsize=3, color="#c0392b", label="worst-robot stuck time")
    ax.set_xlabel("cruise speed setting (fraction of maximum wheel speed)"); ax.set_ylabel("percentage (%)")
    ax.set_ylim(-3, 103); ax.legend(loc="center left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig7_4_ex1_speed_vs_safety.png")); plt.close(fig)

# ---------------- Exercise 4: time step
ts = []
for setting, runs in res.items():
    if setting[0] == "swarm" and (setting[1] == "default" or setting[1].startswith("timestep-")):
        ms_ = 32 if setting[1] == "default" else int(setting[1].split("-")[1])
        ts.append((ms_, runs))
ts.sort()
if len(ts) >= 2:
    rows = [[f"{m} ms" + (" (default)" if m == 32 else ""), len(r), ms([x["path"] for x in r]), ms([x["cov"] for x in r], 1),
             ms([x["stuck"] for x in r], 1), ms([x["worst"] for x in r], 1)] for m, r in ts]
    table("Exercise 4: simulation time step (swarm, 120 s, mean ± SD over runs)",
          ["basicTimeStep", "Runs", "Mean path per robot (m)", "Coverage (%)", "Mean stuck (%)", "Worst-robot stuck (%)"], rows)

# ---------------- trajectory figures (run 1 of each)
def traj_fig(world, setting, fname, title):
    runs = sorted(res.get((world, setting), []), key=lambda r: r["run"])
    if not runs:
        return
    data = load(runs[0]["file"])
    half, cell = GRID[world]
    fig, ax = plt.subplots(figsize=(5.2, 5))
    for robot, s in sorted(data.items()):
        a = np.array(s)
        ax.plot(a[:, 1], a[:, 2], lw=0.9, label=robot)
        ax.plot(a[0, 1], a[0, 2], "o", ms=4, color="k")
    ax.set_xlim(-half - cell, half + cell); ax.set_ylim(-half - cell, half + cell); ax.set_aspect("equal")
    ax.set_xticks(np.arange(-half, half + 1e-9, cell * (2 if world == "swarm" else 2)))
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
    ax.set_title(f"{title} (run 1, coverage {runs[0]['cov']:.0f}%)", fontsize=10)
    if world == "swarm":
        ax.legend(fontsize=7, loc="upper right")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, fname)); plt.close(fig)


traj_fig("swarm", "default", "fig7_2_swarm_trajectories_default.png", "e-puck swarm, default, 120 s")
traj_fig("swarm", "cruise-0.9", "fig7_2b_swarm_trajectories_cruise0.9.png", "e-puck swarm, cruise = 0.9, 120 s")
traj_fig("pioneer", "default", "fig7_3_pioneer_trajectory_default.png", "Pioneer 3-DX, default, 180 s")
traj_fig("pioneer", "bubble-0.15", "fig7_3b_pioneer_trajectory_bubble0.15.png", "Pioneer 3-DX, bubble = 0.15 m, 180 s")

# per-robot detail for the record
detail = []
for (world, setting), runs in sorted(res.items()):
    for r in sorted(runs, key=lambda x: x["run"]):
        for robot, v in sorted(r["per"].items()):
            detail.append([world, pretty(setting), r["run"], robot, f"{v['path']:.2f}", f"{v['speed']:.4f}", f"{v['stuck']:.1f}"])
with open(os.path.join(OUT, "exp7_per_robot.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["world", "setting", "run", "robot", "path_m", "mean_speed_mps", "stuck_pct"]); w.writerows(detail)
with open(os.path.join(OUT, "exp7_tables.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(md))
# ---------------- combined figures for the report
def coverage_grid(data, world):
    half, cell = GRID[world]
    n = int(round(2 * half / cell))
    g = np.zeros((n, n))
    for s in data.values():
        a = np.array(s)
        ix = np.clip(((a[:, 1] + half) / cell).astype(int), 0, n - 1)
        iy = np.clip(((a[:, 2] + half) / cell).astype(int), 0, n - 1)
        g[iy, ix] = 1
    return g


def draw_paths(ax, data, world, start_dots=True, legend=True):
    half, cell = GRID[world]
    for robot, s in sorted(data.items()):
        a = np.array(s)
        ax.plot(a[:, 1], a[:, 2], lw=0.9, label=robot)
        if start_dots:
            ax.plot(a[0, 1], a[0, 2], "o", ms=4, color="k")
    ax.set_xlim(-half - cell / 2, half + cell / 2); ax.set_ylim(-half - cell / 2, half + cell / 2); ax.set_aspect("equal")
    ax.set_xlabel("x (m)"); ax.set_ylabel("y (m)")
    if legend:
        ax.legend(fontsize=7, loc="upper right")


runs = sorted(res.get(("swarm", "default"), []), key=lambda r: r["run"])
if runs:
    data = load(runs[0]["file"]); half, cell = GRID["swarm"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.6))
    draw_paths(a1, data, "swarm"); a1.set_title("trajectories (dot = start)", fontsize=10)
    g = coverage_grid(data, "swarm")
    a2.imshow(g, origin="lower", extent=[-half, half, -half, half], cmap="Greens", vmin=0, vmax=1.4)
    a2.set_xticks(np.arange(-half, half + 1e-9, 0.2)); a2.set_yticks(np.arange(-half, half + 1e-9, 0.2))
    a2.set_xlabel("x (m)"); a2.set_ylabel("y (m)"); a2.grid(False)
    a2.set_title(f"visited 10 cm cells: {100 * g.mean():.0f}% of 16 x 16 grid", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig7_2_swarm_trajectories_and_coverage.png")); plt.close(fig)

pa = sorted(res.get(("pioneer", "default"), []), key=lambda r: r["run"])
pb = sorted(res.get(("pioneer", "bubble-0.15"), []), key=lambda r: r["run"])
if pa and pb:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8))
    for ax, rr, ttl in ((axes[0], pa[0], "default (bubble = 0.45 m)"), (axes[1], pb[0], "bubble = 0.15 m")):
        d = load(rr["file"]); draw_paths(ax, d, "pioneer", legend=False)
        a = np.array(next(iter(d.values()))); ax.plot(a[-1, 1], a[-1, 2], "x", color="#c0392b", ms=8, mew=2)
        ax.set_title(f"{ttl}: path {rr['path']:.1f} m, stuck {rr['stuck']:.0f}%, coverage {rr['cov']:.0f}%", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig7_3_pioneer_trajectories.png")); plt.close(fig)
print("combined figures written")
print(f"\nFigures and tables written to {OUT}")
