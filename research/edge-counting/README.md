# 什么时候总边数就能判定群检可解性？

**研究预印稿，未经同行评审。** [全文与证明](PAPER.md) · [有限情形](FINITE.md) · [转移范围](TRANSFER.md) · [先例与归属](SOURCES.md) · [原九轮结果](../../README.md)

这份研究沿用九轮两批次品问题的状态模型。每个候选分量是一张完全二分图，整张图上只有一条未知边。我们允许分量数随轮数增长，并问每个分量能大到什么程度，才仍能只用总边数判定可解性。

**主结论。** 设 $D_k$ 是可统一保证“总边数不超过 $3^k$ 即可解”的最大单分量边数上限。本文给出统一的构造下界，结合 Aigner 主序必要条件所蕴含的上界，得到

$$
 D_k=\Theta((3/2)^k).
$$

具体地，$D_{50+h}\ge\lfloor64(1+(3/2)^{h/2})^2\rfloor$，而 $D_k\le\lceil3^k/(2^k-1)\rceil-1$。允许恰好占满全部叶位。这个指数是精确的，常数尚有较大差距。例如八种九轮相关的矩形形状都能从 62 轮起达到不交副本数的容量上限。这里问的是许多副本中有一条未知边。

| 想了解的问题 | 结论和入口 |
|---|---|
| 如何在三个回答中精确分配边数并控制取整 | [主文](PAPER.md)给出完整证明和按重数生成查询的算法 |
| 能否用所有线性分量权重解决一般状态 | [三轮中点反例](FINITE.md)有 27 条边，所有有效线性不等式都通过，仍不可解 |
| 小轮数有什么立即可用的判据 | 若每个矩形的两侧均至多有 2 个顶点，三轮起只看总边数。[命题 F3](FINITE.md)给出初始图为单个完全二分图时的自适应混合路径必要条件，并用两条独立边说明该限制 |
| 原文猜想 5.1 的适用范围 | [转移附文](TRANSFER.md)从已有有限估计推出对增长短侧有效的充分区间，并给出整数差分证书 |
| 哪些成果已有先例 | [来源与结论归属](SOURCES.md)区分论文、公开证书和本研究的推导 |

## 九轮问题的现状

公开的 $n(9,80)=112$ 和 $n(9,92)=98$ 均已在本地复算。九轮策略分别区分 8,960 和 9,016 对位置，两个公开排除程序都拒绝 $113\times80$ 和 $99\times92$。正例另做了逐个三轮后继状态的独立复核。这些边界属于[已经发布的版本](https://github.com/alenlili/quantitative-group-testing-113-80/commit/7f808141faf42eac40d00cdf3838ac7dbcc862ab)。

原猜想要求把 $K_{n,m}$ 换成 $K_{n+1,m-1}$。短侧 80 和 92 的充分轮数分别为 7,050 和 14,141，远高于九轮。$113\times79$、$99\times91$、$111\times81$、$101\times91$ 用于检验前缀条件。本文排除一类前缀，这四个单矩形的九轮可解性不由该检验判定。没有声称解决完整猜想、九轮前沿或单批十一轮问题。

## 一条命令复验本研究

用 Python 3.10 或以上版本进入本目录。全部本地新结果只用标准库。验证入口不联网，按单进程顺序运行。已在 Python 3.12.5 下执行。

```sh
python -B verify.py
```

默认入口运行十个测试，并重新计算三份结果。程序在数据不符、条件失败或缺少所指定输入时返回非零退出码。

| 记录 | 如何复核 |
|---|---|
| [construction.json](evidence/construction.json) | [audit.py](audit.py)按两端点的入选位独立重建三个孩子，检查消费重数、面积、暂缓分量、二次量和前缀区间。12 个输入各沿四条路径抽样，共检查 1,676 次查询。另记录 15 个精确命中奇数容量分界附近的输入及实际预留份数 |
| [finite.json](evidence/finite.json) | [finite.py](finite.py)核验三轮中点、F3 的两条独立边反例、八个单矩形的九轮前缀实验和转移多项式 |
| [catalogue.json](evidence/catalogue.json) | [catalogue.py](catalogue.py)从零轮向上建立完整目录，独立判定三轮中点和小矩形类，核对 6,123 个带其他分量的转移 |

在引理 5 中令 $C=3^{49+h}$，$M=(C-1)/2$。记录 `odd_capacity` 对五个 $h$ 值分别取单边数 $U=M-1,M,M+1$，从实际查询读取为生成单边而预留的通常分量份数。三者应依次为 $18B_{h-1},18B_{h-1},0$。反例记录 `f3_two_disjoint_edges` 给出逐边回答、实际混合边数和跨分量合并标签时的错误计数。

### 从一个节点继续构造

[packing.py](packing.py)保存数量和切法，不展开天文数量的副本。下例产生首问和一次后继，打印三处各自的边数。`1` 表示选择混合回答继续。

```python
from packing import start, shrink, child, mass

k = 62
graph = {(99, 91): 3**k // (99*91)}
plan = start(graph, k)
print([mass(child(plan, d)) for d in range(3)])
state = child(plan, 1)
plan = shrink(state, k-50)
print([mass(child(plan, d)) for d in range(3)])
```

`plan` 以 `(x,y,原类别,i,j,下一类别)` 为键，值是用此切法的副本数。状态以 `(长侧,短侧,类别)` 为键。类别 0、1、2 对应通常、第一类、第二类。沿路径逐次减小 `h`，最后一次 `shrink` 后可以用 `child(plan,d,reset=True)` 清除类别。若初始 `h=0`，直接清除首问后的类别。接着取 25 次 `contract`，最后用 `slots(state,24)`。完整路径驱动见 [`audit.exercise`](audit.py)。输入超过充分范围时，`start` 拒收，不推断该状态不可解。

## 可选的公开结果复算

两项输入均为只读。九轮所需的六个文件已在本仓库根目录下的原有路径中，外部表格需另行取得。提供下列两个选项中的任意一个或两个。编译和临时输出只放进指定的现有工作目录下的临时子目录。省略 `--scratch` 时使用系统临时目录。

```sh
python -B verify.py --public ../..
python -B verify.py --table PATH_TO_PARETO_CSV
```

- `--public` 指向[固定提交的文件树](https://github.com/alenlili/quantitative-group-testing-113-80/tree/7f808141faf42eac40d00cdf3838ac7dbcc862ab)，须保留原始字节和换行。在本版仓库的研究目录运行时，`../..` 即仓库根目录。只读[列出的六个文件](SOURCES.md)。先验 SHA-256，再用 [external.py](external.py) 重建正例并依次编译执行 C++14 和 C# 排除程序，比较全部有向首问。摘要见 [replay.json](evidence/replay.json)。需要 `g++` 和 64 位 .NET Framework 的 `csc.exe`，可通过 `CXX`、`CSC` 指定可执行文件。在非 Windows 环境默认用 `mcs` 和 `mono`，本次只在 Windows 上实测。
- `--table` 指向[固定短侧归档](https://doi.org/10.5281/zenodo.23996093)中 `data/pareto_sb.csv` 的解包文件。核验 SHA-256 后检查前八轮相邻端点，摘要见 [frontiers.json](evidence/frontiers.json)。此项核对表内关系。

默认检查独立于上述材料。旧的两套排除程序共用系数，具体排除依赖程序运行。新增证明是书面数学证明，路径抽样只复核实现，未作新的 Lean 内核证明。所有文件校验值见 [SHA256SUMS](SHA256SUMS)。

修订前的完整复验于 2026 年 12 月 29 日在 Windows 上串行执行，含两项可选检查及重新编译，耗时约 228 秒。环境为 Python 3.12.5、MinGW GCC 6.3.0 和 64 位 .NET Framework C#。本修订版已重跑默认检查和两项可选复验，五份记录均与重算结果一致。
