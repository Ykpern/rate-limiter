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
