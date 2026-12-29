# Reproducing the two boundaries

[The proof](PAPER.md) · [Formal scope](PAPER.md#7-formal-statements-and-computational-premises) · [History](history/README.md) · [Attribution](NOTICE.md)

## Offline checks

Run from the repository root. Python 3.10 or later and a C++14 compiler suffice for the default check. Only standard libraries are used. The verifier builds from source, runs one child at a time, and uses a new temporary directory. `--keep` selects a **new** directory and retains all outputs, including logs on failure. It does not reuse an existing directory. Use a regular local filesystem with enough space for the compiler's temporary files.

```sh
python verify.py
python verify.py --case 80
python verify.py --case 92
```

The default run checks the input hashes and formats, both nine-test trees by two algorithms, two ten-test constructions on each adjacent grid, one shared primary exclusion and two compact replays. Expect exit code zero and these final lines for a two-case run.

```text
PASS n(9,80) = 112   M(K_113,80) = 10   [computer-assisted]
PASS n(9,92) = 98   M(K_99,92) = 10   [computer-assisted]
```

Only a completed check supports the stated result. A failed or interrupted search leaves the corresponding claim undecided. The default commands need no network, LP software, prior proof cache, old source trees, or downloaded data.

| Command | Work beyond or in place of the default |
|---|---|
| `python verify.py --quick` | Checks the witnesses and input envelope. Skips native exclusions. |
| `python verify.py --quick --tests --history` | Adds Python regression tests and byte-level verification of the two public lineages. |
| `python verify.py --directed --keep build/audit` | Adds the checked C# replay, all directed first cuts and a per-root comparison of actual mixed grandchildren. |
| `python verify.py --quick --lean` | Builds all four proof modules for both instances and reports axioms. Skips the native search. |
| `python verify.py --all --keep build/full` | Adds C#, history, tests, Lean and parsing of the concrete compact reports in Lean. |
| `python verify.py --compare --keep build/paired` | Adds C# and rebuilds the archived native programs for a controlled comparison. Includes the old strategy checks. |
| `python -B -m src.study build/paired` | Reads a retained **two-case** run and prints profiles, set intersections and, when present, directed maxima. |

`--case` selects the native and witness instances. Lean always compiles both instantiations. `--all` covers the current proof suite. The archived performance comparison and external provenance checks are separate options. The Python tests exercise corrupted tokens, wrong roots, incomplete inventories, collisions and state substitutions. The native controls reject truncated coefficients and a swapped route. Replacing all base rows by the first direction leaves the six-test goal 51 × 5 unproved. A 1 × 1 control must remain unrefuted.

### Tools

The compiler defaults to `g++`. Set `CXX` to a single executable name or absolute path to change it. Each C++ program is built with `-std=c++14 -O3 -Wall -Wextra -pedantic`. For C# use a checked 64-bit build. On Windows the default is the .NET Framework v4.0.30319 Framework64 compiler. On Unix the launcher accepts Mono's `mcs` and `mono`. Override with `CSC` and `MONO`. The test environment was Windows, Python 3.12.5, MinGW GCC 6.3.0 and 64-bit .NET Framework. Unix and Mono have not been tested in this release.

Use [Lean 4.24.0](https://github.com/leanprover/lean4/releases/tag/v4.24.0) and its bundled libraries, with `lean` on PATH or `LEAN` set to the compiler executable. No mathlib or Lake download is required. The launcher copies only the current proof sources and certificate directory, sets an isolated `LEAN_PATH`, builds one module at a time with `-j1` and inspects the axiom reports. A full run can take several minutes. Individual commands for a fresh copy are given below. The relative paths matter for the mask reader and `include_str`.

```sh
cd formal
export LEAN_PATH=.
lean -j1 -o Basis.olean ./Basis.lean
lean -j1 -o Boundaries.olean ./Boundaries.lean
lean -j1 -o Routing.olean ./Routing.lean
lean -j1 -o Sieve.olean ./Sieve.lean
lean -j1 --run ./ReadPages.lean ../build/full/sweep-80.log
lean -j1 --run ./ReadPages.lean ../build/full/sweep-92.log
```

In PowerShell replace `export LEAN_PATH=.` by `$env:LEAN_PATH = "."`. The last two commands use the retained reports and should print `parsed 1571 36451 2703` and `parsed 365 5057 1131`. They run the page reader only. The reported axiom sets are subsets of `propext`, `Classical.choice` and `Quot.sound`. The two exact positive depths and bounds on the adjacent cases are unconditional. `QGT.Routes.fromReport80` and `QGT.Routes.fromReport92` still require the corresponding `replay ... = true`. No executable output is inserted as an axiom.

## Certificate interface

[The manifest](certificates/cases.json) pins `QGT1`, depth 9, the two positive pairs $(a,b)$, expected counts and SHA-256 digests. The negative target is always $(N,b)=(a+1,b)$. The verifier rejects an unexpected endpoint. Within `certificates/` the only instance-specific inputs are `<b>/tree.txt` and `<b>/route.txt`. `coeff.txt` and `block.txt` are shared. Files with pinned bytes retain their original line endings. All computational text inputs use ASCII.

| Input | Interpretation |
|---|---|
| `tree.txt` | Each line is a prefix, A mask and B mask. `-` is the root, other prefixes are ternary strings. Bit 0 selects the first item. Each reachable internal history must occur exactly once. |
| `block.txt` | The same mask format with five tests and shore sizes 11. Missing nodes pad resolved prefixes with empty queries. |
| `coeff.txt` | `QGT1`, then sections `k width` for $k=3,\ldots,7$ of widths 50, 46, 65, 63, 68. Every seed row contains 18 integers from 0 to $10^9$, in the `basis_order` of [Basis.lean](formal/Basis.lean). A later row contains the term count then zero-based index and positive coefficient pairs. With $p$ preceding columns, indices below $p$ specify pure multipliers. Subtract $p$ from the others for mixed multipliers. Repeated indices add. There are at most $2p$ terms, each at most $10^7$, with twice the coefficient sum at most 30,000,000. |
| `route.txt` | First line $N$. Sections `5 count` and `6 count` have 520 and 40 hints for $b=80$, 41 and 28 for $b=92$. A line supplies length 2–8 and shape codes $128x+y$ with $x\ge y>0$. Empty shapes and units are omitted. A componentwise upper bound may cause an optional child to be skipped. A skipped child never proves rejection. |

Canonical states keep repeated rectangles. The primary implementation uses stride 93 and the directed one uses triangular indices. Both export the same diagnostic encoding with stride 128. The problem and table bounds are separate. The shared primary table permits $1\le b\le92$, $b\le N\le113$. The compact program also requires its smaller table to cover all surviving shapes and its own root-specific routing data. The published manifest intentionally registers just the two certified cases. The budgets, target shapes and resource limits have to be reconsidered for other families.

### Native command lines

Given a new writable output directory called `out`, the following commands show the argument order. Use `.exe` on Windows where applicable. The primary and directed programs take one or more triples after the coefficient path. Each triple needs a distinct output prefix. The compact program takes a route path instead of an output prefix.

```sh
g++ -std=c++14 -O3 -Wall -Wextra -pedantic src/refute.cpp -o out/refute
out/refute certificates/coeff.txt 113 80 out/reps80 99 92 out/reps92
g++ -std=c++14 -O3 -Wall -Wextra -pedantic src/sweep.cpp -o out/sweep
out/sweep certificates/coeff.txt 113 80 certificates/80/route.txt --pages
out/sweep certificates/coeff.txt 99 92 certificates/92/route.txt --pages
```

```powershell
$csc = "$env:WINDIR\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
& $csc /nologo /checked+ /optimize+ /platform:x64 /out:out/Directed.exe src/Directed.cs
.\out\Directed.exe certificates/coeff.txt 113 80 out/full80 99 92 out/full92
```

### Retained results

* `refute-B.csv` and `directed-B.csv`, with B the fixed shore, give first counts, rejection stage, number of local products tried and obligations sent to depth seven. Directed singleton failures are split into `answer0`, `answer2` and `answer1-part`. Either implementation can test the remaining first cuts with weights alone (`stage8-weight`) or require recursion (`stage7`).
* The matching `.states` files have no header. Each row is `i,j,r1,r2,r3,r4` for one surviving second-cut product, with four nondecreasing codes and zero padding for empty shapes. The checker counts rows **with repetition** and compares the **sets** of multisets separately for each directed preimage of every representative.
* `sweep-B.log` contains `page k r1 ... rm` for each retained nonunit state, in nonincreasing code order. Page levels run from 7 down to 5. The first number in each manifest `pages` pair counts pending states and the second counts retained states.
* `checks.json` contains results and regression digests. A census lists first cuts, singleton survivors, recursive roots, local products, surviving products and distinct depth-seven states, in that order. `raw_products` counts unfiltered directed local choices on the indicated first-cut domain. For digests sort the ASCII rows lexicographically, append LF per row and use SHA-256. Root rows exclude the header. State digests use distinct four-code rows without first-cut coordinates. Page digests include the `page k` prefix. [The stored results](evidence/checks.json) are compared after recomputation. They cannot establish exclusion.
* `seconds.json` gives wall times per child process. For `--compare` the archived executables have `old-80` and `old-92` prefixes. [The paired measurements](evidence/comparison.json) record elapsed times separately from search counts. For the primary counts read the `k=8` cuts and `6 calls` visits fields. For the directed counts read `retained_directed` at eight and `unique` at six.

## Optional checks against the deposits

Obtain the original [finite evidence](https://doi.org/10.5281/zenodo.23006289) and [fixed-shore evidence](https://doi.org/10.5281/zenodo.23996093) ZIPs. The launcher reads data members without executing code from either archive. These options may also be supplied separately.

```sh
python verify.py --quick --archive finite-evidence-1.0.0.zip --table fixed-shore-evidence-1.0.0.zip
```

The first option verifies the source license map, reconstructs all 6,492 queries for 112 × 80 byte for byte, and checks the 1,227 and 2,148 query masks following 0 and 2 for 98 × 92. Label the 42 × 37 restriction separately, extending each shore with dummy items before tie-breaking among equal rectangles. Simply truncating the already labelled 56 × 55 masks can give different histories. The second option checks the tabulated interval and the absence of its two referenced 98 witness files. See [NOTICE](NOTICE.md) for changes and credit.

For old versions, run `python history/restore.py` or follow the [exact checkout and Git reconstruction instructions](history/README.md).
