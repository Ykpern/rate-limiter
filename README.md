# API Rate Limiter

Rate limiting has several valid implementations with different burst behaviour. This project compares the admission pattern of a token bucket with a bounded sliding window.

[![Tests](https://github.com/Ykpern/rate-limiter/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/rate-limiter/actions/workflows/tests.yml)

## Start with a reproducible request

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/rate-limiter.git
cd rate-limiter
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

### Direct domain commands

Print the token-bucket admission decision during an eight-request synthetic burst.

```sh
python token_bucket.py --capacity 3 --rate 1 --requests 8
```

## Compare algorithms on the same timestamps

The token bucket refills by elapsed time under a lock and consumes a token when possible. The scenario records allow/deny decisions per client. The sliding-window model uses an independent deque per client, evicts timestamps outside its window and reports a suggested retry delay.

A token bucket credits elapsed time, whereas a sliding window retains historical admissions until they age out. Their decisions can legitimately differ at boundaries; the fixture is not a throughput benchmark.

### Sliding-window admission

Each client has its own queue of admitted timestamps. The time window controls eviction and the next eligible retry interval.

```mermaid
flowchart TD
    A["Configured capacity and rate"] --> B["Derive window width"]
    B --> C["Next client request and time"]
    C --> D{"Clock precedes latest client timestamp?"}
    D -->|Yes| X["Reject nonmonotonic time"]
    D -->|No| E["Evict timestamps outside the window"]
    E --> F{"Queue already at capacity?"}
    F -->|Yes| G["Deny and calculate retry delay"]
    F -->|No| H["Append timestamp and allow"]
    G --> I["Record per-client result"]
    H --> I
    I --> J{"More requests?"}
    J -->|Yes| C
    J -->|No| K["Summarize rejected requests"]
```

## Burst admission for independent clients

Client `a` submits three requests at time zero with capacity two; client `b` submits one independently, then `a` submits again one second later. The token model admits 80%, while sliding-window rules reject two.

`capacity` and `rate` define the limit; each request carries a client and synthetic time.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `capacity`: integer; `rate`: integer; `requests`: array (5 items; object).

- Token-bucket acceptance ratio: `0.8` (`acceptance_rate`)
- Core limited requests: `1` (`limited`)
- Sliding-window rejections: `2` (`engineering_analysis.rejected`)

## Local service and batch requests

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

## Regression and integration checks

Core checks: Burst exhaustion, per-client isolation, fractional refill and recovery.

[`test_sliding_window.py`](test_sliding_window.py) checks the sample invariants, including:

```python
self.assertEqual(report['rejected'], 2)
self.assertEqual(report['requests'][2]['retry_after'], 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_token_bucket.py
python test_traffic_replay.py
python test_server.py
python test_sliding_window.py
python test_client.py
python test_batch_runner.py
```

## Implementation entry points

- [`token_bucket.py`](token_bucket.py) — Apply locked token bucket. Code: `Limiter`.
- [`traffic_replay.py`](traffic_replay.py) — Acceptance and retry report (scenario orchestration). Code: `base_run`, `run`.
- [`sliding_window.py`](sliding_window.py) — Replay sliding window admission. Code: `SlidingWindow`, `analyze`.

## Exercise another request sequence

Issue a burst from one client, then add requests from a new client and after elapsed time.

## Deployment boundaries

This is an in-memory demonstration, not a distributed quota provider; the two algorithms intentionally need not return identical decisions.

Further work: Add bounded memory, distributed coordination and metrics about rejection rates.
