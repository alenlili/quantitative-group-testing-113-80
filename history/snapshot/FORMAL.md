# Lean 4 verification for 113 × 80 and 112 × 80

[Original result](README.md) · [中文原命题](README.zh-CN.md) · [Snapshot d42d356d](https://github.com/alenlili/quantitative-group-testing-113-80/tree/d42d356db77725de6cf8ed4d5315c14a65b00c8f) · [Lean source](Tests113.lean)

**The kernel proves M(K_112,80) = 9 and 9 ≤ M(K_113,80) ≤ 10.** The nine-test exclusion still uses the external checkers. `result_if` states precisely how two finite obligations imply both M(K_113,80) = 10 and n(9,80) = 112.

**内核已证明 M(K_112,80) = 9 以及 9 ≤ M(K_113,80) ≤ 10。** 排除九次策略的最后一步仍依赖外部复验。`result_if` 明确给出两个有限条件，并证明由此得到 M(K_113,80) = 10 和 n(9,80) = 112。

## Reproduce / 复验

Run from the repository root with [Lean 4.24.0](https://github.com/leanprover/lean4/releases/tag/v4.24.0) and its bundled libraries. The only input files read by the Lean source are `block.txt` and `neighbor112.txt`. No Lake build or network is required. 在仓库根目录执行，使用 Lean 自带库即可。

~~~sh
lean --version
lean -j1 Tests113.lean
~~~

Expect exit code 0 and the `#print axioms` report. Among its lines / 正常退出码为 0，依赖报告包括

~~~text
'QGT.three_iff' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.area_gate' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.no_nine_if' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.exact112' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.upper113' depends on axioms: [propext, Classical.choice, Quot.sound]
'QGT.result_if' depends on axioms: [propext, Classical.choice, Quot.sound]
~~~

All reported dependencies are drawn from `propext`, `Classical.choice`, `Quot.sound`. The tree reader builds closed constructor terms, never proof terms. Arithmetic checks use kernel reduction. File parsing and provenance are outside the theorem statement. The proof applies to the actual terms built on each run.

依赖仅来自上述标准公理。读表器只生成具体树项，证明由内核检查。文件解析与来源核对在定理之外，换表后会重新证明所读树的区分性质。

## Model and scope / 模型与范围

A pair has one defective on each of two disjoint shores. Bit 0 selects the first item of its own shore. A `Query` is a pair of membership functions. `count_eq` proves that the sole reply is their sum, 0, 1 or 2. A `Plan k` branches only on replies. Its fixed length expresses at most k tests by empty padding. `Separates` means equal traces imply equal pairs. `check_sound` follows candidate rectangles through the tree, keeping both mixed components on reply 1. For large trees `join` combines separate kernel checks below the first three levels.

两批各有一个缺陷样本，两侧掩码的最低位各指向本批首项。`Query` 表示两个子集，唯一反馈为两个成员指示值之和。`Plan k` 只能根据已观测的返回值选择后续查询，提前结束可用空集补齐。`Separates` 要求回答串相同就必须是同一对样本。`check_sound` 证明沿树传递候选矩形时不会丢失真实样本，返回 1 保留两种来源。`join` 合并前三层以下的独立内核检查。

`block_ok` checks all 121 pairs of digits in the five-test [block](block.txt). The plan `ten` first queries the high base-11 digits, then restarts the same tree on the low digits. `ten_separates` proves injectivity on all 9,040 pairs. Missing nodes pad resolved paths with empty tests, as in [upper.py](upper.py). `neighbor_separates` checks the labelled [neighbor](neighbor112.txt) on all 8,960 pairs at depth nine.

`block_ok` 核验 [block.txt](block.txt) 中五次测试对 121 对数字的区分能力。`ten` 先查两个编号的十一进制高位，再从根重启同一棵树查低位。`ten_separates` 证明 9,040 对样本的十次回答均能唯一解码。缺失节点按 [upper.py](upper.py) 使用空集补齐。`neighbor_separates` 检查 [邻例树](neighbor112.txt) 在九次内区分全部 8,960 对样本。

### Lower bound / 下界

* `first_test` is an equivalence for arbitrary labelled edge sets. `Fits.step` proves the required direction for lists of rectangle sizes. If a query takes i of i+u and j of j+v, reply 0 keeps (u,v), reply 2 keeps (i,j), and reply 1 keeps (i,v) **together with** (u,j). All components for the same reply share a continuation. The proof restricts the actual query, so every successful strategy supplies a directed joint cut. Counting may retain extra choices. `Fits.sublist`, `Fits.perm`, `Can.shrink` and `flip_good` justify restriction, reordering, containment and complementing the whole first query.
* `Fits.capacity` and `Can.sides` prove 3^k and 2^k bounds. `Can.rectangle` improves the single-rectangle area bound. With pure areas P,Q ≤ L and mixed areas X,Y satisfying X+Y ≤ M, the identity PQ = XY gives 4L(P+Q+X+Y) ≤ (2L+M)². Starting at L = 1 and using M = 3^k at each step gives 4,480 at depth eight. Thus `area_gate` and `area_count` leave at most 1,692 of the 4,617 first representatives without any coefficient assumptions.
* `joint_complete` and `reject_sound` certify a directed, bounded rejection search. `three_iff` identifies exactly the 18 nonempty sorted single rectangles at depth three using four explicit trees, rejection of 6 × 3 and 8 × 2, and the capacity rules. This is the indexing set of the base directions in [coeff.txt](coeff.txt).
* `base_bound`, `normalize`, `lift_column` and `excess_limit` justify filling slack with unit weights, integer rounding, lifting nonnegative combinations of valid columns and pruning by excess. Each local minimum must be at most the charge of **every** locally viable directed cut. No search output is used as an axiom.

`first_test` 给出任意带标号边集的首测等价递推。`Fits.step` 把真实查询按各分量取样数投影。两侧分别取 i、j 个，剩余 u、v 个，返回 0 留下 (u,v)，返回 2 留下 (i,j)，返回 1 同时留下 (i,v)、(u,j)。同一返回值下的所有分量共用后续策略。每个成功策略都产生一组有向切分，因此排除时只需覆盖这些切分，允许多保留候选。内核还证明了取子图、重排、缩小矩形、首测整体取补及两种容量界。

单矩形的两纯分支面积 P、Q 和两混合分量面积 X、Y 满足 PQ = XY。上式递推得到八次测试的单矩形面积上限 4,480，无需读取系数即可把 4,617 个首测代表限制到至多 1,692 个。内核用四棵小树和可证明健全的有向排除检查器等，确定三次可解的 18 种正面积有序单矩形，并证明单位边填充的权重上界、向下取整、权重提升及超额剪枝所需的不等式。

### Exact boundary and external work / 精确边界与外部计算

`no_nine_if` and `result_if` require both of the following.

1. `Excluded 8 singles` rules out 21 specific individual rectangles. For consecutive i starting at 57, an entry m of `maxima` excludes (i,m+1). The last blocker excludes all larger rows by containment. After complementing the whole first query, i is at least 57. Both j and 80−j must be at most m.
2. `PairLoss 7 113 80 candidates` requires a failing seven-test child for every pair of directed second cuts of the mixed state, for each of 270 distinct surviving first cuts. The two cuts have independent orientations. `cover`, `candidate_count` and `boundary_reduction` prove the reduction and the size of this list.

`no_nine_if` 和 `result_if` 保留两个明确前提。第一，八次测试无法解决 `singles` 的 21 个指定矩形。整体取补后 i 从 57 起，`maxima` 中的 m 对应排除 (i,m+1)，故 j 和 80−j 都不能超过 m，最后一个排除点截去更大的 i。第二，余下 270 个首测代表的混合状态，无论两个分量各自怎样有向取样，都至少有一个七次不可解的子状态。内核验证范围归约和列表长度。

The full multiset catalogue, coefficient values and minima, optimized pruning, auxiliary exclusions, and recursive numerical searches establishing these premises remain external. Lean does not import a verdict or a coverage file. The [C++](verify.cpp) and [C#](Replay.cs) replays use the same directions and different enumeration schemes. See the [original proof](README.md) for the algorithms and citations.

完整多重集目录、具体系数与逐项最小值、优化剪枝、辅助排除以及落实这两个前提的数值递归仍由原程序复核。Lean 没有把覆盖表或外部程序的结论作为输入。两种复验使用相同整数方向，枚举方法不同。算法和引文见[原证明](README.zh-CN.md)。

~~~sh
python -B upper.py
g++ -std=c++14 -O3 -Wall -Wextra -pedantic verify.cpp -o verify
./verify coeff.txt
~~~

~~~text
VERIFIED: M(K_113,80) <= 10
VERIFIED: M(K_113,80) > 9
~~~

On 64-bit Windows with the .NET Framework compiler, use PowerShell for the directed cross-check. 在 64 位 Windows 上可用 PowerShell 复验所有有向首测。

~~~powershell
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
& $csc /nologo /checked+ /optimize+ /platform:x64 /out:Replay.exe Replay.cs
.\Replay.exe coeff.txt new-coverage.csv
~~~

~~~text
first=9234 after_single=540 need_depth7=94 unresolved=0
directed_products=203515684 passed=5376 distinct_depth7=1254
PASS: no nine-test strategy for K(113,80)
~~~

### Match the two obligations to the replay / 核对两个前提的取值

Save as `compare_rows.py` and run `python -B compare_rows.py` after the directed replay. Expect `21 blockers, 270 representatives`. This checks the correspondence of the lists. The numerical exclusions rely on running the verifier itself.

将下段保存为 `compare_rows.py`，在有向复验后执行上述命令。逐行核对排除点、区间和取补方向，数值排除仍以验证器重算为准。

~~~python
import csv
from pathlib import Path

n, b = 113, 80
lo = (n + 1) // 2
text = Path("Tests113.lean").read_text(encoding="utf-8")
ms = list(map(int, text.split("def maxima : List Nat := [")[1].split("]")[0].split(",")))
with open("new-coverage.csv", encoding="utf-8-sig", newline="") as src:
    rows = list(csv.DictReader(src))
why = {(int(x["takeA"]), int(x["takeB"])): x["reason"] for x in rows}
assert len(why) == len(rows) == (n + 1) * (b + 1)
blocks = [(i, m+1) for i, m in enumerate(ms, lo)] + [(lo+len(ms), (b+1)//2)]
assert all(why[p] == "answer2" for p in blocks)
cases = {(i, j) for i, m in enumerate(ms, lo) for j in range(b-m, m+1)}
for i in range(n+1):
    for j in range(b+1):
        kept = why[i, j] in ("stage7", "stage8-weight")
        assert kept == ((i, j) in cases or (n-i, b-j) in cases)
print(len(blocks), "blockers,", len(cases), "representatives")
~~~

## Witness attribution and reconstruction / 见证来源与重建

Fedor Karpelevitch, [Reproduction materials for certified exact bounds in two-defective quantitative group testing](https://doi.org/10.5281/zenodo.23006289), v1.0.0. The original `witnesses/sa192_k10_b.tree` is marked [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode) in the archive's `LICENSE-MAP.json`, supplied without warranties. The labelled `neighbor112.txt` adapts node 3 and descendants. [neighbor.py](neighbor.py) assigns labels, embeds components and assigns unused words to isolated edges. The conversion below orders histories by length and then lexicographically, and splits the item set into two hexadecimal masks. No archive is needed for the Lean check.

[邻例见证](neighbor112.txt) 改编自上述作者和版本的 CC BY 4.0 数据。以原树第 3 号节点为根，使用原仓库脚本标号、嵌入分量、给孤立边分配空闲回答串，再按长度和字典序排列前缀，分别输出两侧十六进制掩码。以下步骤仅用于核对来源，Lean 复验可离线完成。

1. Download `finite-evidence-1.0.0.zip` from the [original record](https://zenodo.org/records/23006289). The archive MD5 is `88b83af64ae914e3882a4c38e787cafc`. The tree SHA-256 is `86aa1d375643a8487db0796494297ac6dbdee55b7d274e104a2dcba10da2baea`.
2. Save the following as `compare_neighbor.py` beside [neighbor.py](neighbor.py). Run `python -B compare_neighbor.py finite-evidence-1.0.0.zip`. Expect `6492 masks match`. 将下列代码保存至仓库根目录，执行同一命令即可逐行核对。

~~~python
from itertools import product
from pathlib import Path
import sys
import neighbor

edges = set(product(range(112), range(112, 192)))
tests = {}
words = neighbor.make_queries(neighbor.read_tree(sys.argv[1]), edges, "", 3, tests)
neighbor.check(len(words) == 8960, "lost a pair")
rows = []
for h in sorted(tests, key=lambda s: (len(s), s)):
    pool = sum(1 << i for i in tests[h])
    x, y = pool % (1 << 112), pool >> 112
    rows.append(f"{h or '-'} {x:x} {y:x}\n")
stored = Path("neighbor112.txt").read_text(encoding="ascii")
neighbor.check(stored == "".join(rows), "different labelled tree")
print(len(rows), "masks match")
~~~
