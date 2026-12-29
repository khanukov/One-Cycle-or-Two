"""Enumerate the conditional reconnection law and leaf insertions. Run Python >=3.10 with assertions.
The reconnection example isolates one pair of strands and two cuts.
It is a check of conditional counts, not a full protocol lower bound.
"""
from collections import Counter, defaultdict
from itertools import product, permutations
from math import factorial


def parts(x, y, owners=(0, 1), W=2):
    """Zero-based indices. A single cursor walks the two odd-edge words."""
    start, picked, next_a, next_b = (0, [], 0, 0)
    for want in owners:
        while True:
            if start >= len(x):
                return
            a = next((t for t in range(start, min(len(x), start + W)) if x[t] == want), None)
            if a is None:
                start += W
                continue
            b = next((t for t in range(a + 1, min(len(y), a + 1 + W)) if y[t] == want), None)
            if b is None:
                start = a + W + 1
                continue
            picked.append((x[next_a:a + 1], y[next_b:b + 1], b - a))
            start, next_a, next_b = (b + 1, a + 1, b + 1)
            break
    first, middle = picked
    return (first, (first[-1], *middle), (middle[-1], x[next_a:], y[next_b:]))


def law(K):
    partial = {}
    for n in range(4, K - 3):
        partial[n] = [p for word in product(range(2), repeat=2 * n) if (p := parts(word[:n], word[n:]))]
    tables = defaultdict(Counter)
    leaks = defaultdict(set)
    for n, p in partial.items():
        for f, g in product(p, partial[K - n]):
            for mid, pi in product(range(2), repeat=2):
                rows = (f, g)
                F0 = (f[0], g[0])
                F1 = (rows[mid][1], rows[1 - mid][1])
                F2 = (rows[pi][2], rows[1 - pi][2])
                record = (F0, F1, F2)
                joins = (mid, mid ^ pi)
                tables[record][joins] += 1
                leaks[record].add(n)
    hist = Counter()
    for (x, y, z), row in tables.items():
        allowed = {(a, b) for a, b in product(range(2), repeat=2)
                   if all((x[i][-1] == y[i ^ a][0] and y[i][-1] == z[i ^ b][0] for i in (0, 1)))}
        assert set(row) == allowed and set(row.values()) == {1}
        hist[len(row)] += 1
    ambiguous = sum((len(lengths) > 1 for lengths in leaks.values()))
    assert hist == {1: 16384, 2: 65536, 4: 40960}
    assert ambiguous == 67584
    print('Offset records, K =', K, 'samples', sum((i * v for i, v in hist.items())),
          'records by allowed join count', sorted(hist.items()),
          'records where revealing source length excludes completions', ambiguous)


def replay():
    # Check the uniform order after a random injection
    # of extra leaves. Each joint input must have exactly one preimage.
    for m in range(2, 6):
        for d in range(4):
            table = Counter()
            for p in permutations(range(m)):
                for z in permutations(range(m + d), d):
                    word = [None] * (m + d)
                    for i, j in enumerate(z):
                        word[j] = i + m
                    it = iter(p)
                    table[tuple((next(it) if x is None else x for x in word))] += 1
            assert len(table) == factorial(m + d) and set(table.values()) == {1}
    print('Leaf interleavings, m=2..5, d=0..3: exact uniform law')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Enable assertions')
    law(10)
    replay()
