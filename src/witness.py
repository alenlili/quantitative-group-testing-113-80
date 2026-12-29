"""Labelled upper bounds and an independent partition by sets of vertices."""
from collections import Counter
from functools import lru_cache
from itertools import product
import re

from .certificate import DATA, require


def read_masks(lines, a, b, depth):
    table = {}
    for line in lines:
        key, left, right = line.split()
        h = "" if key == "-" else key
        require(len(h) < depth and set(h) <= set("012") and h not in table, "bad prefix")
        require(all(re.fullmatch("[0-9a-f]+", v) for v in (left, right)), "bad mask")
        x, y = int(left, 16), int(right, 16)
        require(x < 1 << a and y < 1 << b, "mask out of range")
        table[h] = x, y
    require("" in table and all(h[:-1] in table for h in table), "missing parent")
    return table


def simulate(a, b, depth, query):
    used, decoded = {}, {}
    for i, j in product(range(a), range(b)):
        h = ""
        for _ in range(depth):
            x, y = query(h)
            require(0 <= x < 1 << a and 0 <= y < 1 << b, "invalid test")
            require(used.setdefault(h, (x, y)) == (x, y), "ambiguous query")
            h += str(((x >> i) & 1) + ((y >> j) & 1))
        require(h not in decoded, f"collision at {h}")
        decoded[h] = (i, j)
    require(len(decoded) == a*b, "wrong number of transcripts")
    return used, decoded


def partition(lines, a, b, depth):
    """Parse masks separately, label shores disjointly and split whole candidate sets."""
    pools = {}
    for line in lines:
        prefix, ma, mb = line.split()
        h = "" if prefix == "-" else prefix
        require(h not in pools, "duplicate partition")
        selected = set()
        for hexmask, width, offset in [(ma, a, 0), (mb, b, a)]:
            bits = bin(int(hexmask, 16))[2:][::-1]
            require(len(bits) <= width and set(bits) <= set("01"), "invalid pool")
            selected.update(offset+t for t, bit in enumerate(bits) if bit == "1")
        pools[h] = selected
    answers, sizes = {}, {}

    def descend(h, pairs):
        sizes[h] = len(pairs)
        if len(h) == depth:
            require(len(pairs) == 1, "ambiguous leaf")
            i, j = pairs[0]
            answers[h] = (i, j-a)
            return
        require(h in pools, f"missing partition at {h!r}")
        pool = pools.pop(h)
        bins = [[], [], []]
        for pair in pairs:
            bins[len(pool.intersection(pair))].append(pair)
        for digit, child in enumerate(bins):
            if child:
                descend(h+str(digit), child)

    descend("", list(product(range(a), range(a, a+b))))
    require(not pools, "unreachable node")
    return answers, sizes


def extend(table, a, b, k):
    """Test the extra A item, then use the tree or the bits of B."""
    bits = (b - 1).bit_length()
    require(bits <= k, "second shore too large")
    masks = [sum(1 << j for j in range(b) if j >> bit & 1)
             for bit in reversed(range(bits))] + [0] * (k - bits)

    def query(h):
        if not h:
            return 1 << a, 0
        if h[0] == "0":
            return table[h[1:]]
        require(h[0] == "1", "impossible answer to singleton")
        return 0, masks[len(h) - 1]

    return query


def two_blocks(c):
    lines = (DATA / "block.txt").read_text(encoding="ascii").splitlines()
    block = read_masks(lines, 11, 11, 5)
    used, _ = simulate(11, 11, 5, lambda h: block.get(h, (0, 0)))
    require(block.keys() <= used.keys(), "unreachable digit query")
    require(max(c.n, c.b) <= 121, "third digit required")

    @lru_cache(None)
    def expand(mask, width, high):
        return sum(1 << v for v in range(width)
                   if mask >> (v // 11 if high else v % 11) & 1)

    def query(h):
        high = len(h) < 5
        x, y = block.get(h if high else h[5:], (0, 0))
        return expand(x, c.n, high), expand(y, c.b, high)

    simulate(c.n, c.b, 10, query)


def verify_witness(c):
    lines = (c.path / "tree.txt").read_text(encoding="ascii").splitlines()
    table = read_masks(lines, c.a, c.b, 9)
    require(len(table) == c.queries and c.a * c.b > 3**8, "depth or query count")
    used, decoded = simulate(c.a, c.b, 9, table.__getitem__)
    require(used == table, "unreachable query")
    independent, sizes = partition(lines, c.a, c.b, 9)
    require(decoded == independent, "disagreement on labelled transcript")
    if c.b == 92:
        require(sizes["1111"] == 243 and decoded["1"*9] == (36, 81), "special branch")
    _, larger = simulate(c.n, c.b, 10, extend(table, c.a, c.b, 9))
    two_blocks(c)
    widths = Counter(map(len, sizes))
    return dict(queries=len(used), leaves=len(decoded), first=[sizes[d] for d in "012"],
                widths=[widths[k] for k in range(10)], adjacent_leaves=len(larger))
