"""Enumerate small masks for the cographic rank identity and the star scan."""
from collections import Counter
from itertools import product

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def component_forest(m, n, edges):
    """Count components of the graph of missing entries, including isolates."""
    labels = list(range(m + n))
    for i, j in edges:
        a, b = labels[i], labels[m + j]
        if a != b:
            labels = [a if c == b else c for c in labels]
    count = len(set(labels))
    return count, len(edges) == len(labels) - count


def star_scan(m, n, edges):
    if m > n:
        return star_scan(n, m, {(j, i) for i, j in edges})
    labels = list(range(m))
    empty = cyclic = False
    for j in range(n):
        first = None
        for i in range(m):
            if (i, j) not in edges:
                continue
            if first is None:
                first = i
            elif labels[i] == labels[first]:
                cyclic = True
            else:
                a, b = labels[i], labels[first]
                labels = [b if c == a else c for c in labels]
        empty |= first is None
    return not empty and len(set(labels)) == 1, not cyclic


def circuit(m):
    basis = [[int(i == j) for j in range(m - 1)] for i in range(m - 1)]
    return basis + [[-1] * (m - 1)]


def rank(columns, p):
    """Modular elimination using normalized pivot columns."""
    pivots = {}
    for v in columns:
        for i in range(len(v)):
            value = v[i] % p
            if not value:
                continue
            if i not in pivots:
                inverse = pow(value, -1, p)
                pivots[i] = [(x * inverse) % p for x in v]
                break
            v = [(x - value * y) % p for x, y in zip(v, pivots[i])]
    return len(pivots)


def check(m, n):
    labels = list(product(range(m), range(n)))
    columns = {
        (i, j): [a * b for a in x for b in y]
        for i, x in enumerate(circuit(m)) for j, y in enumerate(circuit(n))
    }
    dimension = (m - 1) * (n - 1)
    samples = 1 << len(labels)
    defects = Counter()
    for mask in range(samples):
        missing = {pair for bit, pair in enumerate(labels) if mask & (1 << bit)}
        selected = [columns[pair] for pair in labels if pair not in missing]
        count, forest = component_forest(m, n, missing)
        assert star_scan(m, n, missing) == (count == 1, forest)
        for p in (2, 3, 5):
            r = rank(selected, p)
            assert r == len(selected) + 1 - count
            assert (r == len(selected), r == dimension) == (count == 1, forest)
        if len(selected) == dimension:
            defects[count - 1] += 1
    assert defects[0] == m ** (n - 1) * n ** (m - 1)  # spanning trees
    assert defects[1] > 0
    print(f"K({m},{n}): {samples} masks, defects at size D:", sorted(defects.items()))
    return samples


if __name__ == "__main__":
    cases = sum(check(m, n) for m, n in product((3, 4), repeat=2))
    assert cases == 74240
    print("Masks checked over each of F2, F3, F5:", cases)
