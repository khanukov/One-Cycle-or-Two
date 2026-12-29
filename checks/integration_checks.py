"""Finite full-graph tests for staggered cuts in two pairs of strands.

The five-bundle fixture uses q=2 fresh passes and ten cuts. Its small
dimensions exercise reconstruction, not the asymptotic selection bounds.
The mask check constructs one legal placement per join sequence.
"""
from collections import Counter
from itertools import permutations, product
from random import Random


PI = (1, 3, 4, 0, 2)
X, Y = (0, 1, 0, 0, 0), (1, 1, 0, 0, 0)
LENGTHS = ((1, 64, 67, 72, 78), (2, 76, 73, 68, 63))
ACTIVE = (1, 2, 3)
K, N = sum(LENGTHS[0]), len(PI)
WIDTH, OWNERS = 4, "ABABAABABA"
S = 16*N + 4*K + 2


def address(u, v):
    assert (u ^ v) & 1
    return (v, u) if u & 1 else (u, v)


def stage(j, i, lane, side):
    return 2*(4*(N*j + i) + lane) + side


def fixture():
    """Vertex parity encodes the side. Both pairs point from i to PI[i]."""
    assert sum(LENGTHS[1]) == K and all(a != b for a, b in zip(*LENGTHS))
    counters = [20*N, 20*N]

    def new(side):
        counters[side] += 1
        return 2*(counters[side]-1) + side

    fixed, rows, colors = [], [], {}
    for i, target in enumerate(PI):
        for a in range(4):
            for j in range(4):
                fixed.append((stage(j, i, a, 1), stage(j+1, i, a, 0)))
            if i+1 < N:
                fixed.append((stage(4, i, a, 1), stage(0, i+1, a, 0)))
            for j in (0, 4):
                fixed.append((stage(j, i, a, 0), stage(j, i, a ^ (2*X[i]), 1)))
            fixed.append((stage(2, i, a, 0), stage(2, i, a ^ (Y[i] if a < 2 else 0), 1)))
            if a >= 2:
                for j in (1, 3):
                    fixed.append((stage(j, i, a, 0), stage(j, i, a, 1)))
        row = []
        for p in range(2):
            n, j = LENGTHS[p][i], 1 + 2*p
            for a in range(2):
                path = [stage(j, i, a, p)]
                path.extend(new((p+t) % 2) for t in range(1, 2*n-1))
                path.append(stage(j, target, a, 1-p))
                row.append(path)
                colors.update((u, ".") for u in path[::2])
            if i == 0:
                continue  # The first bundle fails. The last succeeds but is omitted.
            cursor = 0
            for level, who in enumerate(OWNERS):
                # Two failed windows, one on each line, before successful marks.
                if level == 2:
                    cursor += WIDTH
                if level == 4:
                    colors[row[2*p][2*cursor]] = who
                    cursor += WIDTH+1
                group = (i-level) % 3
                if level % 3:
                    group = int(group == 0)
                shift = 1 + (p + level + (group if p == level % 2 else 0)) % WIDTH
                first = cursor + (i + level + p) % 3
                second = first + shift
                assert second < n
                colors[row[2*p][2*first]] = colors[row[2*p+1][2*second]] = who
                cursor = second+1
        rows.append(row)
    assert counters == [S-2, S-2] and len(colors) == 4*K
    left = [stage(0, 0, a, 0) for a in range(4)]
    right = [stage(4, N-1, a, 1) for a in range(4)]
    for path in ((left[0], new(1), left[2]), (right[1], new(0), right[3]),
                 (right[0], new(0), new(1), left[3])):
        fixed.extend(zip(path, path[1:]))
    assert counters == [S, S]
    closing = (right[2], left[1])
    mid = new(1)
    tail = [(left[1], mid), (mid, new(0))]
    return rows, colors, fixed, closing, tail


def scan(row, color):
    """Each cut coordinate counts vertices retained on the source side."""
    cuts = [[] for _ in OWNERS]
    for a, b in (row[:2], row[2:]):
        assert len(a) == len(b) and len(a) % 2 == 0
        n, start = len(a)//2, 0
        for cut, who in zip(cuts, OWNERS):
            def hit(line, j):
                return next((t for t in range(j, min(n, j+WIDTH))
                             if color(line[2*t], line[2*t+1]) == who), None)
            while start < n:
                first = hit(a, start)
                if first is None:
                    start += WIDTH
                    continue
                second = hit(b, first+1)
                if second is None:
                    start = first+WIDTH+1
                    continue
                cut.extend((2*first+1, 2*second+1))
                start = second+1
                break
            else:
                return None
    return cuts


def shifts(cut):
    a, b, c, d = cut
    return (b-a)//2, (d-c)//2


def marks(rows, cuts):
    assert [i for i, c in enumerate(cuts) if c][:len(ACTIVE)] == list(ACTIVE)
    result = {path[j-1]: (path[j], who) for i in ACTIVE
              for cut, who in zip(cuts[i], OWNERS) for path, j in zip(rows[i], cut)}
    ends = set(result) | {v for v, _ in result.values()}
    assert len(ends) == 8*len(OWNERS)*len(ACTIVE)
    return result


def reconnect(rows, cuts, joins):
    result, pi, removed = rows.copy(), list(PI), {}
    for start in ACTIVE:
        i, lo = start, [0]*4
        strand = [[] for _ in range(4)]
        for j, perm in enumerate(joins):
            dst = perm[ACTIVE.index(i)]
            hi, nxt = cuts[i][j], cuts[dst][j]
            assert shifts(hi) == shifts(nxt)
            for lane, path in enumerate(strand):
                path.extend(rows[i][lane][lo[lane]:hi[lane]])
                removed[path[-1]] = (rows[dst][lane][nxt[lane]], OWNERS[j])
            i, lo = dst, nxt
        for lane, path in enumerate(strand):
            path.extend(rows[i][lane][lo[lane]:])
        result[start], pi[start] = strand, PI[i]
    for lane in range(4):
        assert sum(len(row[lane]) for row in result) == 2*K
    assert sorted(pi) == list(range(N))
    return result, pi, removed


def traverse(edges, sides, open_path, bit, rows):
    adj = [[] for _ in range(2*sides)]
    for u, v in edges:
        address(u, v)
        adj[u].append(v)
        adj[v].append(u)
    assert len(edges) == 2*sides-open_path
    assert all(1 <= len(a) <= 2 and len(set(a)) == len(a) for a in adj)
    seen, sizes = set(), []
    for v in range(2*sides):
        if v in seen:
            continue
        component, todo = set(), [v]
        while todo:
            u = todo.pop()
            if u not in component:
                component.add(u)
                todo.extend(adj[u])
        seen.update(component)
        sizes.append((len(component), sum(len(adj[u]) == 1 for u in component)))
        if bit:
            for row in rows:
                for pair in (row[:2], row[2:]):
                    assert sum(path[0] in component for path in pair) == 1
    expected = [(2*sides-bit*S, 2*open_path)] + [(S, 0)]*bit
    assert sorted(sizes) == sorted(expected)


def run():
    rows, colors, fixed, close, tail = fixture()
    cuts = [scan(row, lambda u, v: colors[u]) for row in rows]
    assert cuts[0] is None and cuts[-1] is not None
    old = marks(rows, cuts)
    choices = []
    for j in range(len(OWNERS)):
        tags = {i: shifts(cuts[i][j]) for i in ACTIVE}
        choices.append([p for p in permutations(ACTIVE)
                        if all(tags[i] == tags[t] for i, t in zip(ACTIVE, p))])
    assert sorted(map(len, choices)) == [1]*4 + [2]*6

    rng = Random(419)
    labels = list(range(2*S))
    for side in (0, 1):
        pool = labels[side::2]
        rng.shuffle(pool)
        labels[side::2] = pool
    # Use a fixed mask on labelled addresses, with all other addresses shared.
    odd = [(u, v) for row in rows for path in row for u, v in zip(path[::2], path[1::2])]
    mask = {address(labels[u], labels[v]): colors[u] for u, v in odd}
    assert len(mask) == 4*K
    public = fixed + [close] + [(u, v) for row in rows for path in row
                               for u, v in zip(path, path[1:]) if u not in old]
    # Slot names are local edges or the source endpoints of removed edges.
    slots = public + list(old)
    assert len(slots) == len(set(slots)) == 2*S
    ranks, pass_colors = [], []
    for _ in range(2):
        rng.shuffle(slots)
        ranks.append({slot: t for t, slot in enumerate(slots)})
        pass_colors.append({slot: old[slot][1] if slot in old else rng.choice("AB")
                            for slot in slots})
    # Set the prescribed colors on all odd positions, including unsuccessful tests.
    for u, v in odd:
        if u not in old:
            pair = colors[u]*2 if colors[u] != "." else "AB"
            for j in range(2):
                pass_colors[j][u, v] = pair[j]

    pools = {(who, side): {z for u, (v, owner) in old.items() if owner == who
                           for z in (u, v) if z % 2 == side}
             for who in "AB" for side in (0, 1)}

    counts, distinct, changed = Counter(), set(), [False, False]
    for joins in product(*choices):
        new, pi, hidden = reconnect(rows, cuts, joins)
        assert hidden.keys() == old.keys()
        distinct.add(tuple(hidden[u][0] for u in old))
        for p in range(2):
            changed[p] |= tuple(len(row[2*p])//2 for row in new) != LENGTHS[p]
        body = fixed + [e for row in new for path in row for e in zip(path, path[1:])]
        assert set(body + [close]) == set(public) | {(u, v) for u, (v, _) in hidden.items()}
        bit = sum(x*Y[i] for x, i in zip(X, pi)) % 2
        counts[bit] += 1
        traverse(body + [close], S, False, bit, new)
        traverse(body, S, True, bit, new)
        traverse(body + tail, S+1, True, bit, new)

        fresh = labels.copy()
        for u, (v, who) in hidden.items():
            w, original_owner = old[u]
            assert who == original_owner and v % 2 == w % 2
            fresh[v] = labels[w]
        assert sorted(fresh) == list(range(2*S))
        for pool in pools.values():
            assert {fresh[v] for v in pool} == {labels[v] for v in pool}

        def mask_color(u, v):
            return mask.get(address(fresh[u], fresh[v]), ".")

        assert marks(new, [scan(row, mask_color) for row in new]) == hidden

        def stream_color(u, v):
            slot = u if u in hidden else (u, v)
            a, b = (c[slot] for c in pass_colors)
            return a if a == b else "."

        assert marks(new, [scan(row, stream_color) for row in new]) == hidden
        present = {address(labels[u], labels[v]) for u, v in body + [close]}
        slot_edges = {e: e for e in public} | {u: (u, v) for u, (v, _) in hidden.items()}
        for rank, color in zip(ranks, pass_colors):
            stream = []
            for who in "AB":
                # Each owner consults only the public slots and its own joins.
                own = {u: (u, v) for u, (v, w) in hidden.items() if w == who}
                visible = {e: e for e in public if color[e] == who} | own
                assert all(color[u] == who for u in own)
                for slot in sorted(visible, key=rank.get):
                    u, v = visible[slot]
                    stream.append(address(labels[u], labels[v]))
            assert len(stream) == len(present) == 2*S and set(stream) == present
            ordered = sorted(slots, key=lambda z: (color[z], rank[z]))
            assert stream == [address(labels[u], labels[v]) for u, v in map(slot_edges.get, ordered)]

    assert len(distinct) == sum(counts.values()) == 64 and all(changed)
    assert counts[0] and counts[1]
    print(f"Full joins: {sum(counts.values())}, bit 0: {counts[0]}, bit 1: {counts[1]}")
    print("Graph traversals: 192, mask placements: 64, insertion passes: 128")


def shuffle_law():
    # Enumerate both color and rank draws independently on three slots.
    draws = [tuple(sorted(range(3), key=lambda i: (color[i], rank[i])))
             for color in product("AB", repeat=3) for rank in permutations(range(3))]
    pairs = Counter(product(draws, repeat=2))
    assert len(pairs) == 36 and set(pairs.values()) == {64}
    print("Three-slot order pairs: 36, each with 64 preimages")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    run()
    shuffle_law()
