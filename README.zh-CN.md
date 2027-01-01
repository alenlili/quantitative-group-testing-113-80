# 九次定量群检的两个精确边界

[English](README.md) · [完整论文与证明](PAPER.md) · [复现实验](REPRODUCE.md) · [数据署名与许可](NOTICE.md) · [历史版本与恢复](history/README.md)

两批物品互不相交，各有一件次品。每次可以混合抽取两批中的任意物品，只得到所选次品的**总数** 0、1 或 2。后续选择可以依赖此前所有回答。固定第二批为 $b$ 件，要求在最坏情形下也能用至多九次测试确定两件次品，第一批最多能有多少件？

| 固定规模 | 精确边界 | 恰需九次 | 恰需十次 |
|---:|---:|---:|---:|
| 80 | **n(9,80) = 112** | 112 × 80 | 113 × 80 |
| 92 | **n(9,92) = 98** | 98 × 92 | 99 × 92 |

## 研究预印稿 · 星形森林的自适应寻边

[中文论文](research/star-forest-search/paper-zh.pdf) · [English paper](research/star-forest-search/paper-en.pdf) · [中文源码](research/star-forest-search/paper-zh.tex) · [English LaTeX](research/star-forest-search/paper-en.tex) · [代码与复验](research/star-forest-search/README.md) · [来源](research/star-forest-search/SOURCES.md) · [校验清单](research/star-forest-search/SHA256SUMS) · [下载 ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/star-forest-search/star-forest-search.zip)

**给定星长和询问预算，能否保证找到隐藏边？** 本文给出任意单个星形森林的充要判据。对 $n\ge1$ 颗非空星，只需标记至多 $n-1$ 个互不可比的回答历史，再在边界分配规范容量。即使星数超过下文 B1 预印稿的统一支撑阈值，判据仍然适用。本文另给出该阈值的三态归纳新证，研究多棵询问树的联合容量，并在超过阈值一颗星时给出更快的局部检查。

已有正证可直接核对。一般求解和判否可能需要指数规模的表。两种语言均含完整证明。用 Python 3.10 或更高版本和支持 C++14 的 GNU g++，从仓库根目录运行 `python -I -B -S research/star-forest-search/verification/verify.py`，可复验分配证明中的有限计算及求解器测试。预印稿未经同行评审。

ZIP SHA-256 `efa1168bf38fd3eb2be771c53bc23798bfac8da7a1ad85f6d709113d6a48692c`

## 研究预印稿 · 星形森林自适应寻边的精确支撑阈值

[中文论文](research/star-forest-support/paper-zh.pdf) · [English paper](research/star-forest-support/paper-en.pdf) · [LaTeX、代码与复验](research/star-forest-support/README.md) · [来源](research/star-forest-support/SOURCES.md) · [校验清单](research/star-forest-support/SHA256SUMS) · [下载 ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/star-forest-support/qgt-13-level4.zip)

在顶点不交的星形森林中寻找一条未知边。对每个整数 $k\ge 10$，使 Aigner 的必要前缀不等式足以保证最坏情形至多 $k$ 问可解的最大非空星数上限为 $B(k)=2^{\lfloor k/2\rfloor+1}$。本文证明界内充分性，包含等号及总长未饱和的情形。结合 Karpelevitch 多一颗星的反例，得到其猜想 6.1 的等式。

两种语言均给出完整证明。用 Python 3.12 和 GNU g++ 在仓库根目录运行 `python -I -B -S research/star-forest-support/verification/verify.py` 可复验有限计算。本预印稿未经同行评审。

ZIP SHA-256 `750c4c41441b5dbce92d05287fe4d9350856a86c43a501e64707f0384020127c`

## 研究预印稿 · 矩形并自适应寻边的精确阈值

[中文论文](research/exact-rectangle-threshold/paper-zh.pdf) · [English paper](research/exact-rectangle-threshold/paper-en.pdf) · [LaTeX、代码与复验](research/exact-rectangle-threshold/README.md) · [来源](research/exact-rectangle-threshold/SOURCES.md) · [校验清单](research/exact-rectangle-threshold/SHA256SUMS) · [下载 ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/exact-rectangle-threshold/qgt-13-level3.zip)

在任意有限个顶点不交的完全二分图之并中寻找全图唯一的未知边。当总边数至多为 $3^k$ 时，保证最坏情形至多 $k$ 次确定性自适应询问即可解的最大统一分量边数上限，对每个整数 $k\ge 100$ 都恰为 $\lfloor(3^k-1)/(2^k-1)\rfloor$。分量形状和重数不限。100 是证明给出的充分起点。

两种语言均给出完整证明。有限检查可在仓库根目录运行 `python -B research/exact-rectangle-threshold/verification/verify.py`。本预印稿未经同行评审，未作 Lean 形式化。

ZIP SHA-256 `2bc0304292b3c808f6273999246ff285ee2d4e9230571c1b2f35b528a601d13c`

## 研究预印稿 · 矩形并自适应寻边的满容量阈值

[中文论文](research/rectangle-threshold/paper-zh.pdf) · [English paper](research/rectangle-threshold/paper-en.pdf) · [LaTeX、代码与复验](research/rectangle-threshold/README.md) · [来源](research/rectangle-threshold/SOURCES.md) · [校验清单](research/rectangle-threshold/SHA256SUMS) · [下载 ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/rectangle-threshold/qgt-13-level2.zip)

在顶点不交的完全二分图并中寻找一条未知边。设 $D_k^{\mathrm{rect}}$ 为使总边数至多 $3^k$ 足以保证 $k$ 问可解的最大统一分量边数上限。本文证明 $D_k^{\mathrm{rect}}/(3/2)^k\to 1$，允许任意分量数和形状，也允许恰好满容量。

两种语言均给出完整证明。有限检查可在仓库根目录运行 `python -B research/rectangle-threshold/verification/verify.py`。本预印稿未经同行评审，未作 Lean 形式化。

ZIP SHA-256 `32c8e174c8ffaa48f4b657498acefdf5aab5add8175d7e7a43d01cb2398ee151`

## 研究预印稿 · 二分图自适应寻边的满容量分量阈值

[中文论文](research/bipartite-edge-search/paper-zh.pdf) · [English paper](research/bipartite-edge-search/paper-en.pdf) · [LaTeX、代码与复验](research/bipartite-edge-search/README.md) · [来源](research/bipartite-edge-search/SOURCES.md) · [校验清单](research/bipartite-edge-search/SHA256SUMS) · [下载 ZIP](https://raw.githubusercontent.com/alenlili/quantitative-group-testing-113-80/main/research/bipartite-edge-search/qgt-13-level1.zip)

在已知的有限简单二分图中寻找一条未知边，每次只获知选中的端点数。每个连通分量最多可以有多少条边，才能保证总边数不超过 $3^k$ 就能在 $k$ 轮自适应查询内找到目标？按分量的**实际边数**计，最大的统一上限为 $\Theta((3/2)^k)$，允许恰好满容量，分量个数不限。放宽到所有简单图时，对每个 $k\ge 1$，这一上限恰为 $2$。

在仓库根目录运行 `python -B research/bipartite-edge-search/verification/verify.py` 可复验有限实例。中英文论文均给出一般性证明。本预印稿未经同行评审，尚未进行 Lean 形式化。

ZIP SHA-256 `fd5a61893bdefc8a85a48cac187919578f5e17a762757c975e8e277155b647dc`

## 先复验，再读证明

在仓库根目录运行 `python verify.py`。默认使用 Python 3.10 以上版本和支持 C++14 的 `g++`，只依赖标准库。程序先检查输入文件，再复验两棵九次树和两种十次构造，随后运行共享的整数排除和逐例紧凑复验。退出码为零且末尾出现两条边界等式才算完成。

| 目的 | 命令 |
|---|---|
| 快速检查正例和十次上界 | `python verify.py --quick` |
| 单独复核某一例 | `python verify.py --case 80` 或 `python verify.py --case 92` |
| 加入 C# 全方向枚举并保留轨迹 | `python verify.py --directed --keep build/audit` |
| 加入 Lean 4.24.0、C#、历史和反向测试 | `python verify.py --all --keep build/full` |
| 将原程序与新版放在相同编译参数下对照 | `python verify.py --compare --keep build/paired` |
| 重算两例的候选区间、瓶颈和状态交集 | `python -B -m src.study build/paired` |

`--keep` 使用尚不存在的目录。验证器依次启动各程序，Lean 每次使用一个工作线程。默认命令无需下载论文附件。如需按原始数据重建掩码，请见[来源复核](REPRODUCE.md#optional-checks-against-the-deposits)。

## 为什么只需证明两个相邻规模

用 $K_{a,b}$ 表示可能的次品对，用 $M(G)$ 表示最小最坏测试次数。确定 $n(9,b)=a$ 需要一棵覆盖 $a\times b$ 的九次决策树，以及对 $(a+1)\times b$ 的九次排除。更大实例上的策略限制到子图后仍能使用，故相邻排除就给出最大性。

还有一个适用于任意轮数的上界。给第一批增加一件物品，先单独测试它。若它是好品，就执行原策略。若它是次品，只需确定第二批的次品。原实例中固定第一件次品后，每问至多有两种回答，所以 $b\le2^k$，二进制编号的 $k$ 个比特足够。这样从任意非空的 $k$ 次正例都能得到相邻规模的 $k+1$ 次上界。[共享引理](formal/Basis.lean)同时给出此构造和边界判据。

两棵正例树分别产生 8,960 和 9,016 个不同的回答串，均多于 $3^8=6561$，故恰需九次。除新增物品法以外，用同一棵 [11 × 11 五次小树](certificates/block.txt) 依次测试编号的十一进制高位和低位，也能覆盖两个相邻实例。两种构造各自在 9,040 和 9,108 对位置上复验。

## 判据如何共用

在同一历史下，尚存的可能边组成若干顶点不交的完全二分图。只需保留每个矩形的两边长度和重复次数。对 $x\times y$ 取 $i,j$ 件，记 $u=x-i,v=y-j$。回答 0 留下 $u\times v$，回答 2 留下 $i\times j$，回答 1 同时留下 $i\times v$ 与 $u\times j$。所有分量中给出同一回答的部分共同进入下一轮。漏掉这一步的合并，会让检查器错误地给每个分量分配一整套后续测试。

先精确枚举至多三次可解的状态。孤立边可以占用未使用的回答串，去掉它们后只需登记 5,616 个三次可解多重集。保留孤立边的独立枚举得到 29,109 个。每列非负整数权重都满足同一个必要条件，即可解状态的分量权重和不超过 $10^8$。在三个子回答上分别应用该条件，加权求和，向下取整，再对每个矩形的局部选择取最小值，就得到上一层的新列。局部费用超出最小值的部分之和，不能超过父状态的剩余预算。完整推导及取补后恢复相对方向的方法见[正文第 4、5 节](PAPER.md#4-an-exact-base-and-integer-inequalities)。

| 主程序的排除进度 | 113 × 80 | 99 × 92 |
|---|---:|---:|
| 首测取补后的代表 | 4,617 | 4,650 |
| 仅用矩形面积上界后 | 1,692 | 1,658 |
| 四个单矩形均通过筛选 | 270 | 265 |
| 需要递归到七次层的首测 | 47 | 19 |
| 根部送出的不同七次混合状态 | 1,254 | 166 |
| 未决首测 | **0** | **0** |

[主程序](src/refute.cpp)共用小状态目录、权重表、已证辅助矩形和递归缓存。[C# 程序](src/Directed.cs)分别遍历 9,234 和 9,300 个有向首测，按未舍入的三项费用配对。[交叉检查](src/audit.py)对每个首测代表及其补集复核排除阶段和实际送出的混合多重集。[紧凑复验](src/sweep.cpp)按层收集待证状态，再用已排除的小状态覆盖较大状态。两例根部送出的七次状态互不相同，六次层的紧凑状态却有 2,469 个重合。详见[实测记录](evidence/comparison.json)。

## 原论文和形式化结果

[Karpelevitch 原论文第 3.3 节](https://arxiv.org/pdf/2609.38489#page=5)给出 112 × 80 可解、112 × 81 不可解。后一个结果固定的是 112 这一侧，无法代替 113 × 80 的排除。九月记录还给出 $n(9,92)\ge97$。[后续附表](https://doi.org/10.5281/zenodo.23996093)已列出 98 × 92 可解，99 × 92 当时未决。这里沿用已有正例的贡献归属，分别补足相邻排除。本文只确定这两个边界点。

Lean 内核已证明两个正例恰需九次，两个相邻实例的最优次数均在九到十之间，并证明共享检查器的健全性。`fromReport80` 和 `fromReport92` 各自要求具体报告满足 `replay ... = true`。Lean 读取页文件和统计行数只能检查格式。完整大规模求值以及 C++ 与 Lean 检查器的等价性仍未在内核中证明。两条九次排除依赖外部整数计算。

[历史区](history/README.md)保存默认分支原貌、两个项目的初版和中间提交。`python history/restore.py` 可离线检查十个提交并重建两条提交链所需的对象。Git 作者日期、提交日期、GitHub 分支活动和最迟可确认的公开时间分列记录。
