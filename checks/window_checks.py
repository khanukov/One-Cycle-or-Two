"""Finite checks for staggered odd-edge cuts in forward and return pairs.

Each strand is its odd-edge color word, read from the source. A dot is
unowned. A marked slot stays with its source fragment. Even edges, vertex
labels and rank permutations are outside this check.
"""
from itertools import permutations, product


def scan(first, second, owners, width):
    """Greedy search. Positions are one-based counts of slots consumed."""
    assert len(first) == len(second)
    marks = []
    p = 0
    for owner in owners:
        while p < len(first):
            a = first.find(owner, p, p + width)
            if a < 0:
                p += width
                continue
            b = second.find(owner, a + 1, a + 1 + width)
            if b < 0:
                p = a + 1 + width
                continue  # discard the first hit
            marks.append((a + 1, b + 1))
            p = b + 1
            break
        else:
            return None
    return tuple(marks)


def stepwise(first, second, owners, width):
    """Independent reference that consumes one depth at a time."""
    marks, hit, remaining = [], None, width
    for pos, (a, b) in enumerate(zip(first, second), 1):
        if (a if hit is None else b) == owners[len(marks)]:
            if hit is None:
                hit = pos
            else:
                marks.append((hit, pos))
                if len(marks) == len(owners):
                    return tuple(marks)
                hit = None
            remaining = width
        else:
            remaining -= 1
            if remaining == 0:
                hit, remaining = None, width
    return None


def check_scans():
    count = 0
    for n in range(1, 6):
        words = tuple(map("".join, product("AB.", repeat=n)))
        for a, b, width, owners in product(words, words, (1, 2, 3), ("A", "AB")):
            assert scan(a, b, owners, width) == stepwise(a, b, owners, width)
            count += 1
    assert scan("A..A.", "....A", "A", 2) == ((4, 5),)
    return count


OWNERS = "ABAABA"  # A1, A2, A3, B3 inverse, B2 inverse, B1 inverse
ROWS = range(4)
LANES = range(4)


def example(width):
    """Four sources. The compatible two-row classes change between cuts."""
    rows = []
    for i in ROWS:
        strands = []
        for pair in (0, 1):
            a, b = "", ""
            for j, owner in enumerate(OWNERS):
                # Alternate which of the two offsets separates the classes.
                group = (i // 2, i % 2, (i // 2) ^ (i % 2))[j % 3]
                d = width if group and pair == j % 2 else 1
                mode = (i + 2 * pair + j) % 3
                if mode == 0:  # failed first search
                    a += "." * width
                    b += owner * width
                if mode == 1:  # failed second search
                    a += owner * (width + 1)
                    b += "." * (width + 1)
                skip = (i + pair + j) % width
                a += "." * skip + owner * (1 + d)
                b += owner * (skip + 1) + "." * (d - 1) + owner
            strands.extend((a, b))
        rows.append(strands)
    # The compositions have the same total, with possibly different entries.
    for lane in LANES:
        rows[lane // 2][lane] += "." * (width + 1)
    totals = [sum(len(row[t]) for row in rows) for t in (0, 2)]
    for t, total in zip((0, 2), totals):
        for lane in (t, t + 1):
            rows[-1][lane] += "." * (max(totals) - total)
    assert any(len(row[0]) != len(row[2]) for row in rows)
    return tuple(map(tuple, rows))


def cut(row, width):
    f = scan(*row[:2], OWNERS, width)
    r = scan(*row[2:], OWNERS, width)
    assert f is not None and r is not None
    offsets = tuple((b - a, d - c) for (a, b), (c, d) in zip(f, r))
    bounds = [(0,) * 4] + [x + y for x, y in zip(f, r)] + [tuple(map(len, row))]
    pieces = tuple(tuple(row[t][lo[t]:hi[t]] for t in LANES)
                   for lo, hi in zip(bounds, bounds[1:]))
    return pieces, offsets


def assemble(records, joins):
    # A single permutation per cut moves all four strands together.
    paths = [tuple(ROWS)]
    for perm in joins:
        paths.append(tuple(perm[i] for i in paths[-1]))
    pieces = tuple(tuple(records[level[i]][0][j] for j, level in enumerate(paths))
                   for i in ROWS)
    rows = tuple(tuple("".join(piece[t] for piece in row) for t in LANES)
                 for row in pieces)
    return rows, pieces, paths


def check_joins(width):
    original = example(width)
    records = tuple(cut(row, width) for row in original)
    total = sum(len(row[0]) for row in original)
    identity = tuple(ROWS)
    choices = []
    for j in range(len(OWNERS)):
        labels = [record[1][j] for record in records]
        valid = [p for p in permutations(ROWS) if all(labels[i] == labels[p[i]] for i in ROWS)]
        assert len(valid) == 4
        choices.append(valid)
    count = 0
    for joins in product(*choices):
        rows, pieces, paths = assemble(records, joins)
        for t in (0, 2):
            assert all(len(row[t]) == len(row[t + 1]) for row in rows)
            assert sum(len(row[t]) for row in rows) == total
        recut = tuple(cut(row, width) for row in rows)
        for i, (fragments, offsets) in enumerate(recut):
            # Identical fragments imply identical cumulative cut positions.
            assert fragments == pieces[i]
            for j, offset in enumerate(offsets):
                assert offset == records[paths[j][i]][1][j]
                assert offset == records[paths[j + 1][i]][1][j]
        # In recut source numbering, link pieces from the same original row.
        undo = tuple(tuple(right.index(i) for i in left)
                     for left, right in zip(paths, paths[1:]))
        restored, _, _ = assemble(recut, undo)
        assert restored == original
        count += 1
    # Break just one offset, once per direction, with all other joins fixed.
    for j, bad in enumerate(((2, 1, 0, 3), (1, 0, 2, 3))):
        assert bad not in choices[j]
        joins = [identity] * len(OWNERS)
        joins[j] = bad
        rows, _, _ = assemble(records, joins)
        unequal = [any(len(r[t]) != len(r[t + 1]) for r in rows) for t in (0, 2)]
        assert unequal == [j == 0, j == 1]
    return count


def parity_audit():
    # Odd m forces equal parity slices. Count exceptions at even m as a negative control.
    for m in (3, 4, 5):
        ps = list(permutations(range(m)))
        yy = list(product((0, 1), repeat=m))
        def act(p, y):
            return tuple(y[i] for i in p)
        tables = [[act(p, y) for y in yy] for p in ps]
        fail = 0
        for a, b in product(tables, repeat=2):
            ker = [y for y, v, w in zip(yy, a, b) if v == w]
            fail += len(ker) != 2*sum(sum(y) % 2 for y in ker)
        assert fail == (216 if m == 4 else 0)
        print(f"m={m}: ordered pairs with unequal kernel parity counts {fail}/{len(ps)**2}")


def coloring_audit():
    # Compress repeated supports into a frequency table. The weighted
    # counts are scaled by 2^q, so that every mean is N.
    from collections import Counter
    from random import Random
    rng = Random(56)
    count = 0
    for q, d, size in ((1, 4, 10), (2, 9, 22), (3, 12, 48)):
        for _ in range(6):
            # Synthetic padded words may miss some addresses before padding.
            word = [i for i in range(size) for _ in range(rng.randrange(q+1))]
            rng.shuffle(word)
            word += [i for i in range(size) if i not in word]
            pieces = [word[(j*len(word))//d:((j+1)*len(word))//d] for j in range(d)]
            sets = Counter(sum(1 << j for j, part in enumerate(pieces) if i in part)
                           for i in range(size))
            clear = sum(v*w for i, v in sets.items() for j, w in sets.items() if i & j == 0)
            sx = sy = sxy = both = 0
            for c in range(1 << d):
                x = sum(v << i.bit_count() for i, v in sets.items() if i & c == i)
                y = sum(v << i.bit_count() for i, v in sets.items() if not i & c)
                sx += x
                sy += y
                sxy += x*y
                both += 4*min(x, y) > size
            assert sx == sy == size * (1 << d)
            assert sxy == clear * (1 << d)
            if 2*clear > size**2:
                assert both
            count += 1
    print("Weighted block-coloring moments:", count, "padded words, all colorings per word")


def cycles(p):
    seen = set()
    c = 0
    for v in range(len(p)):
        if v in seen:
            continue
        c += 1
        while v not in seen:
            seen.add(v)
            v = p[v]
    return c


def class_moments():
    # Test a stronger exact product bound preceding the exponential estimate.
    # Arbitrary left and right compositions reduce to one by cyclic invariance.
    from math import prod, factorial
    count = 0
    for sizes in ((1, 3), (2, 2), (1, 2, 2), (2, 3), (1, 2, 3)):
        ps = list(permutations(range(sum(sizes))))
        labels = [t for t, n in enumerate(sizes) for i in range(n)]
        maps = [p for p in ps if all(labels[i] == labels[j] for i,j in enumerate(p))]
        assert len(maps) == prod(factorial(n) for n in sizes)
        for z in (2, 4, 8):
            cap = prod(j+z-1 for n in sizes for j in range(1, n+1))
            for t in ps:
                assert sum(z**cycles([t[j] for j in p]) for p in maps) <= cap
                count += 1
    print("Restricted cycle moments checked:", count)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    parity_audit()
    coloring_audit()
    class_moments()
    print("Greedy comparisons:", check_scans())
    print("Compatible six-cut reconstructions:", sum(map(check_joins, (2, 3))))
    print("Mismatched-offset negative controls: 4")
