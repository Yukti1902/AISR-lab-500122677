# AISR-lab-500122677

CSAI4014 Algorithms for Intelligent Systems and Robotics, lab Experiments 1-6.
Name: Yukti Gupta  |  SAP ID: 500122677  |  Roll No.: R2142231276  |  Batch: D (B.Tech CSE AI & ML B4)  |  Partner: none

## Setup (once)
    python3 -m venv ~/aisr-venv
    source ~/aisr-venv/bin/activate        # Windows: ~\aisr-venv\Scripts\activate
    pip install -r requirements.txt

## Run
    python run_all.py                       # all six, about 30-60 s (exp02 n=10 is the slow part)
or one at a time, e.g. `python exp03-search/exp03.py`.

Each script writes its figures to `expNN-*/figs/` and its measured numbers to `expNN-*/results.json`.

| Folder | Experiment |
|---|---|
| exp01-signals | Time and frequency domain, aliasing, pendulum |
| exp02-queens | Eight queens: generate-and-test vs backtracking |
| exp03-search | BFS and DFS on a carved maze |
| exp04-hillclimb | Hill climbing and random restarts |
| exp05-rl | Q-learning on a grid world |
| exp06-neural | Two-layer network on XOR (NumPy only) |

## Sources
Code follows the worked examples in the CSAI4014 Laboratory Manual (Experiments 1-6).
AI assistance: Claude (Anthropic) wrote the Python scripts from the manual's worked examples and drafted the report text; I ran every script on my own laptop and checked the output.
