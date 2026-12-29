"""Exact small checks of the posterior count and parity slice."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations
from math import comb, factorial


def cycles(p):
    visited = set()
    count = 0
    for i in range(len(p)):
        if i not in visited:
            count += 1
            while i not in visited:
                visited.add(i)
                i = p[i]
    return count


def apply(p, bits):
    return sum(((bits >> j) & 1) << i for i, j in enumerate(p))


def parity_test(m):
    # By relabelling we can take one permutation to be the identity.
    count = 0
    hist = Counter()
    for p in permutations(range(m)):
        rank = m - cycles(p)
        hist[rank] += 1
        assert 2*rank >= sum(i != j for i, j in enumerate(p))
        fixed = Counter(y.bit_count() % 2 for y in range(2**m) if apply(p, y) == y)
        for b in (0, 1):
            assert fixed[b] * 2**rank == 2**(m-1)
        count += 1
    coeff = [1]
    for j in range(1, m):
        coeff.append(0)
        for i in range(j, 0, -1):
            coeff[i] += j*coeff[i-1]
    assert [hist[i] for i in range(m)] == coeff
    print("Odd residual size", m, "permutations on both slices:", count)


def conditioned_law():
    ps = list(permutations(range(3)))
    likelihood = {p: 1 + (p[0] + p[1] % 2) % 3 for p in ps}
    rank = {}
    for p in ps:
        for q in ps:
            rank[p, q] = 3 - cycles([p.index(i) for i in q])
    for parity in (0, 1):
        for w in (0, 1):
            counts = {p: v if w else 4-v for p, v in likelihood.items()}
            moment = best = 0
            for x in range(8):
                for y in range(8):
                    if y.bit_count() % 2 != parity:
                        continue
                    a = sum(v*(-1)**((x & apply(p, y)).bit_count())
                            for p, v in counts.items())
                    moment += a*a
                    best += abs(a)
            replica = sum(counts[p]*counts[q]*Q(1, 2**rank[p, q])
                          for p in ps for q in ps)
            assert Q(moment, 32) == replica and Q(best, 32)**2 <= replica
    # Even m: the transposition fixes both even vectors and no odd one.
    assert [y for y in range(4) if apply((1, 0), y) == y] == [0, 3]
    print("Biased posterior: 4 second moments, even-size negative control")


def count_descriptions(k=8, m=3):
    # Choose indices depending on the hidden images. Disclose the other
    # pairs and a one-bit message, then compare two posterior draws.
    messages = defaultdict(list)
    bad = 0
    r = k-1
    for p in permutations(range(k)):
        selected = tuple(i for i in range(r) if (i + 2*p[i]) % 5 < 3)[:m]
        if len(selected) < m:
            bad += 1
            continue
        outside = tuple(p[i] for i in range(k) if i not in selected)
        message = sum((i+1)*p[i] for i in selected) % 2
        messages[selected, outside, message].append(tuple(p[i] for i in selected))
    sizes = {len(group) for group in messages.values()}
    assert bad and len(sizes) > 1 and max(sizes) > 1
    assert len(messages) <= comb(r, m)*factorial(k)//factorial(m)*2
    total = Counter()
    for group in messages.values():
        hist = Counter(sum(a != b for a, b in zip(p, q)) for p in group for q in group)
        for h in range(m+1):
            volume = sum(comb(m, j)*factorial(j) for j in range(h+1))
            close = Q(sum(hist[j] for j in range(h+1)), len(group))
            assert close <= volume
            total[h] += close
    assert total[0] == len(messages) and total[m] + bad == factorial(k)
    print("Image-dependent selection:", factorial(k), "permutations,",
          len(messages), "descriptions, sizes", sorted(sizes), "failures", bad)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    for m in (1, 3, 5, 7):
        parity_test(m)
    conditioned_law()
    count_descriptions()
