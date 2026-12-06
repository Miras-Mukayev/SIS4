## Tool used

Claude (Sonnet 5.5)


## Interactions

### Examples

| # | What I asked | What Claude produced | What I changed or decided |
|---|---|---|---|
| 1 | Whether my practice answers were logical | Feedback: the prediction method was correct; question 2 mixed users and req/s; question 3 was unanswered. Suggested the overhead explanation, including 5 / 97.5 = 51.3 ms per request | I wrote my own answer to question 3 | 
| 2 | Read my four `_stats.csv` files | A results table, a Little's Law check, an offered-load vs. throughput table, a per-endpoint comparison and a prediction-vs.-measured comparison | Verified against the CSVs |

Mainly, used for structuring, exploring and understanding the results in the work. Additionally, to conver my notes into structured report, as well as suggesting some ideas on how to improve the methods.


## Verification

The handout warns that AI models read percentile data badly (averaging percentiles, comparing across different sample sizes). To handle this:

- Each load level is reported as its own row. No percentiles were averaged across runs.
- I checked these values directly in the CSV files:
