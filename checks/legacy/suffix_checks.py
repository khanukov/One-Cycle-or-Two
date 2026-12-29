"""Reconstruct queried suffixes from cut pieces, including sign flips.

Three orders use fixed address prefixes. The forced case is a decoder
stress test only: its cut set depends on the routes.
"""
from collections import Counter
from itertools import chain
from random import Random

from construction_checks import ORDERS, classify, early_in_order, edge, instances, path_edges

if not __debug__:
    raise SystemExit("Run with assertions enabled")


def split(g, early):
    cuts = {}
    for key, nodes in g.routes.items():
        cuts[key] = next(
            (d for d in range(1, 2 * g.h, 2) if early(edge(nodes[d - 1], nodes[d]))),
            None,
        )
    hidden = {i for i in range(len(g.perm))
              if all(cuts[f, b, i] is not None for f in "PQ" for b in (0, 1))}
    sources, terminals = {}, {}
    for (f, b, i), nodes in g.routes.items():
        if i in hidden:
            d = cuts[f, b, i]
            sources[f, b, i] = nodes[:d]
            terminals[f, b, g.perm[i]] = nodes[d:]
        else:
            sources[f, b, i] = nodes
    return sources, terminals, hidden, cuts


def forced_breaks(g):
    assert g.h >= 4
    forced = set()
    for (group, bit, _), nodes in g.routes.items():
        d = 2 * (2 * (group == "Q") + bit) + 1
        forced.add(edge(nodes[d - 1], nodes[d]))
    return forced.__contains__


def simulate(g, counts):
    # Remove the routes and sign-controlled edges to obtain the fixed part.
    fixed = g.ref.copy()
    for nodes in g.routes.values():
        fixed -= path_edges(nodes)
    for (j, b), vertex in g.junctions.items():
        fixed.remove((g.terminals["Q", b ^ g.bits[j], j], vertex))
    addresses = {
        j: {(g.terminals["Q", t, j], g.junctions[j, b]) for t in (0, 1)
            for b in (0, 1)}
        for j in range(len(g.perm))
    }
    for order in (*ORDERS, "forced"):
        if order == "forced":
            early = forced_breaks(g)
        else:
            def early(e, current=order):
                return early_in_order(current, g.s, e)

        sources, terminals, hidden, cuts = split(g, early)
        unread = {j for j in addresses if not any(map(early, addresses[j]))}
        prefix = {e for e in g.ref if early(e)}
        visible = fixed.copy()
        for nodes in chain(sources.values(), terminals.values()):
            visible |= path_edges(nodes)

        # The same prefix and the same lists must work for both sign assignments.
        for flip in (False, True):
            bits = [b ^ (flip and j in unread) for j, b in enumerate(g.bits)]
            seen = visible.copy()
            for (j, b), vertex in g.junctions.items():
                seen.add((g.terminals["Q", b ^ bits[j], j], vertex))

            truth = g.ref.copy()
            if flip:
                for j in unread:
                    truth ^= addresses[j]
            assert {e for e in truth if early(e)} == prefix
            assert {e for e in truth if not early(e)} == {e for e in seen if not early(e)}
            for i, edits in enumerate(g.changes):
                if any(map(early, edits)):
                    continue
                decoded = prefix | {e for e in (seen ^ edits) if not early(e)}
                assert decoded == truth ^ edits
                assert len(classify(g.s, decoded)) == 1 + bits[g.perm[i]]
                counts[order, "total"] += 1
                if i in hidden and g.perm[i] in unread:
                    if len({cuts[f, b, i] for f in "PQ" for b in (0, 1)}) == 4:
                        counts[order, "distinct"] += 1


def run():
    rng = Random(3241)
    counts = Counter()
    for h, k, draws in ((5, 4, 40), (16, 3, 20), (56, 3, 10)):
        for _ in range(draws):
            s = 8 * (h + 1) * k + 2 * rng.randrange(4 * (h + 1))
            perm = rng.sample(range(k), k)
            bits = [rng.randrange(2) for _ in range(k)]
            for g in instances(rng, h, s, perm, bits):
                simulate(g, counts)
    fixed = sum(counts[o, "total"] for o in ORDERS)
    distinct = sum(counts[o, "distinct"] for o in ORDERS)
    assert (fixed, distinct) == (1692, 144)
    assert counts["forced", "total"] == counts["forced", "distinct"] == 720
    print("Fixed orders:", fixed, "simulations, including", distinct,
          "with four distinct depths and an unread target")
    print("Forced four-depth stress cases:", counts["forced", "total"])


if __name__ == "__main__":
    run()
