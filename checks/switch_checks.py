"""Finite checks of the four-lane parity construction.

Index labels i and j are zero-based. Lanes have names 1, 2, 3, 4.
Every edge is represented by the ordered pair (left vertex, right vertex).
Only the matching in a stage depends on a share or the permutation.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import permutations, product
from random import Random

if not __debug__:
    raise SystemExit("Run with assertions enabled")

LANES = (1, 2, 3, 4)
TAU = {1: 2, 2: 1, 3: 4, 4: 3}


@dataclass
class SwitchGraph:
    t: int
    s: int
    k: int
    d: int
    left: dict
    right: dict
    backbone: set
    edges: set
    controls: dict
    supports: dict
    permutation_edges: dict


def shares(bit, t, rng):
    """One fresh uniform string of length t conditional on its XOR."""
    prefix = [rng.randrange(2) for _ in range(t - 1)]
    return prefix + [bit ^ (sum(prefix) % 2)]


def build(t, s, pi, x, y, rng, cycle=True):
    """Build the queried graph, both options at every switch and the open paths.

    For a switch key (kind, index, lane, offset), kind is first or last
    for the X swaps, middle for the Y swaps. The lane is the smaller
    element of the swapped pair. Offsets within a chain start at zero.
    """
    k = len(pi)
    d = 3 * t + 2
    assert t >= 1 and k >= 1 and sorted(pi) == list(range(k))
    assert len(x) == len(y) == k and sum(y) % 2 == 0
    assert all(bit in (0, 1) for bit in (*x, *y))
    assert s >= 4 * d * k + 2 and (not cycle or s % 2 == 0)

    def vertex(stage, i, lane):
        return 4 * (stage * k + i) + lane - 1

    def match(stage, i, a, j, b):
        return vertex(stage, i, a), s + vertex(stage, j, b)

    backbone = set()
    controls, supports = {}, {}
    permutation_edges = {i: set() for i in range(k)}

    def switch_chain(kind, start, i, a, b, bit):
        chain = shares(bit, t, rng)
        assert len(chain) == t and sum(chain) % 2 == bit
        for offset, control in enumerate(chain):
            stage = start + offset
            key = kind, i, a, offset
            direct = frozenset((match(stage, i, a, i, a), match(stage, i, b, i, b)))
            crossed = frozenset((match(stage, i, a, i, b), match(stage, i, b, i, a)))
            controls[key] = control
            supports[key] = direct, crossed
            backbone.update(supports[key][control])

    for i, j in enumerate(pi):
        for kind, start in (("first", 0), ("last", 2 * t + 2)):
            switch_chain(kind, start, i, 1, 3, x[i])
            switch_chain(kind, start, i, 2, 4, x[i])
        switch_chain("middle", t + 1, j, 1, 2, y[j])
        for lane in (1, 2):
            permutation_edges[i].add(match(t, i, lane, j, lane))
            permutation_edges[i].add(match(2 * t + 1, j, lane, i, lane))
        backbone.update(permutation_edges[i])
        for lane in (3, 4):
            for stage in range(t, 2 * t + 2):
                backbone.add(match(stage, i, lane, i, lane))
        for lane in LANES:
            for stage in range(d - 1):
                backbone.add((vertex(stage + 1, i, lane), s + vertex(stage, i, lane)))
            if i + 1 < k:
                backbone.add((vertex(0, i + 1, lane), s + vertex(d - 1, i, lane)))

    left = {a: vertex(0, 0, a) for a in LANES}
    right = {a: s + vertex(d - 1, k - 1, a) for a in LANES}
    edges = backbone.copy()
    # Allocate spare vertices in public order. For odd s reserve a two-edge tail.
    free = [4 * d * k, s + 4 * d * k]
    padding = s - s % 2 - (4 * d * k + 2)
    assert padding >= 0 and padding % 2 == 0

    def connect(a, b, length):
        for step in range(length):
            side = int(a < s)
            if step + 1 == length:
                nxt = b
            else:
                nxt = free[side]
                free[side] += 1
            pair = (a, nxt) if side else (nxt, a)
            assert 0 <= pair[0] < s <= pair[1] < 2 * s and pair not in edges
            edges.add(pair)
            a = nxt

    connect(left[1], left[3], 2 + padding)
    connect(right[2], right[4], 2)
    connect(right[1], left[4], 3 + padding)
    if cycle:
        connect(right[3], left[2], 1)
    elif s % 2:
        tail_end = free[0]
        free[0] += 1
        connect(left[2], tail_end, 2)
    assert free == [s, 2 * s]
    return SwitchGraph(t, s, k, d, left, right, backbone, edges,
                       controls, supports, permutation_edges)


def components(vertices, edges):
    """Traverse the undirected edges, checking degrees and returning endpoints."""
    adj = {v: [] for v in vertices}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    assert all(len(neighbors) in (1, 2) for neighbors in adj.values())
    seen = set()
    for start in adj:
        if start in seen:
            continue
        stack = [start]
        size, ends = 0, set()
        while stack:
            v = stack.pop()
            if v in seen:
                continue
            seen.add(v)
            size += 1
            if len(adj[v]) == 1:
                ends.add(v)
            stack.extend(adj[v])
        assert len(ends) in (0, 2)
        yield size, frozenset(ends)


def check_roles(g, pi):
    # Each possible address of a forward or inverse permutation edge is
    # assigned to its source i, even when pi(i) ranges over all targets.
    roles = [set() for _ in pi]
    inverse = {j: i for i, j in enumerate(pi)}
    assert len(g.controls) == len(g.supports) == 5 * g.k * g.t
    for key, (direct, crossed) in g.supports.items():
        kind, index, _, _ = key
        i = inverse[index] if kind == "middle" else index
        addresses = direct | crossed
        assert len(addresses) == 4 and not addresses & roles[i]
        assert addresses & g.edges == g.supports[key][g.controls[key]]
        roles[i].update(addresses)
    for i in range(g.k):
        options = set()
        for j in range(g.k):
            for lane in (0, 1):
                a = 4 * (g.t * g.k + i) + lane
                b = 4 * (g.t * g.k + j) + lane
                options.add((a, g.s + b))
                offset = 4 * (g.t + 1) * g.k
                options.add((b + offset, g.s + a + offset))
        assert len(options) == 4 * g.k and not options & roles[i]
        assert options & g.edges == g.permutation_edges[i]
        roles[i].update(options)
    assert len(set.union(*roles)) == sum(map(len, roles))


def verify(g, pi, x, y, cycle):
    check_roles(g, pi)
    b = sum(x[i] * y[j] for i, j in enumerate(pi)) % 2
    half = 4 * g.d * g.k
    vertices = (*range(half), *range(g.s, g.s + half))
    assert len(g.backbone) == 2 * half - 4
    paths = list(components(vertices, g.backbone))
    assert len(paths) == 4 and all(size == 2 * g.d * g.k for size, _ in paths)
    assert {ends for _, ends in paths} == {
        frozenset((g.left[a], g.right[TAU[a] if b else a])) for a in LANES
    }

    assert len(g.edges) == 2 * g.s - 1 + cycle
    actual = sorted((len(ends), size) for size, ends in components(range(2 * g.s), g.edges))
    ends = 0 if cycle else 2
    if b:
        short = g.s - g.s % 2
        assert actual == [(0, short), (ends, 2 * g.s - short)]
    else:
        assert actual == [(ends, 2 * g.s)]
    return b


def run():
    rng = Random(3241)
    counts = Counter()

    def test(t, pi, x, y):
        step = 4 * (3 * t + 2)
        for remainder in (0, 1, step - 2, step - 1):
            s = step * len(pi) + 2 + remainder
            assert (s - 2) // step == len(pi)
            for cycle in ((False, True) if s % 2 == 0 else (False,)):
                g = build(t, s, pi, x, y, rng, cycle)
                b = verify(g, pi, x, y, cycle)
                counts[t, cycle, b] += 1

    for t, k in ((1, 2), (2, 3)):
        vectors = list(product(range(2), repeat=k))
        for pi, x, y in product(permutations(range(k)), vectors, vectors):
            if sum(y) % 2 == 0:
                test(t, pi, x, y)
    for t, k in ((4, 4), (15, 3), (24, 3), (32, 4), (128, 2)):
        for case in range(12):
            pi = rng.sample(range(k), k)
            x = [rng.randrange(2) for _ in range(k)]
            y = [rng.randrange(2) for _ in range(k - 1)]
            y.append(sum(y) % 2)
            if case < 2:
                y = [1, 1] + [0]*(k-2)
                x = [int(case == 1 and j == 0) for j in pi]
            test(t, pi, x, y)

    assert sum(counts.values()) == (16 + 192 + 60) * 6
    for t in (1, 2, 4, 15, 24, 32, 128):
        assert all(counts[t, cycle, b] for cycle, b in product(range(2), repeat=2))
        print(f"t={t}: path and cycle counts by bit:",
              *(counts[t, cycle, b] for cycle, b in product(range(2), repeat=2)))


if __name__ == "__main__":
    run()
