## Files
| File | Purpose |
|---|---|
| `target.py` | The system under test: an HTTP server with 8 workers. `/items` takes 0.04 s, `/items/42` takes 0.12 s |
| `locustfile.py` | The workload: 70% `GET /items`, 30% `GET /items/42`, think time 0.5 to 1.5 s |
| `prediction.md` | Prediction written and committed before the graded runs |
| `results/` | Locust CSV output for 60, 120, 150 and 200 users |
| `report.md` | Final Report |
| `ai.md` | AI use |

## Requirements

- Python 3.10 or newer
- Locust (`pip install locust`)

## Steps

Use two terminals

**Terminal 1: start the target**
```
python target.py
```

It prints its theoretical capacity (about 125 req/s) and listens on `http://127.0.0.1:8000`.

**Terminal 2: run one load level**

```
locust -f locustfile.py --host http://127.0.0.1:8000 --headless --users ... --spawn-rate ... --run-time 90s --reset-stats --csv results/users...
```

Repeat for each load level, changing `--users` and `--csv`:

| Run | `--users` | `--spawn-rate` | `--csv` |
|---|---|---|---|
| 1 | 60 | 10 | `results/users60` |
| 2 | 120 | 20 | `results/users120` |
| 3 | 150 | 30 | `results/users150` |
| 4 | 200 | 40 | `results/users200` |

**Between runs:** stop the target with `Ctrl+C` and start it again, so each run starts clean.

## Results summary

| Users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---|---|---|---|---|---|
| 60 | 56.1 | 44 | 130 | 130 | 0% |
| 120 | 109.1 | 77 | 180 | 230 | 0% |
| 150 | 122.7 | 220 | 350 | 410 | 0% |
| 200 | 123.8 | 620 | 750 | 850 | 0% |
