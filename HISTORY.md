# What changed on 29 December 2026

## Tighter constants and local proof checks

Relative to [a8ae0dc](https://github.com/khanukov/One-Cycle-or-Two/tree/a8ae0dc136b92fd84f65e52e2c1b321ad5d077df), the asymptotic results concern the same models, promises and pass ranges. The following are improvements to sufficient constants and verification coverage.

| Quantity | Earlier | Revised |
|---|---:|---:|
| One-pass rate, shuffled insertions | $27/94000$ | $1/2030$ |
| One-pass rate, mask order | $1/18528$ | $1/11600$ |
| Insertion example at $s=94{,}002$, whole bits | 25 | 44 |
| Mask example at $s=3{,}000{,}000$, whole bits | 91 | 115 |
| Search horizon $h$ | $48rW$ | $16rW$ |
| Selected sources $m$ | $\lfloor k/32\rfloor$ | $\lfloor k/8\rfloor$ |
| Transmitted control bits | $2k$ | $2m$ |
| Mask intervals for multiplicity $q$ | $4q^2$ | $2q^2+1$ |

Section 3 retains the success probability and uses a weighted rank count at finite sizes. The asymptotic estimates allow the density and number of switches to vary independently of the finite examples. Sections 7–8 trade a weaker exponential factor ($2^{-m/10}$ in place of $2^{-m/3}$) for a larger communication budget. With the old setup and $L_{\rm tot}\le\lambda m/32$, even a zero-bit insertion state required $\lambda>2048$ in that argument. The new sufficient conditions allow $\lambda=4$ with room for data. This comparison concerns sufficient parameter choices.

Section 9 gives the common operator bound for a separable prior with a nontrivial receiver register. The repository also includes [local Lean proofs](lean/GraphCore.lean) and [additional finite checks](checks/COVERAGE.md).

## Connectivity and growing numbers of fresh shuffles

The [earlier multipass draft](https://github.com/khanukov/One-Cycle-or-Two/tree/61ffa85b24a8062dcdeac55c06cc0502261d8144) already gave the fixed-pass result on the graph promises. The new title and corollary make explicit its consequence for connectivity at every vertex count. The corollary uses at most three extra leaf edges. It is a consequence of the promised lower bound.

Theorem 3(c,d) now quantifies the dependence on a growing number of fresh shuffles and on the maximum multiplicity of a mask address. Instead of synchronizing all four strands, the proof searches two pairs in windows and matches their offsets. Lemma 13 handles the resulting public classes of bijections. Section 8 counts valid completions, bounds the cost of assigning labels and treats the four regimes separately. The added figures illustrate an index and a single exchange of tails. That revision retained the preceding one-pass rates.

## Earlier one-pass change

The [previous stand-alone draft](https://github.com/khanukov/One-Cycle-or-Two/tree/0d7df55a33ec4e592ce3ddf1a03dfa5bf237e28a) proved the fixed-error space bound by breaking four routes at different depths and predicting one queried permutation image. The current proof encodes a permuted inner product, controls the full conditional distribution of a hidden bijection and treats uniformly shuffled insertions directly.

## Repeated reads and quantum memory

Relative to [the one-pass revision](https://github.com/khanukov/One-Cycle-or-Two/tree/dc4868bb8d83a25630ae26b7a9bcf0fe6f107af2), Theorem 3 distinguishes replay, fresh shuffles and bounded mask reads. Section 7 uses likelihood weights and separate products over odd and even rounds. Section 8 gives a conditional count for reconnections, including the labels of endpoints for mask queries. Section 9 extends the original one-pass proof to quantum memory and to prescribed lists of cycle lengths.

The protocol starts with Alice and ends with Bob computing the answer. Reversing this convention already permits a short exact protocol at one round. The word-coloring argument pads missing addresses before it partitions the reads. The test suite includes counterexamples to freezing the original bundle lengths, using the wrong order of inverse maps, and conditioning on one extra coordinate in a transition.

## Comparison of the one-pass statements

- The graph promises and the tight fixed-error order of growth are unchanged. The path statement specifies a hard pair of component sizes for both parities of the side size.
- The new theorems bound the advantage on a single distribution of uniformly labelled graphs. Below explicit rates this advantage is exponentially small. The one-way theorem covers every fixed cut with both densities bounded below.
- At error $1/3$ the earlier finite mask inequality used $h=220$ and $\beta_0=1/1296$. Its positivity condition $k>e^2h^8/\beta_0^2$ with $k=\lfloor s/1768\rfloor$ put the starting size at about $1.20\cdot10^{29}$ vertices per side. The new mask and insertion bounds apply from 3,000,000 and 94,002 respectively. These comparisons concern sufficient conditions in the proofs.

## Two conditioning details

In [the former Lemma 4](https://github.com/khanukov/One-Cycle-or-Two/blob/0d7df55a33ec4e592ce3ddf1a03dfa5bf237e28a/paper/main.tex), the description reconstructs the observation $Z$ before the original predictors are applied. Each predictor uses its law conditional on $Z$ alone. The success set $F$ guarantees that those predictions recover the missing images. It supplies no extra conditioning to the predictors.

In the current Lemma 6 the decoder draws a second bijection using only the observation $Z$. The proof subsequently fixes more variables solely to count descriptions. It never updates the decoder with these variables. Odd residual size keeps the rank identity valid on either parity slice.

## Attribution and reproducibility

Section 1.1 compares the result with Radhakrishnan, Reddy and Venkat (ITCS 2026) and Zhang (2026), and identifies the steps adapted from Zhang and from Assadi and Sundaresan. Section 2 gives the complete construction. The paper makes no priority claim for the underlying inner-product or permutation gadgets.

The [coverage map](checks/COVERAGE.md) distinguishes the current finite checks from historical experiments. The release candidate has the same sole author as the earlier manuscript. The PDF discloses AI assistance.
