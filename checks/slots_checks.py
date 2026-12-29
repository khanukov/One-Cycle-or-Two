"""Check the insertion order, candidate list, and exact ordered suffix.

Use small, deliberately chosen slot marks so the enumeration exercises a
truncated candidate list, a failed Y chain and hidden shares at several
positions. The numerical size bounds are tested separately.
"""
from collections import Counter
from itertools import permutations, product
from math import factorial
from random import Random

from decoder_checks import active_chains, bits_on, complete, sample_graph
from switch_checks import build

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def shuffle_law(n):
    """Exhaust the two shuffles with Bernoulli(3/5) marks, in integer units."""
    mass = Counter()
    for marks in product((0, 1), repeat=n):
        early = tuple(i for i, bit in enumerate(marks) if bit)
        late = tuple(i for i, bit in enumerate(marks) if not bit)
        # Common denominator 5^n n! includes both uniform shuffles.
        weight = 3**len(early) * 2**len(late) * factorial(n)
        weight //= factorial(len(early)) * factorial(len(late))
        for a, b in product(permutations(early), permutations(late)):
            mass[a + b] += weight
    assert len(mass) == factorial(n) and set(mass.values()) == {5**n}


def slots(g, wrong_key=False):
    """Read the actual graph by stage and endpoint. Return slot -> edge."""
    result = {}
    for i, edges in g.permutation_edges.items():
        for left, right in edges:
            stage, row = divmod(left // 4, g.k)
            reverse = stage == 2 * g.t + 1
            assert reverse or stage == g.t
            assert (right - g.s if reverse else left) // 4 % g.k == i
            key = row if reverse and wrong_key else i
            result["perm", key, reverse, left % 4] = (left, right)
    for key, bit in g.controls.items():
        for edge in g.supports[key][bit]:
            result["switch", edge[0]] = edge
    for edge in g.edges.difference(result.values()):
        result["fixed", *edge] = edge
    assert len(result) == len(g.edges) and set(result.values()) == g.edges
    return result


def experiment(t, cycle):
    k = 6
    s = 4 * (3 * t + 2) * k + 2 + (not cycle)
    rng = Random(903 + t)
    x0, y0 = (1, 0, 1, 1, 0, 0), (1, 1, 0, 0, 0, 0)
    ref = build(t, s, range(k), x0, y0, rng, cycle)
    template = slots(ref)
    early = {slot for slot in template if slot[0] == "perm"}
    early.remove(("perm", 3, True, 0))
    for slot in sorted(template):
        if slot[0] == "fixed" and rng.randrange(5) < 3:
            early.add(slot)

    pairs = {}
    for key, (direct, crossed) in ref.supports.items():
        pair = sorted({("switch", u) for u, v in direct | crossed})
        assert len(pair) == 2
        pairs[key] = pair
        kind, index, lane, offset = key
        stop = t if (kind, index) == ("middle", 4) else (index + lane) % t
        if offset < stop:
            early.add(pair[offset % 2])
        elif offset > stop:
            early.update(pair)
    prefix = sorted(early)
    suffix = sorted(set(template) - early)
    rng.shuffle(prefix)
    rng.shuffle(suffix)

    def first_late(chain):
        for h in range(t):
            key = chain + (h,)
            if early.isdisjoint(pairs[key]):
                return key
        return None

    def candidates(keys):
        return tuple(i for i, key in enumerate(keys)
                     if all(("perm", key if rev else i, rev, lane) in early
                            for rev, lane in product((False, True), (0, 1)))
                     and all(first_late(c) for c in active_chains([i], [])))[:4]

    b0 = candidates(range(k))
    assert b0 == (0, 1, 2, 4)
    sources, targets = (0, 2, 4), (1, 3, 5)
    outside = {1: 4, 3: 0, 5: 2}
    holes = {first_late(c) for c in active_chains(sources, targets)}
    assert None not in holes and len(holes) == 15
    known = {key: bit for key, bit in ref.controls.items() if key not in holes}

    def decode(x, y):
        # Generate the suffix without any entry of the hidden bijection.
        values = complete(t, known, holes, x, y)
        lookup = {("switch", u): (u, v) for key, bit in values.items()
                  for u, v in ref.supports[key][bit]}
        ordered = []
        for slot in suffix:
            if slot[0] == "fixed":
                edge = slot[1:]
            elif slot[0] == "switch":
                edge = lookup[slot]
            else:
                _, i, rev, lane = slot
                j = outside[i]
                a, b, stage = (j, i, 2 * t + 1) if rev else (i, j, t)
                edge = (4 * (stage * k + a) + lane, s + 4 * (stage * k + b) + lane)
            ordered.append(edge)
        return tuple(ordered)

    queries = {}
    for a, b in product(product((0, 1), repeat=3), repeat=2):
        if sum(b) % 2 == 1:
            x, y = bits_on(sources, a, x0), bits_on(targets, b, y0)
            queries[x, y] = decode(x, y)
    assert len(queries) == 32
    prefixes, wrong_lists, wrong_suffixes = set(), set(), set()
    for image in permutations(targets):
        mapping = {**outside, **dict(zip(sources, image, strict=True))}
        pi = tuple(mapping[i] for i in range(k))
        assert tuple(i for i in b0 if first_late(("middle", pi[i], 1))) == sources
        before = None
        for (x, y), expected in queries.items():
            values = complete(t, known, holes, x, y)
            g = sample_graph(t, s, pi, x, y, cycle, values)
            actual = slots(g)
            assert actual.keys() == template.keys()
            ordered = tuple(actual[name] for name in prefix)
            if before is None:
                before = ordered
                # Wrong keying sends the hidden i with pi(i)=3 into the
                # suffix. With all queries fixed, both B0 and the order leak.
                wrong_lists.add(candidates(pi))
                wrong = slots(g, wrong_key=True)
                wrong_suffixes.add(tuple(wrong[name] for name in suffix))
            assert before == ordered
            assert tuple(actual[name] for name in suffix) == expected
        prefixes.add(before)
    assert len(prefixes) == 6
    assert len(wrong_lists) == len(wrong_suffixes) == 3
    return len(prefixes) * len(queries)


if __name__ == "__main__":
    shuffle_law(6)
    print("Exact two-shuffle law: all 720 orders of six slots have equal mass")
    total = experiment(3, False) + experiment(15, True)
    print("Ordered prefix and suffix checks:", total, "at t=3 (path) and t=15 (cycle)")
    print("Negative control: reverse keys by j give three candidate lists and three suffixes per tape")
