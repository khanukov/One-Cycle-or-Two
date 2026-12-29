"""Exact checks of Sections 7 and 8, including the two-pass examples."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import factorial


def check_fillers():
    """Enumerate public completions fixing neither the original controls nor their parity bit."""
    k, m = 5, 2
    vectors = list(product((0, 1), repeat=m))
    positions = list(combinations(range(k), m))
    words = list(product((0, 1), repeat=2*(k-m)-1))
    experiments = 0
    for i, j in product(positions, repeat=2):
        others = [a for a in range(k) if a not in j]
        for reserved in others:
            counts = Counter()
            for x, y, public in product(vectors, vectors, words):
                full_x = [None]*k
                full_y = [None]*k
                for a, b in zip(i, x):
                    full_x[a] = b
                for a, b in zip(j, y):
                    full_y[a] = b
                rng = iter(public)
                for a in range(k):
                    if a not in i:
                        full_x[a] = next(rng)
                for a in others:
                    if a != reserved:
                        full_y[a] = next(rng)
                assert next(rng, None) is None
                full_y[reserved] = 0
                full_y[reserved] = sum(full_y) % 2
                assert sum(full_y) % 2 == 0
                counts[tuple(full_x), tuple(full_y)] += 1
            assert len(counts) == 2**(2*k-1) and set(counts.values()) == {1}
            experiments += 1
    # Reserving a selected coordinate with all remaining public bits zero
    # overwrites the query whenever the supplied Y has odd parity.
    bad = [(x, y) for x, y in vectors if (x, x) != (x, y)]
    assert len(bad) == len(vectors) // 2
    print(f"Public control completions: {experiments} choices, {len(counts)} equiprobable pairs each")


def check_splits():
    schedules = 0
    for q in range(1, 201):
        d = 2*q*q + 1
        size = 2*q*d + 1
        assert q*((q*size+d-1)//d)*2 < size
        for v in range(1, d+1):
            for start in (0, 1):
                last = (start+v-1) % 2
                messages = v - 1 + start + (last == 0)
                assert messages <= d and (d-messages) % 2 == 0
                schedules += 1
    print(f"Alternating runs: {schedules} start/length combinations for q=1..200")


def check_budgets():
    # ln 2 = 2*atanh(1/3). Bound the remainder by a geometric sum.
    low = sum(Q(2, (2*i+1)*3**(2*i+1)) for i in range(5))
    high = low + Q(2, 11*3**11)/(1-Q(1, 9))
    assert Q(2, 3) < low < high < Q(694, 1000)
    assert 1/(16*low) < Q(1, 10)
    # The linear inequality for lambda >= 4 is tight at 4 with the rounded 1/10.
    assert (-Q(4, 4)+Q(1, 10))/(2*4+1) == -Q(1, 10)
    e_low = sum(Q(1, factorial(i)) for i in range(5))
    assert (1-1/e_low)**2 > Q(3, 8)
    assert (4*Q(13, 16)**8)**3 < Q(45, 100)
    assert Q(1, 3)*(1-Q(3, 4))**2 / 2 == Q(1, 96)
    assert Q(1, 4) - (Q(11, 4)-1)/8 == Q(1, 32)
    assert Q(55, 100)*(1-Q(10, 11))**2 / 2 == Q(1, 440)
    for w, bits, side in [(2, 17, 1_358_954_498), (4, 20, 21_609_054_210)]:
        r, u, b = 5, 3, w*w
        h = 16*r*w
        k = (side-2)//(16+8*h)
        m, n, total = k//8, k//4, 2*h*k
        assert m == 2**bits and n == 2*m and k == 8*m
        assert m >= 512*b*r*(1+bits*Q(694, 1000))
        space = m//4
        assert u*space+2*m+1 <= 3*m
        assert u*space+2*k+1 > 3*m  # old long setup fails at lambda=4
        assert 2*h*(total+1) < 2**43
        assert Q(k, 96) > (850+86)*high
        assert Q(n, 440) > 850*high
        assert k > 850 and m > 10*850
        assert 4 * 2**800 < 2**850
        print(f"W={w}, s={side}, h={h}, m={m}, S={space}: advantage below 2^(-800)")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check_fillers()
    check_splits()
    check_budgets()
