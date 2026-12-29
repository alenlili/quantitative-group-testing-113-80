# 来源、版本与结论归属

本稿讨论三值检测下的单条未知边。两份论文的定理、引理和参考文献编号相同。稿件由 Codex 在给定研究材料基础上辅助推导、写作与代码复验，内部复核不等同于独立学术同行评议。未作优先权声明。

## 公开基线与未公开材料

公开基线为 [alenlili/quantitative-group-testing-113-80 的指定版本](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/PAPER.md)，提交 `79f9100a3b1d69a62963f847a948364b7850de67`。下列文件均以该提交为准。主文 Git 对象为 `98ca1e69ff08abdfa7d73c5654e5dd1b4ea1d8fa`。

| 材料 | 本稿采用的内容与范围 |
|---|---|
| [公开矩形并预印稿](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/PAPER.md) | 定理 1 已在矩形并上证明 $\Theta((3/2)^k)$。对整数 $t\ge0$，显式下界为 $D_{50+t}^{\rm rect}\ge\lfloor64(1+(3/2)^{t/2})^2\rfloor$。全纯串、单边补位、两轮追赶、边对势及前缀分配均有前身。 |
| [附文 FINITE](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/FINITE.md)、[TRANSFER](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/TRANSFER.md)、[来源表](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/SOURCES.md) | 三轮重数中点、混合路径约束、有限边界和转移的充分区间留在附文。F2 的单边、二边星和四环判据已由 Hwang 与 Lee 的分类覆盖。 |
| 《任意简单二分候选图上的满容量边搜索》，2026 年 12 月 29 日，未公开项目稿 | 已提出任意简单二分图的同阶结论和 $D_{74+h}^{\rm bip}\ge\lfloor256(1+(3/2)^{h/2})^2\rfloor$ 的候选证明。引入标记边的度数操作、低度顶点的单侧切分和二分图上的二值编码。文献 [13] 据这一稿定位。 |
| 本稿，中文与英文同版 | 采用 $38+h$ 轮的确定性证明。用两侧小度数之和选定同一侧，在整个目标区间控制取整。按 $a-d-e+1$、$d$、$d-e$ 先后配对，实现两个纯计数同时加一。恰留 $3B$ 条旧单边，其他单边仍可用。收尾只按 $(a,p)$ 配组，不要求同构。 |

公开稿与未公开稿均有独立的证明复核记录。正文从模型直接证明所用命题。旧稿中的随机查询、极点取整及旧常数不构成本稿的引理。按同一预算比较，取 $k=50+t$ 时本稿使用 $h=12+t$。此时 $4+2(3/2)^6s_t>8(1+s_t)+1$，平方并下取整仍严格改善旧矩形界。

### 输入版本指纹

以下为 SHA-256。先前本地矩形稿与公开稿有表述和出处差别，正文只引用公开版。内部审核稿仅作检查提示。

~~~text
4aec1dbd6023590278705d85ed8cde6e79968211514d5abeae86ffda48856c48  research/edge-counting/PAPER.md (79f9100a3b1d)
525aafb023cb78b1c1b2aa023a41b1f1cd21accafcc3edabf928976a3fe2fa56  research-13-group-testing/delivery/PAPER.md
df5ac3523b2f1725cf20632926e6845d515bd429f146b84ebd46b3cd5a30e90c  research-outlook-18-13/delivery/bipartite.md
eac386ebecea15a8923e2ba461ec57380afa2c5fd657ff359e11ac615edc1118  research-outlook-18-13/docs/review-13.md
~~~

输出版本以 [SHA256SUMS](SHA256SUMS) 为准。两种语言均明确了辅助分量的选侧与翻转方向、等分时按位置计重的四份切分、剩余轮数不足两轮时的标记上限，以及计算 $B_h$ 的整数式。推论 8 要求 $e(H)>0$，允许最大可解副本数为零，此时取空图。输出不包含旧项目代码、树文件或历史草稿。

## 先例与查证范围

- **图搜索。** [Aigner 1986](https://doi.org/10.1016/0166-218X%2886%2990026-0) 和 [Andreae 1989](https://doi.org/10.1016/0166-218X%2889%2990030-9) 查到出版者摘要。最大度为三的森林除有限个例外外达到信息界的归属据 [Colbourn 评论 Zbl 0668.68074](https://api.zbmath.org/v1/document/4094836)。该结论允许单棵树任意大。本文控制分量边数，允许偶环和增长的度数，两者的假设各有侧重。
- **路径与环。** [Hwang 与 Lee 2001 全文](https://ir.lib.nycu.edu.tw/handle/11536/29341/1/11536-29341-1.pdf) 第 299 页定理 1 将路径并结果归于 Aigner，第 301–302 页定理 7 给出路径与环的不交并分类，第 302 页给出满容量环并的奇偶障碍。将后者用于三角形并，再用路径并结果，就得到所有简单图的统一阈值为 2。本稿另给短证明。
- **星形森林。** Aigner 专著第 3.3 节的式 (3.12) 及命题 3.24–3.25 按 [Karpelevitch 的有限论文第 2.1 节](https://arxiv.org/html/2609.38489v1#S2.SS1) 及[星形森林论文第 2 节](https://arxiv.org/pdf/2609.38284v2#page=3) 转引，未直接取得该书原页。规范星长列表有 $2^k$ 个正项，和为 $3^k$，末项为 1。因而 $2^k-1$ 颗星不能承载满容量。本稿的全纯串证明独立给出上界。固定星数的最终主序充分性和一般反例属于上述星形森林论文。
- **度数子集和。** [Brown 1961](https://doi.org/10.2307/2311150) 的判据据[作者 1978 年重述的式 (1)](https://www.fq.math.ca/Scanned/16-1/brown1.pdf) 核对。在正度数序列之前补 $T-1$ 个 1，有限间隙形式即可从该判据推出。图上如何选定一侧另需证明。[Juan 与 Chang 2002](https://doi.org/10.11650/twjm/1500407400) 的[引理 5–7](https://scholars.lib.ntu.edu.tw/server/api/core/bitstreams/63d50f8e-13b6-40a3-8039-b843dc562b7d/content#page=4) 涉及二值检测，允许调整两侧以控制诱导边数。以 $K_{3,3}$ 为例，可取到四边诱导子图，单侧度数子集和却只能为 0、3、6、9。
- **单个矩形及多块估计。** [Karpelevitch 的固定短侧论文](https://arxiv.org/abs/2611.09076v2) 给出短侧固定的渐近公式和多块亏损下界。更早的五行工作 [Li、Wu 与 Triesch 2018](https://doi.org/10.1016/j.dam.2018.05.026) 只按书目与[有限论文第 3.2 节](https://arxiv.org/html/2609.38489v1#S3.SS2) 转述比对，主文不引用其具体公式。以上查核不能排除未取得的文献中还有相关结果。

## 有限结论与形式化边界

[公开九轮合并稿](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/PAPER.md) 已给出 $n(9,80)=112$ 与 $n(9,92)=98$。可行树的上游包括 Karpelevitch 的[复验材料](https://doi.org/10.5281/zenodo.23006289)，具体改编、混合分支、许可和原项目沿革见[同版本 NOTICE](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/NOTICE.md)。相邻排除分别是 $113\times80$ 和 $99\times92$。反对角转移的目标是 $113\times79$ 和 $99\times91$，并非上述排除对象。[原猜想](https://arxiv.org/pdf/2609.38489v1#page=9) 与[附文的充分区间](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/research/edge-counting/TRANSFER.md) 分开处理。本稿未判定这两个转移目标，也未复算九轮外部证书。

据[原项目的形式化说明](https://github.com/alenlili/quantitative-group-testing-113-80/blob/79f9100a3b1d69a62963f847a948364b7850de67/README.zh-CN.md)，原有 Lean 工作涵盖两例正例的最优轮数、相邻实例的区间和检查器的条件健全性。大规模否定证书求值仍依赖外部计算。该 Lean 工作不覆盖本文的一般定理，随稿程序仅检验文中明确说明的有限范围。
