"""Condition on public cuts and check the entire late mask.

The small cuts deliberately control which switches are wholly late. They
exercise reconstruction and conditional independence, not the probability
of finding many usable indices. All lane and stage positions are public.
"""
from itertools import permutations, product
from random import Random

from switch_checks import build, components

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def permutation_grid(g):
    """Potential forward and inverse edges for every assignment pi(i)=j."""
    def block(stage, i):
        return 4 * (stage * g.k + i)

    def options(i, j):
        edges = set()
        for a, b, stage in ((i, j, g.t), (j, i, 2 * g.t + 1)):
            for lane in (0, 1):
                edges.add((block(stage, a) + lane, g.s + block(stage, b) + lane))
        return edges

    return {(i, j): options(i, j) for i in range(g.k) for j in range(g.k)}


def active_chains(sources, targets):
    return ([(side, i, lane) for side in ("first", "last")
             for i in sources for lane in (1, 2)]
            + [("middle", j, 1) for j in targets])


def public_cut(g, grid, sources, targets):
    """Choose addresses before sampling any private permutation or bits."""
    early = set()
    for i in sources:
        for j in targets:
            early.update(grid[i, j])
    # Put one address of each earlier switch into the prefix. All
    # remaining switches in an active chain are wholly late.
    chains = active_chains(sources, targets)
    split_at = {chain: (number + 1) % g.t for number, chain in enumerate(chains)}
    for key, (direct, crossed) in g.supports.items():
        if key[-1] < split_at.get(key[:-1], g.t):
            early.add(min(direct | crossed))
    return early


def first_late(g, chain, early):
    for offset in range(g.t):
        key = chain + (offset,)
        direct, crossed = g.supports[key]
        if early.isdisjoint(direct | crossed):
            return key
    return None


def complete(t, controls, holes, x, y):
    """Fill exactly one missing share in each listed chain by parity."""
    result = controls.copy()
    for kind, index, lane, offset in holes:
        bit = (y if kind == "middle" else x)[index]
        for a in range(t):
            if a != offset:
                bit ^= controls[kind, index, lane, a]
        result[kind, index, lane, offset] = bit
    return result


def sample_graph(t, s, pi, x, y, cycle, controls):
    # Supply t-1 coins in the order in which build() draws them. build()
    # computes the last share itself, even if the hidden share was earlier.
    coins = []
    for i, j in enumerate(pi):
        chains = active_chains([i], [j])
        for chain in chains:
            coins.extend(controls[chain + (offset,)] for offset in range(t - 1))

    class Tape:
        def __init__(self):
            self.values = iter(coins)

        def randrange(self, bound):
            assert bound == 2
            return next(self.values)

    tape = Tape()
    g = build(t, s, pi, x, y, tape, cycle)
    assert next(tape.values, None) is None and g.controls == controls
    return g


def switched_edges(supports, controls):
    return {e for key, bit in controls.items() for e in supports[key][bit]}


def bits_on(active, values, default):
    bits = list(default)
    for index, bit in zip(active, values, strict=True):
        bits[index] = bit
    return tuple(bits)


def experiment(t, s, cycle, parity):
    k = 4
    sources, targets = (0, 1, 3), (0, 2, 3)
    m = len(sources)
    assert (s - 2) // (4 * (3 * t + 2)) == k and m % 2 == 1
    outside = {2: 1}
    assert set(outside).isdisjoint(sources) and set(outside.values()).isdisjoint(targets)
    # The hidden target bits have a prescribed XOR. Start with an even
    # global vector and keep y outside the active image fixed throughout.
    x0 = (0, 0, 1, 0)
    y0 = (parity, parity, 0, 0)
    ref = build(t, s, range(k), x0, y0, Random(3784 + t), cycle)
    grid = permutation_grid(ref)
    early = public_cut(ref, grid, sources, targets)
    chains = active_chains(sources, targets)
    holes = {first_late(ref, chain, early) for chain in chains}
    assert None not in holes and len(holes) == 5 * m
    assert len({key[-1] for key in holes}) > 1
    assert all(grid[i, j] <= early for i in sources for j in targets)
    known = {key: bit for key, bit in ref.controls.items() if key not in holes}

    # Obtain public fixed edges by stripping the identity-permutation
    # template. The late decoder never receives the private bijection.
    fixed = ref.edges - switched_edges(ref.supports, ref.controls)
    for i in range(k):
        fixed -= grid[i, i]
    for pair in outside.items():
        fixed.update(grid[pair])

    def decode_late(x, y):
        values = complete(t, known, holes, x, y)
        return (fixed | switched_edges(ref.supports, values)) - early

    queries = {}
    for a in product((0, 1), repeat=m):
        x = bits_on(sources, a, x0)
        for b in product((0, 1), repeat=m):
            if sum(b) % 2 != parity:
                continue
            y = bits_on(targets, b, y0)
            assert sum(y) % 2 == 0
            queries[x, y] = decode_late(x, y)
    assert len(queries) == 32
    cases = 0
    prefixes = set()
    for image in permutations(targets):
        mapping = {**outside, **dict(zip(sources, image, strict=True))}
        pi = tuple(mapping[i] for i in range(k))
        prefix = None
        for (x, y), late in queries.items():
            values = complete(t, known, holes, x, y)
            g = sample_graph(t, s, pi, x, y, cycle, values)
            if prefix is None:
                prefix = g.edges & early
            # Equality of edge sets also fixes every absent address.
            assert g.edges & early == prefix
            assert g.edges - early == late
            assert prefix | late == g.edges
            count = sum(1 for _ in components(range(2 * s), prefix | late))
            assert count == 1 + sum(x[i] * y[j] for i, j in enumerate(pi)) % 2
            cases += 1
        prefixes.add(frozenset(prefix))
    assert len(prefixes) == 6 and cases == 192

    # Negative control. Omit an earlier switch with one early address
    # instead of the wholly late one. Flipping X_0 must now alter the
    # prefix even with the same permutation and all revealed shares fixed.
    chain = chains[0]
    wrong = chain + (0,)
    bad_holes = (holes - {first_late(ref, chain, early)}) | {wrong}
    bad_known = {key: bit for key, bit in ref.controls.items() if key not in bad_holes}
    x1 = (1, *x0[1:])
    v0 = complete(t, bad_known, bad_holes, x0, y0)
    v1 = complete(t, bad_known, bad_holes, x1, y0)
    changed = (switched_edges(ref.supports, v0) ^ switched_edges(ref.supports, v1)) & early
    assert len(changed) == 1
    return cases


def run():
    total = 0
    for t, cycle in ((3, False), (4, True), (24, True)):
        s = 4 * (3 * t + 2) * 4 + 2 + (not cycle)
        for parity in (0, 1):
            total += experiment(t, s, cycle, parity)
    assert total == 1152
    print("Late-mask reconstructions:", total, "at t=3,4,24 with both active parities")
    print("Three fixed cuts, two parity classes, 6 permutations and 32 hidden-bit assignments each")
    print("Negative control: one leaked prefix address per incorrect omission")


if __name__ == "__main__":
    run()
