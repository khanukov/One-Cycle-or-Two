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

### Files

- **One-Cycle-or-Two.pdf** is the 24-page manuscript.
- **One-Cycle-or-Two-arXiv.zip** contains the self-contained LaTeX source in main.tex.
- **cite-this-work.bib** gives the manuscript citation.
- **SHA256SUMS** covers the three files above.

Run **make verify** in the repository to check the package, run twelve current, one auxiliary and five historical finite suites, and rebuild both PDF variants. Run **make quantum** with NumPy for the additional numerical tests. The [coverage map](https://github.com/khanukov/One-Cycle-or-Two/blob/main/checks/COVERAGE.md) and [revision history](https://github.com/khanukov/One-Cycle-or-Two/blob/main/HISTORY.md) explain the tests and change of proof.

The paper discloses AI assistance and makes no claim of formal verification or external peer review. The [companion tensor manuscript](https://github.com/khanukov/Tensor-Matroid-Streaming) has its own citation.
