# 来源、版本和证明依赖 / Sources, versions and proof dependencies

[中文论文](paper-zh.pdf) 与 [English paper](paper-en.pdf) 的文献序号一致。期刊按印刷页，预印稿按指定版本的 PDF 页序。The two papers use the same reference numbers. Page references follow the printed journal and the PDF of the specified preprint version.

## [1] Martin Aigner

[Search problems on graphs](https://doi.org/10.1016/0166-218X%2886%2990026-0). *Discrete Applied Mathematics* **14** (1986), 215–230.

端点计数的寻边模型见该文摘要。Aigner 的规范星长与必要前缀不等式见下列文献 [2] 的[第 1 页](https://arxiv.org/pdf/2609.38284v2#page=1)。本文第 2 节按固定纯位置重新证明所需界，并把它推广到有限树高重集。

The abstract describes the endpoint-counting model. For Aigner’s canonical star lengths and necessary prefix inequalities see [page 1 of reference 2](https://arxiv.org/pdf/2609.38284v2#page=1). Section 2 proves the needed inequalities by fixing the pure answer positions and extends them to a finite multiset of heights.

## [2] Fedor Karpelevitch

[Aigner’s majorization conjecture in quantitative group testing: counterexamples and eventual sufficiency for star forests](https://arxiv.org/abs/2609.38284v2). arXiv:2609.38284v2, 6 November 2026. [Versioned PDF](https://arxiv.org/pdf/2609.38284v2).

本稿以第 2 版的编号和量词为准。核对用的原文 PDF 的 SHA-256 如下。包内不附该论文或其外部程序。This work uses the numbering and quantifiers in version 2. The source PDF inspected has the following SHA-256. The source paper and its external programs are not redistributed.

~~~text
0f928e2ff389b2ef027e1aec2500f5c5114b80c21426f81bb9140b4c64b586b5
~~~

| 原文位置 / Location | 用途 / Use |
|---|---|
| [第 1–2 页 / pp. 1–2](https://arxiv.org/pdf/2609.38284v2#page=1) | 定理 1.1 给出五问以内充分性及此后一般逆命题的失败。定理 1.2 给出固定支撑的最终充分性，供背景说明。Theorems 1.1 and 1.2 give the five-test base and the context of the unrestricted and fixed-support questions. |
| [第 2 页 / p. 2](https://arxiv.org/pdf/2609.38284v2#page=2) | 定义 $B(k)$。引用定理 1.3 的小支撑充分性，特别是三行任意预算，六、七问 16 行及八、九问 32 行。Definition of $B(k)$ and small-support consequences of Theorem 1.3 used for three labels at any height, 16 at six or seven tests and 32 at eight or nine. |
| [第 3–4 页 / pp. 3–4](https://arxiv.org/pdf/2609.38284v2#page=3) | 第 2 节给出纯回答、规范容量和兼容首问的流判据，特别是引理 2.2。Section 2, especially Lemma 2.2, for pure answers, capacities and the common allocation at a first cut. |
| [第 13–14 页 / pp. 13–14](https://arxiv.org/pdf/2609.38284v2#page=13) 及 [附录 A.1 / Appendix A.1](https://arxiv.org/pdf/2609.38284v2#page=20) | 定理 4.1 的超出一星反例提供本文全部上界。交替首问只保证三个子问题满足主序。本文在较小或已解支撑上调用它。Theorem 4.1 supplies the upper bound. Its alternating cut gives majorized children whose solvability must still be justified. |
| [第 18 页 / p. 18](https://arxiv.org/pdf/2609.38284v2#page=18) | 猜想 6.1 对所有整数 $k\ge10$ 的等式。Conjecture 6.1, including both parities and equality at the proposed support limit. |
| [第 22 页 / p. 22](https://arxiv.org/pdf/2609.38284v2#page=22) 与 [第 26 页 / p. 26](https://arxiv.org/pdf/2609.38284v2#page=26) | 24 行七问和五问的候选半集分别限制自附录 A.3 与 B.3。六问前两个 24 行半集恰与附录 A.3 的 $J_3,J_4$ 在前 24 行的限制一致。程序重验全部六项。The 24-row half-sets at seven and five tests restrict the partitions of Appendices A.3 and B.3, respectively. The first two 24-row sets at six tests coincide with the restrictions of $J_3,J_4$ from Appendix A.3. The code checks all six cases. |

## 本文的论证与计算 / Argument and computations in this work

第 2 至 9 节及附录 A、B 证明匹配的充分性。关键步骤包括联合树高重集、指定头均分与保持词集的替换、五态分组以及两个无界范围的估计。单区间检验使用最大流最小割及整数流，正文给出割的形式和归约。支撑数可取到上限，补满再删边涵盖总长不取等的输入。本文不以任何其他项目的论文、搜索日志或未证明猜想作前提。

Sections 2–9 and Appendices A–B prove the matching sufficiency result. They use grouped trees, balance and word-preserving substitution on a tight head, five simultaneous states, and uniform estimates for the two infinite ranges. The interval checks use max-flow min-cut and integral flows in the form derived in the paper. Padding and restriction cover unsaturated inputs. No other project paper, discovery log or unresolved conjecture is required.

| 证据 / Evidence | 说明 / Description |
|---|---|
| [小头](verification/src/check_balanced.py) · [十问](verification/src/ten.py) · [字符表](verification/src/transition.py) | 固定半集、起始掩码与低秩变号字符。Fixed half-sets, initial masks and low-rank characters. |
| [12](verification/data/twelve.json) · [14](verification/data/fourteen.json) · [16](verification/data/sixteen.json) | 平均区间检验的 5、6、4 个分组。The five, six and four grouped induction records after the first two. |
| [base11](verification/data/base11.json) · [window27](verification/data/window27.jsonl) · [low10](verification/data/low10.jsonl) | 46 个依赖节点、80 个共同头节点、310 个前缀。46 dependency records, 80 common-head records and 310 prefixes. |
| [主检查器](verification/src) · [独立实现](verification/cross) | 两套程序重建容量及检验。共用上列数据及字面量，附录 C 区分适用范围。Two implementations reconstruct capacities and run the checks. They share the listed inputs. See Appendix C for their respective coverage. |
| [中文字体映射 / CJK helper](typesetting/embed_cjk.py) | 沿用本项目系列的 PDF 文本映射工具，核对原页面内容流未变。The PDF mapping utility used in this research series checks that the page content streams are unchanged. |

研究、写作和复验由 Codex 辅助完成。项目内部核验包含两路数学与计算检查，未代替学术同行评审。引用的原文定理作为文献结论，本包没有复验其全部附录证书。本文不作优先权声明。

Codex assisted the research, writing and verification. Two internal checks covered the mathematics and computations. This preprint has not been peer reviewed. The cited theorems are used as literature results. The package does not replay every certificate in the cited preprint. No priority claim is made.
