"""Traverse each graph with two independently extended closing paths."""
from collections import defaultdict, Counter
from itertools import product, permutations
from math import factorial
if not __debug__:
    raise SystemExit('Enable assertions')


def graph(pi, X, Y, D, E):
    k = len(pi)
    # label inputs stage,index,lane by order in 20k
    L = lambda i, j, a: (j * k + i) * 4 + a
    R = lambda i, j, a: L(i, j, a) + 20 * k
    fresh = 40 * k
    adj = defaultdict(list)

    def edge(u, v):
        assert u != v and v not in adj[u]
        adj[u].append(v)
        adj[v].append(u)
    for i in range(k):
        for j in range(5):
            for a in range(4):
                b, c = (a, i)
                if j in (0, 4):
                    b ^= 2 * X[i]
                if a < 2:
                    if j == 1:
                        c = pi[i]
                    if j == 2:
                        b ^= Y[i]
                    if j == 3:
                        c = pi.index(i)
                edge(L(i, j, a), R(c, j, b))
                if j < 4:
                    edge(R(i, j, a), L(i, j + 1, a))
                elif i + 1 < k:
                    edge(R(i, j, a), L(i + 1, 0, a))
    l = [L(0, 0, a) for a in range(4)]
    r = [R(k - 1, 4, a) for a in range(4)]
    for u, v, d in [(l[0], l[2], 2 + D), (r[1], r[3], 2), (r[0], l[3], 3 + E), (r[2], l[1], 1)]:
        for z in range(d - 1):
            edge(u, fresh)
            u = fresh
            fresh += 1
        edge(u, v)
    seen = {}
    cyc = []
    for u in range(fresh):
        if u in seen:
            continue
        seen[u] = 0
        stack = [u]
        count = 0
        while stack:
            v = stack.pop()
            count += 1
            assert len(adj[v]) == 2
            for w in adj[v]:
                if w not in seen:
                    seen[w] = 1 - seen[v]
                    stack.append(w)
                elif D % 2 == 0 and E % 2 == 0:
                    assert seen[w] != seen[v]
        cyc.append(count)
    b = sum((X[i] * Y[pi[i]] for i in range(k))) % 2
    A = 20 * k + 2 + D
    B = 20 * k + 2 + E
    assert sorted(cyc) == ([A + B] if b == 0 else sorted([A, B]))
    if D % 2 == 0 and E % 2 == 0:
        assert sum(seen.values()) == (A + B) // 2
    return b


for k in (2, 3, 4):
    cnt = Counter((graph(pi, X, Y, D, E)
                   for pi in permutations(range(k))
                   for X in product([0, 1], repeat=k)
                   for Y in product([0, 1], repeat=k) if sum(Y) % 2 == 0
                   for D, E in product(range(4), repeat=2)))
    assert (cnt[0] - cnt[1]) * 2 ** (k - 1) == sum(cnt.values())
    assert sum(cnt.values()) == factorial(k) * 2 ** (2 * k - 1) * 16
    print(k, sorted(cnt.items()))
