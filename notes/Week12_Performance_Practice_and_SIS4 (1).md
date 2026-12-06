# Week 12 — Performance testing

**Practice handout and SIS 4 brief**
Software Testing and Debugging · KBTU 2026

---

## One rule before anything else

**Never run a load test against a system you do not own or have written permission to
test.**

Not the Toolshop. Not Kaspi. Not your employer's production system. Not a public API.
A load test is technically indistinguishable from a denial-of-service attack, and people
have been dismissed and prosecuted for exactly this.

Everything tonight runs on **your own machine**, on `127.0.0.1`. The same rule applies to
SIS 4.

---

## Part 0 — Setup (5 minutes)

You need **Python 3.10 or newer** and **pip**.

```bash
pip install locust
locust --version
```

Save the two files below into the same folder.

---

## target.py

A deliberately small server. It does nothing useful on purpose. Read it — everything you
need to predict tonight's result is in the first two lines.

```python
"""
target.py - a deliberately small server, for load testing practice.

Run it:   python3 target.py
It listens on http://127.0.0.1:8000
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 5          # how many requests the server works on at once
WORK_SECONDS = 0.05  # how long one request takes to process

gate = threading.Semaphore(WORKERS)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        with gate:                      # only WORKERS get through here at a time
            time.sleep(WORK_SECONDS)
            body = json.dumps({"ok": True, "path": self.path}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, *args):
        pass                            # quiet, so you can watch Locust instead


if __name__ == "__main__":
    print("listening on http://127.0.0.1:8000")
    print(f"capacity: {WORKERS} / {WORK_SECONDS} s = "
          f"{int(WORKERS / WORK_SECONDS)} requests per second")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
```

That semaphore is a connection pool with the costume removed. Every real system has a
`WORKERS` number somewhere — in a thread pool, a connection pool, a database. It is just
harder to find.

---

## locustfile.py

```python
"""
locustfile.py - one virtual user hitting the practice target.

Run it:
    locust -f locustfile.py --host http://127.0.0.1:8000
Then open http://localhost:8089
"""
from locust import HttpUser, between, task


class PracticeUser(HttpUser):
    # Think time: a real user pauses between actions. Without this, one
    # virtual user generates the load of about twenty real ones.
    wait_time = between(0.5, 1.5)

    @task(7)
    def list_items(self):
        # name= groups requests in the report. Without it, parameterised
        # URLs produce thousands of separate rows.
        self.client.get("/items", name="GET /items")

    @task(3)
    def view_item(self):
        self.client.get("/items/42", name="GET /items/[id]")
```

The weights (`@task(7)` and `@task(3)`) are your workload model, expressed in code: seven
list requests for every three detail requests.

---

## Part 1 — Predict (10 minutes, in pairs)

**Do this before you run anything.** Write your three numbers down.

Little's Law is the only tool you need:

> **L = λ × W**
> concurrency = throughput × response time

1. **What is the server's capacity, in requests per second?**
   You have `WORKERS` and `WORK_SECONDS`. That is enough.

2. **How many requests per second does one virtual user generate?**
   Think time averages 1.0 s. Add the response time you expect at low load.

3. **How many users will it take to saturate the server?**

```
Server capacity:   __________ req/s
Per user:          __________ req/s
Users at the knee: __________
```

Committing to a prediction before the measurement is what separates an engineer from
someone operating a tool. It is also the only way to find out whether your mental model of
the system was right.

---

## Part 2 — Run it (20 minutes)

**Terminal 1:**
```bash
python3 target.py
```

**Terminal 2:**
```bash
locust -f locustfile.py --host http://127.0.0.1:8000
```

Open **http://localhost:8089**.

Run these steps, giving each one about a minute to settle:

| Step | Users | Spawn rate |
|---|---|---|
| 1 | 20 | 5 |
| 2 | 50 | 10 |
| 3 | 100 | 20 |
| 4 | 150 | 25 |
| 5 | 200 | 50 |

At each step record three numbers from the **Statistics** tab:

| Users | Requests/s | Median (50%) | p95 |
|---|---|---|---|
| 20 | | | |
| 50 | | | |
| 100 | | | |
| 150 | | | |
| 200 | | | |

Watch the **Charts** tab as you go. You are looking for the moment the two lines stop
moving together.

### What you are looking for

- **Below the knee** — requests per second rise in step with the user count; response time
  stays near 50 ms.
- **At the knee** — requests per second stop rising, whatever you add.
- **Above it** — throughput flat or falling, response time climbing without limit, and p95
  and p99 separating dramatically from the median.

### Then answer

1. Where was the knee?
2. How close was your prediction?
3. **Why is the measured capacity slightly below the theoretical one?**

Question 3 is the interesting one. Think about HTTP overhead, thread scheduling, and the
fact that your load generator is running on the same machine as the target.

**Stop the test when you are done.** Do not leave a load generator running.

---

## Running it headless

For a repeatable run you can put in a report or a pipeline:

```bash
locust -f locustfile.py --host http://127.0.0.1:8000 \
       --headless --users 200 --spawn-rate 50 --run-time 60s \
       --csv results
```

This writes `results_stats.csv` and `results_stats_history.csv` — which is what you want
for SIS 4, rather than a screenshot.

---

# SIS 4 — Simple performance test

**Weight:** 5 points · **Deadline:** week 14 · **AI policy:** Level 1 (allowed, with
disclosure)

> **SIS 3 — the CI pipeline — is due week 13.** That is the nearer deadline. Do not start
> this one instead of finishing that one.

## What you are producing

A small performance test, run against a target you control, written up as a report. The
report matters as much as the test.

### 1. A target you own

Either tonight's `target.py` with your own changes, or any small application you run
locally. Change something and say what: more workers, slower work, an endpoint that is
deliberately slower than the others.

**Not a public site. Not your employer's system.** Same rule as tonight.

### 2. A workload model

Which operations, in what proportion, with what think time. State where the mix came from
— even if the honest answer is "I assumed it, because I have no analytics."

### 3. A performance requirement

In the six-part form from the lecture:

> With **[N] concurrent users** on **[which operation]**: p95 under **[X] ms**, p99 under
> **[Y] ms**, error rate under **[Z]%**, sustained for **[duration]**, on **[environment]**
> with **[data volume]**.

### 4. A load test

In Locust or JMeter, run at **three or more load levels**.

### 5. Results as a table

| Load level | Throughput (req/s) | p50 | p95 | p99 | Error rate |
|---|---|---|---|---|---|

Percentiles, not averages. If you report a mean, report it beside the percentiles and not
instead of them.

### 6. A prediction, and an explanation of the gap

Written **before** you ran it. Then: how close was it, and what accounts for the
difference?

### 7. One conclusion

Where is the knee, and what would you investigate next if this were a real system?

---

## How it is graded

| Criterion | Points | What I check |
|---|---|---|
| It is reproducible | 1.5 | The repo has the target, the test, and a README that lets me run both. Conditions recorded: machine, data, load profile, duration |
| The numbers are read correctly | 1.5 | Percentiles not averages; throughput distinguished from offered load; the knee claim supported by the data shown |
| You predicted and explained | 1.5 | A prediction written before the run, and an honest account of where it was wrong and why |
| Report quality | 0.5 | Readable, with the requirement stated and the conclusion actionable |

**A result without its conditions scores nothing.** A performance number with no record of
the environment, the data and the load profile is a number without a meaning.

**Being wrong with a good explanation scores higher than being right with none.** That is
the point of requirement 6.

---

## Submission

Push to a repository and post the link in the course chat before the week 14 session.
Include your AI appendix: prompts used, raw output, what you changed and why.

**One warning on AI for this assignment:** models read percentile data badly. They will
average percentiles across runs, compare across different sample sizes, and sound
confident doing it. Check every number a model reports about your results yourself.

---

## Further reading

- JMeter user manual, CLI mode — https://jmeter.apache.org/usermanual/get-started.html
- Locust quick start — https://docs.locust.io/en/stable/quickstart.html
- Locust, writing a locustfile — https://docs.locust.io/en/stable/writing-a-locustfile.html
