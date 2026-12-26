"""Replay multi-client request traffic through token buckets, measure accepted versus throttled traffic by client, and report burst behavior."""
from collections import defaultdict
from app import Limiter

def run(data):
    limiter = Limiter(data['capacity'], data['rate'])
    clients = defaultdict(lambda: {'allowed': 0, 'limited': 0})
    trace = []
    for req in sorted(data['requests'], key=lambda r: r['time']):
        ok = limiter.allow(req['client'], req['time'])
        clients[req['client']]['allowed' if ok else 'limited'] += 1
        trace.append({**req, 'allowed': ok})
    allowed = sum((x['allowed'] for x in trace))
    return {'trace': trace, 'clients': dict(clients), 'acceptance_rate': allowed / max(1, len(trace)), 'limited': len(trace) - allowed}
