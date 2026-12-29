"""Finite checks for the likelihood calculation and the slot argument.

This also tries an auxiliary protocol whose senders announce probability
bins. The proof works directly with the original messages.

Run with assertions enabled on Python 3.10+. No dependencies.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import permutations, product
from math import factorial


def norm(counter):
    total = sum(counter.values())
    return {k: F(n, total) for k, n in counter.items()}


def swap(v, b):
    return v if not b else ((v & 1) << 1) | (v >> 1)


def step(v, u):
    return tuple(swap(t, b) for t, b in zip(v, u))


def check(seed):
    # Full uniform IP composed with three rounds, two positions.
    # Each U_i is a pair of S2 elements. U0 holds the two bit strings.
    pairs = tuple(product(range(2), repeat=2))
    rows = list(product(product(range(4), repeat=2), pairs, pairs, pairs))
    states = {}
    tapes = {u: [()] for u in rows}
    for u in rows:
        v = [u[0]]
        for f in u[1:]:
            v.append(step(v[-1], f))
        states[u] = v
    masses = {u: [F(1, 16)] for u in rows}
    bins = 0
    posterior_tail = {u: F(1) for u in rows}
    for i in (1, 2, 3):
        raw = defaultdict(Counter)
        keys = {}
        for u in rows:
            t = tapes[u][-1]
            w = sum(t)
            (x, y), (a, b), (c, d), (e, f) = u
            msg = (a + (b & e) + seed*f if i == 1 else
                   x + y*c + d + seed*(w & c) if i == 2 else
                   e + f*b + (a & w) + seed*(w & b)) % 2
            keys[u] = (u[:i], t, msg)
            raw[keys[u]][u[i]] += 1
        for u in rows:
            _, t, msg = keys[u]
            c = raw[keys[u]]
            n, den = c[u[i]], sum(c.values())
            bucket = (den//n).bit_length()-1
            assert n*2**bucket <= den < n*2**(bucket+1)
            tapes[u].append(t + (msg, bucket))
            bins += int(bucket != 2)
        g = defaultdict(list)
        full = defaultdict(list)
        for u in rows:
            t = tapes[u][-1]
            g[u[:i-1], t].append(u)
            full[u[:i], t].append(u)
        for group in full.values():
            q = norm(Counter(u[i] for u in group))
            distribution = norm(Counter(states[u][i] for u in group))
            for u in group:
                assert max(q.values()) <= 2*q[u[i]]
                posterior_tail[u] *= 4*q[u[i]]
                masses[u].append(distribution[states[u][i]])
        for group in g.values():
            joint = norm(Counter((u[i-1],u[i]) for u in group))
            q = norm(Counter(u[i] for u in group))
            prev = norm(Counter(u[i-1] for u in group))
            for a, b in product(prev, q):
                assert joint.get((a,b),0) == prev[a]*q[b]
            vals = norm(Counter(states[u][i-1] for u in group))
            assert all(masses[u][i-1] == vals[states[u][i-1]] for u in group)
            lhs = sum(masses[u][i]/masses[u][i-1] for u in group)/len(group)
            rhs = 0
            for v in vals:
                law = Counter()
                for f, prob in q.items():
                    law[step(v, f)] += prob
                rhs += sum(p*p for p in law.values())
            assert lhs == rhs
            kernel = sum(q[a]*q[b]*2**(2+sum(x==y for x,y in zip(a,b)))
                         for a,b in product(q, repeat=2))
            assert rhs <= kernel
            if i == 3:
                # Exact final correlation identity.
                total = 0
                for v in product(range(4), repeat=2):
                    value = 0
                    for f, prob in q.items():
                        x, y = step(v, f)
                        value += prob * (-1)**((x & y).bit_count())
                    total += value**2
                target = sum(q[a]*q[b]*(1 if sum(a+b)%2 == 0 else F(1,2))
                             for a,b in product(q, repeat=2))
                assert total/16 == target
    for x in product(range(4), repeat=2):
        sub = [u for u in rows if u[0] == x]
        for t in {tapes[u][-1] for u in sub}:
            assert sum(posterior_tail[u] for u in sub if tapes[u][-1] == t) <= 4**3
    return len(rows), bins


def order():
    # In a two-bundle toy example six slots carry different random ranks.
    # The rank and color travel with the outgoing cut end, even if it is
    # paired to a new destination. For any fixed pairing all orders are uniform.
    n = 6
    for perm in ((0, 1), (1, 0)):
        edges = (("gate", 0, perm[0]), ("gate", 1, perm[1]),
                 ("public", 2), ("public", 3), ("public", 4), ("public", 5))
        mass = Counter()
        for ranks in permutations(range(n)):
            for mark in product(range(2), repeat=n):
                idx = sorted(range(n), key=lambda i: (mark[i],ranks[i]))
                mass[tuple(edges[i] for i in idx)] += 1
        assert set(mass.values()) == {2**n} and len(mass) == factorial(n)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    checks = [check(seed) for seed in range(2)]
    assert any(b for _, b in checks)
    print("Two deterministic three-message protocols:", sum(n for n,_ in checks), "inputs")
    print("Conditional independence, bins, likelihood, collision and final sign checks passed")
    order()
    print("Two pairings, six slots, all 720 orders have uniform mass for each pairing")
