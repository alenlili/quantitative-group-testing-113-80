
"""Independent partition of all labelled pairs and audit of the directed root log.
Uses Python 3.8+ standard library. Only Replay.cs proves the CSV rows afresh.
"""
import csv
import sys
from collections import Counter
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(test, msg):
    if not test:
        raise ValueError(msg)


def check_tree():
    pools = {}
    for row in (HERE / 'strategy.txt').read_text(encoding='ascii').splitlines():
        h, a, b = row.split()
        h = '' if h == '-' else h
        check(h not in pools, 'repeated history')
        selected = set()
        for value, width, offset in [(a, 98, 0), (b, 92, 98)]:
            bits = bin(int(value, 16))[2:][::-1]
            check(len(bits) <= width and set(bits) <= set('01'), 'invalid test')
            selected.update(offset+i for i, bit in enumerate(bits, 1) if bit == '1')
        pools[h] = selected

    width = [0] * 10
    earliest = Counter()
    counts = {}
    answer = {}

    def partition(h, pairs, solved):
        width[len(h)] += 1
        counts[h] = len(pairs)
        if not solved and len(pairs) == 1:
            earliest[len(h)] += 1
            solved = True
        if len(h) == 9:
            check(len(pairs) == 1, 'ambiguous leaf ' + h)
            i, j = pairs[0]
            answer[h] = (i, j-98)
            return
        check(h in pools, 'missing at ' + h)
        query = pools.pop(h)
        groups = [[], [], []]
        for pair in pairs:
            groups[len(query.intersection(pair))].append(pair)
        for d, group in enumerate(groups):
            if group:
                partition(h+str(d), group, solved)

    partition('', list(product(range(1, 99), range(99, 191))), False)
    check(not pools and len(answer) == len(set(answer.values())) == 9016, 'tree coverage')
    check(all('1111'+''.join(t) in answer for t in product('012', repeat=5)),
          'incomplete full subtree')
    print('reachable nodes by depth', *width)
    print('first unique at depth', dict(sorted(earliest.items())))
    for h in ('', '1', '11', '111', '1111'):
        print(h or '-', counts[h], '->', *(counts[h+d] for d in '012'))
    print('111111111 -> A%d B%d' % answer['111111111'])
    print('PASS: all 9016 labelled pairs separated, 243/243 suffixes used after 1111')


def read_coverage(path):
    data = {}
    with path.open(encoding='utf-8-sig', newline='') as f:
        reader = csv.reader(f)
        check(next(reader) == ['takeA', 'takeB', 'reason', 'directed_stage8',
                               'stage7_obligations'], 'unexpected header')
        for i, j, why, trials, hits in reader:
            ij = int(i), int(j)
            check(ij not in data, 'duplicate row')
            data[ij] = (why, int(trials), int(hits))
    return data


def check_coverage(path):
    data = read_coverage(path)
    check(set(data) == set(product(range(100), range(93))), 'missing root')
    reasons = Counter()
    trials = hits = 0
    for (i, j), (why, n, h) in data.items():
        check(0 <= h <= n, 'invalid case counts')
        if why == 'stage7':
            check(h > 0, 'empty recursion')
        elif why == 'stage8-weight':
            check(n > h == 0, 'invalid weight rejection')
        else:
            check(why in ('answer0', 'answer2', 'answer1-part') and n == 0,
                  'invalid initial rejection')
        opposite = {'answer0': 'answer2', 'answer2': 'answer0'}.get(why, why)
        check(data[99-i, 92-j] == (opposite, n, h), 'complement mismatch')
        reasons[why] += 1
        trials += n
        hits += h
    check(data == read_coverage(HERE / 'coverage.csv'), 'directed replay has changed')
    print('root reasons', dict(sorted(reasons.items())))
    print('PASS: 9300 directed roots, 4650 complement pairs,', trials, 'products,', hits,
          'depth-seven obligations')


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: python crosscheck.py [recomputed-coverage.csv]')
    check_tree()
    check_coverage(Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / 'coverage.csv')
