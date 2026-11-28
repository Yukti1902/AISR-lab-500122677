"""Shared plotting style and output helpers for the AISR lab experiments."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "font.size": 10,
    "axes.grid": True, "grid.alpha": 0.3, "axes.spines.top": False,
    "axes.spines.right": False, "legend.frameon": False,
})

ROOT = os.path.dirname(os.path.abspath(__file__))


def outdir(exp):
    d = os.path.join(ROOT, exp, "figs")
    os.makedirs(d, exist_ok=True)
    return d


def save(fig, exp, name):
    p = os.path.join(outdir(exp), name)
    fig.tight_layout()
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    return p


def dump(exp, obj):
    with open(os.path.join(ROOT, exp, "results.json"), "w") as f:
        json.dump(obj, f, indent=2, default=float)
