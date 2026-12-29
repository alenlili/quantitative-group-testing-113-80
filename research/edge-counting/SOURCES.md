# 先例、数据和证据边界

## 公开资料

截至 2026 年 12 月 29 日，检索了 arXiv 论文及全文、Zenodo 版本元数据、公开网页和 GitHub 的公开条目。除按论文编号和作者查找，组合检索了 `antidiagonal transfer`、`quantitative group testing`、`bounded components`、`star forests`、`disjoint union`、`information bound`、`Aigner`、`Karpelevitch` 等。对 GitHub 的版本和文件检查用匿名公开 API。表中日期采用论文提交、修订或期刊出版记录。研究稿的公开日期以本仓库首次包含本稿的公开分支更新为准。

| 资料 | 和本文的关系 |
|---|---|
| M. Aigner, [Search problems on graphs](https://doi.org/10.1016/0166-218X(86)90026-0), 1986 | 按入选端点数三分的未知边搜索。最大度至多二的森林达到信息下界，归属据下列 Andreae 论文摘要。 |
| M. Aigner, *Combinatorial Search*, Wiley–Teubner, 1988, §3.3 | 规范星长及主序必要条件，式 (3.12) 和命题 3.25。出处据 [Karpelevitch §2](https://arxiv.org/pdf/2609.38284v2#page=3) 及该文书目 [A88]。 |
| T. Andreae, [A ternary search problem on graphs](https://doi.org/10.1016/0166-218X(89)90030-9), 1989 | 研究有界度森林的三分搜索。F2 中只有单边和二边星的情形属于前述森林特例。加入四环后超出森林范围。两篇早期期刊论文按公开摘要核对。 |
| F. Karpelevitch, [Certified exact bounds for adaptive quantitative group testing with two defectives](https://arxiv.org/abs/2609.38489v1), 2026-09-29 | 第 2 节给出模型与单边规则。第 3.3 节是当时的九轮结果，第 5 节给出反对角转移猜想，表 C.1 给出八轮以内的单矩形端点。[复验材料 1.0.0](https://doi.org/10.5281/zenodo.23006289)是若干旧正例的源头。 |
| F. Karpelevitch, [Aigner’s majorization conjecture in quantitative group testing: counterexamples and eventual sufficiency for star forests](https://arxiv.org/abs/2609.38284v2), 2026-11-06 | 定理 1.1 至 1.4、第二节。主序必要性、固定星数的最终充分性、至多 29 颗星的充分性及一般反例已有证明。[补充材料 2.0.0](https://doi.org/10.5281/zenodo.23996063)。 |
| F. Karpelevitch, [Quantitative group testing with a fixed shore: sharp asymptotics and exact formulas](https://arxiv.org/abs/2611.09076v2), 2026-11-25 | 定理 1 给出 6、7、8 行公式。定理 2、第 5 节给出固定行数的亏损主项、多个块的有限下界和标签构造。[补充材料 1.0.0](https://doi.org/10.5281/zenodo.23996093)中的 `data/pareto_sb.csv` 提供比较数据。 |
| [公开九轮合并版](https://github.com/alenlili/quantitative-group-testing-113-80/commit/7f808141faf42eac40d00cdf3838ac7dbcc862ab) | 2026-12-29 公开的两例合并版，早期公开记录见[历史目录](../../history/README.md)。两个九轮边界、小目录规模、价格、树、排除程序和 Lean 成果均为已有材料。归属见[原说明](https://github.com/alenlili/quantitative-group-testing-113-80/blob/7f808141faf42eac40d00cdf3838ac7dbcc862ab/NOTICE.md)。 |
| 其他有限计算，例如[固定 10 行的九轮条目](https://github.com/hrfueinade-pixel/math-proof-snapshots/pull/7)和[十一轮单批构造](https://github.com/lefttosolve2/open-math-agents/pull/303898) | 题型或参数相近，本文不把这些计算当作证明前提。 |
| S. H. Florin, M. H. Ho, Z. Jiang, [On the binary adder channel with complete feedback, with an application to quantitative group testing](https://arxiv.org/abs/2101.09898v2) | [定理 10](https://arxiv.org/pdf/2101.09898v2#page=8)对应单个消息对笛卡尔积。矩形并模型中，两端各自知道共同的分量编号，接收端不知道。单积的渐近对称速率不能直接保证每个这样的输入在有限轮内用满叶位。 |

## 结论如何划分

- **已有理论。** 上述模型、叶数限制、固定一侧后的二叉限制、星形列表、固定短侧渐近式和本文重述的平移亏损方法已有出处。主定理的上界由 Aigner 的主序必要条件直接推出。对每个固定 $m$ 取足够大 $k$ 时的反对角转移是既有首项结果的直接推论。
- **本研究的推导。** [主定理](PAPER.md)给出对任意分量数、任意形状混合且允许满容量的统一量级，构造包括整数调节、两轮追赶和有序对收缩。[三轮整数中点、精确小矩形判据、单个完全二分图的混合路径截断约束](FINITE.md)分别说明线性权重的局限和两个具体可用条件。[转移附文](TRANSFER.md)把已有有限估计组合成对增长短侧有效的充分范围和差分检验。在所查资料中未见同样覆盖任意多种、任意多个分量且允许满容量的统一构造下界，也未见同一三轮矩形重数中点反例。检索不完备，不作首创声明。
- **应分开的反例。** 星形论文排除一般主序充分性，包含六轮起的星形森林。其第 2.8 节讨论星长向量的整数空缺。这里的三轮中点含 $K_{3,2}$，针对任意按矩形类型分解的线性半空间族。星形论文第 6 节的支撑数猜想和有限论文猜想 5.1 均未被本文推翻。
- **计算的角色。** 三轮目录是小规模直接复核。指明的九轮正例由标签重放。九轮相邻排除靠已发布的两个独立实现及共用整数输入。原有 Lean 工作保留在公开项目中，本目录没有重跑 Lean 或对新一般定理作内核形式化。大规模构造的路径抽样和整数验算是对实现的检查。
- **未覆盖的范围。** 没有证明九轮两项待验转移的可行性或不可行性，没有枚举完整九轮边界，也没有推出单批十一轮的最大值。$D_k$ 的最佳常数和一般精确公式仍待确定。

## 复验输入

[`external.py`](external.py)固定所用公开文件的 SHA-256。以下路径均相对于本仓库根目录，文件与固定的九轮合并版逐字节相符。

- `src/refute.cpp`、`src/Directed.cs` 和 `certificates/coeff.txt`
- `certificates/80/tree.txt`、`certificates/92/tree.txt` 和 `certificates/block.txt`

前两个树的部分上游材料适用 CC BY 4.0，具体署名和改动说明见[公开版 NOTICE](https://github.com/alenlili/quantitative-group-testing-113-80/blob/7f808141faf42eac40d00cdf3838ac7dbcc862ab/NOTICE.md)。本研究目录不另行复制这些文件，不变更既有许可。

表格输入来自 `fixed-shore-evidence-1.0.0.zip`，Zenodo 声明的 MD5 为 `52f4a12aa98f0eefe3cad1acb239f2fc`。解包后的 `pareto_sb.csv` 的 SHA-256 是 `e334d1ec0a0ae6605f8dd517d51518f353d146f538579e9d8fb4d056a83b3d13`。检查时只取前八轮的规范化 `max` 行。九轮的 `upper` 字段只标记已知上界，不保证对应矩形可解。
