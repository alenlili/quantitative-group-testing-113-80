# 矩形并自适应寻边的精确阈值

[中文论文](paper-zh.pdf) · [中文 LaTeX](paper-zh.tex) · [English paper](paper-en.pdf) · [English LaTeX](paper-en.tex) · [来源与版本](SOURCES.md) · [校验清单](SHA256SUMS)

**研究预印稿 M3，2026 年 12 月 30 日。** 两份论文均含完整证明。项目内部审查已完成，未经外部学术同行评审。

已知图为任意有限个顶点不交的完全二分图之并，整张图只有一条未知边。每问选取一个顶点集，得到其中的未知边端点数。记 $D_k^{\mathrm{rect}}$ 为最大整数 $D$，使所有总边数至多 $3^k$、每个分量至多 $D$ 条边的这类图，都有确定性自适应策略在最坏情形至多 $k$ 问内确定未知边。

**定理 1** 证明，对每个整数 $k\ge100$，

$$
D_k^{\mathrm{rect}}=\left\lfloor\frac{3^k-1}{2^k-1}\right\rfloor .
$$

允许总边数恰为 $3^k$，分量数、形状和重数都可随 $k$ 变化。100 是证明给出的充分起点，最小起点未确定。结论限于上述矩形并。

## 证明导读

令 $N_t=3^t,\ n_t=2^t,\ q_t=N_t/n_t$，并记 $B_2=4,\ B_t=\lfloor q_t\rfloor+3$（$t\ge3$）。称一侧只有一个顶点的分量为星，长度即其边数。回答 0 和 2 称为纯回答。

| 正文 | 核心步骤 |
|---|---|
| 第 1 节 | 一颗星至多实现一条全纯串。将 $N_k$ 条边尽量均分到 $n_k-1$ 颗星，最大星长是阈值加一。反向先补单边到满容量，精确取整保证至少 $n_k$ 个分量。 |
| 引理 2，式 (4) | 剩 $t$ 问时保持 $N_t$ 条边、至少 $n_t$ 个非空分量、最大面积至多 $B_t$。每组用一问或两问，使每个存活块的短侧至多为原短侧的一半向上取整，并按实际问数更新条件。 |
| 第 3 节，引理 3 | 星边总数 $S\ge100B_t^2$ 时，由星补齐纯计数。先按数量确定方向，再分配边数。首答混合即可结束本组。首答纯时，第二问选取面积从小到大排列的最短达标前缀，以保持分量数。 |
| 第 4 节 | $S<100B_t^2$ 时，用短侧相同的非星消除两个纯计数之差，再用五份同形矩形同时调高两个计数。第二问用指定单边精确补齐，所有组末面积至多 $q_{t-2}$。 |
| 引理 4，第 6 节 | 反复归约，至多 $\lceil\log_2\sqrt{B_k}\rceil$ 组即到星形森林，剩余至少 39 问。星形引理通过整数区间同时控制三个后继的星数和星长。 |

## 离线复验

完整解压，进入含本说明的目录。使用 Python 3.10 或更高版本，标准库即可，须开启断言。

~~~sh
python -B verification/verify.py
~~~

[入口](verification/verify.py) 重算所有有限检查，比较 [预期摘要](verification/results.json)，退出码为 0 且末行为 `OK` 即通过。无须访问网络、仓库、旧版文件或 TeX 环境。按脚本位置定位摘要，复验不写入交付目录。保留原始换行后，在有 GNU coreutils 的系统上可用下面的命令另核文件摘要。

~~~sh
sha256sum -c SHA256SUMS
~~~

### 有限检查的范围

- [局部核验](verification/local.py) 对短侧 1 至 8、长侧不小于短侧且不超过 10 的所有选点数，按带标号顶点重建三个回答的连通分量，共 2,034 种检测。另查 12,096 例五份组、8,835 例批量取补及 573,962 组计数取整。上界整数恒等式核到 $k=4096$，式 (5) 从 39 起、式 (6) 从 40 起、式 (18) 的组数和预算从 100 起均核到 4096。
- [构造输入](verification/cases.py) 包括引理 3 在总长恰为 $25B_u^2$ 时的 30 个端点组合，以及在 $t=40,41,100,101,256$ 各 17 个单组样本。单组样本满足式 (4)，其中的内部状态允许面积达到 $B_t$，不要求都由阈值根输入产生。覆盖分流点 $100B_t^2$ 及其两侧相邻整数、恰 $n_t$ 个分量、全星、无星、同短侧但长侧不同的预留分量和指定单边调节。
- [查询记录](verification/queries.py) 按长侧、短侧、组首短侧、类别和整数重数表示分量。对每问记录实际选取点数，另按两侧顶点是否入选重建全部非空积并核对消耗和输出。[第 3 节](verification/many.py) 有 50 组，每组 7 个末节点，其中前缀目标超过可用面积 5 次。[第 4 节](verification/few.py) 有 35 组，每组 9 个末节点，其中用同短侧补差 16 次，调高五份组 34 次。共核对 665 个组末节点。
- 另从满足原阈值的 $k=100,101$ 样本沿 6 条选定历史走到单边，其中一条从补单边的图出发。共跨 178 组，核对这些组全部 1,506 个组末节点。进入星形阶段后用[压缩递推](verification/forest.py) 继续 288 步，每步核对三个后继。摘要中点号分隔各组回答，星形阶段的回答串另列。未展开整棵百问决策树。
- [星形核验](verification/check_stars.py) 调用[逐星分配](verification/star_cut.py)。一至四问的合格满容量星长列表分别有 2、15、743、436,871 种。一至三问重放整树，四问穷举只查首问及三个后继。另取 739 个补边样本和四至十问每个预算各 4 个完整树样本。合计重放 1,527 棵完整树、196,106 个查询节点、393,739 条逐边路径，计入重复实例。

程序核对有限实例和算术关系。定理对所有 $k\ge100$、所有合格输入和全部回答历史的断言由书面证明给出。未作 Lean 形式化。

## 复编

把两份独立 TeX 源文件放在新的空目录。使用 Tectonic，或对每种语言运行两遍 XeLaTeX。中文稿用 ctexart 和 Fandol，参考文献已写入两个源文件。首次配置排版环境可能需要联网获取 TeX 资源。

~~~sh
tectonic paper-zh.tex
tectonic paper-en.tex
~~~

交付的中文 PDF 还为三种 Fandol 字体补入了 ToUnicode 映射。需要重现时，将[辅助脚本](typesetting/embed_cjk.py) 复制到复编目录，使用 pypdf 6.21.4 和 pdfminer.six 20251230 另行执行

~~~sh
python embed_cjk.py paper-zh.pdf paper-zh-mapped.pdf
~~~

映射前后页面内容流和逐页渲染已比对。编译环境为 Tectonic 0.17.0+20260731，设置 `SOURCE_DATE_EPOCH=1798599600`。时间戳、字体和工具版本都可能影响复编 PDF 的字节摘要，精确公式以 TeX 为准。

## English guide

[Theorem 1](paper-en.pdf) determines the exact largest component bound for all integer budgets $k\ge100$. The graph may be any prescribed vertex-disjoint union of complete bipartite graphs with at most $3^k$ edges, including equality. The entire graph contains one hidden edge. Each adaptive query counts its endpoints in a chosen vertex set. The strategy is deterministic and takes at most $k$ queries in the worst case. The starting budget is sufficient and has not been optimized.

Run `python -B verification/verify.py` from the unpacked directory with Python 3.10 or later and assertions enabled. Only the standard library is needed. The program compares its results with [the stored summary](verification/results.json). It checks 85 blocks with 665 endpoints, six selected root-to-leaf histories and 1,527 full small star trees, in addition to local and arithmetic checks. The large trees are sampled. The general guarantee rests on the self-contained proof. Compile the [standalone source](paper-en.tex) with Tectonic or run XeLaTeX twice. This research preprint has not undergone external peer review.
