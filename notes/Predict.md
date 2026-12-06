1)
Server capacity: Workers/Work_seconds = 5/0.05 = 100 req/s
Per user: 1/(Think t. + Response t.) = 1 / (1+0.05) = 0.9524 req/s
Users at the knee: Capacity / Per user = 100 / 0.9524 = 105 users


2)
| Users | Requests/s | Median (50%) | p95 |
|---|---|---|---|
| 20 | 19.1 | 53 | 58 |
| 50 | 48.5 | 56 | 71 |
| 100 | 92.5 | 83 | 150 |
| 150 | 97.5 | 540 | 620 |
| 200 | 97.6 | 1000 | 1100 |

1. Where was the knee?
The knee was when the users amound was between 100 and 150, since there is a hard limit of about 97.5 requests/s. Little's Law gives 97.5 / 0.952 ≈ 102 users, based on the formula and actual found out capacity
2. How close was your prediction?
Since we predicted knee to be about 105 users, it is near the theoretical prediction of 102 users. Measure capacity by the experiment approached 97.5, so knee was lower that predicted.
3. Why is the measured capacity slightly below the theoretical one?
There could be several reasons, such as that 1 request can take up more time than stated (0.05) due to internal slight delays to make operations. Additionally, since we run all on the same machine, both use same resources, so additional time delays may be introduced.
