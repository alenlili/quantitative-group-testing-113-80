"""Replay the labelled nine-test strategy on 98 x 92 positions. Python 3.8+."""
from pathlib import Path
from collections import Counter
import sys

A, B, DEPTH = 98, 92, 9

def require(test, message):
    if not test:
        raise ValueError(message)

def read_tests(path):
    tests = {}
    for n, row in enumerate(path.read_text(encoding="ascii").splitlines(), 1):
        h, a, b = row.split()
        h = "" if h == "-" else h
        require(len(h) < DEPTH and set(h) <= set("012"), f"bad history on line {n}")
        require(h not in tests, f"duplicate history on line {n}")
        require(all(s and set(s) <= set("0123456789abcdef") for s in (a, b)),
                f"bad mask on line {n}")
        x, y = int(a, 16), int(b, 16)
        require(x < (1 << A) and y < (1 << B), f"out-of-range mask on line {n}")
        tests[h] = (x, y)
    return tests

def next_test(tests, history):
    """Return two masks. Bit zero denotes the first item of the corresponding batch."""
    return tests[history]

def replay(tests):
    used, outputs = {}, {}
    for i in range(A):
        for j in range(B):
            h = ""
            for step in range(DEPTH):
                require(h in tests, f"missing test after {h!r}")
                masks = next_test(tests, h)
                require(used.setdefault(h, masks) == masks, f"inconsistent test after {h!r}")
                x, y = masks
                response = ((x >> i) & 1) + ((y >> j) & 1)
                h += str(response)
            require(h not in outputs, f"collision at {h} for {outputs.get(h)} and {(i, j)}")
            outputs[h] = (i, j)
    require(set(used) == set(tests), "unreachable test")
    require(len(outputs) == A * B, "incomplete identification")
    return outputs

def main():
    if len(sys.argv) > 2:
        raise SystemExit("usage: python strategy.py [strategy.txt]")
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name("strategy.txt")
    tests = read_tests(path)
    outputs = replay(tests)
    x, y = next_test(tests, "")
    print("first test sizes", bin(x).count("1"), bin(y).count("1"))
    print("pairs by first answer", *(sum(h[0] == c for h in outputs) for c in "012"))
    print("reachable histories by length", *(len({h[:i] for h in outputs}) for i in range(DEPTH+1)))
    print(len(tests), "queries,", len(outputs), "distinct answer strings")
    print("VERIFIED: M(K_98,92) <= 9")

if __name__ == "__main__":
    main()
