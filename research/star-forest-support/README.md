# 星形森林自适应寻边的精确支撑阈值

[中文论文](paper-zh.pdf) · [中文 LaTeX](paper-zh.tex) · [English paper](paper-en.pdf) · [English LaTeX](paper-en.tex) · [来源与版本 / Sources](SOURCES.md) · [SHA256SUMS](SHA256SUMS)

**研究预印稿 B1，2026 年 12 月 30 日。** 中英文两份论文均含完整论证，使用同一套节号、命题号、公式号和计算证书。研究、写作和复验由 Codex 辅助完成。项目内部核验已经覆盖数学论证和计算，未经外部学术同行评审。

在若干颗顶点不交的星中寻找一条未知边。每次询问给出所选顶点集中有几个未知边端点，后续询问可依此前回答改变。星长为边数，支撑只计非空星。对非增、允许补零的星长列，要求每个前缀都满足

$$
\sum_{i=1}^{s}a_i\le\sum_{j=0}^{k}\binom{k}{j}\min(s,2^j).
$$

**定理 1** 证明，对所有整数 $k\ge10$，上述条件保证最坏情形至多 $k$ 问可解的最大统一支撑上限为

$$
B(k)=2^{\lfloor k/2\rfloor+1}.
$$

支撑可取等号，总长无须饱和。目标是 [Karpelevitch 第 2 版第 18 页猜想 6.1](https://arxiv.org/pdf/2609.38284v2#page=18)。多一颗星的反例属于原文定理 4.1。本文给出整个界内的充分性。

## 阅读顺序与中英文页码

| 节 | 中文起页 | English first page | 内容 / Topic |
|---|---:|---:|---|
| 1–2 | 2 | 2 | 模型、多树归纳、单区间归约 / Model, several trees and interval reduction |
| 3 | 4 | 5 | 固定方向的单秩割 / Cuts for fixed directions |
| 4 | 6 | 7 | 向充分组加入较低的树 / Adding shorter trees |
| 5 | 9 | 10 | 紧头均分、借量归还与换词 / Balanced heads, loans and word substitution |
| 6 | 11 | 13 | 分块流与 $d\le27$ / Block flows and the finite induction |
| 7 | 12 | 14 | 从 $K=2d=56$ 起的五态递推 / Five states from $K=56$ |
| 8 | 14 | 16 | 全部均分区间的分类 / Exhaustion of the intervals |
| 9 | 15 | 17 | 至 $K=1022$ 的有效参数 / Effective choices through $K=1022$ |
| A | 16 | 18 | 所有偶数 $K\ge1024$ 的显式界 / Uniform bounds for the infinite tail |
| B | 18 | 21 | 相邻带插值与 13 种模式 / Interpolation for 13 band configurations |
| C | 20 | 23 | 复验及算术范围 / Computation and arithmetic bounds |

## 离线复验

完整解压，在含本说明的目录运行。机器上应已安装 Python 3.12 和带 GNU 标准库的 g++，并允许在系统临时目录编译和执行程序。复验只用 Python 标准库，支持把环境变量 `CXX` 设为编译器可执行文件的完整路径。不要关闭 Python 或 C++ 的断言。

~~~text
python -I -B -S verification/verify.py
~~~

[总入口](verification/verify.py) 先按字节检查清单，再串行运行全部六段，临时编译四个 C++14 程序。不需要网络、搜索器、预编译程序或已有流量日志。完整复验成功以以下一行结束。

~~~text
VERIFIED foundation graph prefix middle seam cross
~~~

仅核对完整性可执行 `python -I -B -S verification/verify.py --check-only`。参数为一个或多个阶段名时只重放相应部分。单段成功仅验证那一段计算。勿把复编 PDF 写回已校验的发行目录。请保留原换行，特别是 [六份数据](verification/data) 的原始字节。

| 阶段 / Stage | 核验范围 / Coverage |
|---|---|
| `foundation` | 自由权、六项小头、七档扩充、前 17 条记录 / Free weights, six small heads, seven height classes, first 17 records |
| `graph` | 46 个依赖节点、80 个指定头节点 / 46 dependency records and 80 head records |
| `prefix` | 310 条低秩表及相应高秩不等式 / 310 prefix records and their higher-rank bounds |
| `middle` | 一致配比、间距及其后 2,110 个状态 / Uniform letter bounds, separation and 2,110 further states |
| `seam` | 13 种带型共 111,298,582 个割 / 111,298,582 cuts across 13 modes |
| `cross` | 第二套实现，独立重建 453 条记录及其余主要计算 / Second implementation, rebuilding all 453 records and the other main computations |

[主程序](verification/src) 与 [第二套程序](verification/cross) 共用数据和少量字面量表。第二套程序实际建立 5,592,369 张流网络，按调用计覆盖 160,127,987,187,162,532 个区间次。这个数包括分块插值和重复调用。论文附录 C 说明两套实现范围的差异。无限范围由正文的归约和附录的估计、插值来覆盖。引用的原文小支撑定理作为已证结果使用。

## The exact support threshold for adaptive edge search in star forests

**Research preprint B1, 30 December 2026.** The English and Chinese papers each contain the proof, with matching section, theorem and equation numbers. Codex assisted the research, writing and verification. The checks are internal to the project. The work has not been peer reviewed.

One edge is hidden in a disjoint union of stars. Each adaptive test counts its endpoints in a chosen vertex set. For all integers $k\ge10$, Theorem 1 proves that the largest number of nonempty stars for which the prefix inequalities above always suffice is $2^{\lfloor k/2\rfloor+1}$. This includes the boundary and unsaturated inputs. The question is [Karpelevitch's Conjecture 6.1, v2, page 18](https://arxiv.org/pdf/2609.38284v2#page=18). The one-extra-star obstruction is his Theorem 4.1. This paper proves the matching sufficiency result.

### Offline verification

Extract the entire package. From the directory containing this file run the command below using Python 3.12 and g++ with the GNU C++ standard library. The default compiler is `g++`. To change it, set `CXX` to an executable path. The system temporary directory must allow compilation and execution. Keep assertions enabled. The verifier uses only the Python standard library and compiles four programs locally. No network access is needed.

~~~text
python -I -B -S verification/verify.py
~~~

Expect `VERIFIED foundation graph prefix middle seam cross` at the end. Append `--check-only` to check only the manifest, or append stage names from the table to replay a subset. The two implementations share the certificate data and literal tables. The second builds 5,592,369 networks covering 160,127,987,187,162,532 interval occurrences, including repeated calls and interpolation. See Appendix C for the exact extent of each calculation. The proof of coverage for infinite ranges is mathematical. The cited small-support results are used as theorems.

## 离线复编 / Rebuilding the papers offline

把两份 TeX 复制到新的空目录。每份源文件均可独立编译，文献表已内嵌。使用安装了 amsmath、amssymb、amsthm、geometry、xcolor、hyperref、ctex 和 Fandol 字体的完整 XeLaTeX 环境，或资源已经缓存的 Tectonic。XeLaTeX 各运行两遍，若交叉引用仍提示变化则再运行一遍。

Copy the two standalone sources into a fresh directory. The bibliography is embedded. Use a local XeLaTeX distribution with the packages and fonts listed above, or Tectonic with the required resources cached. Repeat XeLaTeX until references stabilize.

~~~text
xelatex -halt-on-error paper-en.tex
xelatex -halt-on-error paper-en.tex
xelatex -halt-on-error paper-zh.tex
xelatex -halt-on-error paper-zh.tex
~~~

本发行版采用已缓存的 Tectonic 0.17.0+20260731，环境变量 `SOURCE_DATE_EPOCH=1798599600`。等效的离线编译命令如下。

The distributed PDFs were built with Tectonic 0.17.0+20260731 in cached-only mode, with `SOURCE_DATE_EPOCH=1798599600`.

~~~text
tectonic --only-cached paper-en.tex
tectonic --only-cached paper-zh.tex
~~~

中文发行 PDF 另为三种 Fandol 字体加了 ToUnicode 映射，方便搜索和复制。可选用 [embed_cjk.py](typesetting/embed_cjk.py) 复现。将脚本复制到复编目录，另备 pypdf 6.21.4 和 pdfminer.six 20251230，输出名须未被占用。

For the Chinese PDF the optional helper adds ToUnicode maps for three Fandol fonts without changing page contents. Copy it into the build directory with pypdf 6.21.4 and pdfminer.six 20251230 installed locally. Choose a new output file.

~~~text
python embed_cjk.py paper-zh.pdf paper-zh-searchable.pdf
~~~

工具和字体版本会影响 PDF 字节。清单用于校验发行文件，复编应比较内容和页面。The manifest authenticates the distributed bytes against their recorded hashes. Rebuilds may differ in bytes with different fonts and tools. Compare the rendered content.
