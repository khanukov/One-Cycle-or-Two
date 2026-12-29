"""A small conditional-count check for the multipass mask construction.

The instance has four bundles, two selected, one switch per chain.
Gate records are the endpoints of the four parallel odd edges, read from
the source even on the return strands. Vertex IDs denote roles; the mask
operates on their labels. Only the marked endpoints can be relabelled.

For every matching sequence we count compatible label assignments exactly
using a three-type mask. A separate graph traversal checks both bit values.
These are finite examples, not an asymptotic argument.
"""
from collections import Counter
from functools import lru_cache
from fractions import Fraction
from itertools import product
from math import factorial
from random import Random

K = 4
M = 2
ACTIVE = (1, 2)
PI = (1, 3, 0, 2)
X, Y = (0, 1, 0, 0), (1, 1, 0, 0)
RED, BLUE = 0, 1


def color(a, b):
    return RED if a == b or (a, b) == (0, 1) else BLUE


def edge(u, v):
    assert u[0] != v[0]
    return (u, v) if u[0] == 0 else (v, u)


def pos(side, stage, i, lane):
    return side, 4*(stage*K + i) + lane


def build(r):
    # A_1,...,A_r,B_r^{-1},...,B_1^{-1}. The order of private
    # matching layers matters even when adjacent owners coincide.
    side = tuple(i % 2 for i in range(r))
    owners = side + side[::-1]
    plans = []
    for i in range(K):
        plan = []
        for j, who in enumerate(owners):
            for _ in range((i + 2*j) % 3):
                plan.append((1-who, False))
            plan.append((who, True))
        plan.extend([(i % 2, False)] * (i-1))
        if i == 0:
            plan = [(BLUE, False)]  # fails the first test
        plans.append(plan)

    fresh = [20*K, 20*K]

    def new(side):
        fresh[side] += 1
        return side, fresh[side]-1

    types, bundles = {}, []
    for i, plan in enumerate(plans):
        gates = []
        for t, (who, _) in enumerate(plan):
            g = []
            for lane in range(4):
                rev = lane // 2
                stage = 1+2*rev
                a = pos(rev, stage, i, lane % 2) if t == 0 else new(rev)
                b = (pos(1-rev, stage, PI[i], lane % 2)
                     if t+1 == len(plan) else new(1-rev))
                g.append((a, b))
                left, right = edge(a, b)
                assert left not in types and right not in types
                c = (0 if i == 1 else 2) if lane % 2 == 0 else 1
                types[left] = c
                types[right] = c if who == RED else (2 if c == 0 else 0)
            gates.append(tuple(g))
        bundles.append(tuple(gates))

    n = sum(map(len, plans))
    s = 16*K + 4*n + 2
    assert fresh == [s-2, s-2]
    fixed = set()

    def add(u, v):
        e = edge(u, v)
        assert e not in fixed
        fixed.add(e)

    for i, gates in enumerate(bundles):
        # The even edges are not tested for ownership.
        for g, h in zip(gates, gates[1:]):
            for (_, u), (v, _) in zip(g, h):
                add(u, v)
        for a in range(4):
            for j in range(4):
                add(pos(1, j, i, a), pos(0, j+1, i, a))
            if i+1 < K:
                add(pos(1, 4, i, a), pos(0, 0, i+1, a))
            for j in (0, 4):
                add(pos(0, j, i, a), pos(1, j, i, a ^ (2*X[i])))
            add(pos(0, 2, i, a), pos(1, 2, i, a ^ (Y[i] if a < 2 else 0)))
            if a >= 2:
                for j in (1, 3):
                    add(pos(0, j, i, a), pos(1, j, i, a))
    l = [pos(0, 0, 0, a) for a in range(4)]
    z = [pos(1, 4, K-1, a) for a in range(4)]
    for path in ((l[0], new(1), l[2]), (z[1], new(0), z[3]),
                 (z[0], new(0), new(1), l[3]), (z[2], l[1])):
        for u, v in zip(path, path[1:]):
            add(u, v)
    assert fresh == [s, s]
    # Labels are unique within each side. The first field is their type.
    roles = [(b, j) for b in range(2) for j in range(s)]
    ids = list(range(2*s))
    Random(107+r).shuffle(ids)
    labels = {u: (types.get(u, j % 3), j) for u, j in zip(roles, ids)}
    return owners, bundles, labels, fixed, s


def greedy(bundle, owners, labels):
    hits = []
    for j, gate in enumerate(bundle):
        pairs = [edge(a, b) for a, b in gate]
        if all(color(labels[u][0], labels[v][0]) == owners[len(hits)]
               for u, v in pairs):
            hits.append(j)
            if len(hits) == len(owners):
                return tuple(hits)
    return ()


def count_assignments(pairs, labels, owner):
    """Exact permanent for a fixed ordering of left labels, times n!.

    A left-label permutation just reorders the requirements on the right
    endpoints. The recursion counts distinct labels of each right type.
    """
    assert len({l for l, _ in pairs}) == len({r for _, r in pairs}) == len(pairs)
    req = [labels[l][0] for l, _ in sorted(pairs, key=lambda p: p[1])]
    counts = Counter(labels[r][0] for _, r in pairs)

    @lru_cache(None)
    def rec(i, left):
        if i == len(req):
            return 1
        ways = 0
        for j, n in enumerate(left):
            if n and color(req[i], j) == owner:
                ways += n * rec(i+1, left[:j]+(n-1,)+left[j+1:])
        return ways

    n = len(req)
    ways = rec(0, tuple(counts[j] for j in range(3)))
    return ways * factorial(n), Fraction(ways, factorial(n))


def components(edges, s):
    adj = {(a, j): [] for a in range(2) for j in range(s)}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    assert all(len(v) == 2 for v in adj.values())
    sizes = []
    seen = set()
    for start in adj:
        if start in seen:
            continue
        todo = [start]
        n = 0
        while todo:
            v = todo.pop()
            if v in seen:
                continue
            seen.add(v)
            n += 1
            todo.extend(adj[v])
        sizes.append(n)
    return sorted(sizes)


def run(r):
    owners, wires, labels, fixed, s = build(r)
    marked = [greedy(g, owners, labels) for g in wires]
    assert tuple(i for i, m in enumerate(marked) if m)[:M] == ACTIVE
    pools = {who: set() for who in (RED, BLUE)}
    for i in ACTIVE:
        for who, cut in zip(owners, marked[i]):
            for a, b in wires[i][cut]:
                pools[who].update((a, b))
    assert pools[RED].isdisjoint(pools[BLUE])
    old = tuple(map(len, wires))
    n = sum(old)
    observed, assignments, probs, shapes = set(), set(), set(), Counter()
    stale = retained = 0
    for choices in product((0, 1), repeat=len(owners)):
        # At each level keep every prefix and attach the chosen suffix.
        pieces = list(wires)
        final_pi = list(PI)
        private = {who: [] for who in pools}
        fresh = labels.copy()
        for start in ACTIVE:
            src = start
            route = []
            first = 0
            for d, flip in enumerate(choices):
                dst = 3-src if flip else src
                end, nxt = marked[src][d], marked[dst][d]
                route.extend(wires[src][first:end])
                gate = []
                for (a, old_b), (_, b) in zip(wires[src][end], wires[dst][nxt]):
                    gate.append((a, b))
                    private[owners[d]].append(edge(a, b))
                    # Move the far-end labels with the chosen joins,
                    # including on the two reversed strands.
                    fresh[b] = labels[old_b]
                route.append(tuple(gate))
                src, first = dst, nxt+1
            route.extend(wires[src][first:])
            pieces[start] = tuple(route)
            final_pi[start] = PI[src]

        for who, pool in pools.items():
            assert {fresh[v] for v in pool} == {labels[v] for v in pool}
            assert {v for pair in private[who] for v in pair} == pool
        assert all(fresh[v] == labels[v] for v in labels.keys()-pools[RED]-pools[BLUE])
        assert sum(map(len, pieces)) == n
        recovered = [greedy(g, owners, fresh) for g in pieces]
        assert tuple(i for i, m in enumerate(recovered) if m)[:M] == ACTIVE
        for d, who in enumerate(owners):
            assert {edge(a, b) for i in ACTIVE for a, b in pieces[i][recovered[i][d]]} <= set(private[who])

        # Recompute the ordered segments with marks removed. They agree
        # as unordered sets at each depth despite different path lengths.
        def skeleton(paths, marks):
            levels = [set() for _ in range(len(owners)+1)]
            for i in ACTIVE:
                first = 0
                left = ()
                for d, j in enumerate(marks[i]):
                    ends = paths[i][j]
                    levels[d].add((left, paths[i][first:j], tuple(a for a, _ in ends)))
                    left = tuple(b for _, b in ends)
                    first = j+1
                levels[-1].add((left, paths[i][first:], ()))
            return levels
        assert skeleton(pieces, recovered) == skeleton(wires, marked)

        by_owner = [count_assignments(private[w], labels, w) for w in pools]
        assignments.add(by_owner[0][0]*by_owner[1][0])
        probs.add(tuple(x[1] for x in by_owner))
        all_edges = fixed | {edge(a, b) for g in pieces for gate in g for a, b in gate}
        assert len(all_edges) == 2*s
        observed.add(frozenset(all_edges))
        b = sum(X[i]*Y[j] for i, j in enumerate(final_pi)) % 2
        assert components(all_edges, s) == ([s, s] if b else [2*s])
        shapes[b] += 1
        # Controls: stale endpoint labels can spoil ownership and the
        # old length vector can rule out valid re-pairings.
        stale += any(color(labels[u][0], labels[v][0]) != w
                     for w in pools for u, v in private[w])
        retained += tuple(map(len, pieces)) != old

    q = 2**len(owners)
    assert len(observed) == q and shapes[0] == shapes[1] == q//2
    assert len(assignments) == len(probs) == 1 and min(assignments) > 0
    assert 0 < stale < q and 0 < retained < q
    print(f"r={r} s={s} pairings={q} single={shapes[0]} double={shapes[1]}")
    print("  exact legal label assignments per pairing:", min(assignments))
    print("  acceptance by owner:", *(str(p) for p in min(probs)))
    print(f"  controls: stale labels fail {stale}/{q}, frozen lengths exclude {retained}/{q}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for rounds in (1, 2, 3):
        run(rounds)
