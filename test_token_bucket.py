from token_bucket import Limiter
l = Limiter(2, 1)
assert l.allow('a', 0) and l.allow('a', 0)
assert not l.allow('a', 0)
assert l.allow('b', 0)
assert not l.allow('a', 0.5)
assert l.allow('a', 1)
print('5 checks passed')
