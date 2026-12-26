# API Rate Limiter

[![Tests](https://github.com/Ykpern/rate-limiter/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/rate-limiter/actions/workflows/tests.yml)

Rate limiting has several valid implementations with different burst behaviour. This project compares the admission pattern of a token bucket with a bounded sliding window.

## How it works

The token bucket refills by elapsed time under a lock and consumes a token when possible. The scenario records allow/deny decisions per client. The sliding-window model uses an independent deque per client, evicts timestamps outside its window and reports a suggested retry delay.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/rate-limiter.git
cd rate-limiter
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

### Standalone domain tool

Print the token-bucket admission decision during an eight-request synthetic burst.

```sh
python token_bucket.py --capacity 3 --rate 1 --requests 8
```

## Input and sample results

`capacity` and `rate` define the limit; each request carries a client and synthetic time.

| Field | Shape in the fixture |
| --- | --- |
| `capacity` | integer |
| `rate` | integer |
| `requests` | array (5 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "capacity": 2,
  "rate": 1,
  "requests": [
    {
      "client": "a",
      "time": 0
    },
    {
      "client": "a",
      "time": 0
    },
    {
      "client": "a",
      "time": 0
    },
    {
      "client": "b",
      "time": 0
    },
    {
      "client": "a",
      "time": 1
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `acceptance_rate` | Token-bucket acceptance ratio | `0.8` |
| `limited` | Core limited requests | `1` |
| `engineering_analysis.rejected` | Sliding-window rejections | `2` |

The `engineering_analysis` section comes from `sliding_window.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Issue a burst from one client, then add requests from a new client and after elapsed time.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`token_bucket.py`](token_bucket.py) | Apply locked token bucket. |
| [`traffic_replay.py`](traffic_replay.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`sliding_window.py`](sliding_window.py) | Replay sliding window admission. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Burst exhaustion, per-client isolation, fractional refill and recovery.

The scenario and `sliding_window.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_sliding_window.py`](test_sliding_window.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['rejected'], 2)
self.assertEqual(report['requests'][2]['retry_after'], 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_token_bucket.py
python test_traffic_replay.py
python test_server.py
python test_sliding_window.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

This is an in-memory demonstration, not a distributed quota provider; the two algorithms intentionally need not return identical decisions.

A natural next step would be to add bounded memory, distributed coordination and metrics about rejection rates.
