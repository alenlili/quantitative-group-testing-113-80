# Two exact nine-test boundaries in quantitative group testing

**Abstract.** Two disjoint batches each contain one defective item. A query may select items from both batches and returns a single count. For a fixed batch of size $b$, we determine the largest companion batch identifiable in nine adaptive queries for $b=80$ and $b=92$. A common catalogue of small states and a single family of integer inequalities exclude the two adjacent rectangles $113\times80$ and $99\times92$. A general extension lemma gives both ten-test strategies. We describe the finite calculations, compare the states encountered in the two exclusions, and specify the division between kernel proofs and external evaluation.

[Run the checks](REPRODUCE.md) · [Verification data](evidence/checks.json) · [Sources of the witnesses](NOTICE.md) · [Historical versions](history/README.md)

## 1. Problem and result

Write $K_{a,b}$ for the complete bipartite graph with shores of sizes $a,b$. An unknown edge specifies the two defectives. For a vertex subset $T$, the reply on edge $uv$ is $\mathbf 1_{u\in T}+\mathbf 1_{v\in T}$. A decision tree may choose a new subset at every history of replies. The minimum worst-case depth identifying every possible edge of $G$ is $M(G)$. Write $F_k(G)$ for $M(G)\le k$. We allow empty queries, so paths can be padded to fixed length. For the nonempty ranges considered here put

$$
n(k,b)=\max\{a\ge b: F_k(K_{a,b})\}.
$$

**Theorem 1 (computer-assisted).** The following four depths are exact.

| Fixed shore $b$ | Endpoint $a$ | $M(K_{a,b})$ | First excluded size $N=a+1$ | $M(K_{N,b})$ | $n(9,b)$ |
|---:|---:|---:|---:|---:|---:|
| 80 | 112 | 9 | 113 | 10 | **112** |
| 92 | 98 | 9 | 99 | 10 | **98** |

### Relation to the published frontier

[Karpelevitch, §3.3 and Appendix A](https://arxiv.org/pdf/2609.38489#page=5) gives the two-shore classification through eight tests and partial information at nine. In particular $K_{112,80}$ is searchable and $K_{112,81}$ is excluded. These two facts fix a boundary in the *other* coordinate. The latter graph cannot embed in $K_{113,80}$ since its short shore has size 81. Nor does the unrestricted two-defective bound $A(10)=192$ exclude this split of 193 items. The pure child on 113 items already exceeds $A(9)=112$, independently of the mixed child.

The September snapshot gives $n(9,92)\ge97$. The later [fixed-shore data](https://doi.org/10.5281/zenodo.23996093) list 98 feasible and an upper bound of 100 from the exclusion of 101. The two entries cited for the 98 witness are absent from the checked ZIP. We supply a complete labelled tree and claim no priority for feasibility at 98. The [fixed-shore paper](https://arxiv.org/abs/2611.09076) proves formulas for sizes 6, 7 and 8. Those formulas are not premises here.

The two adjacent exclusions were first recorded in the respective [project histories](history/README.md). Here they are instances of one criterion, with a joint implementation and a state-by-state comparison. The graph formulation follows the Aigner framework discussed in Karpelevitch. The [329-item construction](https://github.com/lefttosolve2/open-math-agents/pull/303898) credits Cameron-Lyons for search prices. The [331-item computation](https://github.com/sparklesviii23/solved-conjectures/tree/814487a0d8d114dbf4e1b6aa806c48e5c7b551ea/results/combinatorics/karpelevitch-2026-section-3-4-two-defectives) is a precedent for cost lifting, slack bounds and recursion. These single-population results are context only. The proof below needs no answer table from them.

## 2. A single endpoint criterion

**Lemma 2 (restriction and extension).** Searchability passes to subgraphs. For $a>0$, $F_k(K_{a,b})$ implies $F_{k+1}(K_{a+1,b})$.

*Proof.* Restrict each test to the vertices still in the instance. Any retained edge yields the same reply at every prefix. For extension, test the new item alone. On zero use the given tree. On one the first defective is known. Fixing one original item in the old tree leaves only two possible replies per query, so $b\le2^k$. The $k$ bits of the second label suffice. Reply two is impossible. $\square$

It follows that for $a\ge b>0$ a feasible endpoint and an excluded immediate successor imply both $n(k,b)=a$ and $M(K_{a+1,b})=k+1$. A larger feasible first shore would restrict to the excluded successor. If also $ab>3^{k-1}$, the endpoint itself needs exactly $k$ tests. This is the role of `add_one`, `adjacent` and the capacity theorem in [Basis.lean](formal/Basis.lean).

### Labelled positive evidence

Use zero-based labels on each shore. At history $h$ read the two hexadecimal masks in the tree, test their union, and append the sum of the two membership bits. Leading zeros in $h$ matter. The files contain a query at every reachable prefix shorter than nine.

| Tree | First query sizes | Edges after replies 0, 1, 2 | Queries | Distinct words |
|---|---|---|---:|---:|
| [112 × 80](certificates/80/tree.txt) | 47, 33 | 3,055 · 4,354 · 1,551 | 6,492 | 8,960 |
| [98 × 92](certificates/92/tree.txt) | 56, 55 | 1,554 · 4,382 · 3,080 | 6,185 | 9,016 |

Two algorithms in [witness.py](src/witness.py) check the same assertion. One follows each pair by bit operations and rejects collisions. The other parses the masks into sets of vertices, partitions the entire candidate set, and requires a singleton at each occupied depth-nine leaf. They compare the label pair at **every** word. For instance the prefix `1111` in the second tree has 243 pairs, filling all $3^5$ suffixes. Nine ones identify $(36,81)$.

Both edge counts exceed $3^8=6561$. The extension in Lemma 2 separates 9,040 and 9,108 pairs respectively in ten tests. There is also an independent small construction. The [five-test block](certificates/block.txt) separates all 121 pairs of digits in base 11. Query the high digits of both labels, restart on their low digits, and pad resolved paths with empty queries. Each label is below $11^2$, so the two digit pairs recover it. Both ten-test constructions are simulated on both enlarged grids. Only the adjacent exclusions remain.

## 3. The exact state recursion

A state is a multiset of vertex-disjoint complete bipartite components, called rectangles. Write $R=(x,y)$ with $x\ge y$ after canonicalization. Drop rectangles of area zero and retain all multiplicities. The number of possible edges is $e(G)=\sum_{R\in G}xy$. A local test chooses counts $i,j$ from the two shores. Put $u=x-i$ and $v=y-j$.

| Reply | Local contribution before canonicalization |
|---|---|
| 0 | $Q=(u,v)$ |
| 1 | $X=(i,v)$ **and** $Y=(u,j)$ |
| 2 | $P=(i,j)$ |

For a joint choice $t$, let $G_d(t)$ be the multiset union of the contributions to reply $d$ from *all* components. For example the first reply 1 in the second tree gives $(56,37)$ and $(42,55)$, with 4,382 possibilities sharing one continuation.

**Lemma 3 (state sufficiency).** $F_0(G)$ holds exactly when $e(G)\le1$. For $k>0$,

$$
 F_k(G)\quad\Longleftrightarrow\quad
 \exists t\ \bigwedge_{d=0}^2 F_{k-1}(G_d(t)).
$$

*Proof.* In each rectangle the selected and unselected vertices form the four displayed products. The mixed products share no vertex. Induction from the initial rectangle gives the invariant. Every labelled query induces a vector of counts. Conversely one can select any prescribed counts independently in the disjoint components. Permuting vertices within a shore, permuting components or transposing a component gives an isomorphic testing problem. Attach the three child trees to the resulting query. $\square$

**Lemma 4 (capacity and units).** At budget $k$ a searchable state has $e(G)\le3^k$ and each positive side at most $2^k$. If $H$ is searchable, adjoining $r$ isolated unit edges preserves searchability exactly when $e(H)+r\le3^k$.

*Proof.* Count leaves and then fix one endpoint as in Lemma 2. For sufficiency pad the tree of $H$ and assign each new edge a distinct unused word. At each prefix of that word choose as many of its endpoints as its next digit prescribes. Disjointness makes the assignments simultaneous, including on previously unused branches. $\square$

**Lemma 5 (area of a single rectangle).** Define $L_0=1$ and

$$
 L_{k+1}=\max\left(1,\left\lfloor
 \frac{(2L_k+3^k)^2}{4L_k}\right\rfloor\right).
$$

A searchable rectangle at depth $k$ has area at most $L_k$.

*Proof.* For the induction let $p,q,s,t$ be the areas of $P,Q,X,Y$. Then $p,q\le L_k=L$, $s+t\le3^k=D$ and $pq=st$. Since $(L-p)(L-q)\ge0$, we have $L(p+q)\le L^2+st\le L^2+D^2/4$. Add $L(s+t)\le LD$ and divide by $L$. The zero-test case follows from Lemma 3. $\square$

The sequence through eight is $1,2,6,18,55,165,497,1493,4480$. The largest of the four root products has area $\max(i,u)\max(j,v)$. This gives an independently checkable first filter without any prices.

## 4. An exact base and integer inequalities

### Small states

For $k=0,1,2,3$ enumerate multisets of nonunit rectangles bounded by Lemma 4, including the empty state. In a fixed order extend by one component at a time, allowing repetitions. To test a multiset try its local splits, accumulating three child bins. A bin stores its total area and a catalogue index after deleting units. Lemma 4 makes that pair sufficient. Restriction justifies pruning when a partial bin fails, or when a multiset prefix is already impossible. The zero-test catalogue contains only the empty core. At depth four one additional split into the depth-three table gives an exact endgame on any core submitted to it.

| Budget | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Searchable cores | 1 | 2 | 22 | 5,616 |
| Searchable multisets with units distinguished | 2 | 6 | 89 | 29,109 |

The second line is independently obtained by propagating all reachable ordered triples of child identifiers with unit edges retained. The 18 searchable single shapes at depth three, including the unit, index the base columns in lexicographic order of $(x,y)$. Equivalently the maxima of $y$ for $x=1,\ldots,8$ are $1,2,3,4,3,2,2,1$.

### Additive prices

A price is a nonnegative integer function $w$ vanishing on empty shapes. With $C=10^8$ the invariant at budget $k$ is

$$
 F_k(G) \Longrightarrow \sum_{R\in G}w(R)\le C. \tag{1}
$$

For each base direction $d$ in [coeff.txt](certificates/coeff.txt), compute

$$
 D_d=\max_H\left[\sum_{R\in H}d(R)+(27-e(H))d(1,1)\right],
 \qquad w(R)=\left\lfloor C d(R)/D_d\right\rfloor .
$$

Here $H$ ranges over the 5,616 cores. Filling all spare capacity is optimal by nonnegativity and Lemma 4. We require $D_d>0$. Rounding down each term gives (1). The 50 denominators lie between $C$ and $C+8$ in the supplied data.

At higher budgets retain a superset of all local cuts usable in successful strategies. Reject a cut if one of $P,Q,X,Y$ is excluded at the child level or if $w_j(X)+w_j(Y)>C$ for some child column. Any actual strategy must pass these checks by restriction. With no retained cut the rectangle is itself excluded. Containment of a proved exclusion is another valid reason to discard a rectangle.

**Lemma 6 (lift and slack).** For nonnegative integer multipliers $\alpha_j,\beta_j$ let $S=\sum_j(\alpha_j+\beta_j)>0$ and define

$$
 f(t)=\sum_j\alpha_j\bigl(w_j(P)+w_j(Q)\bigr)
       +2\sum_j\beta_j\bigl(w_j(X)+w_j(Y)\bigr),
 \qquad q(t)=\left\lfloor\frac{f(t)}{2S}\right\rfloor .
$$

The new price $w'(R)=\min_t q(t)$ over retained local cuts obeys (1). For a successful joint test with local cuts $t_R$,

$$
 \sum_R\bigl(q(t_R)-w'(R)\bigr)\le C-\sum_R w'(R). \tag{2}
$$

*Proof.* Apply (1) separately to each pure answer and once to the mixed answer. Multiply the pure inequalities by $\alpha_j$ and the mixed inequality by $2\beta_j$ and sum. The resulting unrounded total is at most $2SC$. Divide, round each summand down, then take local minima. Subtracting the sum of the minima gives (2). The minimizing cuts need never be used together. $\square$

Every excess on the left is nonnegative. One may check any prefix against the same slack. The primary search chooses the tightest column, orders each list by increasing excess, and uses selected child columns to prune prefixes. It checks all child columns on completed choices. Passing these inequalities only permits further search.

## 5. From local inequalities to a finite refutation

**Lemma 7 (one-sided recursion).** A state is impossible if it violates a necessary bound, contains a proved impossible subgraph, or every joint cut that survives necessary filters has at least one impossible child.

*Proof.* The direct cases follow from restriction and (1). In the remaining case a strategy would supply a surviving joint cut with three searchable children by Lemma 3. This contradicts the stated child condition. Induction on the remaining depth justifies recursive applications. $\square$

The main verifier [refute.cpp](src/refute.cpp) constructs lower levels once. Its logic can be expressed as follows.

```text
refute(k, G)
    reject on an excluded component or excessive area
    remove isolated edges, canonicalize the core, retain multiplicities
    return unknown for a core of size below two
    consult completed entries keyed by (k, core)
    reject on a violated column
    return unknown if the core exceeds the search limit of eight
    at k = 4 reject exactly when the core fails the exact endgame
    for every surviving joint cut
        if no child can be refuted, return unknown
    return refuted
```

An area failure involving units is never cached against the smaller core. Dropping units or a whole search opportunity can only weaken a rejection attempt. A cache entry for an unknown result cannot prove impossibility. Hash comparisons are followed by exact key equality. The table is fixed at lower budgets before a higher budget uses it. Hence a completed result on a specific multiset is valid for either root.

### Coverage of orientations

For a single component complementation interchanges the pure children and permutes the mixed pair. One may store the half with $2i\ge x$, breaking ties by $2j\ge y$. On a square transposition also permits placing the largest of $i,u,j,v$ first. The lift is invariant under these changes.

A joint choice must restore relative orientations. If the pure contributions are equal flipping that component has no effect. Until the accumulated pure bins differ, complementing every remaining choice just swaps the final pure children. Otherwise the program visits both orientations. For two components it checks the two possible alignments. These reductions preserve every mixed multiset and every unordered pair of completed pure children.

### Proving auxiliary rectangles

At budgets 6, 7 and 8 the primary and directed algorithms have 8, 22 and 15 target rectangles. Their coordinates appear as `targets` and `goals` respectively. [Table C.1](https://arxiv.org/pdf/2609.38489#page=15) suggested targets. No table entry is taken as a negative premise.

For each target either lower-level information already excludes it or every surviving cut has a refuted mixed child. Failure of even one obligation stops the proof. Exclusion then propagates by containment. In the primary construction a same-level predecessor used for initial containment has strictly smaller area. Target proofs themselves descend in depth. The directed replay visits 37, 331 and 670 mixed obligations respectively. A single table covers long sides through 113 and short sides through 92, including the auxiliary $110\times5$ even when $N=99$.

### Row criterion for the first query

Put $i\ge\lceil N/2\rceil$ by complementation and $m=\max(j,b-j)$. For any collection of excluded eight-test rectangles closed upward under containment, testing the largest product $(i,m)$ suffices to check all four single products. Indeed each product embeds in $(i,m)$ and that product itself occurs in one reply. This explains why the feasible *candidate* values of $j$ at a fixed $i$ form an interval.

More precisely, let $i_0=\lceil N/2\rceil$ and choose a list $m_0,\ldots,m_{\ell-1}$. Suppose $(i_0+t,m_t+1)$ is excluded for every $0\le t<\ell$ and $(i_0+\ell,\lceil b/2\rceil)$ is excluded. Then every successful root has

$$
 i=i_0+t,\qquad b-m_t\le j\le m_t,\qquad 0\le t<\ell. \tag{3}
$$

For a row in the list, $j$ and $b-j$ must both be at most $m_t$. Beyond it, at least one is at least $\lceil b/2\rceil$, so the final exclusion applies. This argument only requires the displayed exclusions. It makes no assertion of feasibility inside the intervals.

The following two profiles are obtained from the proved singleton checks. [Boundaries.lean](formal/Boundaries.lean) also uses them as proposals whose exclusions have to be supplied.

| $b$ | $i_0$ | Consecutive $m_t$ |
|---:|---:|---|
| 80 | 57 | 54, 53, 52, 51, 50, 49, 49, 48, 47, 46, 45, 45, 44, 43, 43, 42, 42, 42, 40, 40 |
| 92 | 50 | 61, 60, 59, 58, 57, 56, 56, 54, 53, 52, 51, 50, 49, 49, 48, 47, 46 |

The 15 singleton targets at depth eight cover the 21 proposed blockers for $b=80$. Ten of the same targets suffice to cover the 18 blockers for $b=92$. For instance row $i=56$ in the latter case permits $36\le j\le56$. If $j=57$, the rectangle $(56,57)$ contains the target $(57,55)$ after transposition. The endpoint $j=56$ still needs further work.

### Closing the remaining roots

For every surviving $(i,j)$ form $X=(i,b-j)$ and $Y=(N-i,j)$. Both are nonempty here. Pair their local eight-test cut lists. A pair is discarded if the combined mixed child fails a seven-test column, or if both relative orientations violate a pure-child bound. For every other pair recursively refute its mixed child at depth seven. This child is identical for both orientations. This suffices to show that the first reply 1 precludes a solution. A single excluded rectangle among the four first products already precludes a solution for each earlier root.

| Count in the primary replay | $113\times80$ | $99\times92$ |
|---|---:|---:|
| Complement representatives | 4,617 | 4,650 |
| Passing the area test alone | 1,692 | 1,658 |
| Passing the singleton tests | 270 | 265 |
| Local second-cut products before checking alignment | 25,152,716 | 24,227,820 |
| Roots needing depth-seven recursion | 47 | 19 |
| Distinct depth-seven mixed obligations from these roots | 1,254 | 166 |
| Unresolved representatives | **0** | **0** |

The area row is a separate count from Lemma 5. For each root the actual singleton survivors agree exactly with (3). The final row is obtained by executing the finite recursion with the supplied integers. Lemma 7 now excludes both immediate successors. The witnesses and Lemma 2 complete Theorem 1. $\square$

## 6. Independent computations and what they test

### Directed cuts and unrounded budgets

[Directed.cs](src/Directed.cs) keeps every directed local cut and uses a triangular shape index. The catalogue includes units. It uses the same mathematical directions and a different algorithm to join cuts.

For one lift, keep the total costs in $f$ on the three answers separate. Their budgets are $U,V,U$ with $U=C\sum_j\alpha_j$ and $V=2C\sum_j\beta_j$. Let $L$ be the sum over components of their minimum unrounded *total* costs. A negative $\Delta=2U+V-L$ excludes the state. Otherwise every successful test leaves a nonnegative unused amount on each answer, and their sum is at most $\Delta$. Thus for a remaining pure budget $z$ the matching tail must cost between $z-\Delta$ and $z$ on that axis. The two pure axes are indexed in buckets of width

$$
 \max(\Delta+1,\lfloor U/512\rfloor+1).
$$

Each interval meets at most the current and preceding buckets. Every stored entry in these buckets is examined against all three residual budgets and the child columns. Sorted prefixes are dropped only if even the cheapest remaining completion exceeds a necessary bound. Arithmetic is checked for overflow.

| Directed count | $113\times80$ | $99\times92$ |
|---|---:|---:|
| All first queries | 9,234 | 9,300 |
| Fail on reply 0 / 2 / part of 1 | 2,729 / 2,729 / 3,236 | 2,756 / 2,756 / 3,258 |
| Remaining first queries | 540 | 530 |
| Raw second products on these queries | 2,883,572,392 | 2,873,980,940 |
| Products after local checks | 203,515,684 | 199,176,408 |
| First queries needing recursion | 94 | 38 |
| Depth-seven calls at the root, with repetitions | 5,376 | 664 |
| Distinct mixed states | 1,254 | 166 |
| Unresolved | **0** | **0** |

The raw product for one first query is $(i+1)(b-j+1)(N-i+1)(j+1)$. Symmetries and repeated states prevent a universal conversion factor for later columns. For each primary representative we compare the rejection stage and the **set of sorted four-slot grandchildren** against each of its two directed preimages. Within each multiset repetitions are retained. Across equal multisets the two algorithms may visit different numbers of copies. Each trace is also checked against its own multiplicities. The comparison includes every first query. It is stronger than matching totals and still leaves each program responsible for its own recursion.

### Compact exclusion pages

[sweep.cpp](src/sweep.cpp) recomputes a smaller table bounded by $(77,61)$. It handles the two roots separately, with 8 and 15 shared auxiliary targets at depths six and seven. The depth-eight list has 15 or 10 targets as above. It may provisionally use a singleton exclusion by recording every unresolved mixed child as a required obligation at a strictly smaller depth. It can return success only after discharging all obligations in descending order. The dependency becomes well-founded when read from the verified bottom upward. A routing hint may decline an optional child. Some other child must then be refuted.

Two techniques limit the enumeration. First, sort shapes by decreasing $128x+y$. For two sorted equal-length lists, coordinatewise containment in the respective positions gives an explicit subgraph embedding. A smaller refuted state covers a larger one. This sufficient test need not find every embedding. The program checks the actual coordinates of every proposed domination. Second, split a tuple of cuts into a prefix and a tail. Use the same three budgets as above. In the indexed variant activate tails satisfying the first pure residual and sort by the second pure cost. A segment can be skipped when its smallest second cost or its least active mixed cost exceeds the corresponding budget. The streamed variant scans the interval from the first residual minus $\Delta$ to that residual. Each surviving combination must lose at least one reply. The four-test endgame again uses the exact three-test catalogue.

| Remaining tests | 80 pending → retained | 92 pending → retained | Shared retained states | Distinct union |
|---:|---:|---:|---:|---:|
| 7 | 1,579 → 1,571 | 373 → 365 | 199 | 1,737 |
| 6 | 123,600 → 36,451 | 6,329 → 5,057 | 2,469 | 39,039 |
| 5 | 10,709 → 2,703 | 1,578 → 1,131 | 836 | 2,998 |

The 1,254 and 166 primary mixed states originating at the two roots have **empty intersection**. The compact pages include obligations arising from auxiliary proofs and remove dominated states. Their intersections show where work is shared lower down. In particular the larger depth-six page set for $b=80$ cannot be predicted from first-cut counts alone. The largest directed obligation count for a representative is 216 on $(63,49)$ for $b=80$ and 68 on $(56,56)$ for $b=92$. [The measurement script](src/study.py) reconstructs the profiles, checks each surviving interval, and compares the actual sets.

### Arithmetic and scope

The coefficient file has 50, 46, 65, 63 and 68 columns at depths 3 through 7. The base entries are at most $10^9$, hence each scaling product is at most $10^{17}$. A base sum has at most 27 terms. The bound $2S\le30{,}000{,}000$ and individual weights at most $C$ give $f(t)\le6\cdot10^{15}$. Even eight unrounded totals fit in 64 bits. A mixed column sum on at most 16 child rectangles is bounded by $16C$ and fits in 32 unsigned bits. The checks make no floating-point proof decisions. The [protocol](REPRODUCE.md) gives the exact row and trace encodings.

The restriction, unit, area, lift, slack and adjacent-endpoint lemmas apply at other budgets and shore sizes. The finite certificate is specialized to depth nine. Additional roots would require a valid witness, suitable table ranges, new proofs for any auxiliary exclusions, and elimination of every surviving joint cut. The limit on recursive arity is a limit on the proof search. It never rules out a state. The two roots are incomparable by containment. Together they establish two entries, leaving the rest of the ninth frontier outside this result.

## 7. Formal statements and computational premises

The development uses Lean 4.24.0 with the bundled libraries. A query is a pair of membership functions, a plan branches on the sum, and `Separates` is injectivity of the trace on the labelled edge relation. The [recorded run](evidence/lean.txt) lists source checksums, all 65 axiom reports, evaluator diagnostics and parser counts.

* [Basis](formal/Basis.lean) proves the first-test equivalence for labelled graphs, the necessary split condition for embedded lists of rectangles, restriction, capacity, Lemmas 2, 5 and 6, and the reduction to singleton and two-component obligations. Its `Embeds` permits edge-disjoint rectangles sharing vertices. Every successful labelled query supplies a joint cut. Only this direction is needed for rejection. The exact equivalence in Lemma 3 uses vertex disjointness.
* [Boundaries](formal/Boundaries.lean) checks both nine-test trees by kernel reduction. `exact112` and `exact98` give the two exact positive depths. `no_eight113`, `upper113`, `no_eight99` and `upper99` bound each adjacent depth between nine and ten. `Problem.result_if` requires exclusion of the singleton blockers and a failing reply for every directed second cut in the proposed rows. The mask reader constructs closed terms. File parsing and provenance remain outside these mathematical statements.
* [Sieve](formal/Sieve.lean) supplies a separate, weaker pruning argument. `Narrow.corners4` excludes $(16,2),(13,3),(11,4)$ at four tests. `Narrow.fixed5` excludes $(28,3),(25,4)$ at five. The theorem `result_from_seven` still needs both types of seven-test obligations. Its evaluator reports 7,104 and 3,845 joint cuts respectively. These counts describe the sieve's own price system.
* [Routing](formal/Routing.lean) builds a sound finite checker from raw nonnegative directions and proposed pages. Theorems include the depth-two inventory, the depth-three exclusion test, price normalization, propagation, containment and validity of the page recursion. It uses directed choices, functional checks and its own choice of budgets. `fromReport` specializes to both advertised targets.

In particular, the type of `fromReport92` is

```lean
{ s : String } → QGT.Routes.replay QGT.batch92 s = true →
  QGT.Exact 10 99 92 ∧ QGT.Boundary 9 92 98
```

There is an analogous implication `fromReport80`. The antecedent requires mathematical validation of all relevant cuts and states. [ReadPages.lean](formal/ReadPages.lean) runs the actual parser on the reports and counts rows. Neither parsing, an evaluator diagnostic, nor a successful external program establishes that antecedent in Lean. **Full concrete evaluation of both replay premises and a proof relating the native implementations to Lean remain open.** Theorem 1 uses the external integer executions described in §§5–6. No optimizer, earlier negative table, archived CSV, or downloaded witness is a premise of the offline run.

## 8. Paired measurements

The following measurements compare the archived programs to the joint run using the same compiler flags. The archived column sums two processes on their respective roots. The new primary and directed implementations each take both roots in one process. Compact pages remain separate by root. The checks compare the root totals of the two primary programs, every directed CSV row after newline normalization, and sorted compact page rows via SHA-256. All three comparisons matched.

| Quantity | Archived pair | Joint run |
|---|---:|---:|
| Primary depth-eight local cuts stored, summed over builds | 2,344,281 | 1,182,300 |
| Directed depth-eight local cuts stored, summed over builds | 4,717,072 | 2,378,849 |
| Primary depth-six prefix visits | 528,427,352 | 277,078,971 |
| Directed depth-six distinct cache entries, summed over runs | 132,745 | 127,206 |
| Primary elapsed seconds | 44.328 | 41.859 |
| Directed elapsed seconds | 174.587 | 157.721 |
| Compact elapsed seconds | 26.683 | 32.067 |

These are single observations on Windows with MinGW GCC 6.3.0, C++14 `-O3`, Python 3.12.5 and 64-bit .NET Framework `/checked+ /optimize+`. Compilation time is excluded. Other processes were active. The operation counts quantify reuse more directly than wall time. In particular the compact runs use the same local searches and show no measured speedup. The [measurement record](evidence/comparison.json) includes the per-run quantities. See [reproduction](REPRODUCE.md) for commands and expected outputs.
