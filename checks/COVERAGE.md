# Coverage of the finite checks

Run **make test** at the repository root with Python 3.10+ and assertions enabled. Each program checks its own invariants before the runner compares its output with the tracked log. Everything uses the standard library.

## Current proof

| Suite | Paper | Inputs and assertions |
|---|---|---|
| [switch](switch_checks.py) · [log](switch_checks.log) | §2 | 1,608 graphs. Exhaustive permutations and legal bit vectors at $(t,k)=(1,2),(2,3)$ with seeded shares, plus seeded examples including $t=15,128$. Checks both promises, the four open paths, end permutations, switch alternatives, degrees, padding and lengths. |
| [decoder](decoder_checks.py) · [log](decoder_checks.log) | §3, Lemma 4 | 1,152 reconstructions over three designed cuts, both residual parities and all six hidden bijections. Flipping a hidden bit with a deliberately wrong omission leaks one early address. |
| [replica](replica_checks.py) · [log](replica_checks.log) | §3, Lemma 5 | Checks kernel counts in both parity slices for every relative permutation at odd sizes up to 7, biased posterior second moments, and an even-size counterexample to the parity identity. A separate toy selection rule depends on the images of 40,320 permutations and exercises the volume count with failures. |
| [variance](variance_checks.py) · [log](variance_checks.log) | §4 | Exact traces for disjoint-set operators, covariance for ordered blocks, 66,064 small masks for the rectangle estimate, and sequential tests on six families of balanced cuts. |
| [slots](slots_checks.py) · [log](slots_checks.log) | §5 | All 720 orders of six slots, plus 384 ordered reconstructions at $t=3,15$. Keying reverse arrivals by the image instead of the original index spoils the candidate list and suffix in the negative control. |
| [bounds](bounds_checks.py) · [log](bounds_checks.log) | §§3–5 | Exact rational comparisons for the tail bounds, density, variance and equation (2). Checks rounding, the first 100 insertion block counts, and the two displayed starting examples. |
| [cographic](cographic_checks.py) · [log](cographic_checks.log) | §6 | All 74,240 masks on the four complete bipartite graphs with side sizes 3 and 4. Compares modular column rank over each of three prime fields with components, the star scan and the spanning-tree count. |

## Historical experiments

The runner separately reports the following five suites in the legacy directory. They concern earlier graph encodings and are retained for reproducibility. They are excluded from the current proof coverage above.

- [graph](legacy/graph_checks.py) and [route](legacy/route_checks.py) preserve the original experiments on matchings, breaks at different depths and the old constants.
- [construction](legacy/construction_checks.py) checks 22,704 graph queries from the previous stand-alone draft.
- [suffix](legacy/suffix_checks.py) checks 1,692 fixed-order simulations and 720 designed stress cases.
- [posterior](legacy/posterior_checks.py) checks an earlier predictor on 32,352 finite cases. At depth two only two choices per internal bijection are used.

## Limits

The tests cover particular finite instances. They do not quantify over all algorithms or partitions, establish asymptotic rates, or certify the proofs. The paper gives the conditioning, concentration and counting arguments. No proof assistant is used.
