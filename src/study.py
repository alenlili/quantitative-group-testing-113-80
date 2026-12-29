"""Reproduce the cross-case measurements from verify.py --keep DIR (no search)."""
import argparse
import json
from pathlib import Path

from .audit import agree, check_pages, root_counts
from .certificate import ROOT, read_cases, require


WALLS = [(77, 40), (75, 41), (72, 43), (70, 44), (69, 45),
         (67, 46), (66, 47), (65, 48), (64, 49), (62, 50),
         (61, 51), (60, 52), (59, 53), (58, 54), (57, 55)]


def profile(c, roots, walls):
    """Regenerate the entire candidate set from the compact wall shapes alone."""
    def survives(i, j):
        x, y = sorted((i, max(j, c.b-j)), reverse=True)
        return not any(x >= u and y >= v for u, v in walls)

    observed = {ij for ij, (_, trials, _) in roots.items() if trials}
    expected = {(i, j) for i, j in c.representatives() if survives(i, j)}
    require(observed == expected, "singleton profile disagrees with the compact cover")
    maxima = []
    for i in range((c.n+1)//2, max(i for i, j in observed)+1):
        values = {j for x, j in observed if x == i}
        m = max(values)
        require(values == set(range(c.b-m, m+1)), "gap in row")
        maxima.append(m)
    return maxima


def compare(work):
    result, sets = {}, {}
    expected = json.loads((ROOT/"evidence"/"checks.json").read_text(encoding="utf8"))
    for c in read_cases():
        primary = root_counts(c, work/f"refute-{c.b}")
        key = str(c.b)
        require(primary[0] == expected[key]["primary"], "changed primary output")
        walls = [s for s in WALLS if s[1] >= (c.b+1)//2]
        stats = {"wall_count": len(walls), "start": (c.n+1)//2,
                 "maxima": profile(c, primary[1], walls)}
        if (work/f"directed-{c.b}.csv").exists():
            direct = root_counts(c, work/f"directed-{c.b}", True)
            require(direct[0] == expected[key]["directed"], "changed directed output")
            agree(c, primary, direct)
            trial, (why, n, h) = max(((r, direct[1][r]) for r in c.representatives()),
                                     key=lambda item: item[1][2])
            stats["most_obligations"] = dict(cut=list(trial), products=n, obligations=h)
        result[key] = stats
        sets.setdefault("root7", []).append({s for states in primary[2].values() for s in states})
        text = (work/f"sweep-{c.b}.log").read_text(encoding="ascii")
        require(check_pages(c, text) == expected[key]["compact"], "changed compact output")
        for k in [7, 6, 5]:
            states = {tuple(map(int, row.split()[2:])) for row in text.splitlines()
                      if row.startswith(f"page {k} ")}
            sets.setdefault(f"page{k}", []).append(states)
    result["overlap"] = {
        name: dict(b80=len(a), b92=len(b), shared=len(a & b), union=len(a | b))
        for name, (a, b) in sets.items()
    }
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    data = compare(parser.parse_args().work)
    print(json.dumps(data, indent=2, sort_keys=True))
