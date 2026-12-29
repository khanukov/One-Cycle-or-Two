# One Cycle or Two in a Random-Order Edge Stream

**Dmitry Khanukov** · Manuscript of 29 December 2026

[Paper](paper/One-Cycle-or-Two.pdf) · [LaTeX](paper/main.tex) · [Source ZIP](paper/One-Cycle-or-Two-arXiv.zip) · [BibTeX](paper/cite-this-work.bib) · [Test coverage](checks/COVERAGE.md)

A bipartite graph has $s$ vertices on each side. Every vertex has degree two. For even $s$, how much memory does it take to distinguish one cycle of length $2s$ from two disjoint cycles of length $s$?

**One pass requires $\Theta_\varepsilon(s\log s)$ bits** for any fixed worst-case error $\varepsilon<1/2$, even when every present edge arrives once in uniformly random order. The result also holds for a Hamilton path versus a path and a disjoint cycle.

## What is stronger than random order?

Theorem 2 allows **every fixed partition of the $s^2$ potential edges into two parts of constant positive density**. Alice sees the first part of the membership mask, including absent edges. Bob sees the rest and must decide the answer from her one-way message and his input.

Choose the graph shape by a fair coin and label its sides uniformly. The same distribution works for every such partition. Below a sufficiently small constant times $s\log s$ bits, the advantage over guessing is at most $\exp(-\Omega(s))$. Thus even an algorithm that chooses a distribution of mask orders independently of the graph needs the stated space. Adaptive queries and multiple passes are outside the claim.

## Proof and constants

| Section | Argument |
|---|---|
| 1 | Defines the promises and both models, and compares the result with prior communication and streaming bounds. |
| 2 | Four paths encode a permuted inner product. An even-parity constraint and the connections at the ends give exactly the promised component sizes. |
| 3 | Bob can reconstruct the late input given the hidden bits. Two draws from the same conditional permutation law bound his correlation. The count pays for selecting indices after seeing the permutation. |
| 4 | Random labelling works for every fixed mask cut. A separate variance estimate gives a finite bound. |
| 5 | Directly shuffling arrival slots improves the insertion bound. |
| 6 | The cographic interpretation gives optimal one-pass space for the tensor product of two circuits. |

The first numeric column gives a sufficient asymptotic rate. For **each fixed** $c$ below it and $S\le c\,s\log_2 s$, the advantage on the fair mixture is exponentially small for sufficiently large $s$. The last two columns use worst-case error $1/3$ and equation (2), rounded up to integer bits.

| Model | Rate ceiling used in Theorem 1 | Example $s$ per side | Lower bound at that size |
|---|---:|---:|---:|
| Uniform insertions | $27/94000$ | 94,002 | 25 bits |
| Any input-independent mask order | $1/18528$ | 3,000,000 | 91 bits |

These small finite bounds illustrate the losses in the proof. Neither the coefficients nor the sufficient starting sizes are claimed optimal.

## Reproduction and status

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). It checks [file hashes](SHA256SUMS), runs seven current suites and five historical suites against their logs, and builds named and anonymous PDFs from the submission archive. The [coverage notes](checks/COVERAGE.md) separate the two sets. The paper discloses AI assistance. There is no proof-assistant verification or external peer review.

## Citation and history

Use the [manuscript citation](paper/cite-this-work.bib) for the result and [CITATION.cff](CITATION.cff) for the package. [arXiv metadata](metadata/arXiv-metadata.txt) and [preprint metadata](metadata/Zenodo-preprint.txt) are available for submission.

The graph result grew out of an appendix to a combined manuscript. Its [first standalone version](https://github.com/khanukov/Tensor-Matroid-Streaming/tree/2d7f8ded07fa7f84765233ccf44bd12529758813/graph) and the [previous graph draft](https://github.com/khanukov/One-Cycle-or-Two/tree/0d7df55a33ec4e592ce3ddf1a03dfa5bf237e28a) document that history. [Revision notes](HISTORY.md) explain the change of proof. The companion paper [One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations](https://github.com/khanukov/Tensor-Matroid-Streaming) treats bounded component ranks. Neither proof relies on the other.

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
