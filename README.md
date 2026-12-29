# Two exact boundaries for nine quantitative tests

[中文导读](README.zh-CN.md) · [Paper and proofs](PAPER.md) · [Reproduction guide](REPRODUCE.md) · [Sources and licenses](NOTICE.md) · [Public history](history/README.md)

Two disjoint batches each contain exactly one defective item. A test selects any subset of the combined population and reports the **total** number of defectives selected. Each subsequent test may depend on every earlier count. How large can the first batch be if the second batch is fixed and nine tests must always suffice?

| Fixed batch | Largest first batch | Nine tests, exactly | Ten tests, exactly |
|---:|---:|---|---|
| 80 | **n(9,80) = 112** | [112 × 80](certificates/80/tree.txt) · 8,960 pairs | 113 × 80 · 9,040 pairs |
| 92 | **n(9,92) = 98** | [98 × 92](certificates/92/tree.txt) · 9,016 pairs | 99 × 92 · 9,108 pairs |

The two adjacent exclusions are computer-assisted. One exact catalogue and [one set of integer coefficients](certificates/coeff.txt) serve both cases. The root sizes, labelled trees and compact routing hints vary. This settles two entries of the nine-test frontier.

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
