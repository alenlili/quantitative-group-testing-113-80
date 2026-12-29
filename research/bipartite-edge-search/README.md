# 二分图自适应寻边的满容量分量阈值

[中文论文](paper-zh.pdf) · [中文 LaTeX](paper-zh.tex) · [English paper](paper-en.pdf) · [English LaTeX](paper-en.tex) · [来源与版本](SOURCES.md)

**研究预印稿，未经同行评审。** 两个语种均给出完整证明，编号一致。稿件未添加个人署名、单位或期刊信息。一般性结论由书面证明给出。

已知有限简单二分图，未知次品对是图中的一条边。每次可选任意顶点集，得到其中的次品数。若 $k=38+h$、$h$ 是非负整数，且每个连通分量的实际边数至多

$$
B_h=\left\lfloor\left(4+2(3/2)^{h/2}\right)^2\right\rfloor,
$$

则 $k$ 轮内可解当且仅当总边数至多 $3^k$。允许恰好满容量，分量个数和形状可随 $k$ 改变。使这个判据普遍成立的最大统一分量上限为 $\Theta((3/2)^k)$。若允许所有简单图，该统一上限对每个 $k\ge1$ 恰为 2。$38$ 是构造的充分起点。

## 怎样检查证明

| 位置 | 可单独核对的要点 |
|---|---|
| 定理 1 与第 1 节 | 同一颗星至多贡献一个全纯回答串。三角形并的混合边数总是偶数。 |
| 引理 2 | 选定一侧后，度数子集和可在宽度 $\lfloor\sqrt a\rfloor$ 内夹住任意目标。 |
| 引理 3 | 按单一整数配对，在保证三个回答各有 $3A$ 条单边时仍可同时把两个纯计数各加一。 |
| 引理 4 | 只暂留 $3B$ 条旧单边。新单边来自不相交的三批，三处整数缺口合计恰为 $3B$。 |
| 引理 5–7 | 同 $(a,p)$ 的六份分量将各回答的有序对数压到原总数的四分之一以内。20 轮后用前缀编码完成余下 17 轮。 |
| 推论 8 与第 5 节 | 推出任意固定正边数二分图的精确可解副本数，并说明显式图上构造策略的多项式代价。 |

## 离线复验

在本目录执行以下命令。使用 Python 3.10 或更新版本，只依赖标准库，保留断言。

~~~sh
python -B verification/verify.py
~~~

[入口程序](verification/verify.py) 从头计算并与 [results.json](verification/results.json) 比较。以零退出且末行显示 `OK` 表示通过。[构造实现](verification/construction.py) 用顶点集合执行局部检测，按实得回答重算连通分量。相同带标号分量只存一次并用整数记录互不相交的副本数。

- 枚举 $K_{4,4}$ 的 65,535 个非空带标号边集和 524,288 个标记边，独立用位集核对局部操作。对 16,144 对有序度数表各取一张代表图，调用夹逼过程 274,464 次。
- 核对 $h=0,\ldots,512$ 的整数参数和收缩界的精确分数。对 $a\le54$ 的 151 种允许的 $(a,p)$ 检验六份分组，另用六个并非全同构的四边分量检查等分情形。直接重放 3,798 条二值识别路径。
- 对 $A=1,\ldots,54$ 取 $60A^2$ 条星形边，并另测加上 $3(A-1)$ 条单边的情形。去重后共 107 例，逐边调节数涵盖 0 到 53。另有一例含 1,967 个不同带标号分量，及一例同时取满两类标记的份数上限。
- 取匹配、四边分量混合、删去三条互不相邻边的 $K_{5,6}$、路径、星形和混合二分图六组满容量输入。每组沿全 0、全 1、全 2 及一条变化路径推进到前缀分配阶段，共 24 条路径。合计检查 588 个查询节点（含重复），每个节点都检查三个后继，最后核算三叉子树预留。$K_{5,6}$ 删边一例有 $27$ 条边的分量共 $3^{37}$ 份，起始单边数为零。

这些检查覆盖有限实例、算术和抽取的构造路径。没有遍历大规模整棵决策树，没有对本稿进行 Lean 形式化。所有证明均可脱离程序阅读。

## 编译与校验

两个源文件都自带参考文献。可将源文件复制到空目录，用 Tectonic 编译，也可用 XeLaTeX 分别编译两遍。中文稿使用 ctexart 和 Fandol 字体。编译环境需有相应 TeX 资源，Tectonic 初次使用可能下载依赖。

~~~sh
tectonic paper-zh.tex
tectonic paper-en.tex
~~~

中文 PDF 另为三种 Fandol 字体补入所用字符的 ToUnicode 映射，方便仅依赖内嵌映射的程序提取文字。Tectonic 直接编译的页面与补入映射后逐页渲染相同。若需重现此可选步骤，可把[排版辅助脚本](typesetting/embed_cjk.py) 放到复编目录，用 pypdf 6.21.4 与 pdfminer.six 20251230 运行以下命令。数学复验不需要这些包。

~~~sh
python embed_cjk.py paper-zh.pdf paper-zh-mapped.pdf
~~~

[SHA256SUMS](SHA256SUMS) 记录交付文件的字节摘要，不含清单本身和压缩包。复编时字体、日期和 TeX 版本差异可能改变 PDF 摘要。

## English verification note

Both editions contain the complete argument. The preprint is unsigned and has not undergone peer review. Run the Python command above from this directory with assertions enabled. No network access or third-party package is needed for the checks. The script recomputes the saved JSON, checks local queries on all nonempty labelled subgraphs of $K_{4,4}$, tests the integer inequalities and follows 24 construction paths through the exact splits and contractions. At each visited query it checks all three children. The final step checks prefix reservations and local binary identification. The universal guarantee rests on the proofs, independently of the samples. The two TeX sources compile separately.
