## One Cycle or Two v1.0.0

**Tight Space Bounds for Graph Connectivity in Random-Order Streams** by Dmitry Khanukov, 29 December 2026.

Graph connectivity on N vertices costs Θ(N log N) bits for every fixed positive number of passes in random-order insertion streams, for replay or independent reshuffling and any fixed worst-case error below one half.

Any fixed positive number of passes over uniformly shuffled edges requires Θ(s log s) bits at fixed error below one half to distinguish one cycle of length 2s from two equal cycles in a bipartite graph with s vertices per side. The result also covers a Hamilton path versus a path and a cycle.

The paper proves exponentially small advantage below explicit space rates on a fair mixture of uniformly labelled graphs. A one-way lower bound applies across every fixed partition of the possible edges into two parts of constant positive density. Separate finite bounds are given for random insertions and membership masks.

### Extended results

- For p passes replaying one shuffle with p = o(√(s/log s)), the space lower bound is Ω((s/p²) log(s/(p² log s))). The advantage below a sufficiently small multiple is exponentially small in s/p.
- Repeating any one input-independent mask permutation gives Ω(s log s/p²) bits for p = o(log s). The remaining bounds use the number q of fresh shuffles or the maximum multiplicity q of any mask address.
- Independent shuffles give Ω((s/(q² 2^q)) log(s/(q² 8^q log s))) for q² 8^q log s = o(s). Arbitrary input-independent mask words give Ω(s log s/(q⁴ 2^q)) for q³ = o(log s). Both bounds are superlinear for q = floor(c log₂ log₂ s) and fixed 0 < c < 1.
- One quantum pass requires Θ(s log s) qubits. The paper also compares prescribed cycle lengths and gives a bound for Noisy Gap Cycle with cycles of linear size.

The tradeoff for a growing pass count is open. There is no claim about adaptive queries or multiple quantum passes.

### Quantitative bounds and verification

- For one pass the sufficient rates for exponentially small advantage are any fixed positive coefficient below 1/2030 for shuffled insertions or 1/11600 for masks, multiplying s log₂ s. At worst-case error 1/3 the finite count gives at least 44 and 115 whole bits at s = 94,002 and 3,000,000 respectively.
- The multipass simulation sends 2m control bits using public completion. Shorter searches and a larger communication budget give two explicit finite two-pass examples in Section 8.
- Lean 4 checks local identities from Lemmas 4, 6 and 15. The new tests include exhaustive reconnections, restricted permutation protocols, unequal cycle lengths, shared quantum states and exact inequalities for the constants.

### Citation

Cite [the Zenodo preprint, version 1.0.0](https://doi.org/10.5281/zenodo.25763170) for the results (CC BY 4.0). Zenodo preserves [One Cycle or Two — Reproducibility Materials, v1.0.0](https://doi.org/10.5281/zenodo.25761199) as software under the MIT license. The [current BibTeX file](https://github.com/khanukov/One-Cycle-or-Two/blob/main/paper/cite-this-work.bib) provides separate citations for the paper and the archive.

### Files

- **One-Cycle-or-Two.pdf** is the full 26-page manuscript.
- **One-Cycle-or-Two-arXiv.zip** contains the self-contained LaTeX source in main.tex.
- **cite-this-work.bib** in the release gives the original manuscript citation.
- **SHA256SUMS** covers the three files above.

Run **make verify** in the repository to check the package, run sixteen current, one auxiliary and five historical finite suites, and rebuild both PDF variants. Run **make quantum** with NumPy for the additional numerical tests. The [coverage map](https://github.com/khanukov/One-Cycle-or-Two/blob/main/checks/COVERAGE.md) and [revision history](https://github.com/khanukov/One-Cycle-or-Two/blob/main/HISTORY.md) explain the tests and change of proof.

The paper discloses AI assistance. Run **make lean** for the eight local declarations and their axiom reports. The main probability and communication arguments are proved on paper. No full formalization or external peer review is claimed. The [companion tensor manuscript](https://github.com/khanukov/Tensor-Matroid-Streaming) has its own citation.
