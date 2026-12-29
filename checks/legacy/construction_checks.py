"""Test the vertex budget and promises after all five edge changes.

The endpoint permutation and bits are enumerated for the specified sizes.
A fixed seed selects internal bijections and the two vertex relabellings.
The suffix suite reuses the same generator.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import permutations, product
from random import Random

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def edge(a, b):
    return (a, b) if a < b else (b, a)


def path_edges(nodes):
    return {edge(a, b) for a, b in zip(nodes, nodes[1:])}


def classify(s, edges):
    """Return sorted pairs of (number of endpoints, size) per component."""
    adj = [[] for _ in range(2 * s)]
    for left, right in edges:
        assert 0 <= left < s <= right < 2 * s
        adj[left].append(right)
        adj[right].append(left)
    assert all(1 <= len(neighbors) <= 2 for neighbors in adj)

    seen = set()
    components = []
    for start in range(2 * s):
        if start in seen:
            continue
        stack = [start]
        ends = left = right = 0
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            ends += len(adj[u]) == 1
            if u < s:
                left += 1
            else:
                right += 1
            stack.extend(adj[u])
        assert left == right and ends in (0, 2)
        if not ends:
            assert left >= 2
        components.append((ends, left + right))
    return sorted(components)


def early_in_order(order, s, pair):
    """Use the first ceil(s^2/16) addresses of each fixed order."""
    left, right = pair
    right -= s
    if order == "row":
        position = left * s + right
    elif order == "column":
        position = right * s + left
    else:
        assert order == "diagonal"
        position = (right - left) % s * s + left
    return position < (s * s + 15) // 16


ORDERS = ("row", "column", "diagonal")


@dataclass
class Instance:
    s: int
    h: int
    perm: tuple
    bits: tuple
    cycle: bool
    ref: set
    routes: dict
    terminals: dict
    junctions: dict
    changes: list


def instances(rng, h, s, perm, bits):
    """Generate the path instance and, at even s, its cycle counterpart."""
    k = len(perm)
    assert s // (8 * (h + 1)) == k >= 2
    pool = [rng.sample(range(a, a + s), s) for a in (0, s)]
    ref = set()

    def chain(nodes):
        for a, b in zip(nodes, nodes[1:]):
            pair = edge(a, b)
            assert pair[0] < s <= pair[1] and pair not in ref
            ref.add(pair)

    starts, terminals, routes = {}, {}, {}
    for group, bit in product("PQ", range(2)):
        layers = [[pool[t % 2].pop() for _ in range(k)] for t in range(2 * h + 1)]
        for i in range(k):
            starts[group, bit, i] = layers[0][i]
            terminals[group, bit, i] = layers[-1][i]
        for layer in layers[1:-1]:
            rng.shuffle(layer)
        for i, j in enumerate(perm):
            route = [layer[i] for layer in layers[:-1]] + [layers[-1][j]]
            chain(route)
            routes[group, bit, i] = route

    def join(x, y):
        v = pool[1].pop()
        chain((x, v, y))
        return v

    junctions = {}
    for j, value in enumerate(bits):
        for bit in range(2):
            junctions[j, bit] = join(
                terminals["P", bit, j], terminals["Q", bit ^ value, j]
            )
    a = [join(starts["Q", 0, i], starts["Q", 1, i]) for i in range(k)]
    c = [join(starts["P", 1, i], starts["P", 0, i + 1]) for i in range(k - 1)]
    assert len(pool[0]) == s - 4 * (h + 1) * k
    assert len(pool[1]) == len(pool[0]) + 1

    u = s // 2 - 2 * (h + 1)
    assert u >= 1
    aux = [pool[t % 2].pop() for t in range(2 * u)]
    chain(aux)
    tail = [starts["P", 0, 0]] + [
        pool[t % 2].pop() for t in range(1, 2 * len(pool[1]))
    ]
    assert not any(pool)
    chain(tail)

    changes = []
    for i in range(k - 1):
        p, q = starts["P", 1, i], starts["Q", 1, i]
        drop = {(q, a[i]), (p, c[i])}
        add = {(aux[0], a[i]), (p, aux[-1]), (q, c[i])}
        assert len(drop | add) == 5 and drop <= ref and not add & ref
        changes.append(drop | add)

    for cycle in (False, True):
        if cycle:
            if s % 2:
                continue
            chain((starts["P", 1, k - 1], tail[-1]))
        assert len(ref) == 2 * s - 2 + cycle
        yield Instance(s, h, tuple(perm), tuple(bits), cycle, ref.copy(),
                       routes, terminals, junctions, changes)


def run():
    rng = Random(3241)
    counts, late = Counter(), Counter()
    sizes = list(product((1, 2, 3), (2, 3, 4))) + [(56, 2), (220, 2)]
    for h, k in sizes:
        step = 8 * (h + 1)
        for rem in (0, 1, step - 2, step - 1):
            s = step * k + rem
            for perm, bits in product(permutations(range(k)), product(range(2), repeat=k)):
                for g in instances(rng, h, s, perm, bits):
                    ends = 0 if g.cycle else 2
                    for i, edits in enumerate(g.changes):
                        query = g.ref ^ edits
                        assert len(query) == 2 * s - 1 + g.cycle
                        if bits[perm[i]]:
                            expected = [(0, 2 * (s // 2)), (ends, 2 * ((s + 1) // 2))]
                        else:
                            expected = [(ends, 2 * s)]
                        assert classify(s, query) == expected
                        counts[g.cycle, bits[perm[i]]] += 1
                        for order in ORDERS:
                            if any(early_in_order(order, s, e) for e in edits):
                                continue
                            assert {e for e in g.ref if early_in_order(order, s, e)} == {
                                e for e in query if early_in_order(order, s, e)
                            }
                            late[order] += 1

    assert sum(counts.values()) == 22704
    assert len(counts) == 4 and all(late[o] for o in ORDERS)
    for cycle in (False, True):
        print("Cycle" if cycle else "Path", "queries with one and two components:",
              counts[cycle, 0], counts[cycle, 1])
    print("Unchanged prefixes (row, column, diagonal):", *(late[o] for o in ORDERS))


if __name__ == "__main__":
    run()
