# Experiment 8: Cross-Embodiment Transfer of a Manipulation Skill (PyBullet)

Source project: AISR-Cross-Embodiment-PyBullet (README.md, MANUAL.md), used unchanged.
Added: `run_exp8.py` (top folder of the project) and `e4_scale_sweep.py` (in `experiments/`).
Run on 29 Nov 2026: Windows 11 Pro 25H2, Intel Core i5-1155G7, conda env aisr-xembody (Miniforge),
Python 3.11.18, PyBullet API 202010061, NumPy 2.4.6, scikit-learn 1.9.1, Matplotlib 3.11.2 (results/versions.txt).

## Commands
    conda env create -f environment.yml
    conda activate aisr-xembody
    python experiments/00_check_setup.py        # SETUP OK
    python run_exp8.py                          # full run_all.py, then E1 and E4; log in results/run_log.txt

## Exercises (MANUAL.md Section 9)
- E1: `python experiments/04_learn_once_deploy_many.py --source xarm6 --demos 60 --episodes 20`
- E4: `python experiments/e4_scale_sweep.py --episodes 20` (KUKA scale 0.70-1.00; 100% success from 0.85)

## Folders
results/   CSV tables, run log, versions        figs/   figures of Parts 0-6 (+ demo GIF)
exercises/ E1 and E4 CSV and PNG

## Sources and AI tools
MANUAL.md / README.md of the project. Claude (Anthropic) wrote run_exp8.py and e4_scale_sweep.py
and drafted the report text; I installed the environment and ran every experiment.
