# Nine adaptive quantitative tests with a 92-item batch

[中文说明与证明](README.zh-CN.md)

Each of two disjoint batches contains exactly one defective item. A test selects any subset of their union and reports the **total** number of defectives in it, 0, 1 or 2. A new test may use all earlier answers. Write M(K<sub>a,b</sub>) for the minimum worst-case depth for exact identification, and n(k,b) for the largest a ≥ b searchable in k tests.

**Result.** The largest first batch for nine tests and a second batch of 92 items has **98 items**.

<pre>n(9,92) = 98
M(K<sub>98,92</sub>) = 9       M(K<sub>99,92</sub>) = 10</pre>

[Karpelevitch's supplementary table](https://zenodo.org/records/23996093) already reports the positive endpoint. The computer-assisted result here is the exclusion of 99 × 92 and hence the exact boundary. Both endpoints can be verified offline.

## Reproduce the proof

Use Python 3.10 or later and a C++14 compiler. Run from this directory. Only the standard libraries are needed.

~~~sh
python strategy.py
g++ -std=c++14 -O3 -Wall -Wextra -pedantic verify.cpp -o verify
./verify coeff.txt
~~~

In PowerShell use `.\verify.exe coeff.txt` for the last command. Check for exit status zero and the two messages

~~~text
VERIFIED: M(K_98,92) <= 9
VERIFIED: M(K_99,92) > 9
~~~

A second implementation keeps every orientation and uses a different search for joint cuts. To replay it on 64-bit Windows with the .NET Framework compiler, run

~~~powershell
& "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /checked+ /optimize+ /out:Replay.exe Replay.cs
.\Replay.exe coeff.txt new-coverage.csv
python crosscheck.py new-coverage.csv
~~~

Expect `PASS: no nine-test strategy for K(99,92)`. [Replay.cs](Replay.cs) checks that overflow checking is enabled. Both implementations recompute the weights from [coeff.txt](coeff.txt). [crosscheck.py](crosscheck.py) partitions labelled pairs and compares the regenerated rows with [coverage.csv](coverage.csv). Running it without an argument checks the supplied table and tree only. The CSV records the coverage of the proof. Neither exclusion program uses it as a premise.

## 1. The strategy and both exact depths

[strategy.txt](strategy.txt) is a decision tree with 6,185 internal nodes. Each line has a history, a hexadecimal mask for batch A and one for B. Keep leading zeros in histories. The empty history is `-`. Bit zero denotes item 1 within its own batch. Test the union of the selected items and append the answer to the history. The first test takes items 1–56 of A and 1–55 of B. The first answer leaves 42 × 37 for 0, the disjoint union of 56 × 37 and 42 × 55 for 1, or 56 × 55 for 2.

[strategy.py](strategy.py) checks syntax, ranges and uniqueness of histories, runs every pair through all nine queries, and checks reachability and distinct terminal histories. There are 9,016 different leaves. For example, nine ones identify A37 and B82. The early all-ones branch has the following partition sizes.

| History | Pairs | Next 0 | Next 1 | Next 2 |
|---|---:|---:|---:|---:|
| – | 9,016 | 1,554 | 4,382 | 3,080 |
| 1 | 4,382 | 1,212 | 1,878 | 1,292 |
| 11 | 1,878 | 583 | 700 | 595 |
| 111 | 700 | 227 | 243 | 230 |
| 1111 | 243 | 81 | 81 | 81 |

Eight tests give at most 3⁸ = 6,561 answer strings. Thus 98 × 92 needs exactly nine. For 99 × 92, first test the extra item of A alone. If it is good, run the nine-test tree. If defective, binary search in B in at most seven further tests. This gives ten. The rest of the proof rules out nine.

Any strategy for a larger first batch would still work after restricting to 99 of its items. Delete the other items from every test at each observed history. Each retained pair gives identical answers by induction. This proves maximality once the exclusion below is established.

## 2. States and exact small budgets

Represent the possible pairs by edges, and omit isolated vertices. Every state after a fixed history is a disjoint union of complete bipartite components, called rectangles. This follows by induction. If a test takes i and j vertices of the two sides of R = (a,b), its contributions are

<pre>2    P = (i,j)
0    Q = (a−i,b−j)
1    X = (i,b−j)  together with  Y = (a−i,j).</pre>

Omit zero-area rectangles. X and Y have disjoint vertex sets. Combine the contributions from **all** components for each answer. Names within a side, the order of components and a swap of sides within any component are immaterial. The two endpoints of each possible edge contribute symmetrically. Multiplicities matter. Every pair of counts in [0,a] × [0,b] is allowed, and choices in disjoint components can always be realized together.

A state is solvable in k > 0 tests exactly when some such joint choice has all three successors solvable in k − 1. Each successor may have a different continuation. At zero tests at most one edge is allowed. Impossible answers have no edges. Three useful consequences are as follows.

* A strategy works on any subset of its edges. An impossible subgraph excludes the full state.
* At most 3ᵏ edges are possible. Fixing one endpoint leaves at most two answers per query, so any side has size at most 2ᵏ.
* Adding u disjoint isolated edges to a solvable graph H preserves solvability exactly when |E(H)| + u ≤ 3ᵏ. Pad H's decision tree to depth k with empty tests. Give each added edge a different unused answer string. At every prefix of that string select zero, one or two of its endpoints as required. Disjointness allows all prescriptions simultaneously, including at previously unused nodes.

For k = 0,…,3 enumerate multisets under the two size bounds. [verify.cpp](verify.cpp) builds the list without isolated edges. Extend a sorted multiset by one component at a time. Try every joint cut by appending its contributions to three child states in the preceding catalogue. Each child keeps the multiset without isolated edges and the total area including them. The preceding facts justify this representation and stopping an extension as soon as a prefix is impossible. At k = 4, trying one more joint cut into the exact k = 3 catalogue gives an exact test when invoked.

The C# catalogue keeps isolated edges. For every multiset it propagates the set of all attainable ordered triples of solvable child-state identifiers, starting with three empty states. An extension can discard any triple with an impossible partial child by restriction. Thus a nonempty set is equivalent to solvability.

| k | Multisets including isolated edges | Solvable | Solvable without isolated edges |
|---:|---:|---:|---:|
| 0 | 2 | 2 | 1 |
| 1 | 6 | 6 | 2 |
| 2 | 101 | 89 | 22 |
| 3 | 32,364 | 29,109 | 5,616 |

## 3. Necessary integer inequalities

Let C = 100,000,000. At each budget, every column w consists of nonnegative weights with zero on an empty rectangle. The invariant is

<pre>G solvable at this budget  ⇒  Σ over R in G of w(R) ≤ C.</pre>

At three tests take each nonnegative direction d in the file and compute D as the maximum of Σ d(R) over all solvable states. Either enumerate the 29,109 states or fill each of the 5,616 cores to area 27 with isolated edges. Nonnegativity gives the same maximum. Check D > 0 and use w(R) = ⌊C d(R) / D⌋. Rounding downward preserves the invariant.

For a larger budget keep every local cut for which P,Q,X,Y are individually still possible at the child budget and wⱼ(X) + wⱼ(Y) ≤ C for every child column j. These are necessary by restriction. A rectangle with no retained cut is impossible. The C++ implementation also uses containment of already excluded smaller rectangles.

For a new column use nonnegative integers αⱼ, βⱼ, put S = Σⱼ(αⱼ + βⱼ) > 0, and define

<pre>F(t) = Σⱼ αⱼ (wⱼ(P) + wⱼ(Q)) + 2 Σⱼ βⱼ (wⱼ(X) + wⱼ(Y))
q(t) = ⌊F(t) / (2S)⌋
w′(R) = min q(t) over retained cuts t of R.</pre>

For a successful joint choice take the two pure child inequalities with multiplier αⱼ and the mixed one with multiplier 2βⱼ. Summing over j gives Σ over components of F(t) ≤ 2SC. Taking floors and then local minima proves the invariant for w′. In particular

<pre>Σ over R of (q(t_R) − w′(R)) ≤ C − Σ over R of w′(R).</pre>

Every term on the left is nonnegative. The C++ search uses a column with least slack and visits cuts in increasing order of excess, stopping at an excess greater than the remaining slack. It also checks selected child columns on prefixes and all columns on complete choices. Satisfying a weight bound only keeps a possibility open.

## 4. Checking all joint tests

**Directions.** Complementing a local test swaps P,Q and exchanges X,Y. For constructing weights one can take 2i ≥ a and, on equality, 2j ≥ b. In a square one may also transpose so the largest of i, a−i, j, b−j comes first. For combined tests the relative orientations must be restored. The C++ checker tries both whenever the local pure shapes differ and the earlier pure children are no longer identical. If the accumulated pure children agree, complement all remaining choices to exchange the final pure children without changing the mixed one. If P = Q, reversing this component alone changes nothing. With exactly two components at the second test it suffices to try the two relative pairings. C# keeps every directed cut including transposes.

**Alternative enumeration.** For one column C# works before rounding. Write the three contributions to F as costs of answers 0, 1, 2 with budgets U, V, U respectively, where U = C Σαⱼ and V = 2C Σβⱼ. Let L be the sum of the minimum total costs of the components. If Δ = 2U + V − L is negative, no test fits. Otherwise each unused budget lies between 0 and Δ since their sum is at most Δ. For remaining pure budgets a,b, the tail costs must therefore lie in [a−Δ,a] and [b−Δ,b]. The last one or two components are indexed by their pure costs in buckets of width max(Δ + 1, ⌊U/512⌋ + 1). Each interval touches at most the current and previous buckets, with indices from 0 to 511. All entries are retained in each bucket. Each candidate still faces all three budgets and all child inequalities. Sorted prefix choices are skipped only when even the minimum possible remaining cost cannot fit.

**Recursive proof.** A rejection needs an impossible component, a violated capacity or weight, or a failing child for every retained joint choice. It suffices to prove impossibility on the subgraph with isolated edges removed. After direct checks a search may return undecided for fewer than two or more than eight nonunit components. An undecided branch cannot justify rejection. Completed results alone enter the cache keyed by budget and the full sorted multiset with multiplicities. Hash collisions require equality of the actual keys.

**Auxiliary rectangles.** The lists `targets` and `goals` are proof obligations suggested by [Table C.1](https://arxiv.org/pdf/2609.38489#page=15). At budgets 6, 7, 8 there are 8, 22, 15 targets. Each must have been ruled out already or have an impossible mixed child for every retained cut. The directed counts are 37, 331, 670. An unproved target stops the run. Only after a proof may a larger rectangle with that same short side be excluded by containment. The maximum long side is 110, distinct from the root size 99. The sorted short side of a subrectangle cannot increase. Weights and recursive obligations use completed lower budgets. Within-budget containment checks in the C++ construction use smaller area. The root is checked last, so there is no circular dependency.

## 5. The root census

For each first test, reject if any one of P,Q,X,Y has already been excluded at budget eight. The remaining mixed answer has two nonempty components. Pair the two lists of retained local second cuts. Check all seven-test weights on both pure children and on the combined mixed child. For every surviving combination prove that its mixed child is impossible with seven tests.

| Quantity | C++ representatives | C# directed |
|---|---:|---:|
| First tests | 4,650 | 9,300 |
| After individual checks | 265 | 530 |
| First tests needing seven-test recursion | 19 | 38 |
| Products of retained local lists | 24,227,820 | 199,176,408 |
| Passing the joint filter | 166 | 664 |
| Distinct seven-test multisets | 166 | 166 |
| Unresolved first tests | **0** | **0** |

There are 100 × 93 first count pairs. Complementation allows C++ to keep 50 ≤ i ≤ 99. In the directed enumeration, 2,756 first tests fail on 0, 2,756 on 2 and 3,258 on a component of 1. For the remaining 530, the **unfiltered** number of second count choices is

<pre>Σ (i + 1)(93 − j)(100 − i)(j + 1) = 2,873,980,940.</pre>

The 199,176,408 count is **after local checks**, before the joint weight check. The latter disposes of 492 first tests. The final 38 generate 664 obligations, four copies of each of 166 states. All are excluded. Thus every first test has a failing answer.

## 6. Input and arithmetic

[coeff.txt](coeff.txt) starts with `QGT1`. Sections for budgets 3 through 7 start with the budget and column count, respectively 50, 46, 65, 63, 68 columns. Each base row has 18 entries for solvable single rectangles in lexicographic order (long side, short side), including (1,1). A later row starts with a term count and then index, coefficient pairs. With p preceding columns, indices 0 to p−1 denote α and p to 2p−1 denote β, offset by p. Budget eight needs no new columns.

Base entries are at most 10⁹. A base product is at most 10¹⁷ and a state contains at most 27 base entries. Later 2S ≤ 30,000,000. A retained child shape weighs at most C, and a numerator is bounded by 6 × 10¹⁵. Products use 64-bit arithmetic. Even 16 mixed parts sum to at most 16C, which fits in 32 unsigned bits. Unsigned hash wraparound only affects bucket selection. C# uses checked signed arithmetic. All proof decisions are integral.

## Sources and scope

* [Karpelevitch, Sections 2 and 3.3](https://arxiv.org/pdf/2609.38489#page=5) gives a September snapshot with 97 feasible. The [fixed-shore paper](https://arxiv.org/abs/2611.09076) gives exact formulas for 6, 7 and 8. The later [fixed-shore archive](https://zenodo.org/records/23996093) and [star-forest archive](https://zenodo.org/records/23996063) contain matching `data/pareto_sb.csv` tables. They record 98 feasible, 101 infeasible and 99 unresolved. The two referenced files for 98 were absent from those archives. We do not claim the first 98-item solution.
* **Attribution for the two pure branches.** Fedor Karpelevitch, [Reproduction materials for certified exact bounds in two-defective quantitative group testing](https://doi.org/10.5281/zenodo.23006289), version 1.0.0, public evidence release of 2026-09-29. Original witness `finite/witnesses/sb-56-55-k8.tree` under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode), supplied without warranties. Changes include assigning item labels, expanding terminal star forests into tests, restricting to 42 × 37 for answer 0 and converting to masks. The answer-1 subtree was searched separately. The complete labelled strategy is checked directly.
* The [113 × 80 proof](https://github.com/alenlili/quantitative-group-testing-113-80/tree/d42d356db77725de6cf8ed4d5315c14a65b00c8f) supplies the two verifier designs and identical integer directions. All exclusions here are recomputed. Its impossible rectangle has a longer side exceeding 99. The [331-item single-batch proof](https://github.com/sparklesviii23/solved-conjectures/tree/814487a0d8d114dbf4e1b6aa806c48e5c7b551ea/results/combinatorics/karpelevitch-2026-section-3-4-two-defectives) already uses additive weights and recursive exclusions. Its costs leave 47 local cuts for 99 × 92 and both search settings leave this rectangle undecided in a direct check. The [329-item strategy](https://github.com/lefttosolve2/open-math-agents/pull/303898) handles a single batch with two defectives. We make no priority claim for the general methods.
