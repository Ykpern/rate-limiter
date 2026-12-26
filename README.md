# API Rate Limiter

Token-bucket rate limiter with per-client isolation, deterministic simulation and thread-safe state. Integrate allow() before a protected handler.

## Run

```sh
python app.py --capacity 3 --rate 1 --requests 8
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Concurrency and API protection

Token buckets refill according to elapsed time; a lock protects each update from concurrent threads.

## Data contract and behavior

Capacity controls burst size, refill rate controls tokens per second and client IDs isolate buckets.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Burst exhaustion, per-client isolation, fractional refill and recovery.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add bounded memory, distributed coordination and metrics about rejection rates.
