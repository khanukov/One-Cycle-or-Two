# Coverage of the finite checks

Run **make test** at the repository root with Python 3.10+ and assertions enabled. Each program checks its own invariants before the runner compares its output with the tracked log. The default runner uses the standard library. The separate numerical suites below use NumPy.

## Current proof

| Suite | Paper | Inputs and assertions |
|---|---|---|
| [switch](switch_checks.py) · [log](switch_checks.log) | §2 | 1,608 graphs. Exhaustive permutations and legal bit vectors at $(t,k)=(1,2),(2,3)$ with seeded shares, plus seeded examples including $t=15,128$. Checks both promises, the four open paths, end permutations, switch alternatives, degrees, padding and lengths. |
| [decoder](decoder_checks.py) · [log](decoder_checks.log) | §3, Lemma 5 | 1,152 reconstructions over three designed cuts, both residual parities and all six hidden bijections. Flipping a hidden bit with a deliberately wrong omission leaks one early address. |
| [replica](replica_checks.py) · [log](replica_checks.log) | §3, Lemma 6 | Checks kernel counts in both parity slices for every relative permutation at odd sizes up to 7, biased posterior second moments, and an even-size counterexample to the parity identity. A separate toy selection rule depends on the images of 40,320 permutations and exercises the volume count with failures. |
| [variance](variance_checks.py) · [log](variance_checks.log) | §4 | Exact traces for disjoint-set operators, covariance for ordered blocks, 66,064 small masks for the rectangle estimate, and sequential tests on six families of balanced cuts. |
| [slots](slots_checks.py) · [log](slots_checks.log) | §5 | All 720 orders of six slots, plus 384 ordered reconstructions at $t=3,15$. Keying reverse arrivals by the image instead of the original index spoils the candidate list and suffix in the negative control. |
| [bounds](bounds_checks.py) · [log](bounds_checks.log) | §§3–5 | Exact rational comparisons for the four rate choices, rank-weighted volume, tail bounds, density, variance and equation (2). Checks rounding, the first 100 insertion block counts, and the two displayed starting examples. |
| [cographic](cographic_checks.py) · [log](cographic_checks.log) | §6 | All 74,240 masks on the four complete bipartite graphs with side sizes 3 and 4. Compares modular column rank over each of three prime fields with components, the star scan and the spanning-tree count. |
| [weighted](weighted_checks.py) · [log](weighted_checks.log) | §7 | 17,472 inputs across three protocols for each of two exponents. Checks conditional laws, both products, the transcript budget and interpolation with rational bounds. Overconditioning and adjacent-factor measurability have negative controls. Also tests a 32-position case and four finite parameter sets. |
| [likelihood](likelihood_checks.py) · [log](likelihood_checks.log) | §§7–8 | Auxiliary protocols with extra probability bins on 2,048 inputs. Checks conditional independence, collisions and the final sign. Enumerates six-slot orders for two reconnections. The proof itself requires no bins. |
| [window](window_checks.py) · [log](window_checks.log) | §§3, 7–8 | Kernel parity counts at sizes 3, 4 and 5, including 216 ordered exceptions at the even size. Exhausts colorings of 18 seeded padded words, checks 3,024 restricted cycle moments, compares 398,574 greedy searches and tests 8,192 compatible six-cut reconstructions. Four negative controls mismatch offsets. |
| [integration](integration_checks.py) · [log](integration_checks.log) | §8 | All 64 compatible ten-cut sequences of one five-bundle example. Traverses the closed and both opened graph shapes, checks composition totals, one admissible mask placement and two insertion passes per sequence. A separate exhaustive three-slot experiment finds 64 preimages of each of the 36 ordered pairs of shuffles. |
| [profile](profile_checks.py) · [log](profile_checks.log) | §§8–9 | Unequal lengths, subdivisions, odd increments, common components and path tails in 3,744 graphs. Also 7,365 padded mask words using the earlier unweighted split and every three-index, three-round permutation sequence, with negative controls for incorrect inverses and order. |
| [records](records_checks.py) · [log](records_checks.log) | §§1, 8 | 311,296 successful two-source, two-cut outcomes. All 122,880 records admit precisely the allowed joins with equal weight. Revealing the original length excludes valid joins in 67,584 records. Also checks leaf interleavings. |
| [classes](classes_checks.py) · [log](classes_checks.log) | §7 | Four three-message protocols with unequal sets of allowed permutations. Counts conditional laws, independence and the likelihood budget over 49,152 protocol/input pairs. |
| [closures](closures_checks.py) · [log](closures_checks.log) | §§2, 9 | Traverses 52,480 closed graphs with independent increments from 0 to 3, checking the exact cycle sizes and, for even increments, the bipartition. |
| [budget](budget_checks.py) · [log](budget_checks.log) | §§7–8 | Enumerates public filler assignments and alternating schedules. Checks the window tail and two explicit two-pass budgets with rational inequalities, including failed searches and the control setup. |

## Auxiliary reconstruction experiment

The [gate suite](gate_checks.py) and [log](gate_checks.log) retain the earlier proof with four simultaneous cuts at each gate. It enumerates 4, 16 and 64 reconnections and checks the effect of freezing lengths and labels. The new proof uses staggered cuts, tested by the window and integration suites above. The runner counts the gate suite separately.

## Optional numerical checks

Run **make quantum** with NumPy installed. The [quantum suite](quantum_checks.py) and [log](quantum_checks.log) cover 60 ensembles for Section 9, both parity slices, 1,920 signed tests, support restriction and nine bipartite states. A Bell state rules out dropping the dimension factor in the majorant. The [prior suite](prior_checks.py) and [log](prior_checks.log) add 80 ensembles across four models, including separable shared states, with marginal, support, list and measurement checks. The reported parity-slice deviations are expected negative controls at even sizes. These are floating-point tests with tolerances, separate from the standard-library CI run.

## Historical experiments

The runner separately reports the following five suites in the legacy directory. They concern earlier graph encodings and are retained for reproducibility. They are excluded from the current proof coverage above.

- [graph](legacy/graph_checks.py) and [route](legacy/route_checks.py) preserve the original experiments on matchings, breaks at different depths and the old constants.
- [construction](legacy/construction_checks.py) checks 22,704 graph queries from the previous stand-alone draft.
- [suffix](legacy/suffix_checks.py) checks 1,692 fixed-order simulations and 720 designed stress cases.
- [posterior](legacy/posterior_checks.py) checks an earlier predictor on 32,352 finite cases. At depth two only two choices per internal bijection are used.

## Limits

The tests cover particular finite instances. They do not quantify over all algorithms or partitions, establish asymptotic rates, or certify the proofs. The paper gives the conditioning, concentration and counting arguments. Lean covers only the identities listed below.

## Local Lean checks

[GraphCore.lean](../lean/GraphCore.lean) uses only Lean 4 and its standard library. Run **make lean** with the [pinned version](../lean/lean-toolchain). The file reports the axioms used by eight declarations.

- Lemma 4. The action of a list of stages on lane numbers reduces to two parity sums. With even total control parity the two swaps agree.
- Lemma 6. Complementing the bits preserves the kernel predicate and flips parity on an odd list.
- Lemma 15. Equal incoming offsets preserve the outgoing offset, terminal equality and membership in translated search windows.

These identities leave the graph decomposition, probability laws, reconnection count and communication arguments to the paper.
