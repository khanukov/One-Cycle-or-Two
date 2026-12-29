# What the graph checks cover

Run **make test** at the repository root with Python 3.10 or later and assertions enabled. The two standard-library scripts check finite constructions and compare their output with tracked logs.

| Program | Paper | Scope |
|---|---|---|
| [graph_checks.py](graph_checks.py) | Graph note, §§2 and 4 | 8,704 graph masks for duality and the star algorithm. In the earlier three-layer experiment, 5,184 rank queries and 8,640 late-query suffix simulations. The four-copy construction uses two matching layers and 96 vertices, with 1,152 path and cycle queries and 288 checks of the earlier synchronized breaks. |
| [route_checks.py](route_checks.py) | Graph note, §3 | 8,192 exhaustive and 480 seeded reconstructions with different cut depths. The smallest instance has 4,096 ambiguous lists and no common cut. Also checks the depth and error inequalities at error 1/3. |

The [graph test output](graph_checks.log) for the earlier construction also counts 3,528 conditional tables for a prefix state holding a single parity bit and two specific cuts. Some tables leave the missing permutation ambiguous. The test checks independence of the unrevealed signs in these examples. The four-copy test checks the number and sizes of components, the degrees and the five changed addresses. These small layer counts exercise the identities outside the asymptotic range. The [route test](route_checks.log) specifically checks the new description by source and terminal when the four breaks need not coincide.

## Limits

The earlier synchronized-cut tests remain useful as regression tests. The proof in §3 allows each route to split at its own depth. The route suite checks this case and includes a negative control where the four routes have no common early step. The finite tests do not prove the entropy bound, quantify over every algorithm or order distribution, or establish the asymptotic theorem. There is no proof-assistant verification.
