"""Replay Karpelevitch's K(112,80) witness from the original Zenodo archive.

Use python neighbor.py finite-evidence-1.0.0.zip. No network access.
The original tree is read, never executed. All item labels are assigned here.
"""
import itertools
import re
import sys
import zipfile
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def read_tree(path):
    with zipfile.ZipFile(path) as z:
        raw = z.read('finite-evidence-1.0.0/witnesses/sa192_k10_b.tree')
    lines = raw.decode('utf-8').splitlines()
    nodes = {}
    for index, line in enumerate(lines):
        match = re.match(r'(\d+)\. \(in (\d+)\).*?Sb\(([^)]+)\).*?take\[([^]]+)\]', line)
        if not match:
            continue
        number, depth, shapes, cuts = match.groups()
        sides = [tuple(map(int, x.split(':'))) for x in shapes.split(',')]
        counts = list(map(int, cuts.split(',')))
        check(len(counts) == 2 * len(sides), 'arity')
        slots = []
        for (a, b), i, j in zip(sides, counts[::2], counts[1::2]):
            check(0 <= i <= a and 0 <= j <= b, 'invalid split')
            slots.append((a, b, i, j))
        refs = {}
        for child in lines[index + 1:index + 4]:
            d = int(child.strip()[0])
            dest = re.search(r'\(line (\d+)\)', child)
            refs[d] = int(dest[1]) if dest else None
        check(set(refs) == {0, 1, 2} and int(number) not in nodes, 'child labels')
        nodes[int(number)] = (int(depth), slots, refs)
    check(nodes[3][:2] == (9, [(112, 80, 47, 33)]), 'unexpected root')
    return nodes


def components(edges):
    """Recover disjoint rectangles from actual remaining pairs."""
    neighbors = {}
    for a, b in edges:
        neighbors.setdefault(a, set()).add(b)
    by_right = {}
    for a, row in neighbors.items():
        by_right.setdefault(tuple(sorted(row)), []).append(a)
    check(sum(map(len, by_right)) == len(set().union(*by_right)), 'overlapping rows')
    return sorted(((sorted(left), list(right)) for right, left in by_right.items()),
                  key=lambda r: -len(r[0]) * len(r[1]))


def select(rectangles, slots):
    if not rectangles:
        return set()
    left, right = rectangles[0]
    for k, (n, m, i, j) in enumerate(slots):
        for x, y in [(left, right), (right, left)]:
            if len(x) <= n and len(y) <= m:
                other = select(rectangles[1:], slots[:k] + slots[k + 1:])
                if other is not None:
                    return other.union(x[:i], y[:j])
    return None


def answer(test, a, b):
    return int(a in test) + int(b in test)


def make_queries(nodes, edges, prefix, key, queries):
    if not edges:
        return set()
    depth = 9 - len(prefix)
    blocks = components(edges)
    core = [(x, y) for x, y in blocks if len(x) * len(y) > 1]
    isolated = {(x[0], y[0]) for x, y in blocks if len(x) * len(y) == 1}
    occupied = set()
    if core:
        k, slots, refs = nodes[key]
        check(0 < k <= depth, 'depth')
        test = select(core, slots)
        check(test is not None, 'failed embedding')
        queries[prefix] = test
        children = [set(), set(), set()]
        for a, b in edges - isolated:
            children[answer(test, a, b)].add((a, b))
        for d, child in enumerate(children):
            occupied.update(make_queries(nodes, child, prefix + str(d), refs[d], queries))
    # Assign unused complete words to disjoint single edges. Their endpoints
    # never occur in the remaining components at this prefix.
    available = (prefix + ''.join(w) for w in itertools.product('012', repeat=depth))
    for a, b in sorted(isolated):
        word = next(w for w in available if w not in occupied)
        for pos in range(len(prefix), 9):
            queries.setdefault(word[:pos], set()).update((a, b)[:int(word[pos])])
        occupied.add(word)
    check(len(occupied) == len(edges), 'lost pair')
    return occupied


def main(path):
    edges = set(itertools.product(range(112), range(112, 192)))
    queries = {}
    words = make_queries(read_tree(path), edges, '', 3, queries)
    check(all(test <= set(range(192)) for test in queries.values()), 'invalid subset')
    decoded = {}
    for a, b in edges:
        h = ''
        for _ in range(9):
            h += str(answer(queries.get(h, ()), a, b))
        check(h not in decoded, 'ambiguous observations')
        decoded[h] = (a, b)
    check(len(decoded) == 8960 and set(decoded) == words, 'coverage')
    print('K(112,80): 8960 distinct nine-test transcripts')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
