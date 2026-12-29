"""Cross-implementation comparisons. Traces are outputs, never proof inputs."""
import csv
import hashlib
import re
from collections import Counter, defaultdict
from itertools import product

from .certificate import require


def digest(rows):
    return hashlib.sha256("".join(line + "\n" for line in sorted(rows)).encode("ascii")).hexdigest()


def area_bound(depth):
    limit = 1
    for k in range(depth):
        limit = max(1, (2*limit + 3**k)**2 // (4*limit))
    return limit


def root_counts(c, prefix, directed=False):
    with prefix.with_suffix(".csv").open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = "directed_stage8" if directed else "local_products"
        require(next(reader) == ["takeA", "takeB", "reason", header, "stage7_obligations"],
                "unrecognized root trace")
        rows = {}
        for i, j, why, trials, hits in reader:
            key = int(i), int(j)
            require(key not in rows, "repeated root")
            n, h = int(trials), int(hits)
            single = {"answer0", "answer2", "answer1-part"} if directed else {"single"}
            require((why in single and n == h == 0) or
                    (why == "stage8-weight" and n > 0 == h) or
                    (why == "stage7" and 0 < h <= n), "inconsistent root reason")
            rows[key] = (why, n, h)
    expected = product(range(c.n+1), range(c.b+1)) if directed else c.representatives()
    require(set(rows) == set(expected), "incomplete first cuts")
    if directed:
        for (i, j), (why, n, h) in rows.items():
            opposite = {"answer0": "answer2", "answer2": "answer0"}.get(why, why)
            require(rows[c.n-i, c.b-j] == (opposite, n, h), "broken complement")
    by_root = defaultdict(Counter)
    with prefix.with_suffix(".states").open(encoding="ascii") as f:
        for line in f:
            i, j, *state = map(int, line.split(","))
            require((i, j) in rows and len(state) == 4 and state == sorted(state) and
                    all(v == 0 or 1 <= v % 128 <= v // 128 <= 113 for v in state),
                    "invalid mixed grandchild")
            by_root[i, j][tuple(state)] += 1
    require(all(sum(by_root.get(key, {}).values()) == h for key, (_, _, h) in rows.items()),
            "trace multiplicity")
    distinct = {s for block in by_root.values() for s in block}
    census = [len(rows), sum(n > 0 for _, n, _ in rows.values()), len(by_root),
              sum(n for _, n, _ in rows.values()), sum(h for _, _, h in rows.values()),
              len(distinct)]
    require(census == (c.directed if directed else c.roots), f"changed census {census}")
    admissible = {(i, j) for i, j in c.representatives()
                  if i * max(j, c.b-j) <= area_bound(8)}
    retained = {(i, j) for i, j in c.representatives() if rows[i, j][1]}
    require(len(admissible) == c.area and retained <= admissible, "area bound mismatch")
    # Unfiltered products of the full directed second-test lists.
    raw = sum((i+1)*(c.b-j+1)*(c.n-i+1)*(j+1)
              for (i, j), (_, n, _) in rows.items() if n)
    stats = dict(census=census, reasons=dict(sorted(Counter(x[0] for x in rows.values()).items())),
                 area_representatives=len(admissible), raw_products=raw,
                 trace_sha256=digest(f"{i},{j},{why},{n},{h}"
                                     for (i, j), (why, n, h) in rows.items()),
                 states_sha256=digest(",".join(map(str, s)) for s in distinct))
    return stats, rows, by_root


def agree(c, primary, directed):
    """Check both directed preimages, including their actual multisets, at every root."""
    _, rows, children = primary
    _, full, dchildren = directed
    for (i, j), (why, _, _) in rows.items():
        for key in {(i, j), (c.n-i, c.b-j)}:
            label = full[key][0]
            require(why == ("single" if label.startswith("answer") else label),
                    f"different rejection at {key}")
            require(set(children.get((i, j), {})) == set(dchildren.get(key, {})),
                    f"different mixed states at {key}")


def check_pages(c, text):
    pages = {k: set() for k in c.pages}
    counts = {}
    for line in text.splitlines():
        if line.startswith("page "):
            _, k, *tokens = line.split()
            state = tuple(map(int, tokens))
            require(2 <= len(state) <= 8 and tuple(sorted(state, reverse=True)) == state
                    and all(v > 129 and 0 < v % 128 <= v // 128 <= 77 for v in state),
                    "invalid page state")
            require(state not in pages[k], "duplicate page state")
            pages[k].add(state)
        if line.startswith("level "):
            k, n, m = re.fullmatch(r"level (\d+) nodes (\d+) .* minima (\d+) sec .+", line).groups()
            require(k not in counts, "repeated level")
            counts[k] = [int(n), int(m)]
    require(counts == c.pages and all(len(pages[k]) == m for k, (_, m) in counts.items()),
            f"changed page census {counts}")
    return dict(counts=counts, pages_sha256=digest(line for line in text.splitlines()
                                                   if line.startswith("page ")))
