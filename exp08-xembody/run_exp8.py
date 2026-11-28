"""Run Experiment 8 (Cross-Embodiment Transfer) end to end and package MY results.

Put this file in the top folder of AISR-Cross-Embodiment-PyBullet (next to run_all.py)
and put e4_scale_sweep.py inside experiments/. Then, with the environment active:

    python run_exp8.py            # full run, about 10-20 min
    python run_exp8.py --quick    # smaller numbers, about 5-8 min

What it does
  1. Moves the instructor's committed reference results to results_reference_instructor/
     so that results/ contains only files produced on this machine.
  2. Runs run_all.py (Parts 0 to 5 of the manual).
  3. Runs two exercises from Section 9 of the manual:
       E1  a different source robot  (04_learn_once_deploy_many.py --source xarm6)
       E4  shrink the KUKA and find the smallest scale that still works (e4_scale_sweep.py)
  4. Saves every line of terminal output to results/run_log.txt, library versions to
     results/versions.txt, and zips results/ into my_exp8_results.zip.
"""

import argparse
import os
import platform
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
REF = os.path.join(HERE, "results_reference_instructor")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    q = ap.parse_args().quick

    if os.path.isdir(RES) and not os.path.isdir(REF):
        shutil.move(RES, REF)
        print(f"Moved the instructor's reference results to {REF}")
    elif os.path.isdir(RES):
        shutil.rmtree(RES)                    # an earlier run of mine: start clean
    os.makedirs(RES, exist_ok=True)

    log = open(os.path.join(RES, "run_log.txt"), "w", encoding="utf-8")

    def run(cmd):
        line = "$ python " + " ".join(cmd)
        print("\n" + "=" * 78 + "\n" + line + "\n" + "=" * 78, flush=True)
        log.write("\n" + "=" * 78 + "\n" + line + "\n" + "=" * 78 + "\n")
        t0 = time.time()
        p = subprocess.Popen([sys.executable, *cmd], cwd=HERE, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        for out in p.stdout:
            print(out, end="", flush=True)
            log.write(out)
        p.wait()
        msg = f"[finished in {time.time() - t0:.0f} s, exit code {p.returncode}]\n"
        print(msg, flush=True); log.write(msg); log.flush()
        if p.returncode != 0:
            sys.exit(f"Stopped: '{line}' failed. Send me results/run_log.txt.")

    run(["run_all.py"] + (["--quick"] if q else []))
    n_demo, n_ep = (40, 8) if q else (60, 20)
    run(["experiments/04_learn_once_deploy_many.py", "--source", "xarm6",
         "--demos", str(n_demo), "--episodes", str(n_ep)])
    run(["experiments/e4_scale_sweep.py", "--episodes", str(n_ep)])

    import matplotlib, numpy, pybullet, sklearn  # noqa: E401
    with open(os.path.join(RES, "versions.txt"), "w") as f:
        f.write(f"date       {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"machine    {platform.platform()} / {platform.processor() or platform.machine()}\n")
        f.write(f"python     {platform.python_version()}\n")
        f.write(f"pybullet   API {pybullet.getAPIVersion()}\n")
        f.write(f"numpy      {numpy.__version__}\nsklearn    {sklearn.__version__}\n")
        f.write(f"matplotlib {matplotlib.__version__}\nmode       {'quick' if q else 'full'}\n")
    log.close()
    z = shutil.make_archive(os.path.join(HERE, "my_exp8_results"), "zip", HERE, "results")
    print(f"\nALL DONE. Send this file: {z}")


if __name__ == "__main__":
    main()
