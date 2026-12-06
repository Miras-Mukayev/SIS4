## Target changes
- WORKERS: 5 -> 8
- /items work time: 0.04 s
- /items/42 work time: 0.12 s 

## Workload model
- 70% GET /items, 30% GET /items/42 (assumed, no analytics)
- Think time: uniform 0.5 to 1.5 s (mean 1.0 s)

## Numbers

Average work per request = 0.7 x 0.04 + 0.3 x 0.12 = 0.064 s

| Quantity | Formula | Prediction |
|---|---|---|
| Theoretical capacity | 8 / 0.064 | 125 req/s |
| Expected real capacity | ~2-3% lower, based on the practice run (97.5 vs 100) | ~122 req/s |
| Per-user rate | 1 / (1.0 + 0.064) | 0.94 req/s |
| Users at the knee | 125 / 0.94 | ~133 (expected ~130 (122 req/s used)) |

## Latency predictions (low load)
- GET /items: p95 around 46 ms
- GET /items: p99 around 50 ms
- GET /items/[id]: p95 around 126 ms
- GET /items/[id]: p99 around 130 ms

## Expected behaviour
- Below the knee (e.g. 60 users): 60 * 0.94 ~ 56 req/s 
- Near the knee (e.g. 120 users): 120 * 0.94 ~ 113 req/s
- Above the knee (e.g. 200 users): throughput flat at about 120-122 req/s,
  latency growing, p95/p99 separating from median.

## Why I expect real capacity below theoretical
Since from the experiment, we know that theoretical time per requests and other time delays may be introduced, therefore the knee and capacity of the system may be 2-4% below what is expected. Therefore, while in number, system can handle 125 req/s, in practice it's limit is 120 req/s (like in practice before 100 vs 97.5 req/s)

______
