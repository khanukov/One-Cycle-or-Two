# One Cycle or Two in a Random-Order Edge Stream

**Dmitry Khanukov** · Manuscript, 28 December 2026

[Paper · 7 pages](paper/One-Cycle-or-Two.pdf) · [LaTeX](paper/main.tex) · [Source ZIP](paper/One-Cycle-or-Two-arXiv.zip) · [BibTeX](paper/cite-this-work.bib)

A simple bipartite graph has $s$ vertices on each side, with $s$ even. Its edges arrive once each in uniformly random order. **How much memory does it take to tell one cycle of length $2s$ from two disjoint cycles of length $s$?**

Theorem 1 gives a tight one-pass bound of $\Theta_\varepsilon(s\log s)$ bits for every fixed worst-case error $\varepsilon<1/2$. The same bound holds for a Hamilton path versus a path and a disjoint cycle. Both problems have maximum degree two.

## Reading guide

| Section | What it establishes |
|---|---|
| 1 | A lower bound in a membership-mask model implies the random-order insertion bound. The mask order may have any distribution independent of the input. The paper explains how this differs from streaming whole adjacency lists or receiving two complete matchings. |
| 2 | Four collections of paths encode a common permutation. Changing five edge indicators queries one bit and preserves the required component sizes. |
| 3 | Each route can have a different early edge. A counting argument charges the information revealed by the cut depths when reconstructing the missing permutation images. |
| 4 | The mask bound gives the optimal one-pass space for independence, spanning and basis tests on tensor products of two circuits of growing lengths. |

The bound is asymptotic. For error $1/3$ the construction uses 440 edges per route. The explicit finite lower bound in §3 becomes positive only for very large graphs. Adaptive inspection of the mask is outside the model.

## Reproduce the paper

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). It verifies [checksums](SHA256SUMS), compares both finite test suites with the reference logs, and builds named and anonymous copies from the submission archive. The [coverage notes](checks/COVERAGE.md) identify earlier constructions and the limits of these tests. The paper discloses AI assistance. No formal verification or independent external review is claimed.

## Citation and history

Use the [paper citation](paper/cite-this-work.bib) for the result and [CITATION.cff](CITATION.cff) for this package. The [arXiv metadata](metadata/arXiv-metadata.txt) and [preprint metadata](metadata/Zenodo-preprint.txt) are provided for submission.

This note grew out of the graph appendix of an earlier tensor manuscript. Its [first standalone version in the original repository](https://github.com/khanukov/Tensor-Matroid-Streaming/tree/2d7f8ded07fa7f84765233ccf44bd12529758813/graph) preserves the original PDF and source. This repository now maintains the graph paper and its tests. The companion paper [One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations](https://github.com/khanukov/Tensor-Matroid-Streaming) studies bounded component ranks. The two proofs are independent.

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
