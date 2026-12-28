# Exact nine-test boundaries for batches of 80 and 92 items

[中文说明与证明](README.zh-CN.md)

## Two nine-test boundaries

For a fixed second batch of size b, n(9,b) is the largest first batch searchable in nine tests. Start each row at the [repository root](https://github.com/alenlili/quantitative-group-testing-113-80) and run the linked commands in the indicated directory.

| Boundary | Nine tests suffice | Ten tests required | Working directory and checks |
|---|---|---|---|
| **n(9,80) = 112** | 112 × 80 | 113 × 80 | Root · Reproduction steps below · [Compact replay](SWEEP.md) |
| **n(9,92) = 98** | 98 × 92 | 99 × 92 | `cd case-99-92` · [Proof and commands](case-99-92/README.md) · [Compact replay](case-99-92/SWEEP.md) |

[Karpelevitch’s supplementary table](https://zenodo.org/records/23996093) already gives the nine-test endpoint at 98 × 92. The second project checks that witness with `python strategy.py` and establishes the boundary by excluding every nine-test strategy for 99 × 92. Its references to “repository root” mean [`case-99-92/`](case-99-92/). The original snapshot is `alenlili/quantitative-group-testing-99-92` @ `4702ab8543e1495855b13d61e7056933a8abc775`.

**Verification scope.** The Lean kernel proves exact depth nine for both positive endpoints and bounds the depths for [113 × 80](FORMAL.md) and [99 × 92](case-99-92/FORMAL.md) between nine and ten. Both routing proofs establish checker soundness. The theorem `fromReport` assumes `replay report = true`. External C++ runs perform the large concrete checks. The evaluation of that premise in Lean and the equivalence of the C++ and Lean implementations remain unproved.

## The 113 × 80 problem

Two disjoint batches contain exactly one defective item each. A test selects any subset of their union and returns the **total** number of defectives in it, 0, 1 or 2. The next subset can depend on all the counts seen so far. The goal is exact identification in the worst case.

**Result.** Write M(K<sub>a,b</sub>) for the minimum worst-case number of tests on batch sizes a and b, and n(k,b) for the largest a ≥ b searchable in at most k tests. Then

<pre>M(K<sub>113,80</sub>) = 10      and      n(9,80) = 112.</pre>

The first equality is a computer-assisted proof. An integer certificate rules out all nine-test strategies. A small explicit decision tree used twice gives ten tests. The second equality also uses the known nine-test witness for 112 × 80. [Karpelevitch, Section 3.3](https://arxiv.org/pdf/2609.38489#page=5) identifies the missing 113 × 80 case. This determines one entry of the nine-test boundary.

## Reproduce the result

Run from this directory with a C++14 compiler and Python 3.10 or later. The two checks for 113 × 80 are offline and use only the standard libraries.

~~~sh
g++ -O3 -std=c++14 -Wall -Wextra -pedantic verify.cpp -o verify
./verify coeff.txt
python upper.py
~~~

On Windows use `.\verify.exe coeff.txt` after compilation. Look for exit status zero and both lines

~~~text
VERIFIED: M(K_113,80) > 9
VERIFIED: M(K_113,80) <= 10
~~~

- [verify.cpp](verify.cpp) reads [coeff.txt](coeff.txt), regenerates every bound, proves the auxiliary exclusions and checks all first tests. Exit 1 means inconclusive and 2 means an error or a failed auxiliary proof.
- [upper.py](upper.py) expands [block.txt](block.txt) and checks all 9,040 pairs. Its `next_test(history)` returns two bit masks for one combined test. The history is a string of digits from `012`.
- [Replay.cs](Replay.cs) gives a second implementation of the lower bound. It uses the same mathematical inequalities and certificate, enumerates directed choices and checks arithmetic for overflow. On Windows PowerShell with the 64-bit .NET Framework compiler, run

~~~powershell
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $csc /nologo /optimize+ /checked+ /platform:x64 /out:Replay.exe Replay.cs
.\Replay.exe coeff.txt coverage.csv
~~~

A successful run reports `unresolved=0` and `PASS: no nine-test strategy for K(113,80)`. The CSV is an output with one row per directed first test. No search logs or linear programming software are needed.

For an independent replay of the **known neighboring positive case**, download `finite-evidence-1.0.0.zip` from [Karpelevitch's original Zenodo deposit](https://zenodo.org/records/23006289). Keep the archive intact and run

~~~sh
python neighbor.py finite-evidence-1.0.0.zip
~~~

[neighbor.py](neighbor.py) reads node 3 and its descendants in `witnesses/sa192_k10_b.tree` inside the archive. It assigns item labels, reconstructs the test at each prefix and verifies 8,960 distinct nine-test transcripts. The archive is external and is needed only for this optional check.

## 1. What must be ruled out

Represent each possible pair by an edge. At every observed history the remaining graph is a vertex-disjoint union of complete bipartite graphs, called rectangles here. Ignore empty rectangles, sort each pair of side sizes in decreasing order and keep all multiplicities.

Indeed the initial state is a single rectangle. In a rectangle R = (n,m) let a test include i and j vertices from the two sides. Its contributions to the three children are

| Count | Contribution |
|---|---|
| 2 | P = (i,j) |
| 0 | Q = (n−i,m−j) |
| 1 | X = (i,m−j) and Y = (n−i,j) |

X and Y share no vertices. Join all contributions with the same count across all parent components. In particular a count of 1 does **not** identify which rectangle contains the defective pair. This proves the state invariant. Permuting vertices on one side or exchanging the two sides of a component preserves the problem. Every pair of counts 0 ≤ i ≤ n and 0 ≤ j ≤ m is realizable, and disjoint components allow arbitrary simultaneous choices. Thus this enumeration covers every adaptive strategy, with a separate continuation allowed for each answer.

Three elementary rules suffice for the reductions.

1. A strategy restricts to any subgraph. An impossible subgraph excludes the whole state.
2. In k tests there are at most 3ᵏ leaves. With one endpoint fixed, each test has at most two possible answers. Every rectangle therefore has at most 2ᵏ vertices on either side.
3. Disjoint isolated edges can fill any unused leaves. If H is searchable in k tests, pad its paths with empty tests to length k. Give each added isolated edge a distinct unused ternary word. At each prefix choose zero, one or two of that edge's endpoints according to its next digit. These choices are compatible with each other and with H. Consequently adding u isolated edges preserves searchability exactly when the total number of edges stays at most 3ᵏ.

## 2. Exact base cases

For k = 0, 1, 2, 3, enumerate multisets of non-unit rectangles within the two capacity bounds. A unit is (1,1). The empty multiset is the only recorded state at k = 0. At positive k try a first test component by component and look up each of its three children in the previous table, carrying its total edge count including units. Rule 3 makes this exact. A failed partial child cannot be repaired by adding components. Similarly, in a fixed enumeration order no superset of an impossible multiset can succeed.

| Tests remaining | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Searchable multisets without units, including empty | 1 | 2 | 22 | 5,616 |
| With units distinguished by multiplicity | 2 | 6 | 89 | 29,109 |

The C++ routines `make_small` and `pack` use the first representation. The C# catalogue retains every unit and propagates reachable ordered triples of child states. At four tests, one more complete split followed by the three-test lookup decides the states sent to the endgame.

## 3. Necessary inequalities

Set C = 100,000,000. A weight column at level k assigns a nonnegative integer w(R) to each retained rectangle and zero to an empty rectangle. Its invariant is

<pre>G searchable in k tests  ⇒  Σ over R in G of w(R) ≤ C.             (1)</pre>

At level 3 each certificate row gives a direction d. For each searchable non-unit multiset H, write e(H) for its edge count. Compute

<pre>D = max over H of [ Σ d(R) + (27 − e(H)) d(1,1) ]
w(R) = ⌊C d(R) / D⌋.</pre>

The sum is over components of H. Nonnegativity and rule 3 justify filling all spare capacity. The checker requires D &gt; 0. Rounding each term down preserves (1).

**Lift from k−1 to k.** For each rectangle retain a set of possible local splits. Discard splits containing an already excluded child rectangle or violating any child column on the pair X,Y. Capacity and restriction may exclude more rectangles. An empty list proves impossibility. By induction every local split used by a successful strategy survives.

For child columns w<sub>j</sub>, take nonnegative integer coefficients α<sub>j</sub>, β<sub>j</sub>. All sums over j in the next display run over child columns. For a retained local split t put

<pre>S = Σ (αⱼ + βⱼ) &gt; 0
A(t) = Σ αⱼ [wⱼ(P) + wⱼ(Q)]
B(t) = Σ βⱼ [wⱼ(X) + wⱼ(Y)]
q(t) = ⌊(A(t) + 2 B(t)) / (2 S)⌋
w(R) = min over retained splits t of R of q(t).                  (2)</pre>

Take the actual local choices t<sub>R</sub> of a successful first test. The two pure children each satisfy (1), so the sum of A is at most 2C Σ αⱼ. The mixed child satisfies (1) on the **union** of all X and Y, so the sum of B is at most C Σ βⱼ. Divide by 2S, round down locally and take local minima. This proves (1) for the new column even if its minimizing splits cannot be used together.

For a successful test the nonnegative excesses therefore obey

<pre>Σ [q(t<sub>R</sub>) − w(R)] ≤ C − Σ w(R).                                (3)</pre>

The C++ checker chooses the column with least slack on the right. It sorts each list by its excess, stops when the remaining slack is exceeded, and also checks partial child sums against selected child columns. All terms are nonnegative. It checks all child columns on complete combinations. Passing these necessary conditions alone never certifies a strategy.

## 4. Coverage of the rejection search

**Symmetries.** Complementing the local test swaps P with Q and leaves the unordered mixed pair unchanged. Locally choose 2i ≥ n, and if equal choose 2j ≥ m. On a square one can use transposition and complementation to place the largest of i, n−i, j, m−j first. This gives the additional condition i ≥ max(j,m−j).

When combining components the checker restores **both** pure orientations. If P = Q the flip changes nothing. If the accumulated pure children coincide, flipping every remaining choice swaps the completed pure children and gives equivalent continuations. For two components the specialized test checks both relative orientations.

**Recursion.** `refute(k,G)` returns true only with a proof of impossibility. It checks prior exclusions, capacity and (1), then tries every joint test surviving the safe filters. Each must have a refuted child at k−1. A proof on a subgraph obtained by dropping units suffices. Inconclusive branches, including the fallback for more than eight non-unit components, cannot justify a rejection. The memoization key uses the level and the full sorted multiset. Capacity failure before unit removal is never cached against the reduced state. Recursion decreases k strictly.

**Auxiliary bounds.** At levels 6, 7 and 8, the `targets` lists specify 8, 22 and 15 rectangles suggested by [Table C.1](https://arxiv.org/pdf/2609.38489#page=15). Each is already excluded or has every retained split's mixed child recursively refuted. A failed obligation stops the checker. Only then can exclusion propagate to larger rectangles at that same smaller side. The published table supplies no assumed negative bound.

**Root.** For 113 × 80 the first side is odd. Complementing the whole test lets us take 57 ≤ i ≤ 113 and 0 ≤ j ≤ 80. If P, Q, X or Y is excluded at level 8, the corresponding answer fails. Otherwise inspect the mixed child X,Y. Pair every retained second-test choice on X with every one on Y. Reject any pair whose mixed child violates a level-7 column or for which both relative orientations fail the pure-child bounds. The mixed child is identical in the two orientations. Every surviving mixed child is recursively refuted at level 7.

| C++ replay | Count |
|---|---:|
| First-test representatives | 4,617 |
| Passing the four single-rectangle checks | 270 |
| Local second-test pairs before orientation checks | 25,152,716 |
| First tests needing deeper recursion | 47 |
| Mixed children sent to level 7 | 1,254 |
| Unresolved first tests | **0** |

**Directed cross-check.** C# uses every directed split and triangular rectangle indices. Its join computes unrounded totals for the three children separately, bounded by C Σ αⱼ, 2C Σ βⱼ and C Σ αⱼ. Let Δ be the sum of these budgets minus the sum of the minimum unrounded local totals. A negative Δ excludes the state. Otherwise every successful combination leaves at most Δ unused on each child. For a pure residual budget a the matching tail cost lies in [a−Δ,a]. Buckets wider than Δ require at most the current bucket and its predecessor on each pure axis. The join checks all matching entries, the mixed budget and all child columns. This run checks 9,234 first tests, retains 540, tries 203,515,684 directed second-test pairs and sends 5,376 obligations to 1,254 distinct level-7 states. None remains open.

**Input and arithmetic.** After `QGT1`, levels 3 through 7 have 50, 46, 65, 63 and 68 rows. A header gives level and row count. Level 3 uses the 18 individually searchable rectangles in lexicographic order of (larger side, smaller side), starting with (1,1). Each later row lists a count followed by index–coefficient pairs. With p child columns, indices 0 to p−1 encode α and p to 2p−1 encode β. Repeated contributions add. The directions were selected by optimization. Validity uses only the checked integers.

The base products are at most 10¹⁷. The checker bounds 2S by 30,000,000 and individual normalized weights by C, so a numerator in (2) is at most 6 × 10¹⁵. These products fit in 64 bits. Eight components generate at most sixteen mixed contributions, totaling at most 16C, within unsigned 32 bits. C# additionally requires checked arithmetic. This finishes the nine-test exclusion.

## 5. Ten tests and the neighboring endpoint

Number each batch separately from zero. Every item has a unique representation 11u + v with both digits between 0 and 10. The five-test tree in `block.txt` distinguishes all 121 pairs of digits. Its rows contain the within-block answer prefix (`-` for the root) and two hexadecimal masks. Bit 0 represents digit 0. An omitted node selects the empty set to pad an already resolved branch.

Use that tree on the high digits for five tests, selecting every item whose high digit belongs to the requested mask in its batch. Restart the tree on the low digits for five more. Each selection depends only on the observed history. The two decoded pairs determine both item numbers. The simulator also tests actual item memberships, verifies a unique query per history and counts 9,040 distinct length-ten answer strings. Thus ten tests suffice and nine fail.

The known 112 × 80 witness gives n(9,80) ≥ 112. Any larger searchable first batch would restrict to 113 × 80, proving the reverse inequality.

## Prior work and scope

- The graph model, restriction rules, known 11 × 11 feasibility and neighboring data follow [Karpelevitch](https://arxiv.org/abs/2609.38489) and the work of Aigner cited there. The negative 112 × 81 instance does not embed into 113 × 80. The single-batch bound A(10) = 192 also requires both pure first-test branches to fit A(9) = 112. The side of size 113 fails that premise.
- The [fixed-shore paper](https://arxiv.org/abs/2611.09076) treats 6, 7 and 8 exactly. [Further computations](https://github.com/hrfueinade-pixel/math-proof-snapshots/tree/5a1ebe250aad59c65a862c61a17c30cbbd39fe3d) address 9 and 10. The feedback-code formulation is described in [On the binary adder channel with complete feedback](https://arxiv.org/abs/2101.09898).
- The [329-item strategy by damred](https://github.com/lefttosolve2/open-math-agents/pull/303898) credits Cameron-Lyons for search prices. The [331-item exclusion in solved-conjectures](https://github.com/sparklesviii23/solved-conjectures/tree/814487a0d8d114dbf4e1b6aa806c48e5c7b551ea/results/combinatorics/karpelevitch-2026-section-3-4-two-defectives) already uses additive cost lifting, excess bounds and recursive rejection. We make no priority claim for those methods. Its published costs and two search passes leave the single 113 × 80 case undecided in a direct replay. Here the exact three-test catalogue, integer directions and recursively checked auxiliary bounds give the exclusion for this particular pair.
