# SIS 4: Simple performance test

Repository: https://github.com/Miras-Mukayev/SIS4

> Everything was run on my own machine, similar to experiment introduced in SIS4 against `127.0.0.1`.

---

## 1. Target

A small HTTP server (`target.py`) with a fixed number of workers, modified from the practice version.

### Target changes
- WORKERS: 5 -> 8
- /items work time: 0.04 s
- /items/42 work time: 0.12 s 

## 2. Workload model

| Operation | Weight | Work time |
|---|---|---|
| `GET /items` (list) | 7 (70%) | 0.04 s |
| `GET /items/42` (detail) | 3 (30%) | 0.12 s |

- Think time: uniform between 0.5 and 1.5 s (mean 1.0 s).
- I have no analytics, 70/30 split was selected, where users browse a list more often than they open a detail page.
- Average work per request = 0.7 × 0.04 + 0.3 × 0.12 = 0.064 s.

## 3. Performance requirement

With **120 concurrent users** on **`GET /items`**: p95 under **150 ms**, p99 under **200 ms**, error rate under **1%**, sustained for **90 s**, on **my pc (README details)**

Result: the 120-user run measured p95 = 140 ms, p99 = 170 ms, 0% errors, so the requirement is **met**. 

The same requirement is **not met** at 150 users, after the knee (p95 = 310 ms, p99 = 390 ms).

## 4. Load test

- Tool: Locust
- Load levels: 60, 120, 150 and 200 concurrent users (below, near and above the knee)
- Duration: 90 s per run, increased duration slightly from experiment. 
- `target.py` was restarted before each run.
- Main data: `results/users60_stats.csv`, `users120_stats.csv`, `users150_stats.csv`, `users200_stats.csv`, additional information and history in other files inside results.

```
locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 60  --spawn-rate 10 --run-time 90s --reset-stats --csv results/users60
locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 120 --spawn-rate 20 --run-time 90s --reset-stats --csv results/users120
locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 150 --spawn-rate 30 --run-time 90s --reset-stats --csv results/users150
locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users 200 --spawn-rate 40 --run-time 90s --reset-stats --csv results/users200
```

## 5. Results

All values are from the `Aggregated` / endpoint rows of each `_stats.csv`. Each row is a separate run. Percentiles were **not** averaged across runs.

### 5.1 Aggregated

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Mean (ms) | Error rate |
|---|---|---|---|---|---|---|
| 60 | 56.1 | 44 | 130 | 130 | 68.5 | 0% |
| 120 | 109.1 | 77 | 180 | 230 | 93.8 | 0% |
| 150 | 122.7 | 220 | 350 | 410 | 220.5 | 0% |
| 200 | 123.8 | 620 | 750 | 850 | 614.0 | 0% |

The mean is shown beside the percentiles for reference only. The conclusions rely on the percentiles.

### 5.2 Per endpoint

| Users | Endpoint | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) |
|---|---|---|---|---|---|
| 60 | GET /items | 38.7 | 42 | 51 | 63 |
| 60 | GET /items/[id] | 17.4 | 120 | 130 | 140 |
| 120 | GET /items | 76.2 | 59 | 140 | 170 |
| 120 | GET /items/[id] | 32.8 | 140 | 220 | 260 |
| 150 | GET /items | 86.0 | 190 | 310 | 390 |
| 150 | GET /items/[id] | 36.8 | 280 | 380 | 460 |
| 200 | GET /items | 87.2 | 600 | 710 | 780 |
| 200 | GET /items/[id] | 36.6 | 670 | 790 | 850 |

### 5.3 Reading the numbers

- **Throughput vs. offered load.** Without queueing, each user generates about 1 / (1.0 + 0.064) = 0.94 req/s. The server delivered the offered load at 60 users, but not at higher levels:

| Users | Offered load (users × 0.94) | Measured throughput |
|---|---|---|
| 60 | 56.4 | 56.1 |
| 120 | 112.8 | 109.1 |
| 150 | 141.0 | 122.7 |
| 200 | 188.0 | 123.8 |

  At 200 users the server delivered only 123.8 req/s of the 188 req/s offered. The remaining demand did not fail (0% errors). It waited in the queue and appeared as latency.

- (response time = users / throughput − think time): at 150 users it gives 0.222 s (measured mean 220 ms), and at 200 users 0.616 s (measured mean 614 ms).
- At 60 users the medians are 42 and 120 ms (a 78 ms gap). At 200 users they are 600 and 670 ms. Queue wait (about 550 ms) is shared by both endpoints and dominates the response time.

## 6. Prediction and the gap

Predictions inside prediction.md

| Item | Predicted | Measured | Difference |
|---|---|---|---|
| Theoretical capacity | 125 req/s | n/a | n/a |
| Real capacity | about 122 req/s | 123.8 req/s | measured 1.5% higher than my adjusted prediction, 1.0% below theoretical |
| Users at the knee | about 133 (expect about 130) | about 132 by calculation; plateau reached by 150 users | close |
| Throughput at 60 users | 56 | 56.1 | same |
| Throughput at 120 users | 113 | 109.1 | slightly below range |
| p95 at low load | list 45 to 50, detail 125 to 130 | list 51, detail 130 | list slightly above |

Knee calculation from measured capacity: 123.8 req/s × (1.0 s think + 0.064 s work) ≈ 132 users.

### Where the prediction was off, and why

1. I assumed capacity would fall 2 to 3% below theoretical because of my practice run (97.5 vs 100 req/s), and majority of the predictions was based upon similar system's result, but in different conditions. The results i achieve were within my expectations and satisfactory. I estimated additional delay in my assumption, therefore reported values for prediction were slightly above what was seen in Experiment 1, however this assumption was wrong, so actual results were showing better performance than my assumed one.
2. Real capacity was slightly better than expected, knee is almost the same, but for 120 users, there is worse actual result for time, which may be related to being close to the limit, therefore queue possibly already takes place, affecting time to execute for some, lowering the throughput

## 7. Conclusion

- **Where is the knee?** Between 120 and 150 users, about 132 users by calculation (about 124 req/s).
Below it, throughput grows with users and latency stays near the work time. 
Above it, throughput is flat at about 123-124 req/s while the median rises from 220 ms (150 users) to 620 ms (200 users) and p99 reaches 850 ms.

- **What I would investigate next in a real system:**
  1. I will run load generator on a separate machine, getting rid of possible issue introduced in experiment, to remove its CPU use from the measurement.
  2. Possibly use more levels between 120 and 150 users, so we can investigate behaviour about the knee in more detail as it is most problematic region, and locate the knee more exactly.
  3. Whether the traffic mix and think time of the real system will be matching my assumed 70/30 and 1.0 s.

## 8. Limitations

- The workload mix and think time are assumed, not measured from real users.
- Locust and the target run on the same machine, so they compete for CPU.
- Each load level was run once, so I have no estimate of run-to-run variance.
- The work is simulated with `time.sleep` (artificial), so there is no real CPU, I/O or database load.

## 9. Files and reproduction

See `README.md` for setup, commands and environment details.