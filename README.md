# Two exact boundaries for nine quantitative tests

[中文导读](README.zh-CN.md) · [Paper and proofs](PAPER.md) · [Reproduction guide](REPRODUCE.md) · [Sources and licenses](NOTICE.md) · [Public history](history/README.md)

Two disjoint batches each contain exactly one defective item. A test selects any subset of the combined population and reports the **total** number of defectives selected. Each subsequent test may depend on every earlier count. How large can the first batch be if the second batch is fixed and nine tests must always suffice?

| Fixed batch | Largest first batch | Nine tests, exactly | Ten tests, exactly |
|---:|---:|---|---|
| 80 | **n(9,80) = 112** | [112 × 80](certificates/80/tree.txt) · 8,960 pairs | 113 × 80 · 9,040 pairs |
| 92 | **n(9,92) = 98** | [98 × 92](certificates/92/tree.txt) · 9,016 pairs | 99 × 92 · 9,108 pairs |

The two adjacent exclusions are computer-assisted. One exact catalogue and [one set of integer coefficients](certificates/coeff.txt) serve both cases. The root sizes, labelled trees and compact routing hints vary. This settles two entries of the nine-test frontier.

## Research preprint · Adaptive edge search in star forests

[English paper](research/star-forest-search/paper-en.pdf) · [中文论文](research/star-forest-search/paper-zh.pdf) · [English LaTeX](research/star-forest-search/paper-en.tex) · [中文源码](research/star-forest-search/paper-zh.tex) · [Code and verification](research/star-forest-search/README.md) · [Sources](research/star-forest-search/SOURCES.md) · [Checksums](research/star-forest-search/SHA256SUMS) · [Download ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/star-forest-search/star-forest-search.zip)

**Given the star lengths and a test budget, can one always identify the hidden edge?** We give an exact criterion for each individual forest. For $n\ge1$ nonempty stars it suffices to mark at most $n-1$ incomparable answer histories and assign canonical capacities on the frontier. This works even beyond the uniform support threshold in the earlier B1 preprint below. We also give a new three-state proof of that threshold, study joint capacities of several search trees and derive quicker tests on parts of the domain one star beyond the threshold.

A supplied certificate can be checked directly. General search and rejection may require exponential tables. Both editions contain full proofs. With Python 3.10 or later and GNU g++ supporting C++14, run `python -I -B -S research/star-forest-search/verification/verify.py` from the repository root to replay the finite proof computations and solver tests. The preprint has not been peer reviewed.

ZIP SHA-256 `efa1168bf38fd3eb2be771c53bc23798bfac8da7a1ad85f6d709113d6a48692c`

## Research preprint · The exact support threshold for adaptive edge search in star forests

[English paper](research/star-forest-support/paper-en.pdf) · [中文论文](research/star-forest-support/paper-zh.pdf) · [LaTeX, code and verification](research/star-forest-support/README.md) · [Sources](research/star-forest-support/SOURCES.md) · [Checksums](research/star-forest-support/SHA256SUMS) · [Download ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/star-forest-support/qgt-13-level4.zip)

One edge is hidden in a disjoint union of stars. For every integer $k\ge 10$, the largest number of nonempty stars for which Aigner’s prefix inequalities always guarantee identification within $k$ adaptive tests is $B(k)=2^{\lfloor k/2\rfloor+1}$. We prove sufficiency up to and including the bound, even for unsaturated inputs. Together with Karpelevitch’s counterexample on one more star, this proves his Conjecture 6.1.

Both editions give the proof. With Python 3.12 and GNU g++, run `python -I -B -S research/star-forest-support/verification/verify.py` from the repository root to verify the finite computations. The preprint has not been peer reviewed.

ZIP SHA-256 `750c4c41441b5dbce92d05287fe4d9350856a86c43a501e64707f0384020127c`

## Research preprint · The exact threshold for adaptive edge search in unions of rectangles

[English paper](research/exact-rectangle-threshold/paper-en.pdf) · [中文论文](research/exact-rectangle-threshold/paper-zh.pdf) · [LaTeX, code and verification](research/exact-rectangle-threshold/README.md) · [Sources](research/exact-rectangle-threshold/SOURCES.md) · [Checksums](research/exact-rectangle-threshold/SHA256SUMS) · [Download ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/exact-rectangle-threshold/qgt-13-level3.zip)

Consider a single hidden edge in any finite vertex-disjoint union of complete bipartite graphs with at most $3^k$ edges in total. For every integer $k\ge 100$, the largest uniform component edge bound guaranteeing success within $k$ deterministic adaptive queries in the worst case is exactly $\lfloor(3^k-1)/(2^k-1)\rfloor$. Shapes and multiplicities are unrestricted. The proof gives 100 as a sufficient starting point.

Both editions give the proof. Run `python -B research/exact-rectangle-threshold/verification/verify.py` for finite checks. The preprint has not been peer reviewed or formalized in Lean.

ZIP SHA-256 `2bc0304292b3c808f6273999246ff285ee2d4e9230571c1b2f35b528a601d13c`

## Research preprint · The full-capacity threshold for adaptive edge search in unions of rectangles

[English paper](research/rectangle-threshold/paper-en.pdf) · [中文论文](research/rectangle-threshold/paper-zh.pdf) · [LaTeX, code and verification](research/rectangle-threshold/README.md) · [Sources](research/rectangle-threshold/SOURCES.md) · [Checksums](research/rectangle-threshold/SHA256SUMS) · [Download ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/rectangle-threshold/qgt-13-level2.zip)

For vertex-disjoint unions of complete bipartite graphs, let $D_k^{\mathrm{rect}}$ be the largest uniform component edge bound that guarantees success in $k$ adaptive queries whenever the total is at most $3^k$. We prove $D_k^{\mathrm{rect}}/(3/2)^k\to 1$ for arbitrary shapes and multiplicities, including at full capacity. This settles the leading-constant question left open in the earlier edge-counting preprint below.

Both editions give the proof. Run `python -B research/rectangle-threshold/verification/verify.py` for finite checks. The preprint has not been peer reviewed or formalized in Lean.

ZIP SHA-256 `32c8e174c8ffaa48f4b657498acefdf5aab5add8175d7e7a43d01cb2398ee151`

## Research preprint · Full-capacity adaptive edge search in bipartite graphs

[English paper](research/bipartite-edge-search/paper-en.pdf) · [中文论文](research/bipartite-edge-search/paper-zh.pdf) · [LaTeX, code and verification](research/bipartite-edge-search/README.md) · [Sources](research/bipartite-edge-search/SOURCES.md) · [Checksums](research/bipartite-edge-search/SHA256SUMS) · [Download ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/bipartite-edge-search/qgt-13-level1.zip)

One unknown edge lies in a finite simple bipartite graph. Each query counts the selected endpoints. How large may each connected component be for the total edge bound $3^k$ to guarantee success in $k$ adaptive queries? Measured in **actual edges**, the largest uniform component bound is $\Theta((3/2)^k)$, even at full capacity and with arbitrarily many components. For unrestricted simple graphs the bound is exactly $2$ for every $k\ge 1$.

Run `python -B research/bipartite-edge-search/verification/verify.py` for finite checks. Both editions give the general proof. The preprint has not been peer reviewed or formalized in Lean.

ZIP SHA-256 `fd5a61893bdefc8a85a48cac187919578f5e17a762757c975e8e277155b647dc`

## Research preprint · When edge counting suffices

[Full proof in Chinese](research/edge-counting/PAPER.md) · [Finite examples](research/edge-counting/FINITE.md) · [Transfer bounds](research/edge-counting/TRANSFER.md) · [Prior work](research/edge-counting/SOURCES.md) · [Reproduction](research/edge-counting/README.md)

Suppose one unknown edge lies in a vertex-disjoint union of complete bipartite graphs. Each test counts the selected endpoints. How large can each component be while the total edge count alone decides searchability in $k$ adaptive tests?

Let $D_k$ be the largest component edge limit that guarantees success for **every** such union with at most $3^k$ edges. Our construction allows equality and any number or mix of components. Together with an upper bound implied by Aigner’s star majorization condition, it gives **$D_k=\Theta((3/2)^k)$**. The optimal constants remain open. The theorem gives no capacity formula for a single large rectangle or for the binary adder channel with feedback.

At depth three, two searchable states have an unsearchable integer midpoint in rectangle multiplicities. Thus intersections of fixed affine half-spaces in those coordinates cannot characterize searchability. Using Karpelevitch’s fixed-shore estimates, we show that for $n\ge m\ge3$ and $k\ge 5m^2\log_2 m$, a searchable $K_{n,m}$ implies a searchable $K_{n+1,m-1}$ at the same depth. The general conjecture remains open. The [two nine-test endpoints](PAPER.md) above are earlier results.

Run `python -B research/edge-counting/verify.py` from the repository root. The checks reproduce finite cases and sample the construction. The general proofs are written arguments. The preprint has not been peer reviewed or formalized in Lean.

**Suggested citation.** *When edge counting suffices for adaptive quantitative group testing*. Research preprint, 2026, `alenlili/quantitative-group-testing-113-80`, `research/edge-counting/PAPER.md`. For the exact revision, open the proof on GitHub and press `y`, then copy the resulting permalink.

## Verify both results

With Python 3.10+ and a C++14 compiler, run from this directory.

```sh
python verify.py
```

The default command works offline. It checks the labelled trees twice, tests both ten-test constructions, and executes the joint refutation and the compact replay. A successful run ends with both boundary equalities and exit status zero.

| To check | Command |
|---|---|
| Witnesses only, without compiling | `python verify.py --quick` |
| One boundary | `python verify.py --case 80` or `python verify.py --case 92` |
| Every directed first cut and the actual mixed grandchildren, with C# | `python verify.py --directed --keep build/audit` |
| Full current suite, including Lean 4.24.0, C#, history and regression tests | `python verify.py --all --keep build/full` |
| Original programs against the unified implementations | `python verify.py --compare --keep build/paired` |

Choose a fresh directory for `--keep`. [Compiler settings, source ZIP checks and retained outputs](REPRODUCE.md) are documented separately.

## How the proof fits together

1. **An endpoint needs two checks.** A tree separates every labelled pair at size $a$. An exclusion at $a+1$ also excludes all larger first batches by restriction. Testing the extra item alone gives a uniform ten-test upper bound. [Endpoint lemma and witnesses](PAPER.md#2-a-single-endpoint-criterion)
2. **One reply can leave two rectangles.** A count of one keeps both cross-products. All surviving components share the same continuation. An exact three-test catalogue normalizes additive prices. Their integer lifts prune the next test without assuming the cuts attaining different minima can coexist. [State recursion](PAPER.md#3-the-exact-state-recursion) · [Integer inequalities](PAPER.md#4-an-exact-base-and-integer-inequalities)
3. **Every first test loses a branch.** The [primary checker](src/refute.cpp) leaves 270 and 265 first cuts after the singleton filters. It refutes every remaining joint choice. The [directed checker](src/Directed.cs) visits all 9,234 and 9,300 first cuts. The [compact checker](src/sweep.cpp) collects obligations that smaller impossible states can cover. [Counts and comparisons](PAPER.md#6-independent-computations-and-what-they-test)
4. **The proof boundary matters.** [Lean](formal/Boundaries.lean) proves both exact positive depths and bounds both adjacent depths between nine and ten. [Routing.lean](formal/Routing.lean) proves checker soundness conditional on `replay ... = true`. The full concrete replay in Lean and equivalence to the native implementations remain open. The external programs perform the large exclusions. [Formal statements](PAPER.md#7-formal-statements-and-computational-premises)

[Karpelevitch’s original paper, §3.3](https://arxiv.org/pdf/2609.38489#page=5) records the 112 × 80 witness and leaves 113 × 80 unresolved. The [later table](https://doi.org/10.5281/zenodo.23996093) already reports 98 × 92 feasible. The exact boundaries depend on the adjacent exclusions. See [attribution and changes to the witness data](NOTICE.md).

The [previous main tree](history/snapshot/README.md), both original releases, and intermediate commits can be [verified or restored offline](history/README.md). The project remains usable without the historical files for its default verification.
