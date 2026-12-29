"""Ten tests from two adaptive five-test blocks. Python 3, standard library only.

Mask bit i represents item i; both batches are indexed from zero independently.
Import next_test(history) to get the two masks for the next combined test.
"""
from pathlib import Path
import itertools

A, B = 113, 80
RADIX = 11


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_block():
    table = {}
    path = Path(__file__).with_name("block.txt")
    for line in path.read_text(encoding="ascii").splitlines():
        word, left, right = line.split()
        history = "" if word == "-" else word
        require(len(history) < 5 and set(history) <= set("012"), "invalid block history")
        require(history not in table, "duplicate block history")
        masks = int(left, 16), int(right, 16)
        require(all(0 <= x < 1 << RADIX for x in masks), "invalid block mask")
        table[history] = masks
    return table


BLOCK = read_block()


def next_test(history):
    """Compute a legal query from observable counts alone."""
    require(len(history) < 10 and set(history) <= set("012"), "invalid history")
    high = len(history) < 5
    word = history if high else history[5:]
    tests = BLOCK.get(word, (0, 0))  # Pad resolved branches with empty tests.

    def expand(mask, size):
        result = 0
        for i in range(size):
            digit = i // RADIX if high else i % RADIX
            if (mask >> digit) & 1:
                result |= 1 << i
        return result

    return expand(tests[0], A), expand(tests[1], B)


def replay(n, m, depth, strategy):
    # The checker uses the actual integer indices to simulate the oracle.
    # It does not compute either digit of a defective item.
    queries, answers = {}, {}
    for i, j in itertools.product(range(n), range(m)):
        h = ""
        for _ in range(depth):
            a, b = strategy(h)
            require(0 <= a < 1 << n and 0 <= b < 1 << m, "mask out of range")
            require(queries.setdefault(h, (a, b)) == (a, b), "ambiguous history")
            h += str(((a >> i) & 1) + ((b >> j) & 1))
        require(h not in answers, f"collision at {h} on {(i, j)}")
        answers[h] = i, j
    require(len(answers) == n*m, "incomplete coverage")
    print(f"{n} x {m}: {len(answers)} distinct transcripts, depth {depth}")
    return queries, answers


if __name__ == "__main__":
    seen, _ = replay(11, 11, 5, lambda h: BLOCK.get(h, (0, 0)))
    require(BLOCK.keys() <= seen.keys(), "unreachable block entry")
    _, decoded = replay(A, B, 10, next_test)
    print("VERIFIED: M(K_113,80) <= 10")
