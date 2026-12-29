"""Finite checks of the cut probability and the variance of disjoint tests.

All counts use integers, with Fraction for normalized expressions. A test
can use the internal orders on both sides of its block of labels.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def kneser(s, a):
    """Recover every eigenvalue, including multiplicity, by closed walks."""
    sets = list(map(frozenset, combinations(range(s), a)))
    n = len(sets)
    adj = [[j for j, b in enumerate(sets) if not b & x] for x in sets]
    degree = comb(s - a, a)
    assert all(len(row) == degree for row in adj)
    spectrum = [(-1)**j * comb(s - a - j, a - j) for j in range(a + 1)]
    mult = [1] + [comb(s, j) - comb(s, j - 1) for j in range(1, a + 1)]
    assert sum(mult) == n
    # Vertex transitivity gives the full trace from one diagonal entry.
    # Traces of powers 1 through n determine the characteristic polynomial.
    walks = [1] + [0] * (n - 1)
    for power in range(1, n + 1):
        walks = [sum(walks[j] for j in row) for row in adj]
        assert n * walks[0] == sum(m * v**power for m, v in zip(mult, spectrum))
    vals = [F(x, degree) for x in spectrum]
    bound = F(a, s - a)**2
    assert max(vals[i] * vals[j] for i, j in product(range(a + 1), repeat=2)
               if i or j) == bound
    return n


def covariance(s, a, test):
    """Compare full permutations with averaging over the two unordered sets."""
    k = s // a
    labels = list(permutations(range(s)))
    hist = [0] * (k + 1)
    for left, right in product(labels, repeat=2):
        hist[sum(test(left[i:i+a], right[i:i+a])
                 for i in range(0, k * a, a))] += 1
    n = len(labels)**2
    p = F(sum(i * v for i, v in enumerate(hist)), k * n)
    var = F(sum(i*i * v for i, v in enumerate(hist)), n) - (k*p)**2
    cov = (var - k*p*(1-p)) / (k*(k-1))

    sets = list(map(frozenset, combinations(range(s), a)))
    weights = {}
    for x, y in product(sets, repeat=2):
        orders = list(product(permutations(x), permutations(y)))
        weights[x, y] = F(sum(test(l, r) for l, r in orders), len(orders))
    assert p == sum(weights.values()) / len(weights)
    centered = {z: v - p for z, v in weights.items()}
    second = sum(x*x for x in centered.values()) / len(weights)
    assert second <= p*(1-p)
    pair_sum = sum(v*w for (x, y), v in centered.items()
                   for (u, z), w in centered.items() if not (x & u or y & z))
    assert cov == pair_sum / (len(weights) * comb(s - a, a)**2)
    assert cov <= F(a, s-a)**2 * second
    assert var <= k*p*(1-p) * (1 + F(1, k-1))
    return cov, var


def rectangles():
    """Count labelled K2,2 maps directly, both with and without collisions."""
    count = 0
    strict = False
    for n in (2, 3, 4):
        for rows in product(range(1 << n), repeat=n):
            e = sum(x.bit_count() for x in rows)
            common = [(x & y).bit_count() for x, y in combinations(rows, 2)]
            injective = 2 * sum(c*(c-1) for c in common)
            maps = 2 * sum(c*c for c in common) + sum(x.bit_count()**2 for x in rows)
            assert maps * n**4 >= e**4
            assert maps - injective <= n**4 - (n*(n-1))**2
            # Two applications of convexity, now requiring distinct endpoints.
            d = max(0, e * (e-n))
            den = n*n * (n-1)
            assert injective * den**2 >= n * (n-1) * d * (d-den)
            strict |= e > 0 and injective == 0
            count += 1
    assert strict  # The with-replacement lower bound alone would be false.
    return count


def sequential(s, t, early):
    """Exact probability by counting draws in two equal classes per side.

    The cut is specified by a 2x2 pattern of early cells. Each draw deletes
    labels before the next draw, even when a chain has already succeeded.
    """
    assert s % 2 == 0 and len(early) == 2
    assert s > 10*t + 4
    n = s
    states = {(s//2, s//2, False): 1}
    denominator = 1
    bound = F(1)
    for i in range(4 + 5*t):
        h = 1 if i < 4 else 2
        last = h == 1 or (i-3) % t == 0
        # At most s^2-n^2 cells have been removed from each half of the cut.
        q = max(F(0), 1 - F(s*s, 2*n*n))
        if h == 1:
            bound *= q
        else:
            if (i-4) % t == 0:
                miss = F(1)
            # The injective convexity bound and the collision bound both
            # hold for each history. Use the larger at each exposure.
            common = max(F(0), n*q*(n*q-1)/(n-1))
            injective = common*(common-1)/(n*(n-1))
            miss *= 1 - max(F(0), q**4 - F(2, n), injective)
            if last:
                bound *= 1 - miss
        nxt = defaultdict(int)
        for (a, b, seen), mass in states.items():
            for x, y in product(range(h+1), repeat=2):
                ways = (comb(a, x) * comb(n-a, h-x)
                        * comb(b, y) * comb(n-b, h-y))
                if not ways:
                    continue
                cells = set(product((0,)*x + (1,)*(h-x), (0,)*y + (1,)*(h-y)))
                good = (cells <= early if h == 1 else not cells & early)
                if not last or seen or good:
                    nxt[a-x, b-y, (seen or good) and not last] += mass*ways
        states = nxt
        denominator *= comb(n, h)**2
        n -= h
    exact = F(sum(states.values()), denominator)
    assert 0 < bound <= exact < 1
    return exact


def run():
    sizes = [kneser(s, a) for s in range(2, 10) for a in range(1, s//2 + 1)]
    print(f"Kneser and product spectra: {len(sizes)} cases, largest order {max(sizes)}")
    pos, var = covariance(4, 1, lambda l, r: (l[0] + r[0]) % 2 == 0)
    neg, _ = covariance(5, 2, lambda l, r: 0 in l)
    mixed, _ = covariance(6, 2, lambda l, r: l[0] < r[0] and l[1] != r[1])
    assert pos == F(1, 36) and var == F(4, 3) and neg < 0
    print(f"Ordered-block covariances: {pos}, {neg}, {mixed}")
    print(f"K2,2 counts with and without replacement: {rectangles()} masks")
    cuts = list(combinations(product(range(2), repeat=2), 2))
    for t in (1, 2, 3):
        probs = {sequential(1024, t, set(cut)) for cut in cuts}
        assert len(probs) == 2
        print(f"t={t}: four early edges and five chains, {len(cuts)} balanced cuts")


if __name__ == "__main__":
    run()
