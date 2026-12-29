"""Optional provenance checks on the unmodified Zenodo deposits. No archive code runs."""
import csv
import hashlib
import json
import re
from itertools import product
from zipfile import ZipFile

from . import sa192
from .certificate import DATA, require
from .witness import read_masks


def fingerprint(path, expected):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    require(digest.hexdigest() == expected, "unexpected archive checksum")


def recover80(path):
    pairs = set(product(range(112), range(112, 192)))
    tests = {}
    words = sa192.make_queries(sa192.read_tree(path), pairs, "", 3, tests)
    rows = []
    for h in sorted(tests, key=lambda s: (len(s), s)):
        pool = sum(1 << i for i in tests[h])
        x, y = pool % (1 << 112), pool >> 112
        rows.append(f"{h or '-'} {x:x} {y:x}\n")
    require(len(words) == 8960 and "".join(rows).encode() == (DATA/"80/tree.txt").read_bytes(),
            "different labelled tree for 112 x 80")
    print(f"  Recovered all {len(rows)} queries of 112 x 80 from node 3")


def recover_pure(tree, answer):
    """Label each copy separately. Dummy labels are larger than every real item.
    Tie order among equal rectangles can change when a shore is restricted.
    """
    start_a, count_a, start_b, count_b = {
        "2": (0, 56, 98, 55), "0": (56, 42, 153, 37)
    }[answer]
    left = tuple(range(start_a, start_a+count_a)) + tuple(range(190, 190+56-count_a))
    right = tuple(range(start_b, start_b+count_b)) + tuple(range(246, 246+55-count_b))
    source = iter(tree.splitlines()[1:])
    labelled = {}
    capacities = [[1]]
    for _ in range(8):
        prev = capacities[-1]
        capacities.append([v + u for v, u in zip((t for x in prev for t in (x, x)),
                                                  prev + [0] * len(prev))])

    def visit(h, blocks, explicit):
        k = 8 - len(h)
        groups = [(x, y) if len(x) >= len(y) else (y, x) for x, y in blocks if x and y]
        groups.sort(key=lambda r: (-len(r[0])*len(r[1]), -len(r[0]), -len(r[1]), r[0][0], r[1][0]))
        if explicit:
            shapes, depth, action = next(source).strip().split(maxsplit=2)
            require(depth == f"@{k}", "bad source depth")
            sizes = [tuple(map(int, item.split(":"))) for item in shapes.split(",") if item != "0:0"]
            require(sorted(sizes) == sorted((len(x), len(y)) for x, y in groups), "wrong shapes")
            explicit = not action.startswith("[embedded")
        if not groups or not k:
            require(not explicit and sum(len(x)*len(y) for x, y in groups) <= 1, "bad leaf")
            return
        if explicit:
            same_size = {}
            for x, y in groups:
                same_size.setdefault((len(x), len(y)), []).append((x, y))
            groups = [same_size[size].pop() for size in sizes]
            cuts = [(int(i), int(j)) for i, j in re.findall(r"(\d+):(\d+)", action)]
            require(len(groups) == len(cuts), "wrong arity")
        else:
            cuts = []
            for t, (x, y) in enumerate(groups):
                require(len(y) == 1 and len(x) <= capacities[k][t], "bad star slot")
                pure = min(len(x), capacities[k-1][t//2])
                cuts.append((pure, 1) if t % 2 else (len(x)-pure, 0))
        selected = set()
        bins = [[], [], []]
        for (x, y), (i, j) in zip(groups, cuts):
            require(i <= len(x) and j <= len(y), "invalid split")
            selected.update(x[:i] + y[:j])
            bins[0].append((x[i:], y[j:]))
            bins[1].extend([(x[:i], y[j:]), (x[i:], y[:j])])
            bins[2].append((x[:i], y[:j]))
        # Discard dummy-only histories and all dummy bits.
        if any(x[0] < 190 and y[0] < 190 for x, y in groups):
            mask = sum(1 << v for v in selected if v < 190)
            labelled[answer+h] = mask % (1 << 98), mask >> 98
        for digit in (2, 1, 0):
            visit(h + str(digit), bins[digit], explicit)

    visit("", [(left, right)], True)
    require(next(source, None) is None, "trailing source nodes")
    return labelled


def check92(tree):
    table = read_masks((DATA/"92/tree.txt").read_text().splitlines(), 98, 92, 9)
    require(table[""] == (2**56 - 1, 2**55 - 1), "unexpected first test")
    for digit in "02":
        queries = recover_pure(tree, digit)
        require(queries == {h: v for h, v in table.items() if h.startswith(digit)},
                "different labelled subtree for answer "+digit)
        print(f"  Recovered all {len(queries)} queries after answer {digit} on 98 x 92")


def verify_source(path):
    fingerprint(path, "27c2ee3184d4bdd8f0726ce2cddbd2a3fc77c44e205e33ff2813025c16e25ccc")
    prefix = "finite-evidence-1.0.0/"
    with ZipFile(path) as z:
        licenses = json.loads(z.read(prefix+"LICENSE-MAP.json"))["files"]
        for name in ["witnesses/sa192_k10_b.tree", "finite/witnesses/sb-56-55-k8.tree"]:
            raw = z.read(prefix+name)
            require(licenses[name]["license"] == "CC-BY-4.0" and
                    licenses[name]["sha256"] == hashlib.sha256(raw).hexdigest(), "license map")
        require(z.read(prefix+"LICENSES/CC-BY-4.0.license") == (DATA/"CC-BY-4.0.txt").read_bytes(),
                "license text")
        pure = z.read(prefix+"finite/witnesses/sb-56-55-k8.tree").decode()
    recover80(path)
    check92(pure)


def verify_table(path):
    fingerprint(path, "e1c23271d3a07fb4879b403910f473799ddeb9e966ec877cc277abf810e5a347")
    with ZipFile(path) as z:
        rows = list(csv.reader(z.read("data/pareto_sb.csv").decode().splitlines()))
        records = [row[2:4] for row in rows if row[:2] == ["9", "92"]]
        require(sorted(records) == [["100", "upper"], ["98", "lower"]], "published interval")
        require(not any(n.endswith(("sb-98-92-k9.tree", "pareto_98_92_solution_2026-10-28.json"))
                        for n in z.namelist()), "recheck source availability")
    print("  Supplementary table checked for b=92, published interval [98,100]")
