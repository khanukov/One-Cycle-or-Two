# Tight Space Bounds for Graph Connectivity in Random-Order Streams

**Dmitry Khanukov** · Zenodo preprint · Version 1.0.0 · 29 December 2026

**[Preprint DOI 10.5281/zenodo.25763170](https://doi.org/10.5281/zenodo.25763170)** · [View on Zenodo](https://zenodo.org/records/25763170) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

[Paper](paper/One-Cycle-or-Two.pdf) · [LaTeX](paper/main.tex) · [Source ZIP](paper/One-Cycle-or-Two-arXiv.zip) · [BibTeX](paper/cite-this-work.bib) · [Test coverage](checks/COVERAGE.md)

**Deciding connectivity on $N$ vertices requires $\Theta_{p,\varepsilon}(N\log N)$ bits** in a uniformly shuffled edge insertion stream for every fixed positive number $p$ of passes and fixed worst-case error $\varepsilon<1/2$. The result covers replay and independent reshuffling. The upper bound keeps component labels. The hard inputs can already have maximum degree two on a known bipartition for $N$ divisible by four.

A bipartite graph has $s$ vertices on each side. Every vertex has degree two. For even $s$, how much memory does it take to distinguish one cycle of length $2s$ from two disjoint cycles of length $s$?

The answer is $\Theta_{p,\varepsilon}(s\log s)$ bits in the same model. The same bound holds for a Hamilton path versus a path and a disjoint cycle.

## What changes with more passes?

Choose the shape by a fair coin and label the two sides uniformly. Theorem 3 gives the following classical bounds. The constants in the space column are sufficiently small and positive. Here $s$ counts vertices **per side** and logs are binary.

| Access to the graph | Range | Space at most | Advantage over guessing at most |
|---|---|---|---|
| Replay a single uniform shuffle of present edges | $p=o(\sqrt{s/\log s})$ | $c(s/p^2)\log(s/(p^2\log s))$ | $\exp(-\Omega(s/p))$ |
| Replay one input-independent mask permutation | $p=o(\log s)$ | $cs\log s/p^2$ | $\exp(-\Omega(s/p))$ |
| Fresh independent uniform edge shuffles | $q^2 8^q\log s=o(s)$ | $c(s/(q^2 2^q))\log(s/(q^2 8^q\log s))$ | $\exp(-\Omega(s/(q2^q)))$ |
| Input-independent mask word with at most $q$ reads per address | $q^3=o(\log s)$ | $cs\log s/(q^4 2^q)$ | $\exp(-\Omega(s/(q^2 2^q)))$ |

The last two bounds remain superlinear for $q=\lfloor c_0\log\log s\rfloor$ with any fixed $0<c_0<1$. The proof pays for exclusive ownership of an edge through all reads. Whether the exponential dependence on $q$ is necessary is open.

For $p\le s^{1/2-\delta}$ with fixed $0<\delta<1/2$, the first row gives $\Omega_\delta(s\log s/p^2)$ at constant error. The optimal dependence on growing $p$ is open here. The longer range in the first row uses replay of the same order and does not apply to fresh shuffles.

**One quantum pass** costs $\Theta_\varepsilon(s\log s)$ qubits, including retained classical memory, with a classical stream and order. Theorem 16 also covers one-way communication with prior entanglement at half the space coefficient. Corollary 17 treats prescribed cycle lengths, including distinct lists with equal component counts.

## What is stronger than random order?

Theorem 2 allows **every fixed partition of the $s^2$ potential edges into two parts of constant positive density**. Alice sees the first part of the membership mask, including absent edges. Bob sees the rest and must decide the answer from her one-way message and his input.

Choose the graph shape by a fair coin and label its sides uniformly. The same distribution works for every such partition. Below a sufficiently small constant times $s\log s$ bits, the advantage over guessing is at most $\exp(-\Omega(s))$. Thus even an algorithm that chooses a distribution of mask orders independently of the graph needs the stated space. The order cannot depend on observed bits. Quantum access to addresses in superposition and multipass quantum bounds are outside the paper.

## Proof and constants

| Section | Argument |
|---|---|
| 1 | Defines the promises and both models, and compares the result with prior communication and streaming bounds. |
| 2 | Four paths encode a permuted inner product. An even-parity constraint and the connections at the ends give exactly the promised component sizes. |
| 3 | Bob can reconstruct the late input given the hidden bits. Two draws from the same conditional permutation law bound his correlation. The count pays for selecting indices after seeing the permutation. |
| 4 | Random labelling works for every fixed mask cut. A separate variance estimate gives a finite bound. |
| 5 | Directly shuffling arrival slots improves the insertion bound. |
| 6 | The cographic interpretation gives optimal one-pass space for the tensor product of two circuits. |
| 7 | Lemma 12 bounds unconditional correlation by weighting transcript likelihoods. Lemma 13 extends the argument to public classes of bijections. |
| 8 | Window searches find cuts on two pairs of strands. Matching offsets preserve the conditional law of reconnections. A separate count pays for assigning mask labels. |
| 9 | A quantum measurement recovers the one-pass count. Merging pairs of cycles gives the profile extension and the long-cycle case of Noisy Gap Cycle. |

The first numeric column gives a sufficient asymptotic rate. For **each fixed** $c$ below it and $S\le c\,s\log_2 s$, the advantage on the fair mixture is exponentially small for sufficiently large $s$. The last two columns use worst-case error $1/3$ and equation (2), rounded up to integer bits.

| Model | Rate ceiling used in Theorem 1 | Example $s$ per side | Lower bound at that size |
|---|---:|---:|---:|
| Uniform insertions | $1/2030$ | 94,002 | 44 bits |
| Any input-independent mask order | $1/11600$ | 3,000,000 | 115 bits |

The asymptotic coefficients and finite examples use different choices of cut and chain length. Section 3 gives the general rate formula. The finite proof counts nearby permutations by rank and keeps the probability of successful selection in Cauchy–Schwarz.

**Two passes.** The simulation transmits $2m$ control bits. The rest come from public randomness and a parity constraint. For $r$ messages, at most $B$ classes per bijection and harmonic number $H_m$, it suffices that $\lambda=\log_2(m/(32BrH_m))\ge4$ and the total communication is at most $3\lambda m/4$. The resulting correlation is at most $2^{-m/10}$.

Section 8 gives two finite examples on the promised graphs. For two passes the advantage is below $2^{-800}$ with at most 32,768 bits at $s=1{,}358{,}954{,}498$ for replay, or 262,144 bits at $s=21{,}609{,}054{,}210$ for fresh shuffles. These include the probability of a failed search. All these thresholds are sufficient, with no optimality claim.

## Reproduction and status

Run **make verify** with the dependencies in [BUILD.md](BUILD.md). It checks [file hashes](SHA256SUMS), runs sixteen current, one auxiliary and five historical standard-library suites against their logs, and builds named and anonymous PDFs from the submission archive. Run **make quantum** with NumPy for two additional numerical suites. Run **make lean** with the pinned toolchain for the local identities. The [coverage notes](checks/COVERAGE.md) describe the examples and negative controls. The paper discloses AI assistance. [Lean checks](lean/GraphCore.lean) address local identities only. No full formalization or external peer review is claimed.

## Citation and history

Cite the preprint for the mathematical results. If you use the code, Lean proofs or logs from [release v1.0.0](https://github.com/khanukov/One-Cycle-or-Two/releases/tag/v1.0.0), also cite the software archive.

| Work | DOI for this version | BibTeX key | License |
|---|---|---|---|
| Preprint 1.0.0 | [10.5281/zenodo.25763170](https://doi.org/10.5281/zenodo.25763170) | `khanukov2026cycles` | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| Reproducibility materials v1.0.0 | [10.5281/zenodo.25761199](https://doi.org/10.5281/zenodo.25761199) | `khanukov2026cyclesArchive` | [MIT](LICENSE) |

[Both BibTeX entries](paper/cite-this-work.bib) · [Citation File Format](CITATION.cff) · [All preprint versions](https://doi.org/10.5281/zenodo.25763169) · [arXiv metadata](metadata/arXiv-metadata.txt) · [Zenodo metadata](metadata/Zenodo-preprint.json)

The graph result grew out of an appendix to a combined manuscript. Its [first standalone version](https://github.com/khanukov/Tensor-Matroid-Streaming/tree/2d7f8ded07fa7f84765233ccf44bd12529758813/graph), the [one-pass version](https://github.com/khanukov/One-Cycle-or-Two/tree/dc4868bb8d83a25630ae26b7a9bcf0fe6f107af2) and the [earlier graph draft](https://github.com/khanukov/One-Cycle-or-Two/tree/0d7df55a33ec4e592ce3ddf1a03dfa5bf237e28a) document that history. [Revision notes](HISTORY.md) explain the change of proof. The companion paper [One-Pass Space and Decision Diagrams for Tensor Products of Vector Configurations](https://github.com/khanukov/Tensor-Matroid-Streaming) treats bounded component ranks. Neither proof relies on the other.

[Release notes](RELEASE_NOTES.md) · [MIT license](LICENSE)
