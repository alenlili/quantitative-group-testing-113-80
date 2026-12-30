"""Recompute the finite checks and compare their summary with results.json."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from pathlib import Path
import json

from check_stars import check_stars
from fixtures import fixtures, test_local
from rectangles import Piece, Rules, Split, first, later, replay, weight


def explicit_components(a, b, i, j, reply):
    """Reconstruct the answer graph on disjoint vertex labels by incidence."""
    adjacency = defaultdict(set)
    chosen = set(range(i)) | set(range(a, a+j))
    for left in range(a):
        for right in range(a, a+b):
            if (left in chosen) + (right in chosen) == reply:
                adjacency[left].add(right)
                adjacency[right].add(left)
    remaining = set(adjacency)
    sizes = Counter()
    while remaining:
        pending = [remaining.pop()]
        vertices = set()
        while pending:
            v = pending.pop()
            vertices.add(v)
            new = adjacency[v] & remaining
            pending.extend(new)
            remaining.difference_update(new)
        u = sum(v < a for v in vertices)
        w = len(vertices)-u
        assert sum(len(adjacency[v]) for v in vertices) == 2*u*w
        sizes[min(u,w), max(u,w)] += 1
    return sizes


def local_checks():
    tested = 0
    for a in range(1, 9):
        for b in range(a, 11):
            p = Piece(a, b, a, b, "X")
            for i in range(a+1):
                for j in range(b+1):
                    children = Split()
                    children.place(p, (i,j), 1)
                    for reply, child in enumerate(children.bins):
                        sizes = Counter({(k.a, k.b): c for k,c in child.items()})
                        assert sizes == explicit_components(a,b,i,j,reply)
                    tested += 1
    # Complement choices in batches must give the same absolute final
    # difference as the one-at-a-time greedy recurrence, even at ties.
    balances = 0
    for before in range(-15, 16):
        for delta in range(1, 16):
            for copies in range(1, 20):
                split = Split()
                split.totals = [max(0,before), 0, max(0,-before)]
                p = Piece(1, delta, 1, delta, "S")
                split.orient(p, (0,0), copies)
                gap = abs(before)
                for _ in range(copies):
                    gap = abs(gap-delta)
                assert abs(split.skew) == gap
                assert sum(weight(c) for c in split.bins) == delta*copies
                balances += 1
    return {"vertex_queries": tested, "orientation_checks": balances,
            "five_copy_cases": test_local()}


def three_query_checks():
    stats = Counter()
    budgets = [122, 123, 256, 257]
    for t in budgets:
        rules = Rules(t)
        for graph in fixtures(rules):
            replay(rules, graph, stats)
    assert stats["leaves"] == 27*stats["graphs"]
    assert stats["positive_correction"] + stats["zero_correction"] == stats["graphs"]
    assert sum(stats[k] for k in ("late_nonempty", "early_empty",
                                  "only_early_nonstars")) == 3*stats["graphs"]
    for key in ("positive_correction", "zero_correction", "late_nonempty",
                "early_empty", "only_early_nonstars", "unpaired_shapes"):
        assert stats[key] > 0
    return {"budgets": budgets, **stats}


def boundary_checks():
    """Follow four histories through four three-query blocks on a short-sided input."""
    start = Rules(134)
    graph = Counter()
    for a in (16, 7, 2, 1):
        b = start.A//(2*a)
        graph[a,b] = start.N//(4*a*b)
    graph[1,1] += start.N-sum(a*b*c for (a,b),c in graph.items())
    before = Counter({k:v for k,v in graph.items() if v})
    assert max(a*b for a,b in before)*2 <= start.q
    words = ["0"*12, "1"*12, "2"*12, "012210102021"]
    blocks = 0
    for word in words:
        graph = before.copy()
        stats = Counter()
        for j in range(0, 12, 3):
            t = 134-j
            rules = Rules(t)
            replies = list(map(int, word[j:j+3]))
            node = first(rules, graph, stats)[replies[0]]
            node = later(rules, node, 2, stats)[replies[1]]
            node = later(rules, node, 3, stats)[replies[2]]
            assert weight(node) == rules.N//27
            # Tags and ancestor shapes are local to a block. Keep every
            # surviving component, combining only multiplicities.
            graph = Counter()
            for p, count in node.items():
                assert p.a <= (p.original_a+1)//2
                diff = 27*p.area-8*p.original_a*p.original_b
                assert diff <= 0 or diff**2 <= 162**2*rules.q
                assert p.area*2**(t-3) <= 3**(t-3)
                graph[p.a,p.b] += count
            blocks += 1
        assert all(a == 1 for a,b in graph)
        assert sum(graph.values()) >= 2**122
        assert sum(b*c for (a,b),c in graph.items()) == 3**122
    return {"histories": words, "blocks": blocks, "remaining_budget": 122}


def parameters():
    # Squared form of (3) for the examples. No floating-point powers.
    passed = []
    for t in range(3, 513):
        q = Q(3, 2)**t
        ok = q >= 10000 and (100*(181+t))**2*q**5 <= 3**(2*t)
        assert ok == (q >= 10000 and (100*(181+t))**2*27**t <= 32**t)
        if ok:
            passed.append(t)
    assert passed == list(range(122,513))
    # Check the ceiling, budget and normalized increment identities in Section 5.
    for k in range(1, 2049):
        d = ((3**k-1).bit_length()-k+1)//2
        assert 2**(k+2*d-2) < 3**k <= 2**(k+2*d)
        m = k-3*d
        if m >= 3:
            assert Q(3,2)**m == Q(8,27)**d * Q(3,2)**k
        assert 6*Q(27,8) == Q(81,4)
    return {"condition_3_range": [3,512], "first_pass": passed[0],
            "ceiling_range": [1,2048]}


def compute():
    if not __debug__:
        raise RuntimeError("Assertions required. Run Python without -O.")
    return {"parameters": parameters(), "local": local_checks(),
            "blocks": three_query_checks(), "paths": boundary_checks(),
            "stars": check_stars()}


if __name__ == "__main__":
    result = compute()
    saved = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    print(json.dumps(result, sort_keys=True, indent=2))
    if result != saved:
        raise SystemExit("Mismatch with results.json")
    print("OK")
