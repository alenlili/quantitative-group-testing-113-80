# 矩形并自适应寻边的满容量阈值

[中文论文](paper-zh.pdf) · [中文 LaTeX](paper-zh.tex) · [English paper](paper-en.pdf) · [English LaTeX](paper-en.tex) · [来源与适用范围](SOURCES.md) · [文件清单](SHA256SUMS)

**研究预印稿，未经同行评审。** 两种语言均给出完整的书面证明，定理、引理和公式编号一致。

设 $G$ 为有限个顶点不交的完全二分图之并，整张图有一条未知边。每问可依此前的回答选择顶点集，获知其中有几个未知边的端点。记 $D_k^{\mathrm{rect}}$ 为最大的统一分量边数上限，使得在此限内，所有总边数至多为 $3^k$ 的图都能在最坏情形至多 $k$ 问内解出。

**定理 1** 给出

$$
\lim_{k\to\infty}\frac{D_k^{\mathrm{rect}}}{(3/2)^k}=1.
$$

对任意固定的 $0<\varepsilon<1$，只要 $k$ 充分大，每个分量面积至多为 $(1-\varepsilon)(3/2)^k$ 就足够。分量数、形状和重数都可随 $k$ 改变。总边数允许恰为 $3^k$。结论只涉及矩形并的首项常数。

## 证明导读

| 正文位置 | 复核要点 |
|---|---|
| 第 1、2 节 | 一颗星至多实现一个全纯回答串，故 $2^k-1$ 颗星无法达到满容量。下界证明可先补入独立边。 |
| 引理 2，式 (3)–(8) | 每组三问有 27 个等大的后继。五份同形分量给每个回答各留一条单边，两个纯计数还可同步加一。非星矩形分两批对半切。 |
| 引理 3，式 (9)–(10) | 通过整数区间分配纯边，同时给混合回答预留足够多颗星。两、三问基步直接证明。 |
| 第 5 节，式 (11)–(12) | 面积上限只在三问组的首尾按剩余预算更新。归一化增量上界之和趋于零。化为星形森林时剩余预算仍趋于无穷。 |

## 离线复验

将整个目录保留在一起。在本目录用 Python 3.10 或更高版本执行下列命令。只需标准库，须开启断言。

~~~sh
python -B verification/verify.py
~~~

[复验程序](verification/verify.py) 重算所有有限检查，与 [results.json](verification/results.json) 比较。退出码为 0 且末行为 `OK` 即通过。输入和输出文件均按脚本位置定位，重放无需联网。保留原始换行可直接核对 [SHA256SUMS](SHA256SUMS)。在有 GNU coreutils 的系统上可用以下命令。

~~~sh
sha256sum -c SHA256SUMS
~~~

### 程序实际检查了什么

- [矩形构造](verification/rectangles.py) 和 [输入生成](verification/fixtures.py) 用短侧、长侧的顺序存储形状，论文记号 $(x,y)$ 则为长侧、短侧。逐个计算局部检测得到的两个纯积与两个交叉积。同形、同来源、同处理类别的块只存精确重数。比较分数与根式时使用有理数或判定符号后平方。
- 对 $1\le y\le8,\ y\le x\le10$ 的所有选点数，按带标号顶点重建三个回答的连通分量，共 2,034 种检测。对 $1\le y\le64,\ y\le x\le128$ 的五份组检查两种调节状态，共 12,352 例。另有 8,835 例批量取补与逐项配平的对照。
- 在 $t=122,123,256,257$ 各取 18 个满容量输入，含单边、大星、短侧 2 和 3、奇偶方形、跨形状提取五份组、单个普通非星对和固定种子混合样本。全部 72 个输入共检查 1,944 个三问末节点。第一问有 63 例需要同步加一，9 例无需调节。另从 $t=134$、初始短侧不超过 16 的同一输入，沿四条指定历史各连续重放四组三问，核对星形收尾的入口条件。
- [星形构造](verification/star_cut.py) 返回每颗真实星的纯方向与纯边数。[星形核验](verification/check_stars.py) 对一至四问的合格满容量星长列表分别检查 2、15、743、436,871 种。一至三问重放整树，四问枚举每种列表的首问及其三个后继。再计入 739 个补边样本和四至十问每个预算的四棵样本树，合计重放 1,527 棵完整树、196,106 个查询节点和 393,739 条边的完整路径，含补入的单边与重复实例。
- 参数核算覆盖引理 2 的式 (3) 在 $3\le t\le512$ 的取值、引理 3 的整数估计在 $4\le t\le256$ 的取值，以及 $1\le k\le2048$ 时组数的上取整。

**有限检查的范围**限于上述输入、节点和算术关系。大规模样本未逐边展开整棵 $k$ 问树。一般结论由书面证明给出，未作 Lean 形式化。

## 复编与文件清单

将两个 TeX 文件复制到空目录，使用 Tectonic 或 XeLaTeX。中文稿使用 ctexart 和 Fandol。参考文献已嵌入两份源文件。初次编译可能需要下载 TeX 资源。

~~~sh
tectonic paper-zh.tex
tectonic paper-en.tex
~~~

使用 XeLaTeX 时每种语言各编译两遍。交付的中文 PDF 还补入了三种 Fandol 字体的 ToUnicode 映射，方便提取汉字。此步骤不改变页面内容流，映射前后的中文页面已逐页渲染比对。如需重现，可复制 [排版脚本](typesetting/embed_cjk.py) 到复编目录，用 pypdf 6.21.4 与 pdfminer.six 20251230 执行下列命令。数学复验无需这两个包。精确公式以 TeX 源码为准。

~~~sh
python embed_cjk.py paper-zh.pdf paper-zh-mapped.pdf
~~~

文件清单覆盖除清单自身和 ZIP 外的全部包内文件。重新排版所用的软件、字体和时间戳均可能影响 PDF 的字节摘要。

## English guide

The [English preprint](paper-en.pdf) proves the leading constant for vertex-disjoint unions of rectangles with one hidden edge. The bound is uniform over all shapes and multiplicities, including exactly $3^k$ candidate edges. The argument is self-contained. The paper has not undergone peer review.

Run `python -B verification/verify.py` from the unpacked directory with Python 3.10 or newer and assertions enabled. The script uses the standard library and compares recomputed results with [the saved summary](verification/results.json). A successful run exits with code zero and ends in `OK`. It checks 72 complete three-query subtrees, four selected histories spanning four successive blocks, small star lists through four queries and 1,527 full star trees including padded examples. The finite tests do not establish the asymptotic claim. Compile [the English source](paper-en.tex) with Tectonic or run XeLaTeX twice.
