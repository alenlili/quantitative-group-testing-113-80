# 来源、适用范围与版本

[中文稿](paper-zh.tex) 和 [英文稿](paper-en.tex) 的书目顺序相同。以下按本稿引用的固定版本列出。论文从检测模型直接证明全部所需命题。外部材料用于说明先例、问题来源和适用范围。稿件由 Codex 辅助推导、写作与程序核验，内部审查不等于学术同行评审。未作优先权声明。

## 两份项目基线

**[6] 原矩形并问题。** [When edge counting suffices for adaptive quantitative group testing](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/PAPER.md)，固定提交 `79f9100a3b1d69a62963f847a948364b7850de67`。该稿的 $D_k$ 即本文 $D_k^{\mathrm{rect}}$。其定理 1 已证明同阶增长和相同上界，允许任意多个分量及满容量。其引理 2 使用同形配对、互补检测、制造单边以及两纯回答共同调节。

**[7] 已签收的二分图推广。** [Full-capacity adaptive edge search in bipartite graphs](https://github.com/alenlili/quantitative-group-testing-113-80/blob/a160fc9973de110127cdbc0ec848d8640d08a41c/research/bipartite-edge-search/paper-en.pdf)，固定提交 `a160fc9973de110127cdbc0ec848d8640d08a41c`。[公开版目录](https://github.com/alenlili/quantitative-group-testing-113-80/tree/a160fc9973de110127cdbc0ec848d8640d08a41c/research/bipartite-edge-search) 另有中文稿、源文件和复验材料。其定理 1 包括

$$
D_{38+h}^{\mathrm{bip}}\ge\left\lfloor(4+2(3/2)^{h/2})^2\right\rfloor,
\qquad D_k^{\mathrm{bip}}\le D_k^{\mathrm{rect}} .
$$

按 $k=38+h$ 归一化，该显式下界的首项系数是 $4(2/3)^{38}$。其引理 3、4 已有单边保留、同步加一和推迟部分分量缩小的步骤。本文把每组三问中允许暂时保持原面积的矩形和随后用于补足纯边的碎片分开处理，单边只在本组三问内调配。

## 图搜索和星形森林

**[1] M. Aigner.** [Search problems on graphs](https://doi.org/10.1016/0166-218X%2886%2990026-0), *Discrete Applied Mathematics* 14 (1986), 215–230。[出版者正文](https://www.sciencedirect.com/science/article/pii/0166218X86900260?via%3Dihub) 第 216 页说明自适应检测和计数下界，第 217 页式 (5) 及下文给出逐矩形检测规则，以及从单个矩形出发通过减半归约到星形森林的方法。该处利用两个纯回答所得图能嵌入混合回答所得图。本文的满容量输入需要在每个回答下都实现精确三等分。

- 第 218–219 页定理 1 及式 (7) 给出一族满容量可解的规范星形森林，规范星长列有 $2^k$ 个正项，总和 $3^k$，末项 1。
- 第 222–223 页定理 4 给出任意给定星数的总长度必要上界，即规范列的相应前缀和。取 $2^k-1$ 颗星得到 $3^k-1$，足以推出本文定理 1 的上界。本文用全纯串另给直接证明。

**[2] F. Karpelevitch.** [Aigner’s majorization conjecture in quantitative group testing: counterexamples and eventual sufficiency for star forests](https://arxiv.org/abs/2609.38284v2)，2026 年 11 月 6 日 v2。[定理 1.1 和 1.2](https://arxiv.org/pdf/2609.38284v2#page=1) 证明星长的弱主序条件在至多五问时充分，六问起每个预算都有反例，预先固定星数上限时最终充分。满容量可解星形森林的星数至少为 $2^k$，不能直接套用固定星数的最终充分性。[定理 4.1](https://arxiv.org/pdf/2609.38284v2#page=13) 以及附录 A.1 使用按星长降序、奇偶位交替指定纯方向的首问。本文另用整数预留同时保证三个后继的非空星数和最大星长，直接证明小轮基步。

**[3] F. Karpelevitch.** [Certified exact bounds for adaptive quantitative group testing with two defectives](https://arxiv.org/abs/2609.38489v1)，2026 年 9 月 29 日 v1。[第 3 页引理 2.1、2.2](https://arxiv.org/pdf/2609.38489v1#page=3) 涵盖边上单射的顶点映射拉回策略、独立边补位。本文在第 2 节直接说明虚拟合星和限制回原图。原矩形的不同行有共享顶点，仅在同一历史下各块已顶点不交时才可各自检测。

## 固定短侧及多矩形结果

**[4] F. Karpelevitch.** [Quantitative group testing with a fixed shore: sharp asymptotics and exact formulas](https://arxiv.org/abs/2611.09076v2)，2026 年 11 月 25 日 v2。[第 7 页引理 3](https://arxiv.org/pdf/2611.09076v2#page=7) 给出多块宽度亏损的必要界。[第 14 页定理 S1](https://arxiv.org/pdf/2611.09076v2#page=14) 在固定行数列表与权重下研究宽度优化。

**[5] Y. Zheng.** [Exact losses in quantitative group testing with a fixed shore](https://doi.org/10.5281/zenodo.25117916)，Zenodo 预印稿，2026 年 12 月 12 日。[原文](https://zenodo.org/api/records/25117916/files/16_%E7%BE%A4%E6%B5%8B%E8%AF%95_Discovery.pdf/content) 第 3 页引理 3.1 加强多块亏损必要界，第 6 页引理 4.1 给出规范星列前段加一个矩形的充分条件。这些问题限定了行数、宽度或特定结构。本稿的充分条件须覆盖每个满足面积上限的给定矩形并。

## 本文证明与复验材料

此前未发表的星形草稿曾尝试通过五问主序基步、星长分组及整数区间作递推。本文第 4 节使用逐列预留混合边的自足证明。未将该草稿、九轮计算、固定支持数证书或外部程序作为证明前提。

两种语言均采用引理 2 的同一组参数 $A=\lfloor q_t\rfloor$、$36A$、$6A$ 和 $6\sqrt{q_t}$。程序由本项目的矩形构造、星形构造及核验实现整理而成。[数学复验入口](verification/verify.py) 的全部输入生成逻辑和 [预期摘要](verification/results.json) 均随包提供。可选的 [字符映射脚本](typesetting/embed_cjk.py) 改编自 [7] 的[同名排版文件](https://github.com/alenlili/quantitative-group-testing-113-80/blob/a160fc9973de110127cdbc0ec848d8640d08a41c/research/bipartite-edge-search/typesetting/embed_cjk.py)，仅更新标题检查。文献正文、历史草稿和旧版程序未随包复制。
