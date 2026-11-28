"""Exercise E4: how small can the KUKA be and still do the task?

Runs the task-space expert (as in Part 3) on the KUKA iiwa loaded at several global
scales. Nothing in xembody/ is edited: the scale of the 'kuka_mini' entry is changed in
memory before each evaluation.

    python experiments/e4_scale_sweep.py
    python experiments/e4_scale_sweep.py --scales 0.7 0.8 0.9 1.0 --episodes 20
"""

import argparse

import _common  # noqa: F401  (puts xembody on the path, sets the Agg backend)
import matplotlib.pyplot as plt

from xembody import expert_action
from xembody.robots import EMBODIMENTS
from xembody.rollout import evaluate, print_table, results_path, summarise, write_csv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scales", nargs="+", type=float, default=[0.70, 0.75, 0.80, 0.85, 0.90, 1.00])
    ap.add_argument("--episodes", type=int, default=20)
    args = ap.parse_args()

    policy = lambda obs, joints: expert_action(obs)  # noqa: E731
    seeds = [3000 + i for i in range(args.episodes)]   # same layouts as Part 3
    original = EMBODIMENTS["kuka_mini"]["scale"]
    rows = []
    for s in args.scales:
        EMBODIMENTS["kuka_mini"]["scale"] = s
        r = summarise(evaluate("kuka_mini", policy, seeds))
        rows.append(dict(scale=s, **r))
        print(f"scale {s:.2f}: success {100 * r['success_rate']:.0f}%", flush=True)
    EMBODIMENTS["kuka_mini"]["scale"] = original

    cols = ["scale", "success_rate", "mean_steps", "median_error_cm"]
    print_table(rows, cols, f"E4: KUKA iiwa at different scales, task-space expert ({args.episodes} episodes each)")
    write_csv(results_path("E4_scale_sweep.csv"), rows, ["scale", "n", *cols[1:]])

    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.plot([r["scale"] for r in rows], [100 * r["success_rate"] for r in rows], "o-", color="#b04fa0")
    ax.set_xlabel("KUKA iiwa global scale factor (1.0 = full size)")
    ax.set_ylabel("task success rate (%)")
    ax.set_ylim(-3, 103)
    ax.grid(alpha=0.3)
    ax.set_title(f"E4: success vs. robot size ({args.episodes} layouts per point)")
    fig.tight_layout()
    fig.savefig(results_path("E4_scale_sweep.png"), dpi=130)
    print("\nSaved results/E4_scale_sweep.csv and results/E4_scale_sweep.png")


if __name__ == "__main__":
    main()
