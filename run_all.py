"""Run Experiments 1-6 in order. Usage: python run_all.py"""
import subprocess, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ["exp01-signals", "exp02-queens", "exp03-search", "exp04-hillclimb", "exp05-rl", "exp06-neural"]:
    script = os.path.join(HERE, d, d.split("-")[0] + ".py")
    print("=" * 70, "\n", d, flush=True); t0 = time.time()
    subprocess.run([sys.executable, script], check=True)
    print(f"[{d} done in {time.time()-t0:.1f} s; figures in {d}/figs, numbers in {d}/results.json]")
