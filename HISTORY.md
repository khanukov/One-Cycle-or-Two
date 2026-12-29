# What changed on 29 December 2026

The [previous stand-alone draft](https://github.com/khanukov/One-Cycle-or-Two/tree/0d7df55a33ec4e592ce3ddf1a03dfa5bf237e28a) proved the fixed-error space bound by breaking four routes at different depths and predicting one queried permutation image. The current proof encodes a permuted inner product, controls the full conditional distribution of a hidden bijection and treats uniformly shuffled insertions directly.

## Comparison of statements

- The graph promises and the tight fixed-error order of growth are unchanged. The path statement specifies a hard pair of component sizes for both parities of the side size.
- The new theorems bound the advantage on a single distribution of uniformly labelled graphs. Below explicit rates this advantage is exponentially small. The one-way theorem covers every fixed cut with both densities bounded below.
- At error $1/3$ the earlier finite mask inequality used $h=220$ and $\beta_0=1/1296$. Its positivity condition $k>e^2h^8/\beta_0^2$ with $k=\lfloor s/1768\rfloor$ put the starting size at about $1.20\cdot10^{29}$ vertices per side. The new mask and insertion bounds apply from 3,000,000 and 94,002 respectively. These comparisons concern sufficient conditions in the proofs.

## Two conditioning details

In [the former Lemma 4](https://github.com/khanukov/One-Cycle-or-Two/blob/0d7df55a33ec4e592ce3ddf1a03dfa5bf237e28a/paper/main.tex), the description reconstructs the observation $Z$ before the original predictors are applied. Each predictor uses its law conditional on $Z$ alone. The success set $F$ guarantees that those predictions recover the missing images. It supplies no extra conditioning to the predictors.

In the current Lemma 5 the decoder draws a second bijection using only the observation $Z$. The proof subsequently fixes more variables solely to count descriptions. It never updates the decoder with these variables. Odd residual size keeps the rank identity valid on either parity slice.

## Attribution and reproducibility

Section 1.1 compares the result with Radhakrishnan, Reddy and Venkat (ITCS 2026) and Zhang (2026), and identifies the steps adapted from Zhang and from Assadi and Sundaresan. Section 2 gives the complete construction. The paper makes no priority claim for the underlying inner-product or permutation gadgets.

The [coverage map](checks/COVERAGE.md) distinguishes the current finite checks from historical experiments. The release candidate has the same sole author as the earlier manuscript. The PDF discloses AI assistance.
