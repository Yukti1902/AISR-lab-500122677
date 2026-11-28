**Table 7.1 e-puck swarm, 5 robots, 120 s (path, speed, stuck = mean over robots)**

| Setting | Run | Path (m) | Mean speed (m/s) | Stuck (%) | Coverage (%) |
|---|---|---|---|---|---|
| default | 1 | 6.15 | 0.0514 | 7.1 (worst 29.9) | 80 |
| default | 2 | 6.15 | 0.0514 | 7.1 (worst 29.9) | 80 |
| default | 3 | 6.15 | 0.0514 | 7.1 (worst 29.9) | 80 |
| default: mean ± SD | - | 6.15 ± 0.00 | 0.0514 ± 0.0000 | 7.1 ± 0.0 (worst 29.9 ± 0.0) | 80.5 ± 0.0 |
| cruise = 0.9 | 1 | 10.66 | 0.0890 | 3.6 (worst 4.8) | 86 |
| cruise = 0.9 | 2 | 10.66 | 0.0890 | 3.6 (worst 4.8) | 86 |
| cruise = 0.9 | 3 | 10.66 | 0.0890 | 3.6 (worst 4.8) | 86 |
| cruise = 0.9: mean ± SD | - | 10.66 ± 0.00 | 0.0890 ± 0.0000 | 3.6 ± 0.0 (worst 4.8 ± 0.0) | 85.9 ± 0.0 |

**Table 7.2 Pioneer 3-DX with lidar, 180 s (mean ± SD over runs)**

| Setting | Runs | Path (m) | Stuck (%) | Coverage (%) |
|---|---|---|---|---|
| default | 3 | 83.6 ± 0.0 | 0.0 ± 0.0 | 22.7 ± 0.0 |
| bubble = 0.15 | 3 | 13.4 ± 0.0 | 78.1 ± 0.0 | 12.1 ± 0.0 |
| bubble = 0.9 | 3 | 81.6 ± 0.0 | 0.0 ± 0.0 | 24.2 ± 0.0 |

**Exercise 1: speed vs. safety (swarm, 120 s, mean ± SD over runs)**

| cruise | Runs | Mean path per robot (m) | Coverage (%) | Worst-robot stuck (%) |
|---|---|---|---|---|
| 0.2 | 3 | 2.73 ± 0.00 | 56.2 ± 0.0 | 0.3 ± 0.0 |
| 0.4 | 3 | 5.23 ± 0.00 | 77.0 ± 0.0 | 1.6 ± 0.0 |
| 0.5 (default) | 3 | 6.15 ± 0.00 | 80.5 ± 0.0 | 29.9 ± 0.0 |
| 0.6 | 3 | 7.65 ± 0.00 | 80.9 ± 0.0 | 3.2 ± 0.0 |
| 0.8 | 3 | 9.56 ± 0.00 | 83.6 ± 0.0 | 4.0 ± 0.0 |
| 0.9 | 3 | 10.66 ± 0.00 | 85.9 ± 0.0 | 4.8 ± 0.0 |
| 1.0 | 3 | 11.50 ± 0.00 | 85.9 ± 0.0 | 6.1 ± 0.0 |

**Exercise 4: simulation time step (swarm, 120 s, mean ± SD over runs)**

| basicTimeStep | Runs | Mean path per robot (m) | Coverage (%) | Mean stuck (%) | Worst-robot stuck (%) |
|---|---|---|---|---|---|
| 8 ms | 3 | 6.82 ± 0.00 | 82.8 ± 0.0 | 0.1 ± 0.0 | 0.2 ± 0.0 |
| 32 ms (default) | 3 | 6.15 ± 0.00 | 80.5 ± 0.0 | 7.1 ± 0.0 | 29.9 ± 0.0 |
| 64 ms | 3 | 5.10 ± 0.00 | 63.3 ± 0.0 | 11.0 ± 0.0 | 15.6 ± 0.0 |
