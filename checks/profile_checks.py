"""Component checks after subdivision, and the padded mask coloring argument."""
from collections import Counter
from itertools import permutations, product
from random import Random

from switch_checks import build, components


def profiles():
    rng = Random(112358)
    counts = Counter()
    for k in (2, 3):
        base = 20*k + 2
        bits = list(product(range(2), repeat=k))
        for perm, x, y in product(permutations(range(k)), bits, bits):
            if sum(y) % 2:
                continue
            bit = sum(x[i]*y[perm[i]] for i in range(k)) % 2
            g = build(1, base, perm, x, y, rng)
            for lengths in ((1,)*k, tuple(range(2, k+2)), (1,)*(k-1)+(11,)):
                per_cycle = base + 4*sum(h-1 for h in lengths)
                for a, b, path, tail in ((0, 0, False, 0), (2, 12, False, 0),
                                         (1, 7, False, 0), (3, 0, False, 0),
                                         (2, 2, True, 0), (4, 4, True, 2)):
                    next_id = 2*base
                    edges = set(g.edges)

                    def subdivide(pair, extra):
                        nonlocal next_id
                        u, v = pair
                        edges.remove(pair)
                        for _ in range(extra):
                            edges.add((u, next_id))
                            u, next_id = next_id, next_id + 1
                        edges.add((u, v))

                    for i, h in enumerate(lengths):
                        for e in g.permutation_edges[i]:
                            subdivide(e, 2*h-2)
                    for end, extra in ((g.left[1], a), (g.right[1], b)):
                        e, = [e for e in g.edges-g.backbone if end in e]
                        subdivide(e, extra)
                    if path:
                        edges.remove((g.left[2], g.right[3]))
                        v = g.left[2]
                        for _ in range(tail):
                            edges.add((v, next_id))
                            v, next_id = next_id, next_id + 1
                    # A common cycle and a common path have no active roles.
                    for length, close in ((7, False), (8, True)):
                        for j in range(length-1+close):
                            edges.add((next_id+j, next_id+(j+1) % length))
                        next_id += length
                    got = Counter((size, bool(ends)) for size, ends in
                                  components(range(next_id), edges))
                    want = Counter([(7, True), (8, False)])
                    if bit:
                        want.update([(per_cycle+a, False), (per_cycle+b+tail, path)])
                    else:
                        want.update([(2*per_cycle+a+b+tail, path)])
                    assert got == want
                    counts[bit, path] += 1
    assert len(counts) == 4
    print("Variable bundle and unequal profile graphs:", sum(counts.values()))
    print("Odd extensions, common components and both path tails passed.")


def schedules():
    # Four addresses. Include empty words and all orderings with <=2 reads.
    cases = 0
    for length in range(9):
        for seq in product(range(4), repeat=length):
            if any(seq.count(i) > 2 for i in range(4)):
                continue
            padded = seq + tuple(i for i in range(4) if i not in seq)
            chunks = [set(padded[j:j+2]) for j in range(0, len(padded), 2)]
            seen = [{j for j, c in enumerate(chunks) if i in c} for i in range(4)]
            assert all(1 <= len(z) <= 2 for z in seen)
            colors = list(product((0, 1), repeat=len(chunks)))
            sizes = []
            for coloring in colors:
                private = [{i for i, z in enumerate(seen)
                            if all(coloring[j] == color for j in z)} for color in (0, 1)]
                assert not private[0] & private[1]
                for c, color in zip(chunks, coloring):
                    assert not c & private[1-color]
                sizes.append(len(private[0]))
            n = len(sizes)
            assert sum(sizes) == sum(n >> len(z) for z in seen)
            overlap = sum(bool(x & y) for x in seen for y in seen)
            assert n*sum(x*x for x in sizes)-sum(sizes)**2 <= n*n*overlap
            cases += 1
    print("Padded schedules checked:", cases)


def noncommuting():
    # Basis vectors witness every coefficient in the bilinear form.
    # Two indices would not expose an incorrect order of inverses.
    permutations3 = tuple(permutations(range(3)))
    bad_inverse = bad_order = cases = 0
    for a, b, c, d, e, f in product(permutations3, repeat=6):
        for i in range(3):
            source = c[b[a[i]]]
            target, = [j for j in range(3) if f[e[d[j]]] == source]
            routed = d.index(e.index(f.index(source)))
            assert routed == target
            bad_inverse += d[e[f[source]]] != target
            bad_order += f.index(e.index(d.index(source))) != target
            cases += 1
    assert bad_inverse and bad_order and cases == 3*6**6
    print("Source routes on three indices:", cases)
    print("Wrong inverse and wrong order caught:", bad_inverse, bad_order)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    profiles()
    schedules()
    noncommuting()
