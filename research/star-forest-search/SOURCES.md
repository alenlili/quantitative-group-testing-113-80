# 来源、归属与证明依赖 / Sources, attribution and proof dependencies

[中文论文](paper-zh.pdf) · [English paper](paper-en.pdf) · [复验与编译 / Reproduction](README.md)

论文各语言版本均用以下编号，页码按所链 PDF。本文分别处理单个输入的精确证书、整类输入的联合容量和临界支撑上的数值检查。文末列明各结论间的依赖。

Numbering agrees with both language versions. Page numbers refer to the linked PDFs. We distinguish certificates for individual inputs, joint capacities for classes of inputs and numerical tests at the critical support. A dependency guide follows the sources.

## [1] Martin Aigner

[Search problems on graphs](https://www.sciencedirect.com/science/article/pii/0166218X86900260), *Discrete Applied Mathematics* **14** (1986), 215–230. [DOI](https://doi.org/10.1016/0166-218X%2886%2990026-0).

寻边的端点计数模型见摘要。星形森林的规范列与前缀必要条件沿用 [2] 的历史归属，见其第 1 页及对 *Combinatorial Search* (1988) 第 3.3 节的引用。本文第 2 节用纯位置集重证所需性质。

The abstract describes endpoint-count search. Attribution of the canonical sequence and necessary prefix bounds follows [2], page 1 and its reference to Section 3.3 of *Combinatorial Search* (1988). Section 2 here proves the required properties using sets of pure positions.

## [2] Fedor Karpelevitch

[Aigner’s majorization conjecture in quantitative group testing: counterexamples and eventual sufficiency for star forests](https://arxiv.org/abs/2609.38284v2), arXiv:2609.38284v2, 6 November 2026.

| 原文 / Location | 本文的使用与差异 / Use and distinction |
|---|---|
| [pp. 1–2](https://arxiv.org/pdf/2609.38284v2#page=1) | 定理 1.1、1.3 给出五问以内的充分性、任意预算的 29 行，以及短预算的较大起点。本文用三行、六七问的 16 行及八九问的 32 行。/ Theorems 1.1 and 1.3 give sufficiency through five tests, 29 rows at any budget and extra small-budget bases. We use three rows, 16 at heights six and seven, and 32 at eight and nine. |
| [pp. 3–5](https://arxiv.org/pdf/2609.38284v2#page=3) | 合法切分、引理 2.1 的回答词实现和规范容量。第 2 节给出显式构造。 / Legal splits, answer-word realization in Lemma 2.1 and canonical capacities. Section 2 gives the construction. |
| [pp. 6–8](https://arxiv.org/pdf/2609.38284v2#page=7) | 引理 2.4、命题 2.5 的完整剪枝与 Hall 条件，以及余图联系。本文用局部交换和反链无环限制展开。第 3 节比较显式表示，不给其他算法作下界。 / Lemma 2.4, complete prunings with Hall's condition in Proposition 2.5 and the cograph connection. Local exchanges and acyclicity on antichains bound expansion here. Section 3 compares specified representations without bounding other algorithms from below. |
| [Section 2.8](https://arxiv.org/pdf/2609.38284v2#page=8) | 满质量回答词与色对称函数。本文第 12.3 节考虑幂的牛顿多面体。 / Full-mass words and the chromatic symmetric function. Section 12.3 here considers Newton polytopes of powers. |
| [pp. 13–14](https://arxiv.org/pdf/2609.38284v2#page=13) | 定理 4.1 的临界外一星反例、较大纯组和交替首问。本文第 13 节允许不同头长及松弛，保留同一批尾标号。第 16 节的第二道短缺为原文小一问的奇预算短缺。 / Theorem 4.1 gives the one-extra-star obstruction, larger pure group and alternating first test. Section 13 here allows variable head length and slack, following the same tail labels. The second shortage in Section 16 is the odd-budget shortage one test lower in [2]. |
| [pp. 15–18](https://arxiv.org/pdf/2609.38284v2#page=15) | 原文定理 1.4、5.1、5.2 及命题 5.3 涵盖长延迟、规范头递推、替换与删边稳定性。本文引理 22–24 分配纯位置集并允许一个保护标号承担损失，定理 25 固定临界支撑。 / Theorems 1.4, 5.1, 5.2 and Proposition 5.3 concern long delays, canonical heads, replacement and stability under deletions. Lemmas 22–24 here allocate position sets and allow one protected label to absorb losses. Theorem 25 fixes the critical support. |
| [p. 18](https://arxiv.org/pdf/2609.38284v2#page=18) | 个体紧凑判据问题与统一支撑猜想 6.1 有别。本文给出结构证书，并保留显式求解成本。 / The individual compactness question and the uniform threshold in Conjecture 6.1 are distinct. This paper gives structural certificates with explicit search costs. |

## [3] 公开支撑定理 / Earlier public preprint on support

[星形森林自适应寻边的精确支撑阈值](https://github.com/alenlili/quantitative-group-testing-113-80/blob/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/paper-zh.pdf) · [The exact support threshold for adaptive edge search in star forests](https://github.com/alenlili/quantitative-group-testing-113-80/blob/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/paper-en.pdf). B1, 30 December 2026, [sources and verification](https://github.com/alenlili/quantitative-group-testing-113-80/tree/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support).

## [3] 的范围与本文的证明 / What changes from [3]

**支撑定理的归属。** 本文定理 8 的等式已经由 [3] 定理 1 证明。旧文第 2–5 节的多树模型、首次纯答合组、单弦归约、两方向、临时自由列、整数化以及换词思想均有沿用。本文给出所需论证，保留旧借量递推和粗界。旧文从 $d=11$ 起归纳五态 $(0),(1,3),(1,4),(2,4),(3,3)$。本证明从 $d=9$ 起同时归纳 $(0),(1,4,5,6),(2,3)$，另得不进入子组依赖的 $(2,2)$。短头仅涉及父层 24 行、每色 12 行。定理 10–12 及附录 A–D 给出周期通用性、三方向表的四个精确面、受限模型的方向数下界、锁定与补偿，以及三条帕斯卡边界。三方向的最小性要求共用方向且逐秩通用。

**Threshold attribution.** The equality in Theorem 8 is already Theorem 1 of [3]. We use the multi-tree formulation, grouping by the first pure answer, chord reduction, two directions, temporary free columns, integralization and word replacement from Sections 2–5 there. We include the necessary arguments, retaining the earlier loan recurrence and crude bound. The earlier induction used five states $(0),(1,3),(1,4),(2,4),(3,3)$ from $d=11$. Here the three states $(0),(1,4,5,6),(2,3)$ start at $d=9$, with $(2,2)$ an additional consequence unused in child dependencies. The head has only 24 parent rows and twelve per colour. Theorems 10–12 and Appendices A–D develop period universality, four exact facets of a three-direction table, a direction lower bound in a restricted model, locking, compensation and three Pascal boundaries. Minimality of three directions requires shared directions and rankwise universality.

**双树应用。** 定理 9 的完整表述未见于 [3]，但旧工具配合升高比较也能得到。偶原预算的一些情形已经由旧 $(3,3)$ 直接给出。具体地，置 $h=2d-3$，旧组一棵高 $h$ 的树作混合子，另增同高纯子一对。在父秩 $j$ 只须用 [3] 第 4.2 节的实际分档值比较下式，$z$ 是旧组该秩权。

$$
\binom h{j-1}+2c_{d-1,1,j-1}\le z.
$$

$d\ge11$ 从 $(h,h)$ 起，$z=2\binom hj$。$d=9,10$ 从旧 `base11.json` 第 31、38 项 $(h+1,h)$ 起，$z=\binom hj+\binom{h+1}j$。第二次升高只增加旧权。再用半支撑单树充分性升高，低树由旧借量上界吸收。这里只说明应用的归属。本文定理 9 的证明使用本包三态和第四组，不需要复验旧分档比较。

**Two-tree application.** The full statement of Theorem 9 is absent from [3] but can also be obtained from its tools with an extra lifting comparison. Some even original budgets already follow directly from the old $(3,3)$. Put $h=2d-3$. Keep a height-$h$ tree as the mixed child and add a pure pair of the same height. The comparison above uses the actual tiers in Section 4.2 of [3] and the previous group weight $z$ at parent rank $j$. For $d\ge11$ start with $(h,h)$ and $z=2\binom hj$. For $d=9,10$ start with entries 31 and 38 of the earlier `base11.json`, heights $(h+1,h)$ and $z=\binom hj+\binom{h+1}j$. A second lift increases the old weight. Lift further by single-tree sufficiency at half support and absorb low trees by the earlier loan bound. This comparison concerns attribution. Our proof uses the three states and fourth group supplied here and does not rely on replaying the old tier comparison.

### 复用数据 / Reused data

下表路径相对于 [3] 的[核验目录](https://github.com/alenlili/quantitative-group-testing-113-80/tree/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/verification)。记录序号从 1 起。/ Paths refer to the [verification directory](https://github.com/alenlili/quantitative-group-testing-113-80/tree/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/verification) of [3]. Record numbering starts at one.

| 原文件 / File | 使用部分 / Portion used |
|---|---|
| `src/check_balanced.py` | [heads.py](verification/allocation/heads.py) 保留六行、十二行的三组半集和后缀剪枝 / three half-set cases on six and twelve rows with suffix pruning |
| `src/ten.py` | `first`、`mask1` 对应 / for $d=5$, $(10)$ |
| `data/twelve.json` | 1, 2, 5 |
| `data/fourteen.json` | 1, 6 |
| `data/sixteen.json` | 全四项 / all four |
| `data/base11.json` | $d=5$ · $(6,6),(8,7,5),(8,7,7),(9,6,6,5),(9,7)$ · $d=6$ · $(10,9),(11,8,7),(11,9)$ · $d=7$ · $(12,11),(13,10)$ · $d=8$ · $(14,13),(15,12)$ |

共 22 条输入，统一字段见 [seeds.json](verification/allocation/seeds.json)。附录 C 用相邻互补行对、多个秩的前缀和、同码端点消去及颜色计数细化重新核验。无需旧流结果、搜索软件或外部文件。

The 22 allocation inputs share one format in [seeds.json](verification/allocation/seeds.json). Appendix C checks them afresh by complementary pairs, multi-rank prefix sums, elimination of matching endpoints and refined colour counts. No old flow result, search software or external file is required for replay.

## [4] Pavle V. M. Blagojević, Florian Frick and Günter M. Ziegler

[Barycenters of polytope skeleta and counterexamples to the Topological Tverberg Conjecture, via constraints](https://arxiv.org/abs/1510.07984v2), arXiv:1510.07984v2, 20 February 2019. [Theorem 2.1, p. 2](https://arxiv.org/pdf/1510.07984v2#page=2).

命题 19 的上界用 Dobbins 骨架重心定理的 $k=1,r=m$ 情形。若维数至多 $m$，任一点可写成 $m$ 个位于边或顶点上的点的等权平均。将边点整数化后用引理 3。固定行数的结论再配合合并最小两行，得到全支撑上界。定理 16 的归纳起点由配对和二元线性函数构造。

The upper bound in Proposition 19 uses Dobbins' skeleton barycenter theorem with $k=1,r=m$. In dimension at most $m$, each point is an average of $m$ points on edges or vertices. After integralization we use Lemma 3. Merging the two smallest rows extends the fixed-row result to arbitrary support. Theorem 16 instead starts by pairing rows and using binary linear functionals.

## [5]–[7] 算法背景 / Algorithmic background

* **[5]** Andreas Björklund, Thore Husfeldt, Petteri Kaski and Mikko Koivisto. [Fourier meets Möbius: fast subset convolution](https://arxiv.org/pdf/cs/0611101#page=5), Sections 2.3–2.4. 式 (4.3) 使用已知分秩乘积与容斥，费用可用次数表示。式 (4.4) 按实际原子删除次序计数。 / Equation (4.3) uses the known ranked product with inclusion–exclusion and costs encoded by degree. Equation (4.4) counts orders of actual atom deletions.
* **[6]** Cédric Bentz. [Weighted and locally bounded list-colorings in split graphs, cographs, and partial k-trees](https://arxiv.org/pdf/1709.05000v2#page=14), Theorem 8. 余树的并与连接节点上递推计数状态已有先例。 / Bentz uses recurrences for count vectors at union and join nodes of cotrees.
* **[7]** Holger Dell, Thore Husfeldt and Amir Nikabadi. [Counting equitable k-colorings in graphs of bounded clique-width](https://arxiv.org/pdf/2606.27159#page=2), Theorem 1.1. 相关的均衡着色工作，不据此推断本图族的求解下界。 / Related work on equitable colouring. It supplies no hardness claim here.

另见 Joris van der Hoeven, Romain Lebreton and Éric Schost, [Structured FFT and TFT: symmetric and lattice polynomials](https://www.texmacs.org/joris/symtft/symtft.html)。按置换对称性复用变换有更一般的背景。这里在同一子分拆域对整行和单边分别做精确整数变换，并保留标记费用及标号恢复。未作排他优先权断言。

For additional context on symmetry in transforms see the preceding article. Here two exact integer transforms, on whole rows and on individual edges, share one subpartition domain with mark costs and labelled recovery. No exclusive priority is asserted.

## 依赖与增量 / Logical dependencies and scope

- **个体输入。** [2] 命题 2.5 已给出完整剪枝的精确刻画。本文引理 3 包含任意严格槽差的交换与双份表，引理 4 给非规范极大点的双向交换对。选取同一实现排除任意反链的交换环，才得到定理 1 的标记界。命题 6、定理 7 的式 (4.1) 和定理 20 在非空尾部的必要性均独立于本文定理 8 的计算部分。第 17 节的显式正证可直接核查。
- **Individual inputs.** Proposition 2.5 of [2] already gives an exact pruning characterization. Lemma 3 here addresses arbitrary strict slot gaps and doubled tables, and Lemma 4 gives reversible pairs at noncanonical maximal points. Excluding exchange cycles on every antichain in one realization yields the mark bound in Theorem 1. Proposition 6, bound (4.1) of Theorem 7 and necessity in Theorem 20 on nonempty tails are independent of the computations for Theorem 8. The explicit positive certificates in Section 17 can be checked directly.

- **借用阈值的位置。** 定理 8 说明推论 2 何以临界，支持第 4.4 节另外给出的大预算前缀捷径，在第 13 节保证删去最短行后的其余 $2h$ 行可解，在第 15 节给出 $h+1$ 行保护组的存在性。这用在定理 20 的充分方向、推论 21 的修复上界和定理 25 的正向修复。定理 25 的两轮分离本身不靠该充分性。保护组存在与实际取得策略仍有成本差别。
- **Uses of the threshold.** Theorem 8 identifies the support in Corollary 2 as critical. It gives the separate large-budget shortcut in Section 4.4, supplies the remaining $2h$ rows after removing a shortest row in Section 13 and guarantees a protected group of $h+1$ rows in Section 15. This enters sufficiency in Theorem 20, the repair bound in Corollary 21 and the positive repair in Theorem 25. The two-round separation itself is independent of that sufficiency. Producing the protected strategy has its own cost.

- **树数增长。** 定理 16、推论 17 使用最高档打折、前两对子树重分和较早切口补偿。对推论 17 式 (12.2) 的增长族，$u=2d-k\to\infty$，$u\le d/200$，$r=\lceil.49u\rceil$，故 $2^r\binom kd/\binom{2d}d\le2^{r-u}\to0$，旧文的有界缺口核心无法直接覆盖这个族。定理 16 用已经独立证明的对角线。反向界中，[2] 定理 5.1 给出单树递推，命题 18 再作整数配对，命题 19 的上界另用 [4]。尚有中间重数的缺口。
- **Growing multiplicity.** Theorem 16 and Corollary 17 discount the top level, redistribute the first two pairs and compensate at an earlier cut. For the growing family in (12.2) of Corollary 17, take $u=2d-k\to\infty$, $u\le d/200$ and $r=\lceil.49u\rceil$. Then $2^r\binom kd/\binom{2d}d\le2^{r-u}\to0$, beyond direct use of the earlier bounded-deficit cores. Theorem 16 uses the independently established diagonal. For converse bounds, Theorem 5.1 of [2] gives the single-tree recurrence. Proposition 18 uses integer pair counts, and Proposition 19 also uses [4] for its upper bound. Gaps remain at intermediate multiplicities.

相关模型另见 Fedor Karpelevitch, [Quantitative group testing with a fixed shore: sharp asymptotics and exact formulas](https://arxiv.org/abs/2611.09076v2)，[第 2.2 节](https://arxiv.org/pdf/2611.09076v2#page=3)与[补充材料 S6](https://arxiv.org/pdf/2611.09076v2#page=16)。星形延续与反馈信道的关系仅供比较。上游结论按所引版本使用，未重跑第三方全部证书，不主张排他优先权。

The fixed-shore paper above, Section 2.2 and supplement S6, provides comparisons on star continuations and feedback channels. We use upstream theorems as cited, without replaying all third-party certificates or asserting exclusive priority.

## 材料范围 / Material scope

验证程序和示例表随本文提供。[中文检索映射工具](typesetting/embed_cjk.py)沿用 [3] 同仓库的[排版脚本](https://github.com/alenlili/quantitative-group-testing-113-80/blob/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/typesetting/embed_cjk.py)。本包不分发第三方论文、上游证据压缩包、外部程序库或编译器，不新增仓库统一许可声明。

The checks and sample allocation accompany this paper. The [Chinese text mapping helper](typesetting/embed_cjk.py) is the [typesetting script](https://github.com/alenlili/quantitative-group-testing-113-80/blob/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/typesetting/embed_cjk.py) from [3] in the same repository. No third-party papers, upstream evidence archives, external libraries or compilers are redistributed, and no new repository-wide licence is asserted.
