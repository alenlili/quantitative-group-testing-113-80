# A compact replay for 113 × 80 / 九次下界的紧凑复验

[Problem and sources](README.md) · [原命题与来源](README.zh-CN.md) · [Base Lean model / 基础形式化](FORMAL.md) · [Earlier sieve / 先前筛选](LOWER.md)

Each batch has one defective. Every test returns the **sum** of the two membership indicators. Later tests may depend on all previous counts. The lower-bound claim is **M(K_113,80) > 9**. Together with the witnesses checked in [Tests113.lean](Tests113.lean), it gives M(K_113,80) = 10 and n(9,80) = 112.

* [Sweep113.cpp](Sweep113.cpp) completes a separate integer replay of the lower bound using [coeff.txt](coeff.txt) and [Route113.txt](Route113.txt). It regenerates every obligation. No truth values or earlier verifier caches are inputs.
* [Routing113.lean](Routing113.lean) proves a finite checker sound, including the construction of prices from raw integers. Its theorem `QGT.Routes.fromReport` takes `replay report = true`. The concrete large evaluation of this premise remains open in Lean. The C++ program and its equivalence to the Lean checker are outside the kernel.

两批样本各有一个次品。每次任选测试子集，返回其中次品总数 0、1 或 2，下一次选择可依赖所有历史回答。这里排除 113 × 80 的全部九次自适应方案。结合基础文件验证的正例，可得最坏次数为 10，且 n(9,80) = 112。

* C++ 使用原整数系数和一个小型分支提示文件，独立复验完整下界，不读取已有验证器的缓存。
* Lean 证明了从整数生成价格和检查有限状态的健全性。`fromReport` 仍要求具体报告满足 `replay report = true`。这一步的完整大规模求值尚未在 Lean 中完成。内核未验证 C++ 源码或两个实现的等价性。

## Run the complete integer replay / 完整整数复验

Run at the repository root with a C++14 compiler. The test build used GCC 6.3.0 and the standard library. Only the three files in these commands are needed. Use the executable path `./Sweep113` on Unix and `.\Sweep113.exe` in PowerShell.

在仓库根目录执行。只需下列三个文件和支持 C++14 的编译器。程序单线程运行，正常退出码为零。若要导出给 Lean 参考检查器的状态，使用最后一条命令。两次执行任选其一。

~~~sh
g++ -std=c++14 -O3 -Wall -Wextra -pedantic Sweep113.cpp -o Sweep113
./Sweep113 coeff.txt Route113.txt
./Sweep113 coeff.txt Route113.txt --pages > report.txt
~~~

~~~powershell
g++ -std=c++14 -O3 -Wall -Wextra -pedantic Sweep113.cpp -o Sweep113.exe
.\Sweep113.exe coeff.txt Route113.txt
.\Sweep113.exe coeff.txt Route113.txt --pages | Set-Content -Encoding ascii report.txt
~~~

Check the final line `PASS K(113,80) > 9` and exit status zero. A failure or interrupted run gives no conclusion. Timing fields vary. The following counts provide a cross-check. Each page row contains one retained mixed state.

核对末行 `PASS K(113,80) > 9` 和退出码。中断或失败时不能据此判断可行性。时间字段因机器而异。下表每层最后一列为可选输出的状态行数。

| Tests left / 剩余次数 | Pending mixed states / 原待证状态 | Minimal states / 保留状态 |
| ---: | ---: | ---: |
| 7 | 1579 | 1571 |
| 6 | 123600 | 36451 |
| 5 | 10709 | 2703 |

## Check the formal results / 内核复验

Use [Lean 4.24.0](https://github.com/leanprover/lean4/releases/tag/v4.24.0) with its bundled libraries. Start with `Tests113.lean`, `block.txt`, `neighbor112.txt`, `coeff.txt` and `Routing113.lean`. The first command builds the basis. Keep the leading `./` on the last source path so `include_str` can locate the coefficient file. No C++ executable, report file or Sieve module is needed for these theorems.

在仓库根目录准备 `Tests113.lean`、`block.txt`, `neighbor112.txt`、`coeff.txt` 和 `Routing113.lean`，使用 Lean 4.24.0 自带库。保留最后一行的 `./` 以便定位该源文件旁的系数文件。内核检查本身不依赖 C++、导出报告或先前的 Sieve 模块。

~~~sh
lean -j1 -o Tests113.olean Tests113.lean
LEAN_PATH=. lean -j1 ./Routing113.lean
~~~

~~~powershell
lean -j1 -o Tests113.olean Tests113.lean
$env:LEAN_PATH = "."
lean -j1 ./Routing113.lean
~~~

Expect exit status zero. Selected output follows. The two catalogue diagnostics and the list of 50 denominators come from `#eval`. The inventory equality at depth two and the concrete covering of the depth-eight singleton targets use `decide +kernel`.

正常退出码为零。以下是部分输出。目录大小、方向数以及 50 个分母是解释器实测。两次目录的完整计数向量表和八次单矩形目标覆盖由内核直接计算。

~~~text
'QGT.Routes.walls_cover' does not depend on any axioms
'QGT.Routes.two_test_vectors' does not depend on any axioms
'QGT.Routes.fromReport' depends on axioms: [propext, Classical.choice, Quot.sound]
catalogues 2 22 5616
directions 50 46 65 63 68
~~~

## Why all strategies are covered / 为什么没有漏掉自适应方案

1. A candidate pair is an edge in a bipartite graph. A cut of an a × b rectangle chooses i and j vertices on the two shores. With u = a − i and v = b − j the pure replies give i × j and u × v. Reply one retains **both** i × v and u × j. Any successful plan induces cuts with searchable children. We test this necessary condition even if some simultaneous cuts cannot come from the same query. Complementing the whole test exchanges the pure replies. The program restores both relative orientations for later components.
2. A searchable forest has total area at most 3^k. Each positive side is at most 2^k by fixing the other defective. At depth three the 18 possible shapes follow the basis order. Enumerate nonunit multisets under the area cap and discard an extension only if its answer bins cannot fit the preceding catalogue. For each raw nonnegative price w the denominator is the maximum of the total price plus (27 − area) times w(1,1), with a lower floor of one. Scale by C = 100,000,000 and round down. The 50 actual denominators range from C to C + 8.
3. For later rows, indices below the preceding column count refer to pure prices, and the remaining indices refer to mixed prices. Let a and b be the sums of the pure and mixed coefficients. For each admissible cut, charge both pure children with their coefficients and both mixed components together with twice theirs. Take the minimum over cuts, divide by 2(a+b), round down and cap at C. Each child forest shares a single budget. Summing over a successful cut therefore proves the next price valid. The C++ input bounds give 2(a+b) ≤ 30,000,000. The largest seed scaling product is at most 10^17. Even eight component charges fit in 64 unsigned bits.
4. The root reduction leaves 270 candidate first tests. For each first mixed pair try all admissible joint cuts and both pure alignments. At later levels a selected price row yields three ceilings (aC, aC, 2bC). Split the components into two groups. If the sum of independent minima is m, the slack 2(a+b)C − m bounds every local excess and each unused budget. For a left choice activate right choices whose first cost fits. They are ordered by the second cost. A segment may be skipped if its least second cost or its least active mixed cost exceeds the corresponding residual. A streamed variant bounds the first cost between its residual minus the slack and its residual. Every surviving combination needs at least one impossible reply.
5. A deferred child always has fewer tests left. A singleton exclusion can be used provisionally only because every deferred obligation is checked before success. Nonunit shapes are transposed to longer side first, encoded as 128 times that side plus the shorter side, then sorted in decreasing order. A smaller excluded state of the same length covers a larger one by restriction. The checker confirms the coordinates of every witness located by its bit index. At depth four it tries the three answer bins against the regenerated depth-three catalogue. A child that remains undecided is never counted as a refutation.

1. 候选次品对是二分图中的边。对 a × b 矩形两侧分别选 i、j 个顶点，剩余 u、v 个。回答 2、0 分别留下 i × j、u × v，回答 1 同时留下 i × v 和 u × j。成功策略必诱导三支都可解的切分。即使纳入无法同时实现的额外切分，也只会增加排除难度。整个测试取补会交换纯分支，后续分量仍须恢复两种相对方向。
2. 剩余 k 次时总面积至多 3^k，固定一侧次品可得正面积矩形的每一边至多 2^k。三次层按基础文件的 18 种形状顺序，枚举面积允许的非单位多重集，用上一层目录检查三个回答。每个原始非负方向按总价加上空余面积全填单位矩形的价格取最大值，分母至少为 1。乘一亿后整除。50 个实际分母在一亿和一亿零八之间。
3. 后续行使用从零开始的下标。上一层列数以内的下标给两条纯分支计价，其余下标给混合分支计双倍价格。若两类系数和分别为 a、b，对容许切分取最低总价，除以 2(a+b) 向下取整，再以一亿封顶。每个回答内部共享同一预算，沿可行切分求和即得下一层界。输入上限保证相关整数乘积和八分量累计费用均可由无符号 64 位整数表示。
4. 首测化简留下 270 个候选。首个混合状态的两个矩形须检验联合切分和两种纯分支对齐。后续把分量分成两组，三项预算分别为 aC、aC、2bC。总预算减各分量最低价之和，限制每个分量的额外费用和各项预算的余量。固定左组后，激活第一项费用合格的右组候选，按第二项排序。若整段第二项最低价或已激活的混合费用最低价超过相应余额，才可跳过。流式版本用总余量收紧第一项的下界。每个保留组合都须排除至少一个回答。
5. 待证子问题的剩余次数严格减少。程序在最终通过前必须兑现所有先行使用的单矩形排除。非单位矩形转成长边在前，编码为长边乘 128 加短边，再按码降序排列。同长度的较小不可解状态可以排除逐边更大的状态，位索引选到的每个见证都会再次核对各边。四次层将三个回答装入重建的三次目录，未能排除的分支不能充当证明。

## Reading the data / 数据说明

The 9728-byte route file starts with 113. Each of its depth-five and depth-six sections gives the depth and row count, followed by rows of length and shape codes. An entry can only decline a proposed child whose coordinates are bounded by it. The program must then find another refutation or fail. No assertion of feasibility is made. The optional output lines `page k r₁ … rₙ` use the same codes. The Lean reader ignores diagnostics, adds the fixed single targets and checks the listed obligations against **all** relevant cuts. Its reference implementation uses directed cuts, a fixed budget choice and functional interval minima. It does not reproduce the mutable indexes or the search order. Computing the full `replay` premise would be much more expensive than the diagnostics above.

提示文件共 9728 字节，首行为 113。五次和六次段先给层数、行数，每行再列长度和形状码。若拟选子状态逐边不超过某行，程序可以放弃该分支，但必须找到其他排除依据，否则失败。提示没有可行性含义。可选输出的 `page k r₁ … rₙ` 沿用这些形状码。Lean 忽略诊断行，自行补入固定单矩形目标，参考算法检查有关的全部切分。它采用有向切分、固定预算行和函数式区间最小值。完整求值的代价远大于上述目录诊断，C++ 的可变索引和搜索顺序也不属于内核结论。

The integer directions, target rectangles and provenance follow the [pinned repository version](https://github.com/alenlili/quantitative-group-testing-113-80/tree/d42d356db77725de6cf8ed4d5315c14a65b00c8f) and its [references](README.md), including [Karpelevitch, Table C.1](https://arxiv.org/pdf/2609.38489#page=15). Existing witness credits and terms in [FORMAL.md](FORMAL.md) remain applicable. No witness data is redistributed here.

整数方向、矩形目标及出处沿用上述固定版本和原仓库引文。已有正例的署名和许可见基础说明。本增量不另附正例数据。
