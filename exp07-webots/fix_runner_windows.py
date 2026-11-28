"""Make tools/run_experiment.py work on Windows (two small fixes), then show the changed lines.

Run from the top folder of webots-robotics-sim:   python fix_runner_windows.py

Fix 1: the regex replacement contains the Windows log path; backslashes such as \\U were
       read as regex escapes ("bad escape \\U"). A lambda makes re.sub use the text as is.
Fix 2: the same path was written with backslashes into the temporary .wbt world, which
       Webots rejects ("Invalid escaped character"). Forward slashes work on Windows too.
A backup is kept as tools/run_experiment.py.bak. Running this twice is harmless.
"""
import os
import re
import shutil

P = os.path.join("tools", "run_experiment.py")
src = open(P, encoding="utf-8").read()
if not os.path.exists(P + ".bak"):
    shutil.copyfile(P, P + ".bak")

lines = src.split("\n")
out, done1, done2 = [], False, "log_args = log_args.replace" in src
for i, line in enumerate(lines):
    if not done2 and line.lstrip().startswith("src = re.sub(r'controller \"trajectory_logger\""):
        indent = line[: len(line) - len(line.lstrip())]
        out.append(indent + 'log_args = log_args.replace("\\\\", "/")   # Windows: forward slashes in the .wbt')
        done2 = True
    if "f'controller \"trajectory_logger\" controllerArgs [ {log_args} ]'" in line and "lambda m:" not in line:
        line = line.replace("f'controller \"trajectory_logger\"", "lambda m: f'controller \"trajectory_logger\"", 1)
        done1 = True
    out.append(line)
new = "\n".join(out)
open(P, "w", encoding="utf-8").write(new)

print("Fix 1 (lambda):", "applied now" if done1 else ("already present" if "lambda m: f'controller" in new else "NOT FOUND"))
print("Fix 2 (forward slashes):", "present" if "log_args = log_args.replace" in new else "NOT FOUND")
print("\nLines around the change:")
nl = new.split("\n")
k = next((i for i, l in enumerate(nl) if "log_args = log_args.replace" in l), None)
if k is not None:
    for j in range(max(0, k - 2), min(len(nl), k + 4)):
        print(f"{j + 1:4d}: {nl[j]}")
