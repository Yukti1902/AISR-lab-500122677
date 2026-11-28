# Experiment 7: Webots, reactive swarm and lidar navigation

Source project: https://github.com/reshamrajs/webots-robotics-sim (README.md, GUIDE.md), used unchanged
except `tools/run_experiment.py` (copy in `tools/`).
Run on: Webots R2025a, Windows 11 Pro 25H2, Intel Core i5-1155G7, Python 3.14.3, 28-29 Nov 2026.

## Changed file: tools/run_experiment.py (two Windows fixes, lines 72-74)
1. `re.sub(...)` replacement passed as a `lambda`, because the Windows log path (`C:\Users\...`)
   made Python read `\U` as a regex escape ("bad escape \U").
2. `log_args = log_args.replace("\\", "/")`, because Webots rejects backslashes inside .wbt strings
   ("Invalid escaped character"). `fix_runner_windows.py` applies both fixes.

## Commands run (from the webots-robotics-sim folder)
    python fix_runner_windows.py
    python exp7_runs.py          # 33 headless runs, 3 repeats per setting, each saved as runs/<setting>_r<k>.csv
    python exp7_analyse.py       # tables (figs/exp7_tables.md) and figures (figs/*.png)

Settings: swarm default and cruise = 0.2, 0.4, 0.6, 0.8, 0.9, 1.0 (120 s); swarm basicTimeStep 8 and 64 ms
(Exercise 4, world restored to 32 ms afterwards); Pioneer default, bubble = 0.15 and 0.9 (180 s).
Exercises attempted (GUIDE.md): 1 (speed vs. safety) and 4 (time step).
Observation: every repeat of a setting gave identical numbers on this machine (headless, noise = 0).

## Sources and AI tools
GUIDE.md / README.md of the repository; Claude (Anthropic) wrote exp7_runs.py, exp7_analyse.py and
fix_runner_windows.py and diagnosed the two Windows errors. All simulations were run by me.
