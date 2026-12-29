# A Lean reduction for 113 × 80 / 九次下界的有限化简

[Original statement](https://github.com/alenlili/quantitative-group-testing-113-80/tree/d42d356db77725de6cf8ed4d5315c14a65b00c8f) · [原命题](README.zh-CN.md) · [First proofs / 基础证明](FORMAL.md) · [Sieve113.lean](Sieve113.lean)

`QGT.Sieve.result_from_seven` derives **M(K_113,80) = 10 and n(9,80) = 112** from two sets of seven-test exclusions. The kernel checks the reduction and the pricing rules. The exclusions left by the sieve are open in Lean. The full numerical lower bound still has the separate [published replay](README.md).

`QGT.Sieve.result_from_seven` 把 **M(K_113,80) = 10 和 n(9,80) = 112** 归约到两类剩余的七次排除。内核检查了归约和权重规则。筛后排除在 Lean 中仍是前提，完整数值下界沿用原仓库的独立复验。

## Run / 执行

Use [Lean 4.24.0](https://github.com/leanprover/lean4/releases/tag/v4.24.0) and its bundled libraries. Start at the repository root with `Tests113.lean`, `Sieve113.lean`, `block.txt` and `neighbor112.txt`. The first command builds the import and reads the masks. The second uses only that module and the new source. No search executable, coefficient file, solver or network connection is needed for these two commands.

在仓库根目录准备 `Tests113.lean`、`Sieve113.lean` 和 `block.txt`、`neighbor112.txt`。用 Lean 4.24.0 自带库先编译基础模块，再让 Lean 从当前目录读取该模块。两步都不调用外部搜索程序或求解器，也不读取系数文件。

~~~sh
lean -j1 -o Tests113.olean Tests113.lean
LEAN_PATH=. lean -j1 Sieve113.lean
~~~

PowerShell

~~~powershell
lean -j1 -o Tests113.olean Tests113.lean
$env:LEAN_PATH = "."
lean -j1 Sieve113.lean
~~~

Both commands exit with code 0. The second prints the proved depth-five list, the computed depth-six list and two count vectors in the order of `short` and `candidates`, followed by the lines below. 两条命令正常退出码均为 0。第二步先打印五次、六次辅助排除表，再按 `short` 和 `candidates` 的顺序逐项打印切分数。末尾为

~~~text
Single cuts = 1554, nonempty roots = 122, joint cuts = 7104
'QGT.Sieve.Narrow.fixed5' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.Sieve.layer7_ok' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.Sieve.covered' does not depend on any axioms
'QGT.Sieve.result_from_seven' depends on axioms: [propext, Classical.choice, Quot.sound]
~~~

## Closed exclusions / 内核已证的排除

`Narrow.corners4` rules out 16 × 2, 13 × 3 and 11 × 4 in four tests. **`Narrow.fixed5` rules out 28 × 3 and 25 × 4 in five tests**. These are unconditional theorems. `layer5_ok` uses both five-test exclusions directly. They do not require running the diagnostics.

`Narrow.corners4` 证明 16 × 2、13 × 3、11 × 4 无法在四次内解决。**`Narrow.fixed5` 证明 28 × 3、25 × 4 无法在五次内解决**。`layer5_ok` 直接使用这两个五次排除。它们均由内核无条件检查，不依赖下方的数值输出。

A separate integer argument gives two depth-three price columns with budgets 5 and 7. If the pure branches each have budget A and the mixed branch has budget B, an upper bound of 2A+B holds for any parent prices bounded locally by the sum of these three contributions. `Narrow.inspect_ok` covers every feasible local cut by bounding its largest rectangle. `Narrow.discard5_ok` checks both components together on reply 1. The small closed instances are reduced in the kernel.

独立的整数论证得到三次层预算为 5 和 7 的两列价格。两个纯分支各用预算 A，混合分支用预算 B。只要每个可行局部切分对应的父价格不超过三支贡献之和，就能给父状态预算 2A+B。`Narrow.inspect_ok` 利用最大子矩形的边长和面积界覆盖所有可行局部切分，`Narrow.discard5_ok` 联合检查回答 1 的两个分量。具体小规模排除均经内核归约。

## What remains / 剩余工作

| Obligation / 条件 | Before / 筛前 | After / 筛后 |
| --- | ---: | ---: |
| Single rectangles / 八次单矩形 | 21 | 15 |
| Cuts on these 15 rectangles / 上述 15 个矩形的切分 | 48,316 | 1,554 |
| First tests with joint cases / 有联合切分的首测 | 270 | 122 |
| Directed pairs of second cuts / 两个分量的有向第二次切分组合 | 1,441,786,196 | 7,104 |

The first row uses `covered`, a closed kernel computation, plus transposition and restriction. The remaining counts are diagnostics from `#eval` and elementary counts of the original ranges. They are not premises of the theorem. In row two, requiring the selected first shore to be at least half leaves 24,331 cuts before pricing. For row four the starting count is the sum of `(i+1)(80−j+1)(113−i+1)(j+1)` over `candidates`. These are counts of local choices. They do not measure the work of the original optimized verifier.

第一行利用交换两边、限制样本和内核计算的 `covered`。其余计数来自 `#eval` 与原取值范围的直接计算，不作为任何证明前提。第二行先把第一边选中数限制到至少一半，剩 24,331 个切分，再用权重筛选。第四行起点为对 `candidates` 求和的 `(i+1)(80−j+1)(113−i+1)(j+1)`。这些是局部选择数，原优化程序无须逐一访问。

* `SingleCases` asks for one impossible reply per retained cut. `PairCases` asks for one impossible reply per surviving pair. Each reply must be ruled out with seven tests left. A survivor carries no assertion that a strategy exists. The theorem passes both obligations to `QGT.result_if` through `single_cases`, `reduceSingles` and `pair_cases`.
* `SingleCases` 和 `PairCases` 分别要求对每个保留的切分、每组保留的联合切分，找出至少一个无法用剩余七次测试解决的回答。保留本身不表明有可行策略。这两项通过 `single_cases`、`reduceSingles` 和 `pair_cases` 接回 `QGT.result_if`。

## Why pruning is sound / 筛选依据

A cut selects i of i+u and j of j+v. Replies 0 and 2 leave (u,v) and (i,j). Reply 1 leaves both (i,v) and (u,j). `Fits.step` projects every successful adaptive strategy onto such cuts. For two components, each reply includes both components' contributions. Complementing both cuts together swaps replies 0 and 2 and permutes the mixed parts. Only the first component is normalized. `survive` proves that discarding cuts using the other component's minimum mixed price retains every successful pair. `compatible_ok` checks a joint budget for each reply.

一个切分在两边各取 i 和 j 个，余下 u 和 v 个。回答 0 和 2 分别留下 (u,v) 和 (i,j)，回答 1 同时留下 (i,v) 和 (u,j)。`Fits.step` 覆盖任意成功的自适应策略。两个分量同时取补只会交换两条纯分支，并对混合分量重排，所以只规范化第一个分量。用另一分量的最低混合权重筛选仍保留每个可能成功的联合切分，见 `survive`。三个回答分别使用联合预算，见 `compatible_ok`。

One example in the computed list uses first test (57,26) and mixed rectangles 57 × 54 and 56 × 26. The local selections (33,32) and (10,3) survive together. Selecting at least half of the first shore separately in both components would drop this case. To inspect the list in a copy of the source, append the following lines. 首测 (57,26) 留下 57 × 54 与 56 × 26。局部取样 (33,32) 和 (10,3) 一起通过筛选，要求两个分量各自都选中第一侧至少一半会漏掉它。在源码副本末尾加入以下语句可查看该首测的结果。

~~~lean
open QGT.Sieve
#eval (pairs layer7 rules7.size 113 80 (57,26)).map fun p =>
  (p.1.i, p.1.j, p.2.i, p.2.j)
~~~

For each price column, a feasible forest has total at most C = 100,000,000. At depth one, the starting prices are ⌊C·area/3⌋ and C·⌊area/2⌋. A factor (j,a,b) gives a times the sum of pure prices and 2b times the mixed sum in column j. Divide the sum of contributions by ∑2(a+b), round down and take the minimum over retained cuts, capped at C. Missing columns and zero denominators contribute zero. Unstored shapes stay live with zero prices. `advance_ok` proves this construction for arbitrary nonnegative integer rules. `audit_ok` allows extra exclusions at depth six only when all retained mixed pairs fail a further joint check. `prune_ok` propagates the verified exclusions by restriction and transposition.

对每列权重，可行状态全体分量的权重之和至多为 C = 100,000,000。一次时从 ⌊C·面积/3⌋ 和 C·⌊面积/2⌋ 起步。因子 (j,a,b) 使用第 j 列，以 a 乘两个纯分支的总价，以 2b 乘混合分支总价。各项相加后除以 ∑2(a+b) 向下取整，对保留的切分取最小值并截到 C。缺列或零分母按零计，表外形状保留、权重为零。`advance_ok` 对任意非负整数规则证明该构造。`audit_ok` 只在所有候选混合对均未通过下一步联合检查时，才允许使用六次辅助排除。`prune_ok` 利用限制和转置扩展已证的排除。

## Data and attribution / 数据来源

The formulas at levels two and three are new lifts. Some integer directions were chosen by fitting the published prices. Level-three comments name the corresponding slots, without assuming equality of prices. Levels four through seven use 16, 8, 4 and 3 rows of the [published directions](https://github.com/alenlili/quantitative-group-testing-113-80/blob/d42d356db77725de6cf8ed4d5315c14a65b00c8f/coeff.txt), also in [this snapshot](https://github.com/alenlili/quantitative-group-testing-113-80/blob/d42d356db77725de6cf8ed4d5315c14a65b00c8f/coeff.txt). Comments give zero-based row numbers. With p previous rows in the source file, index h refers to slot h mod p. Find that number in the previous level's comments to recover the new index. Put the coefficient in a for h < p and in b otherwise. At level seven the rows are 55, 58 and 66. No three-test multiset catalogue is imported.

第二、三层按上述公式重新提升，部分方向通过拟合公开价格选取。第三层注释表示对应槽位，不假定价格相等。第四至七层按原 `coeff.txt` 的零基行号各选 16、8、4、3 行。若原上一层有 p 行，取 h 对 p 的余数，在上一层注释中找到它所在的新位置。h 小于 p 时系数填入 a，否则填入 b。第七层用第 55、58、66 行。整个过程无需读入三次多重集目录。原模型、权重方法、相邻策略的引文与许可见 [README](README.md) 和 [FORMAL.md](FORMAL.md)。

The model, prior pricing methods, witness credits and license notices remain in [README](README.md) and [FORMAL.md](FORMAL.md). SHA-256 identifies the inputs used for this replay. File parsing and provenance are outside the kernel statement. 下列 SHA-256 标识复验输入，文件来源与解析不属于内核命题。

* `Tests113.lean` — `54934c000b3bb79359ba06645272887e0a19771e1514115f4c4734bb17fc0cb2`
* `coeff.txt` — `e9e76f03991f0a5850c4b76846ee24af41902c106ad449f5536782030c402428`
