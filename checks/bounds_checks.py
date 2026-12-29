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
    value = Q(factorial(m), comb(r, m) * m**8 * 256)
    return -ilog(1 / value)


def slot_tests():
    t = 15
    y = 1 - Q(21, 25)**t
    x = Q(3, 5)**4 * y**4
    for p, n, c, z, hi in ((x, 500, 34, Q(7, 10), Q(9, 100)),
                           (y, 34, 27, Q(2, 5), Q(6, 100))):
        assert (1 - p + p*z)**n < hi*z**c
    assert Q(7, 10) * Q(9, 100) + Q(2, 5) * Q(6, 100) < Q(1, 8)
    assert 4 * (3*t + 2) * 500 + 2 == 94002
    # e < 11/4 by bounding the series from 1/3! by a geometric series.
    assert 1 + 1 + Q(1, 2) + Q(1, 6)/(1-Q(1, 4)) < Q(11, 4)
    assert Q(104, 11)**26 > 2**(34+8+4) * 27**8
    for blocks in range(1, 101):
        r = 34*blocks
        m = 27*blocks - (blocks % 2 == 0)
        assert m % 2 and 26*blocks <= m <= 27*blocks
        assert factorial(m) >= comb(r, m)*256*m**8 * 2**(4*blocks)*blocks**(18*blocks)
    assert bits(34, 27) == 25
    print("Present edges: both rational moment bounds, L=1..100, 25 bits at s=94002")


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
    assert p / (1899 * (p - Q(1, 12))**2) < Q(1, 8)
    assert Q(11, 4)**2 < 8 and 128 < (1700*f**2)**2
    assert 150**8 * 256 <= 2**75
    # The difference m/2 - 8 log2 m - 8 increases from 150 onward.
    assert Q(151, 150)**16 < 2
    assert bits(1943, 161) == 91
    for k0 in range(1900, 101901):
        m = (k0//12 - 1)//2 * 2 + 1
        assert m % 2 and f*k0 <= m <= k0//12 and m >= 150
    print("Mask: density, variance and rounding at k=1900..101900, 91 bits at s=3000000")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    assert (Q(1, 3)-Q(1, 8))**2 - Q(1, 32) > Q(1, 128)
    slot_tests()
    mask_tests()
