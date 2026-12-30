"""Offline finite checks. Run with Python 3.10+ and assertions enabled."""
from collections import Counter
import json
from pathlib import Path

from cases import BUDGETS, fill_checks, inputs, root
from check_stars import check_stars
from few import few
from forest import next_forests
from local import constants, local_checks
from many import many
from queries import Rect, cap, check_state, mass


def reduce_block(t, g, stats):
    assert t >= 40
    check_state(t, g)
    stars, nonstars = Counter(), Counter()
    for (x, y), c in g.items():
        if y == 1:
            stars[Rect(x, 1, 1, "star")] = c
        else:
            nonstars[Rect(x, y, y, "special")] = c
    stats["empty_nonstar_batch"] += int(not nonstars)
    stats["exact_component_count"] += int(g.total() == 2**t)
    rich = mass(stars) >= 100*cap(t)**2
    run = many if rich else few
    result = run(t, stars, nonstars, stats)
    allowed = ("02" if rich else "012")
    words = {a+b for a in allowed for b in "012"}
    if rich:
        words.add("1")
    assert set(result) == words
    assert sum(mass(g) for g in result.values()) == 3**t
    return result


def one_block():
    stats = Counter()
    for t in BUDGETS:
        for g in inputs(t):
            reduce_block(t, g, stats)
    assert stats["block_endpoints"] == 7*stats["many"] + 9*stats["few"]
    assert stats["checked_queries"] == 3*stats["many"] + 4*stats["few"]
    for key in ("many", "few", "z_above_H", "proper_prefix", "full_prefix",
                "strip_used", "strip_unused", "row_1_used", "only_row_0",
                "several_long_sides", "exact_component_count"):
        assert stats[key], key
    return {"budgets": list(BUDGETS), **stats}


def history(k, initial, mode):
    """Recheck every child at a visited query. Continue down just one path."""
    g = root(k, initial)
    stats, words, tail = Counter(), [], []
    t = k
    while any(y > 1 for x, y in g):
        choices = reduce_block(t, g, stats)
        if mode == "long":
            word, g = max(choices.items(), key=lambda pair:
                          (len(pair[0]), max(y for x, y in pair[1]),
                           max(x*y for x, y in pair[1])))
        else:
            word = "1" if "1" in choices else "11"
            g = choices[word]
        words.append(word)
        t -= len(word)
        assert len(words) <= ((cap(k)-1).bit_length()+1)//2
    assert t >= 39 and t + sum(map(len, words)) == k
    start = t
    while t:
        choices = next_forests(t, g, stats)
        reply = str((k-t) % 3) if mode == "long" else "1"
        tail.append(reply)
        g = choices[reply]
        t -= 1
    assert g == {(1, 1): 1}
    assert sum(map(len, words)) + len(tail) == k
    return {"k": k, "root": initial, "choice": mode, "blocks": len(words),
            "block_replies": ".".join(words), "star_budget": start,
            "star_replies": "".join(tail), **stats}


def compute():
    if not __debug__:
        raise RuntimeError("Assertions required. Run Python without -O.")
    cases = [history(k, initial, "long") for k in (100, 101)
             for initial in ("few", "many")]
    cases += [history(100, initial, "mixed") for initial in ("many", "padded")]
    return {"constants": constants(), "local": local_checks(),
            "fill_boundary_cases": fill_checks(), "single_blocks": one_block(),
            "histories": cases, "stars": check_stars()}


if __name__ == "__main__":
    result = compute()
    saved = json.loads(Path(__file__).with_name("results.json").read_text(encoding="utf-8"))
    print(json.dumps(result, sort_keys=True, indent=2))
    if result != saved:
        raise SystemExit("Mismatch with results.json")
    print("OK")
