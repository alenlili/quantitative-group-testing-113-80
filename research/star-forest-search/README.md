# 星形森林的自适应寻边

**稀疏证书、联合容量与支撑阈值**

**Adaptive edge search in star forests**

Sparse certificates, joint capacities and the support threshold

[中文论文](paper-zh.pdf) · [中文 LaTeX](paper-zh.tex) · [English paper](paper-en.pdf) · [English LaTeX](paper-en.tex) · [来源与依赖 / Sources](SOURCES.md) · [核验程序 / Verifier](verification/verify.py) · [SHA256SUMS](SHA256SUMS)

**研究预印稿，2027 年 1 月 1 日，未经同行评审。** 研究、写作和复验由 Codex 辅助完成。两种语言各含完整证明，章节、命题和公式共用编号。可按问题选择阅读顺序。

**Research preprint, 1 January 2027. Not peer reviewed.** Codex assisted the research, writing and verification. Both language versions contain full proofs with matching section, theorem and equation numbers.

## 能解决哪些问题

在顶点不交的星形森林中识别一条隐藏边。每次询问返回所选顶点集中有几个隐藏边端点，允许任意确定性自适应询问，要求最坏至多 $k$ 问。星长为非负整数，$n$ 为非空星数。空输入直接接受。

**给定星长，是否可解？** 定理 1 给出充要判据。至多标记 $n-1$ 个互不可比的回答历史，只展开它们及其前缀，在边界分配规范槽。核实一份表只需检查槽互斥、逐星相容及容量。命题 6 在 $k\le 2\log_2 n$ 时保证存在 $O(n^{1.99})$ 位正证。定理 7 给出精确求解、判否和策略恢复。一般求解仍可达指数成本，未得到一般短负证。

**什么时候只查前缀就够？** 定理 8 对[已公开的支撑定理](https://github.com/alenlili/quantitative-group-testing-113-80/blob/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/paper-zh.pdf)给出新证明。对 $k\ge10$，统一支撑阈值为 $B(k)=2^{\lfloor k/2\rfloor+1}$。自 18 问起只同时归纳三个状态，辅助树仅在前 24 行独立变向。定理 10–12 包括固定三方向表的精确权域、弦两侧平均量和任意平衡周期表的有限判据。

**树数和高度缺口都增长时呢？** 定理 9 处理双树和附加树，定理 16 允许混合高度。推论 17 给出一族精确界。取 $n=2^{d+1}$、$k=2d-u$、$u\to\infty$ 且 $u\le d/200$。先作 $r=\lceil .49u\rceil$ 次只选叶子的询问，再作 $k$ 次一般询问，所有充分大的参数均以前缀上界 $2^rH_k$ 为充要条件。若再有 $u=o(\sqrt d)$，该界在所有前缀上都达到一般 $k+r$ 问必要界的 $1-o(1)$。在一般询问模型中这里给出充分域。附录 E 的常数只保证存在性，命题 18–19 给出比较界。

**超出阈值一颗星如何处理？** 推论 2 覆盖 $k\ge10$、恰有 $B(k)+1$ 颗非空星的全部输入，包括非饱和情形。取 $h=2^{\lfloor k/2\rfloor}$，$U=g_k(h+1)$，星长按非增序排列。定理 20 的附加必要条件只用于 $a_n\le U$。当 $a_{h+1}\le U$ 时，它们与弱主序合起来充要，推论 21 给出精确删边距离。$a_n>U$ 时尾部为空，须跳过这些条件。第 17 节给出可解实例。其余未决情形用定理 1 或定理 7。

## What can be decided?

One edge is hidden in a vertex-disjoint star forest. Tests count its endpoints in any chosen vertex set. We allow all deterministic adaptive strategies with at most $k$ tests in the worst case. Lengths are nonnegative integers and $n$ counts positive rows. Accept an empty input immediately.

**Given the lengths, is search possible?** Theorem 1 gives an exact criterion. Mark at most $n-1$ incomparable answer histories, expand just the marks and their prefixes and assign canonical slots on the frontier. A supplied allocation needs only slot, compatibility and capacity checks. Proposition 6 gives a positive certificate of $O(n^{1.99})$ bits for $k\le 2\log_2 n$. Theorem 7 gives exact decision, rejection and strategy recovery. General search can still take exponential time. No general short negative certificate is claimed.

**When do prefix inequalities suffice?** Theorem 8 gives a new proof of the [previous support theorem](https://github.com/alenlili/quantitative-group-testing-113-80/blob/eb6bdd7361c4566d898ee66dd2fea0990f6b78ab/research/star-forest-support/paper-en.pdf). For $k\ge10$ the uniform threshold is $B(k)=2^{\lfloor k/2\rfloor+1}$. From 18 tests it uses three simultaneous induction states and separate auxiliary directions only on the first 24 rows. Theorems 10–12 give an exact three-direction region, two-sided chord averages and a finite test for arbitrary balanced periodic tables.

**What if both multiplicity and height deficit grow?** Theorem 9 treats two trees and additional trees. Theorem 16 allows mixed heights. In Corollary 17 let $n=2^{d+1}$, $k=2d-u$, $u\to\infty$ and $u\le d/200$. For $r=\lceil .49u\rceil$ initial leaf-only tests followed by $k$ unrestricted tests, the prefix bounds $2^rH_k$ are exact for all sufficiently large parameters. If also $u=o(\sqrt d)$ they reach $1-o(1)$ of the unrestricted necessary bounds at every prefix. This gives a sufficient region for unrestricted search in $k+r$ tests. The constant in Appendix E is for existence, and Propositions 18–19 give comparisons.

**One extra star?** Corollary 2 covers every input with $B(k)+1$ nonempty stars at $k\ge10$, including unsaturated totals. Put $h=2^{\lfloor k/2\rfloor}$ and $U=g_k(h+1)$ and sort lengths in nonincreasing order. Apply the extra necessities of Theorem 20 only for $a_n\le U$. Together with weak majorization they are exact for $a_{h+1}\le U$, where Corollary 21 gives the exact deletion distance. Skip these inequalities for the empty tail $a_n>U$. Section 17 gives positive examples. Use Theorem 1 or 7 for unresolved cases.

## 阅读路径 / Reading guide

| 节 / Section | 中文起页 | English first page | 主题 / Topic |
|---|---:|---:|---|
| 1–3 | 3 | 3 | 表分配、反链与位数 / Table allocation, antichains and bit bounds |
| 4 | 6 | 7 | 两种卷积、恢复与判否 / Two convolutions, recovery and rejection |
| 5–6 | 10 | 11 | 联合容量、两侧平均量与周期表 / Joint capacities, averages and periodic tables |
| 7–10 | 14 | 16 | 借还自由权、短头换词、三态归纳与阈值 / Loans, head replacement, three states and the threshold |
| 11–12 | 21 | 23 | 增长参数、限叶首段、反向界 / Growing parameters, leaf-only prefixes and converse bounds |
| 13–15 | 27 | 30 | 临界支撑、位置分配与保护组 / Critical support, positions and protected groups |
| 16–17 | 31 | 35 | 两轮分离、空尾与正证 / Two-round separation, empty tails and certificates |
| A–E | 34 | 37 | 分配证明的有限计算与边界 / Finite computations and boundaries in the allocation proof |
| F | 41 | 45 | 程序与复验 / Software and checks |

## 离线复验 / Offline replay

在含 [SHA256SUMS](SHA256SUMS) 的目录运行。使用 Python 3.10 或更高版本的标准库，保留断言。第一条只核对 28 个文件。第二条前后各核一次，依次做分配证明的有限计算和单个输入判据的回归测试。需要支持 C++14 的 GNU g++。环境变量 `CXX` 可指定单个编译器路径。Windows 使用 `-static`，须有静态库。三个程序串行在临时目录编译。全程不联网，无须先前版本。干净副本中只允许清单本身、可选的同名下载包 `star-forest-search.zip` 及 Python 缓存不列入清单。ZIP 整体指纹见仓库首页。

Run from the directory containing [SHA256SUMS](SHA256SUMS). Use Python 3.10 or later, standard library only, with assertions enabled. The first command checks just the 28 files. The second checks them before and after running the allocation proof computations and the individual-input regressions. Use GNU g++ with C++14 support. Set `CXX` to a single compiler path if needed. Windows builds use `-static` and require static libraries. Three executables are built serially in a temporary directory. No network or prior release is needed. Use a clean copy. Only the manifest itself, the optional download `star-forest-search.zip` and Python caches are outside the manifest. The repository front page gives the archive digest.

~~~text
python -I -B -S verification/verify.py --check-only
python -I -B -S verification/verify.py
~~~

成功末行 / Expected final line

~~~text
VERIFIED star-forest-search
~~~

**分配证明 / Allocation proof.** [allocation](verification/allocation) 中的程序只核算明确列出的有限断言。归纳、无界段归约、询问实现和文献前提仍需读证明。/ The [allocation files](verification/allocation) verify stated finite claims. Induction, unbounded reductions, realization and cited results still require mathematical arguments.

| 检查 / Check | 预期结果 / Expected result |
|---|---|
| [两方向](verification/allocation/axes.py)与[借量](verification/allocation/basis.py) / Directions and loans | `axes 5760 bank 114` |
| [整数头 / Integral heads](verification/allocation/heads.py) | 三个问题共 74 个后缀节点 / 74 suffix nodes over three cases |
| [权重 / Weights](verification/allocation/weights.py) | `small high ranks 3920 rank 5 rays 1530 Pascal bounds 26` |
| [起点 / Bases](verification/allocation/seeds.cpp) | `seeds 22 blocks 39243 direct 32465 points 186987 retests 873 refined 875 sizes 4436 flows 0` |
| [低秩 / Low ranks](verification/allocation/low.cpp) | `low blocks 20 arcs 1111800 boxes passed 6306 negative 2041 flows 19275` |
| [周期 / Periods](verification/allocation/period.cpp) | `period charts 175`，按模式列比较次数 / counts by mode |

**单个输入 / Individual inputs.** 下列测试核对实现与例子。定理 1 的一般证明不依赖有限抽样。/ These tests check implementations and examples. The proof of Theorem 1 is independent of sampling.

| 文件 / File | 内容 / Checks |
|---|---|
| [test_rules.py](verification/test_rules.py) | 直接枚举小例、卷积对照、实际顶点询问和非法表 / Small exhaustive oracles, convolutions, actual vertex tests and malformed tables |
| [test_critical.py](verification/test_critical.py) | 整数位置分配、非饱和构造和延迟例 / Integral allocations, unsaturated constructions and delayed examples |
| [test_boundary.py](verification/test_boundary.py) | 9,900 组整数界、两标记表、十二问删 14 条后核 298,237 个词 / 9,900 arithmetic cases, two marks and 298,237 words after the twelve-test repair |
| [test_empty_tail.py](verification/test_empty_tail.py) | 式 (17.1) 的 54 份表，18 例共 2,540,637 个词，三例仅核转交 / 54 allocations from (17.1), 2,540,637 words in 18 cases, three dispatch-only checks |
| [test_interface.py](verification/test_interface.py) | 一次性输入、补零和状态数上下界 / One-shot inputs, zero padding and domain bounds |

## 一般接口 / General interface

以下命令先进入 `verification`。预算后跟各行长度。`--bounds` 只收长度，不收预算。下列示例依次为小正例、小负例的完整费用表和状态数估计。

For the remaining examples first enter `verification`. Supply the budget followed by lengths. The `--bounds` option takes lengths alone. These examples give a small positive result, a full trace for a negative result and a domain estimate.

~~~text
cd verification
python -B -S criteria.py 2 3 2 2 1
python -B -S criteria.py --trace 2 4 4 1
python -B -S criteria.py --bounds 3 2 2 1
~~~

`--bounds` 通常输出 JSON 整数，如 `{"lower": 10, "upper": 35}`。任一界超过 Python 的十进制转换限制时，`"format": "hex"` 表示两个界都是带 `0x` 前缀的精确十六进制字符串。用 `z = json.loads(output)` 读取后，以 `int(z["lower"], 16)` 和 `int(z["upper"], 16)` 还原。`lower_bits` 和 `upper_bits` 给出各自的二进制位长。位长为 $b$ 的界介于 $2^{b-1}$（含）和 $2^b$（不含）之间。Python 接口 `shape_bounds(a)` 始终返回两个整数。

`--bounds` normally emits JSON integers, for example `{"lower": 10, "upper": 35}`. If either bound exceeds Python's decimal conversion limit, `"format": "hex"` marks both bounds as exact hexadecimal strings prefixed with `0x`. After `z = json.loads(output)`, recover them with `int(z["lower"], 16)` and `int(z["upper"], 16)`. The fields `lower_bits` and `upper_bits` give their bit lengths. A bound with $b$ bits lies in $[2^{b-1},2^b)$. The Python function `shape_bounds(a)` always returns two integers.

[criteria.py](verification/criteria.py) 的公开长度接口只接受内置 `list` 或 `tuple`，预算和长度为非负的 Python `int`，不含布尔值。一次性迭代器先由调用者转为列表，直接传入会在读取前报 `TypeError`。星与叶从 0 编号，零行保留原下标。每张表按 `(星标号, 槽号)` 列出，槽从 1 编号，表的键为回答前缀，空串代表根。表项序列、二元组及词行也应使用列表或元组。

The public length interfaces in [criteria.py](verification/criteria.py) require a built-in `list` or `tuple` and nonnegative Python `int` values for lengths and budget, excluding booleans. Materialize iterators first. A one-shot length iterator raises `TypeError` before consumption. Stars and leaves are zero-based, retaining the positions of zero rows. Table keys are answer prefixes with the empty string for the root. Each entry gives a zero-based label and a one-based slot. Use lists or tuples for entry sequences, pairs and word rows as well.

~~~python
import criteria as c
k, a = 2, [3, 2, 2, 1]
T = c.solve(k, a)
assert T is not None
marks, capacity = c.verify_table(k, a, T)
words = c.expand(k, a, T)
assert c.check_words(k, a, words) == 8
centres, leaves = c.query(words, "")
print(marks, centres, leaves)
~~~

`solve` 无解时返回 `None`。`query` 在给定历史后返回选取的星心和叶，叶由星标号和星内编号定位。正表按最少标记数恢复。保证命题 6 的短度可用第 4.4 节的双变量算法，未在程序中实现。`--trace` 列每层 `pure` 和 `costs` 的有限项，`pure[0]` 为空，形按正行降排。未列项表示在限额内无项。核验拒绝须重算推导和缺项。

`solve` returns `None` on infeasibility. `query` returns centres and leaves for the next test after a history, with leaves indexed within their stars. Recovery minimizes marks. The two-variable method in Section 4.4 for enforcing the slot bound of Proposition 6 is described on paper only. The trace lists finite `pure` and `costs` entries by layer, with `pure[0]` empty and shapes sorted on positive rows. Omitted entries have no solution within the cap. Verify a rejection by recomputing the derivation including missing entries.

**资源风险 / Resource limits.** 完整建表使用 $P(a)\operatorname{poly}(n,k,M)$ 位运算和空间，其中 $M$ 为数值总长。`shape_bounds` 取内接矩形 $j\times a_j$ 的最大计数作为下界，外接矩形 $n\times a_1$ 作为上界。附带的 [65 星正例](verification/two-marks-10.json) 仅下界就超过 $10^{76}$，核其 228 个槽即可。`Solver` 和 `--trace` 显式建表。`solve` 先查空输入、二段上界、主序和规范表，不含第 4.4 节另引的统一支撑捷径。显式核表仍依赖数值 $k$，逐词展开输出 $kM$ 个字符。内存或时间耗尽没有判否效力。

Full tabulation takes $P(a)\operatorname{poly}(n,k,M)$ bit operations and space with numerical total $M$. `shape_bounds` uses the largest count for a contained $j\times a_j$ rectangle and the count for the enclosing $n\times a_1$ rectangle. Even the lower bound exceeds $10^{76}$ for the [65-star certificate](verification/two-marks-10.json). Check its 228 slots directly. `Solver` and `--trace` build the domain. `solve` first checks emptiness, the two-stage bound, majorization and canonical fit. It does not implement the separate uniform-threshold shortcut in Section 4.4. Explicit checking still depends on numerical $k$, and expanding all words outputs $kM$ digits. Resource exhaustion never proves impossibility.

~~~python
import json
from pathlib import Path
import criteria as c
z = json.loads(Path("two-marks-10.json").read_text(encoding="utf-8"))
print(c.shape_bounds(z["a"]))
print(c.verify_table(z["k"], z["a"], z["frontier"])[0])  # ['0', '1']
~~~

## 临界接口 / Critical support

[critical.py](verification/critical.py) 要求先去零，恰有 $2h+1$ 条正行，$k\ge10$。如有零行，先保存 `ids = [i for i, x in enumerate(a) if x]`，再传 `[a[i] for i in ids]`，按 `ids` 映回原星。`fast` 返回判断与理由，判断为 `None` 时仍待判。`decide` 对待判输入在 $l\ge2h$ 时先试第 17 节的三份具体证书，未解决则调用 `solve`，可能触发完整建表。已有正证可直接核验。`prepare` 只处理 `protected` 正例，给出降排后下标对应的保护行和损失方案。`realize(k,a,P)` 接收按这些下标存放完整保护词行的字典，输出按输入顺序排列。缺省构造仅适用于程序给定的特殊保护组。

[critical.py](verification/critical.py) requires $k\ge10$ and exactly $2h+1$ positive rows. If necessary retain `ids = [i for i, x in enumerate(a) if x]` before passing `[a[i] for i in ids]`, then map back via `ids`. `fast` returns a status and a reason. Status `None` means undecided. For undecided cases `decide` tries the three certificates of Section 17 when $l\ge2h$ and calls `solve` on any unresolved input, potentially triggering full tabulation. Check existing witnesses directly. For `protected` positives only, `prepare` returns the protected lengths by sorted index and a loss plan. Supply a dictionary of full protected word rows at those indices to `realize(k,a,P)`. Output follows input order. The default construction is restricted to special protected examples.

~~~python
import critical as c
a, delta = c.delayed(12)
assert delta == 14 and c.fast(12, a)[0] is False
a[-1] -= delta
assert c.fast(12, a)[0] is True
print(sum(map(len, c.realize(12, a))))  # 298237
~~~

## 论文复编 / Rebuilding the two editions

将两份 TeX 复制到另一个空目录，各自可独立编译。文献表已内嵌。可用带 amsmath、amssymb、amsthm、geometry、xcolor、hyperref、ctex 和 Fandol 的 XeLaTeX，重复运行至引用稳定。发行 PDF 用已缓存资源的 Tectonic 0.17.0+20260731，环境变量 `SOURCE_DATE_EPOCH=1798761600`。

Copy the two standalone sources into a separate, empty build directory. References are embedded. Use XeLaTeX with the packages and fonts above, repeating until references stabilize. The distributed PDFs use Tectonic 0.17.0+20260731 with cached resources and `SOURCE_DATE_EPOCH=1798761600`.

~~~text
xelatex -halt-on-error paper-zh.tex
xelatex -halt-on-error paper-zh.tex
xelatex -halt-on-error paper-en.tex
xelatex -halt-on-error paper-en.tex
~~~

或使用已缓存的 Tectonic / Alternatively, using a populated Tectonic cache

~~~text
tectonic --only-cached paper-zh.tex
tectonic --only-cached paper-en.tex
~~~

中文发行 PDF 另以 [embed_cjk.py](typesetting/embed_cjk.py) 添加 Fandol 的 ToUnicode 映射以便检索。将脚本复制到编译目录，另需 pypdf 6.21.4 和 pdfminer.six 20251230。运行下列可选步骤，输出文件名须未占用。版本变化可能改变 PDF 字节，复编时比较内容与版面。

The Chinese PDF additionally uses [embed_cjk.py](typesetting/embed_cjk.py) for searchable Fandol ToUnicode maps. Copy the helper into the build directory. This optional step uses pypdf 6.21.4 and pdfminer.six 20251230 and requires an unused output name. Tool versions may change PDF bytes, so compare content and rendering on rebuild.

~~~text
python embed_cjk.py paper-zh.pdf paper-zh-searchable.pdf
~~~
