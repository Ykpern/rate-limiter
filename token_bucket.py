import argparse
import threading
import time

class Limiter:

    def __init__(self, capacity, rate):
        if capacity < 1 or rate <= 0:
            raise ValueError('Positive capacity and refill rate required')
        self.capacity = capacity
        self.rate = rate
        self.buckets = {}
        self.lock = threading.Lock()

    def allow(self, client, now=None):
        now = time.monotonic() if now is None else now
        with self.lock:
            tokens, last = self.buckets.get(client, (self.capacity, now))
            now = max(now, last)
            tokens = min(self.capacity, tokens + (now - last) * self.rate)
            ok = tokens >= 1
            self.buckets[client] = (tokens - 1 if ok else tokens, now)
            return ok
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--capacity', type=int, default=3)
    p.add_argument('--rate', type=float, default=1)
    p.add_argument('--requests', type=int, default=8)
    a = p.parse_args()
    lim = Limiter(a.capacity, a.rate)
    for i in range(a.requests):
        print(f'{i / 4:.2f}s', 'ALLOW' if lim.allow('demo', i / 4) else 'LIMIT')
