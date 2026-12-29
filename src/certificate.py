"""Fixed-depth certificate envelope and input validation. Standard library only."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "certificates"
WIDTHS = (50, 46, 65, 63, 68)


def require(ok, why):
    if not ok:
        raise ValueError(why)


@dataclass(frozen=True)
class Case:
    a: int                         # positive endpoint
    b: int                         # fixed shore
    queries: int
    area: int
    roots: list
    directed: list
    pages: dict

    @property
    def n(self):
        return self.a + 1          # adjacent exclusion

    @property
    def path(self):
        return DATA / str(self.b)

    def representatives(self):
        # A whole-test complement swaps the two pure answers.
        for i in range((self.n + 1) // 2, self.n + 1):
            for j in range(self.b + 1):
                if (i, j) >= (self.n - i, self.b - j):
                    yield i, j


def read_cases():
    manifest = json.loads((DATA / "cases.json").read_text(encoding="utf8"))
    require((manifest["format"], manifest["depth"]) == ("QGT1", 9), "wrong protocol")
    cases = [Case(**c) for c in manifest["cases"]]
    require([(c.a, c.b) for c in cases] == [(112, 80), (98, 92)], "wrong endpoints")
    files = {"coeff.txt", "block.txt"} | {
        f"{c.b}/{name}.txt" for c in cases for name in ("tree", "route")
    }
    require(set(manifest["sha256"]) == files, "unexpected certificate inventory")
    for name, digest in manifest["sha256"].items():
        require(sha256((DATA / name).read_bytes()).hexdigest() == digest, f"changed {name}")
    return cases


def numbers(row):
    require(re.fullmatch(r"[0-9]+(?:[ \t]+[0-9]+)*", row), "expected natural numbers")
    return list(map(int, row.split()))


def validate_prices(lines):
    it = iter(lines)
    require(next(it, "") == "QGT1", "bad QGT1 header")
    previous = 0
    for k, width in enumerate(WIDTHS, 3):
        require(numbers(next(it, "")) == [k, width], f"bad header for budget {k}")
        for _ in range(width):
            row = numbers(next(it, ""))
            if k == 3:
                require(len(row) == 18 and 0 < max(row) <= 10**9, "bad seed")
            else:
                require(1 <= row[0] <= 2 * previous and len(row) == 1 + 2 * row[0],
                        "bad term count")
                require(all(j < 2 * previous for j in row[1::2]), "bad column")
                require(all(0 < t <= 10**7 for t in row[2::2]) and
                        2 * sum(row[2::2]) <= 30_000_000, "bad coefficient")
        previous = width
    require(next(it, None) is None, "trailing price data")


def shape_ok(code):
    x, y = divmod(code, 128)
    return 0 < y <= x <= 77 and code > 129


def validate_hints(lines, n):
    it = iter(lines)
    require(numbers(next(it, "")) == [n], "route for different root")
    for k in (5, 6):
        level, count = numbers(next(it, ""))
        require(level == k and count <= 50000, "bad hint section")
        for _ in range(count):
            length, *codes = numbers(next(it, ""))
            require(2 <= length == len(codes) <= 8 and all(map(shape_ok, codes)),
                    "bad hint state")
    require(next(it, None) is None, "trailing hint data")


def validate(cases):
    validate_prices((DATA / "coeff.txt").read_text(encoding="ascii").splitlines())
    for c in cases:
        validate_hints((c.path / "route.txt").read_text(encoding="ascii").splitlines(), c.n)
