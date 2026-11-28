"""Experiment 7: run every simulation the report needs, headless, each with its own CSV.

Put this file in the top folder of webots-robotics-sim (next to README.md) and run
    python exp7_runs.py            # everything (about 15-30 min, Webots runs headless)
    python exp7_runs.py swarm      # only one part: swarm | pioneer | ex1 | ex4
Already finished runs are skipped, so you can stop and restart it safely.

Runs
  Table 7.1  swarm, default and cruise=0.9, 3 runs each, 120 s
  Table 7.2  pioneer, default, bubble=0.15 and bubble=0.9, 3 runs each, 180 s
  Exercise 1 (GUIDE.md, Speed vs. safety): swarm cruise = 0.2, 0.4, 0.6, 0.8, 1.0, 3 runs each
  Exercise 4 (GUIDE.md, Time step): swarm with basicTimeStep 8 and 64 ms, 3 runs each
             (the default 32 ms runs are the Table 7.1 default runs). The world file is
             restored to 32 ms afterwards.
Everything printed is also saved in analysis/runs/exp7_run_log.txt.
"""
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "analysis", "runs")
WORLD = os.path.join(HERE, "worlds", "swarm_arena.wbt")
REPEATS = 3
os.makedirs(RUNS, exist_ok=True)
LOG = open(os.path.join(RUNS, "exp7_run_log.txt"), "a", encoding="utf-8")


def say(msg):
    print(msg, flush=True)
    LOG.write(msg + "\n"); LOG.flush()


def run(world, seconds, name, sets=()):
    if os.path.exists(os.path.join(RUNS, name + ".csv")):
        say(f"[skip] {name} already done")
        return
    cmd = [sys.executable, os.path.join("tools", "run_experiment.py"), world, "--seconds", str(seconds), "--name", name]
    if sets:
        cmd += ["--set", *sets]
    say("\n$ python " + " ".join(cmd[1:]))
    t0 = time.time()
    p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    say(p.stdout.rstrip())
    if p.stderr.strip():
        say(p.stderr.rstrip())
    say(f"[{name}: {time.time() - t0:.0f} s wall time, exit {p.returncode}]")
    if not os.path.exists(os.path.join(RUNS, name + ".csv")):
        say(f"!! {name} produced no CSV. Open the world in the Webots window once, then rerun this script.")


def set_timestep(ms):
    with open(WORLD, encoding="utf-8") as f:
        txt = f.read()
    new, n = re.subn(r"basicTimeStep\s+\d+", f"basicTimeStep {ms}", txt)
    if n == 0:  # WorldInfo without an explicit basicTimeStep (default 32)
        new = txt.replace("WorldInfo {", f"WorldInfo {{\n  basicTimeStep {ms}", 1)
    with open(WORLD, "w", encoding="utf-8") as f:
        f.write(new)


def swarm():
    for r in range(1, REPEATS + 1):
        run("swarm", 120, f"swarm_default_r{r}")
        run("swarm", 120, f"swarm_cruise-0.9_r{r}", ["cruise=0.9"])


def pioneer():
    for r in range(1, REPEATS + 1):
        run("pioneer", 180, f"pioneer_default_r{r}")
        run("pioneer", 180, f"pioneer_bubble-0.15_r{r}", ["bubble=0.15"])
        run("pioneer", 180, f"pioneer_bubble-0.9_r{r}", ["bubble=0.9"])


def ex1():
    for c in ("0.2", "0.4", "0.6", "0.8", "1.0"):
        for r in range(1, REPEATS + 1):
            run("swarm", 120, f"swarm_cruise-{c}_r{r}", [f"cruise={c}"])


def ex4():
    backup = WORLD + ".orig"
    shutil.copyfile(WORLD, backup)
    try:
        for ms in (8, 64):
            set_timestep(ms)
            say(f"\n# Exercise 4: basicTimeStep set to {ms} ms in worlds/swarm_arena.wbt")
            for r in range(1, REPEATS + 1):
                run("swarm", 120, f"swarm_timestep-{ms}_r{r}")
    finally:
        shutil.copyfile(backup, WORLD)
        os.remove(backup)
        say("# worlds/swarm_arena.wbt restored to its original time step")


PARTS = {"swarm": swarm, "pioneer": pioneer, "ex1": ex1, "ex4": ex4}
if __name__ == "__main__":
    chosen = sys.argv[1:] or list(PARTS)
    say(f"\n===== exp7_runs.py started {time.strftime('%Y-%m-%d %H:%M:%S')} parts={chosen}")
    for part in chosen:
        PARTS[part]()
    say("\nALL DONE. Now run:  python exp7_analyse.py")
