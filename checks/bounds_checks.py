"""Verify the inequalities in the two finite estimates without floating point."""
from fractions import Fraction as Q
from math import comb, factorial


def ilog(x):
    """floor(log2(x)) for positive rationals, with comparisons at powers of two."""
    h = x.numerator.bit_length() - x.denominator.bit_length()
    h -= x < Q(2)**h
    assert Q(2)**h <= x < Q(2)**(h + 1)
    return h


def bits(r, m):
    # Equation (2) rounded up, including the exceptional case of exact powers.
    value = Q(2*factorial(m), comb(r, m)*m**6)
    return -ilog(1 / value)


def slot_tests():
    t = 15
    y = 1 - Q(21, 25)**t
    x = Q(3, 5)**4 * y**4
    for p, n, c, z, hi in ((x, 500, 34, Q(7, 10), Q(9, 100)),
                           (y, 34, 27, Q(2, 5), Q(6, 100))):
        assert (1 - p + p*z)**n < hi*z**c
    assert Q(7, 10) * Q(9, 100) + Q(2, 5) * Q(6, 100) < Q(9, 100)
    assert 4 * (3*t + 2) * 500 + 2 == 94002
    # e < 11/4 by bounding the series from 1/3! by a geometric series.
    assert 1 + 1 + Q(1, 2) + Q(1, 6)/(1-Q(1, 4)) < Q(11, 4)
    assert Q(104, 11)**26 > 2**(34+22-1) * 27**6
    for blocks in range(1, 101):
        r = 34*blocks
        m = 27*blocks - (blocks % 2 == 0)
        assert m % 2 and 26*blocks <= m <= 27*blocks
        assert 2*factorial(m) >= comb(r, m)*m**6 * 2**(22*blocks)*blocks**(20*blocks)
    assert bits(34, 27) == 44
    print("Present edges: both rational moment bounds, L=1..100, 44 bits at s=94002")


def mask_tests():
    s, t = 3_000_000, 128
    a = 4 + 10*t
    k = (s-2) // (4*(3*t+2))
    assert k == 1943 and a == 1284 and k*a <= s
    assert (Q(3, 5) - Q(1, s*s))**4 - Q(12, s) > Q(129, 1000)
    w = (Q(2, 5) - Q(2*a, s))**4 - Q(2, s-a)
    assert w > Q(253, 10000)
    p = Q(106, 1000)
    assert Q(129, 1000) * (1 - Q(9747, 10000)**t)**5 > p
    f = Q(82, 1000)
    assert Q(1, 12)-Q(2, 1900) >= f
    v = p*(1-p)
    assert v / (v + 1899*(p-Q(1, 12))**2) < Q(9, 100)
    assert (Q(11, 4)**2 / (1400*f**2))**10 * 8 < 1
    assert 150**6 <= 2**46
    # m -> m+1 preserves 6 log m - 1 <= 0.3m for m >= 150.
    assert Q(151, 150)**60 < 8
    assert bits(1943, 161) == 115
    for k0 in range(1900, 101901):
        m = (k0//12 - 1)//2 * 2 + 1
        assert m % 2 and f*k0 <= m <= k0//12 and m >= 150
    print("Mask: density, variance and rounding at k=1900..101900, 115 bits at s=3000000")


def rate_tests():
    rows = [(4, Q(1, 2), 42, 11600), (4, Q(3, 5), 128, 14400),
            (2, Q(2, 3), 23, 2030), (2, Q(3, 5), 15, 2130)]
    for j, theta, t, denom in rows:
        prob = theta**4 * (1 - (1 - (1-theta)**j)**t)**5
        assert prob * denom > 4*(3*t+2)
        print(f"j={j}, theta={theta}, t={t}: rate exceeds 1/{denom}")


def rank_tests():
    delta = Q(9, 100)
    def gap(x):
        return (Q(1, 3)-x)**2 - (1-x)**2/16
    assert gap(delta) > Q(1, 150)
    assert -2*(Q(1, 3)-delta) + Q(1, 8) < 0  # negative derivative throughout
    # Dropping the success probability would invalidate this step.
    assert (Q(1, 3)-delta)**2 < Q(1, 16)
    assert sum(Q(81, 4)**j / factorial(j) for j in range(4)) < Q(9**6, 320)
    assert Q(320, 150) > 2
    # [z^j] product(1+i*z), retaining only j <= 3.
    a = [1, 0, 0, 0]
    for m in range(1, 5000):
        for j in (3, 2, 1):
            a[j] += (m-1)*a[j-1]
        if m >= 9:
            assert sum(a[j]*(8 >> j) for j in range(4))*40 < m**6
    print("Rank-weighted count through m=4999 and success-mass negative control passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    rate_tests()
    rank_tests()
    slot_tests()
    mask_tests()
