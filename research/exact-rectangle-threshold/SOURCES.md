# 来源、证明范围与版本

[中文稿](paper-zh.tex) 和 [英文稿](paper-en.tex) 采用相同的八个书目编号。期刊文献用印刷页号，预印稿用所链接版本的 PDF 页序。本文重证全部所需命题，不需要外部搜索程序或未证猜想。研究、写作和复验由 Codex 辅助完成。审查属于项目内部数学核验，未作优先权声明。

## 问题及项目基线

**[6] 原矩形并问题。** [When edge counting suffices for adaptive quantitative group testing](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/PAPER.md)，固定提交 `79f9100a3b1d69a62963f847a948364b7850de67`。原文的 $D_k$ 即本文的 $D_k^{\mathrm{rect}}$。定理 1 给出同阶界和全纯串上界，允许任意多种形状和满容量。引理 2 使用同形配对、互补检测和单边调节。

**[7] 一般二分图的同阶保证。** [Full-capacity adaptive edge search in bipartite graphs](https://github.com/alenlili/quantitative-group-testing-113-80/blob/a160fc9973de110127cdbc0ec848d8640d08a41c/research/bipartite-edge-search/paper-en.pdf)，固定提交 `a160fc9973de110127cdbc0ec848d8640d08a41c`。定理 1 给出一般简单二分图的同阶下界。引理 3、4 有单边留存、两个纯计数同步加一和推迟部分分量缩小的步骤。本文的精确下界使用了真实矩形的切分结构。

**[8] 矩形并的首项常数。** [The full-capacity threshold for adaptive edge search in unions of rectangles](https://github.com/alenlili/quantitative-group-testing-113-80/blob/3f5158aa8e88317c57695a72ca3bc01cc01418b0/research/rectangle-threshold/paper-en.pdf)，[中文稿](https://github.com/alenlili/quantitative-group-testing-113-80/blob/3f5158aa8e88317c57695a72ca3bc01cc01418b0/research/rectangle-threshold/paper-zh.pdf)，[完整目录](https://github.com/alenlili/quantitative-group-testing-113-80/tree/3f5158aa8e88317c57695a72ca3bc01cc01418b0/research/rectangle-threshold)，固定提交 `3f5158aa8e88317c57695a72ca3bc01cc01418b0`，v4。定理 1 给出 $D_k^{\mathrm{rect}}\sim(3/2)^k$。其引理 2 在所列条件下用三问实现 27 等分，结合第 5 节用固定的相对余量吸收累计误差。其引理 3 同时控制非空星数和星长。

只限星形森林时，[8] 引理 3 已经给出 $k\ge2$ 的精确下界。记 $D=\lfloor(3^k-1)/(2^k-1)\rfloor$，补满后至少有 $2^k$ 颗星，且 $D\le\lfloor(3/2)^k\rfloor+1$。本文第 5 节引理 4 及证明沿用 [8] 的原版星形收尾。第 2 节的局部检测与分配规则、第 4 节的互补配对、五份组及早晚两批切分也以 [8] 为基础。

## 图搜索和已有必要条件

**[1] M. Aigner.** [Search problems on graphs](https://doi.org/10.1016/0166-218X%2886%2990026-0), *Discrete Applied Mathematics* **14** (1986), 215–230。[出版者正文](https://www.sciencedirect.com/science/article/pii/0166218X86900260?via%3Dihub) 第 216–217 页给出自适应端点计数模型、矩形检测公式和对半切分归约。第 218–219 页定理 1 及式 (7) 给出一族满容量可解的规范星形森林。第 222–223 页定理 4 给出指定星数的总长上界。规范列有 $2^k$ 项、总长 $3^k$、末项 1，故 $2^k-1$ 颗星的总长至多为 $3^k-1$。本文第 1 节也直接用全纯串证明上界。

**[2] F. Karpelevitch.** [Aigner’s majorization conjecture in quantitative group testing: counterexamples and eventual sufficiency for star forests](https://arxiv.org/abs/2609.38284v2)，v2，2026 年 11 月 6 日。[第 1–2 页定理 1.1、1.2、1.4](https://arxiv.org/pdf/2609.38284v2#page=1) 及[第 15–16 页第 5.1 至 5.3 节](https://arxiv.org/pdf/2609.38284v2#page=15) 给出弱主序在固定星数上限后的最终充分性及从六问起的反例。该处补满的反例含有长为 $2^k$ 的星，超出本文限制。[第 13 页定理 4.1](https://arxiv.org/pdf/2609.38284v2#page=13) 及附录 A.1 使用按非增星长交替指定纯方向的做法。

**[3] F. Karpelevitch.** [Certified exact bounds for adaptive quantitative group testing with two defectives](https://arxiv.org/abs/2609.38489v1)，v1，2026 年 9 月 29 日。[第 3 页引理 2.1、2.2](https://arxiv.org/pdf/2609.38489v1#page=3) 讨论边上单射的顶点映射和单边补位。[第 11 页引理 A.1](https://arxiv.org/pdf/2609.38489v1#page=11) 用矩形的逐行展开给出必要条件。在展开图中，一个列顶点的各副本能被分别选择。本文只在当前历史下真实顶点不交的分量上独立操作。

**[4] F. Karpelevitch.** [Quantitative group testing with a fixed shore: sharp asymptotics and exact formulas](https://arxiv.org/abs/2611.09076v2)，v2，2026 年 11 月 25 日。[第 7 页引理 3](https://arxiv.org/pdf/2611.09076v2#page=7) 在总行数 $m$、块数 $s$ 和 $k\ge m-s$ 时给出多块宽度和的必要界。[第 14 页定理 S1](https://arxiv.org/pdf/2611.09076v2#page=14) 讨论给定行数列表和权重时的最优宽度亏损。

**[5] Y. Zheng.** [Exact losses in quantitative group testing with a fixed shore](https://doi.org/10.5281/zenodo.25117916)，Zenodo 预印稿，2026 年 12 月 12 日。[原文](https://zenodo.org/api/records/25117916/files/16_%E7%BE%A4%E6%B5%8B%E8%AF%95_Discovery.pdf/content) 第 3–4 页引理 3.1 加强多块宽度亏损的必要界。第 6 页引理 4.1 给出规范星列前段加一个矩形的充分条件。本文要求对每一个给定的合格矩形并都保证可解。

## 本文证明和程序

本稿 M3 用同一组条件连接两种归约。第 3 节在星的总长至少为 $100B_t^2$ 时标记足够多的星，先给两列确定方向再填数。首答为纯回答时，第二问按面积从小到大选取早切块，保证两个纯方向均有足够的分量。第 4 节把较少的星边全部归入特殊部分，使用同短侧预留分量抵消星造成的纯计数差。两种归约都对存活块控制短侧，至多两问后可重新分类。第 6 节用显式预算和 [8] 的星形收尾完成精确下界。

[查询与重数记账](verification/queries.py)、[多星分配](verification/many.py)、[少星分配](verification/few.py) 和[输入生成](verification/cases.py) 根据本项目两条构造及独立核验程序整理。[局部检查](verification/local.py) 中的带标号顶点重建改自 [8] 的复验入口。[逐星构造](verification/star_cut.py) 和[小树检查](verification/check_stars.py) 沿用 [8] 的程序并更新说明。[按重数递推](verification/forest.py) 用于连接大预算路径与小预算收尾。[总入口](verification/verify.py) 只依赖同目录程序和 Python 标准库，重算后比对[预期结果](verification/results.json)。检查范围见[随稿说明](README.md)。

中文 PDF 的[字符映射脚本](typesetting/embed_cjk.py) 沿用 [8] 的排版程序。排版工具不参与数学核验。全称结论不依赖任何有限算例的输出。
