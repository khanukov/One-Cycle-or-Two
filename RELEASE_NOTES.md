## One Cycle or Two v1.0.0

**One Cycle or Two in a Random-Order Edge Stream** by Dmitry Khanukov.

For even s, distinguishing a single cycle of length 2s from two disjoint cycles of length s in a bipartite graph takes Θ(s log s) bits in one pass over uniformly random edge insertions, for fixed error below one half. The paper also treats a Hamilton path versus a path and a disjoint cycle, and gives an application to two circuit factors.

### Files

- **One-Cycle-or-Two.pdf** is the seven-page manuscript.
- **One-Cycle-or-Two-arXiv.zip** contains the complete LaTeX source in main.tex.
- **cite-this-work.bib** gives the manuscript citation.
- **SHA256SUMS** covers the three files above.

The repository includes two finite test suites, reference outputs and a review wrapper. Run **make verify** from the repository root. These tests cover examples of the graph constructions and route reconstruction. The manuscript contains the general argument and a statement of AI assistance.

The [earlier standalone copy](https://github.com/khanukov/Tensor-Matroid-Streaming/tree/2d7f8ded07fa7f84765233ccf44bd12529758813/graph) has the same PDF and LaTeX archive. The [tensor paper](https://github.com/khanukov/Tensor-Matroid-Streaming) has its own repository and citation.
