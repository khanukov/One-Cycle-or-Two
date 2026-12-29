"""Finite checks for the weighted IP after permutation chasing argument.

Python 3.10+, standard library only. All comparisons use integers or rational
numbers. Nonintegral powers are handled by integer upper certificates.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb


# For m=2, a pair of permutations is a two-bit mask of swaps. The low
# and high halves of a four-bit integer encode the two binary vectors.
V = tuple(range(16))
U = tuple(range(4))


def swap(x):
    return ((x & 1) << 1) | (x >> 1)


def apply(v, u):
    x, y = v & 3, v >> 2
    return (swap(x) if u & 1 else x) + 4 * (swap(y) if u & 2 else y)


def sign(v):
    return (-1) ** ((v & (v >> 2) & 3).bit_count())


def kernel(u, w):
    return 2 ** (4 - (u ^ w).bit_count())


def protocol(row, adaptive):
    if adaptive:
        # The first message depends on a future permutation. On one branch
        # the posterior of U1 has masses 4/7, 1/7, 1/7, 1/7.
        v, a, b, c = row
        first = int(a == 0 or c == 0)
        second = int(b == (v + first) % 4)
        third = int(c == (a + second) % 4)
        return first, second, third
    # Each sender compares its current input to a locally known target.
    # A run of rare messages makes the upper-tail test nonvacuous.
    tape = []
    for i in range(1, len(row)):
        local = row[i - 2] if i >= 2 else 0
        tape.append(int(row[i] == (local + sum(tape)) % 4))
    return tuple(tape)


@lru_cache(None)
def root_upper(x, degree):
    """A rational upper bound for x**(1/degree) certified by powering."""
    if degree == 1:
        return x
    scale = 1 << 32
    target = x * scale**degree
    lo, hi = -1, 1
    while hi**degree < target:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid**degree < target:
            lo = mid
        else:
            hi = mid
    assert hi == 0 or (hi - 1)**degree < target
    assert target <= hi**degree
    return F(hi, scale)


def check_mean_and_tail(powers, degree, bound):
    """Input entries are the degree-th powers of nonnegative variables."""
    counts = Counter(powers)
    n = len(powers)
    assert sum(count * root_upper(x, degree) for x, count in counts.items()) <= n * bound
    # Test the Markov bound at every distinct attained threshold.
    seen = 0
    for value in sorted(counts, reverse=True):
        seen += counts[value]
        assert seen**degree * value <= (n * bound)**degree


def law(items):
    counts = Counter(items)
    n = sum(counts.values())
    return {x: F(count, n) for x, count in counts.items()}


def check(r, adaptive, power):
    assert r % 2 and (not adaptive or r == 3)
    rows = list(product(V, *([U] * r)))
    n = len(rows)
    tapes = [protocol(row, adaptive) for row in rows]
    states = [[row[0]] for row in rows]
    for row, path in zip(rows, states):
        for u in row[1:]:
            path.append(apply(path[-1], u))

    # Exact moment M = 2**(lambda*h) before the harmonic-number bound.
    moment = comb(2 + 2**power - 1, 2)**2
    for u in U:
        assert sum(kernel(u, w)**power for w in U) == 4 * moment
        for w in U:
            assert sum(apply(v, u) == apply(v, w) for v in V) == kernel(u, w)

    # Track A**lambda, B**lambda and C on every path, without virtual messages.
    odd, even, cost = ([F(1)] * n for _ in range(3))
    prev = [F(1, 16)] * n
    last_z = None
    bias = [None] * n
    witnesses = set()
    for i in range(1, r + 1):
        groups = defaultdict(list)
        full = defaultdict(list)
        for j, row in enumerate(rows):
            prefix = tapes[j][:i]
            groups[row[:i-1], prefix].append(j)  # G_i
            full[row[:i], prefix].append(j)     # also reveal U_{i-1}
        density, mass, z = ([None] * n for _ in range(3))
        for ids in full.values():
            q = law(rows[j][i] for j in ids)
            p = law(states[j][i] for j in ids)
            for j in ids:
                density[j] = 4 * q[rows[j][i]]
                cost[j] *= density[j]
                mass[j] = p[states[j][i]]
        if min(density) < 1:
            witnesses.add("negative log density")
        for ids in groups.values():
            q = law(rows[j][i] for j in ids)
            p = law(states[j][i-1] for j in ids)
            # Independence given G_i and invariance under message i.
            assert all(density[j] == 4 * q[rows[j][i]] for j in ids)
            assert all(prev[j] == p[states[j][i-1]] for j in ids)
            if last_z is not None and len({last_z[j] for j in ids}) > 1:
                witnesses.add("adjacent factor is hidden")
            same_parity = odd if i % 2 else even
            assert len({same_parity[j] for j in ids}) == 1

            if i < r:
                # Compare the coefficients of each density**(-1/lambda)
                # separately, before using the cycle-count bound.
                by_u = Counter()
                for j in ids:
                    ratio = mass[j] / prev[j]
                    by_u[rows[j][i]] += ratio
                    z[j] = ratio**power / (moment * density[j])
                for u in q:
                    restricted = sum(prob * sum(apply(v, u) == apply(v, w) for v in p)
                                     for w, prob in q.items())
                    assert by_u[u] / len(ids) == q[u] * restricted
                    assert restricted <= sum(prob * kernel(u, w) for w, prob in q.items())
            else:
                # The sender has no unfixed input beyond U_r. The full
                # support is uniform, so d_r is constant throughout G_r.
                assert len(set(q.values())) == 1
                f = [sum(prob * sign(apply(v, u)) for u, prob in q.items()) for v in V]
                second = sum(x*x for x in f) / 16
                assert second == sum(q[u] * q[w] * F(1, 2**((u ^ w).bit_count() % 2))
                                     for u, w in product(q, repeat=2))
                assert (4 * second)**power <= density[ids[0]] * moment
                if len({f[states[j][-2]] for j in ids}) > 1:
                    witnesses.add("last receiver input matters")
                for j in ids:
                    bias[j] = f[states[j][-2]]
                    ratio = bias[j]**2 * 4 / (16 * prev[j])
                    z[j] = ratio**power / (moment * density[j])
            check_mean_and_tail([z[j] for j in ids], power, 1)
            for j in ids:
                same_parity[j] *= z[j]

        for ids in full.values():
            if i == r:
                # Given G_r and U_{r-1}, Bob knows all his local data.
                assert len({(rows[j][::2], tapes[j]) for j in ids}) == 1
                real = F(sum(sign(states[j][-1]) for j in ids), len(ids))
                assert all(bias[j] == real for j in ids)
            elif min(z[j] for j in ids) > 1:
                # This stronger conditioning would invalidate the step.
                witnesses.add("conditioning on previous input breaks the bound")
        prev, last_z = mass, z

    # Summation of the likelihood kernels is bounded by one for every
    # fixed U0 and transcript, including prefixes of probability zero.
    total = Counter()
    for row, tape, value in zip(rows, tapes, cost):
        total[row[0], tape] += value
    assert max(total.values()) <= 4**r
    check_mean_and_tail(cost, 1, 2**r)
    check_mean_and_tail(odd, power, 1)
    check_mean_and_tail(even, power, 1)
    constant = F(moment**r, 4**power)
    for a, b, c, f in zip(odd, even, cost, bias):
        assert constant * a * b * c == f**(2 * power)
    # Check the fractional-power interpolation and the final Holder bound.
    exponent = 2 * power + 1
    upper = sum(root_upper(f**(2 * power), exponent) for f in bias) / n
    assert sum(map(abs, bias)) / n <= upper
    assert upper**exponent <= constant * sum(cost) / n <= constant * 2**r
    if adaptive:
        assert "negative log density" in witnesses
        assert "adjacent factor is hidden" in witnesses
        assert "last receiver input matters" in witnesses
    if r == 5:
        assert max(cost) > 2**r
        assert "conditioning on previous input breaks the bound" in witnesses
    return n


def symmetric_case(power):
    # The m=2 global bound may be vacuous. For m=32, r=1, L=0,
    # collapse the exact uniform input by the two Hamming weights.
    m = 32
    first = second = F(0)
    for x, y in product(range(m + 1), repeat=2):
        signed = sum((-1)**j * comb(x, j) * comb(m-x, y-j)
                     for j in range(min(x, y) + 1))
        f = F(signed, comb(m, y))
        prob = F(comb(m, x) * comb(m, y), 4**m)
        first += prob * abs(f)
        second += prob * f**2
    assert second == F(m + 1, 2**m)
    moment = comb(m + 2**power - 1, m)**2
    assert first**(2 * power + 1) <= F(moment, 2**(m * power)) < 1


def parameter_cases():
    # Integer exponents below log2(m/(32*r*H_m)), using H_m <= 1 + log2 m
    # for dyadic m. Certify the bound on the exact cycle moment in bits.
    for bits, r in ((14, 1), (18, 7), (22, 17), (26, 31)):
        m = 1 << bits
        power = (m // (32 * r * (1 + bits))).bit_length() - 1
        assert power >= 4
        moment = comb(m + 2**power - 1, m)**2
        budget = 3 * power * m // 4
        log_bound = budget + r * moment.bit_length() - power * m
        assert 10 * log_bound <= -(2 * power + 1) * m


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    for degree in (2, 3):
        cases = sum(check(r, r == 3, degree) for r in (1, 3, 5))
        symmetric_case(degree)
        print(f"lambda={degree}: {cases} inputs, r=1,3,5. Weighted moments, tails and Holder passed.")
    parameter_cases()
    print("Bob's enlarged view, negative controls, m=32 and four parameter bounds passed.")
