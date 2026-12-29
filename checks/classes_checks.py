"""Independent, small, finite checks of the transcript budget on restricted classes."""
from itertools import permutations, product
from collections import Counter, defaultdict
from fractions import Fraction as Fr
import random


def dynamics():
    # Different class sizes and labelings. A pair can have 4 or 12 allowed inputs.
    P = list(permutations(range(3)))
    options = [list(product([a for a in P if a[0] == 1], [b for b in P if b[1] == 2])),
               list(product(P, [b for b in P if b[2] == 0])),
               list(product([a for a in P if a[2] == 2], [b for b in P if b[1] == 0]))]
    V = list(product(range(8), repeat=2))

    def ap(p, x):
        return sum(((x >> i & 1) << j for i, j in enumerate(p)))

    def go(u, v):
        return (ap(u[0], v[0]), ap(u[1], v[1]))
    go_table = [[[go(u, v) for v in V] for u in pairs] for pairs in options]
    # v-index is 8*x+y
    rng = random.Random(1685)
    tot = 0
    inputs = list(product(V, *[range(len(X)) for X in options]))
    for protocol in range(4):
        # Each speaker can use the entire private input and all messages so far.
        A = {(a, c): rng.getrandbits(1) for a in range(4) for c in range(4)}
        B = {(v, b, i): rng.getrandbits(1) for v in V for b in range(12) for i in range(2)}
        C = {(a, c, i, j): rng.getrandbits(1) for a, c in A for i, j in product(range(2), repeat=2)}
        histories = defaultdict(Counter)
        vectors = defaultdict(Counter)
        groups = defaultdict(Counter)
        rows = []
        for inp in inputs:
            v, a, b, c = inp
            i = A[a, c]
            j = B[v, b, i]
            t = (i, j, C[a, c, i, j])
            row = []
            for w in range(1, 4):
                h = (inp[:w], t[:w])
                g = (inp[:w - 1], t[:w])
                u = inp[w]
                old = v
                v = go_table[w - 1][u][8 * v[0] + v[1]]
                histories[h][u] += 1
                vectors[h][v] += 1
                groups[g][old, u] += 1
                row.append((h, g, u, v))
            rows.append(row)
        # Check every nonempty conditional group, exactly.
        for (pref, ts), counts in groups.items():
            left, right = (Counter(), Counter())
            for (v, u), count in counts.items():
                left[v] += count
                right[u] += count
            n = sum(counts.values())
            for (v, u), count in counts.items():
                assert count * n == left[v] * right[u]
            assert len(counts) == len(left) * len(right)
            if len(ts) > 1:
                past = vectors[pref, ts[:-1]]
                assert all((left[x] * sum(past.values()) == past[x] * n for x in past))
            else:
                assert len(left) == 64 and len(set(left.values())) == 1
        budget = Fr(0)
        for row in rows:
            den = Fr(1)
            for w, (h, g, u, v) in enumerate(row):
                z = histories[h]
                den *= Fr(len(options[w]) * z[u], sum(z.values()))
                if w == 2:
                    assert len(set(z.values())) == 1
            budget += den
        assert budget <= 8 * len(inputs)
        tot += len(rows)
    assert tot == 49152
    print('Restricted 3-message protocols: 4, input/protocol pairs:', tot)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    dynamics()
