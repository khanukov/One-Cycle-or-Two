"""Finite checks of the permutation description and its posterior predictor.

At k=3 all three sources are hidden. Fix the tape, the labelling and all
observed signs. Only W and the route fragments vary in Z. At h=1 the
permutation and internal bijections are exhaustive. At h=2 we restrict
each internal bijection to two choices. The early address sets exercise
the decoder outside the asymptotic parameter range.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product

if not __debug__:
    raise SystemExit("Run with assertions enabled")

INDICES = (0, 1, 2)
COPIES = range(4)
PERMS = tuple(permutations(INDICES))


def draws(h):
    width = 2 * h - 1
    choices = PERMS if h == 1 else (PERMS[0], (1, 0, 2))
    for pi in PERMS:
        for flat in product(choices, repeat=4 * width):
            layers = tuple(flat[c * width:(c + 1) * width] for c in COPIES)
            yield pi, layers


def cut(h, c, seq):
    """First early odd step from an address set fixed in advance."""
    if h == 1 or c == 0:
        return 1
    if c == 1:
        return 3
    return 1 if seq[0] == 2 else 3


def observation(state, src, dst):
    # Never preserve the order in which the encoder visited terminal indices.
    return state, tuple(sorted(src.items())), tuple(sorted(dst.items()))


def describe(h, pi, layers):
    src, dst = {}, {}
    for c in COPIES:
        for i in INDICES:
            seq = tuple(row[i] for row in layers[c])
            d = cut(h, c, seq)
            src[c, i] = (d, seq[:d - 1])
            dst[c, pi[i]] = (d, seq[d - 1:])

    # Read whether source 0 in copy 0 reaches vertex 0 at step 1.
    # At h=2 also require edge (0,0) at step 3 of copy 1. Both are early.
    state = int(layers[0][0][0] == 0 and
                (h == 1 or layers[1][1][0] == layers[1][2][0]))
    return observation(state, src, dst)


def encode(h, pi, layers, z, correct):
    state, src, dst = z
    src, dst = dict(src), dict(dst)
    known = tuple(pi[i] for i in INDICES if i not in correct)
    remaining = sorted(set(INDICES) - set(known))
    # Depths are always sent in index order, even at the terminal end.
    start_depths = tuple(src[c, i][0] for c in COPIES for i in correct)
    end_depths = tuple(dst[c, j][0] for c in COPIES for j in remaining)
    rows = []
    for c in COPIES:
        for a in range(1, 2 * h):
            row = {}
            for i in INDICES:
                if i not in correct or a < src[c, i][0]:
                    slot = (0, i)
                else:
                    slot = (1, pi[i])
                row[slot] = layers[c][a - 1][i]
            # A row uses at most k! choices. The slot labels are omitted.
            values = tuple(row[key] for key in sorted(row))
            assert values in PERMS
            rows.append(values)
    return state, correct, known, start_depths, end_depths, tuple(rows)


def decode(h, code, predict):
    state, correct, known, start_depths, end_depths, rows = code
    pi = dict(zip((i for i in INDICES if i not in correct), known, strict=True))
    remaining = sorted(set(INDICES) - set(known))
    ds = dict(zip(product(COPIES, correct), start_depths, strict=True))
    dt = dict(zip(product(COPIES, remaining), end_depths, strict=True))
    src, dst = {}, {}
    for c in COPIES:
        starts = {i: [] for i in INDICES}
        ends = {j: [] for j in remaining}
        for a in range(1, 2 * h):
            slots = [(0, i) for i in INDICES if i in pi or a < ds[c, i]]
            slots += [(1, j) for j in remaining if a >= dt[c, j]]
            assert len(slots) == len(INDICES)
            values = rows[c * (2 * h - 1) + a - 1]
            for (tag, index), vertex in zip(slots, values, strict=True):
                (ends if tag else starts)[index].append(vertex)

        for i, j in pi.items():
            seq = tuple(starts[i])
            d = cut(h, c, seq)
            src[c, i] = (d, seq[:d - 1])
            dst[c, j] = (d, seq[d - 1:])
        for i in correct:
            src[c, i] = (ds[c, i], tuple(starts[i]))
        for j in remaining:
            dst[c, j] = (dt[c, j], tuple(ends[j]))

    # Use only Z for prediction. Never condition the posterior on 'correct'.
    z = observation(state, src, dst)
    for i in correct:
        pi[i] = predict[z][i]
    layers = []
    for c in COPIES:
        sequences = [src[c, i][1] + dst[c, pi[i]][1] for i in INDICES]
        layers.append(tuple(zip(*sequences, strict=True)))
    return tuple(pi[i] for i in INDICES), tuple(layers)


def experiment(h):
    # All draws have the same probability, so integer multiplicities suffice.
    counts = defaultdict(lambda: [Counter(), Counter()])
    for pi, layers in draws(h):
        z = describe(h, pi, layers)
        for i in INDICES[:-1]:
            counts[z][i][pi[i]] += 1
    predict = {
        z: tuple(min(INDICES, key=lambda j: (-c[j], j)) for c in pair)
        for z, pair in counts.items()
    }
    expected = sum(max(c.values()) for pair in counts.values() for c in pair)
    sizes = Counter()
    for pi, layers in draws(h):
        z = describe(h, pi, layers)
        correct = tuple(i for i in INDICES[:-1] if pi[i] == predict[z][i])
        code = encode(h, pi, layers, z, correct)
        assert decode(h, code, predict) == (pi, layers)
        sizes[len(correct)] += 1

    assert any(len(c) > 1 for pair in counts.values() for c in pair)
    assert sizes[2] > 0 and sum(i * n for i, n in sizes.items()) == expected
    total = sum(sizes.values())
    beta = Fraction(expected, len(INDICES) * total)
    if h == 1:
        assert (total, len(counts), beta) == (7776, 2592, Fraction(7, 18))
    else:
        assert (total, len(counts), beta) == (24576, 18432, Fraction(1, 2))
    print(f"h={h}: {total} cases, {len(counts)} Z classes, beta={beta},",
          "F sizes:", sorted(sizes.items()))


if __name__ == "__main__":
    for depth in (1, 2):
        experiment(depth)
