"""Exact offline checks for the paper. Run with python -I -B -S verification/verify.py."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / 'data'
SRC = HERE / 'src'
STAGES = ('foundation', 'graph', 'prefix', 'middle', 'seam', 'cross')


def fingerprints():
    recorded = set()
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='ascii').splitlines():
        expected, name = line.split('  ', 1)
        file = (ROOT / name).resolve()
        if not file.is_relative_to(ROOT) or name in recorded:
            raise ValueError('Invalid manifest path: ' + name)
        if sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError('SHA-256 mismatch: ' + name)
        recorded.add(name)
    inputs = {f.relative_to(ROOT).as_posix() for f in HERE.rglob('*')
              if f.suffix in {'.py', '.cpp', '.json', '.jsonl'}}
    assert inputs == {s for s in recorded if s.startswith('verification/')}
    print('CHECKSUMS PASS', len(recorded), flush=True)


def replay(stages, temp):
    def run(*cmd, stdin=None):
        print('RUN', *(Path(str(s)).name for s in cmd), flush=True)
        subprocess.run(cmd, check=True, cwd=temp, stdin=stdin)

    def py(path, *args):
        run(sys.executable, '-I', '-B', '-S', HERE / path, *args)

    def build(name, src):
        cc = os.environ.get('CXX', 'g++')
        exe = temp / (name + ('.exe' if os.name == 'nt' else ''))
        static = ['-static'] if os.name == 'nt' else []
        run(cc, '-std=c++14', '-O3', '-Wall', '-Wextra', *static, HERE / src, '-o', exe)
        return exe

    if 'foundation' in stages:
        py('src/free_bounds.py')
        py('src/check_balanced.py')
        py('src/profile.py')
        py('src/ten.py')
        py('src/check_chain.py')
        py('src/check_seeds.py', DATA / 'sixteen.json', '--blocks')

    if 'graph' in stages or 'prefix' in stages:
        sys.path.insert(0, str(SRC))
        from fast import Oracle
        import check_base11 as base
        import check_window as window
        import transition as eff

        with Oracle(build('flow', 'src/fast.cpp')) as oracle:
            if 'graph' in stages:
                nodes = json.loads((DATA / 'base11.json').read_text(encoding='utf8'))
                assert len(nodes) == 46
                base.verify(nodes, oracle)
                path = DATA / 'window27.jsonl'
                rows = [json.loads(r) for r in path.read_text(encoding='utf8').splitlines() if r]
                assert len(rows) == 80 and {(r['d'], r['state']) for r in rows} == {
                    (d, s) for d in range(12, 28) for s in eff.STATES}
                known = window.verify(path, oracle)
                assert all((27, s) in known for s in 'RAXTDG')
            if 'prefix' in stages:
                eff.STATS.clear()
                eff.verify_small(DATA / 'low10.jsonl', oracle)
                assert eff.STATS['covered'] + eff.STATS['even'] == 310 * ((2048**2 - 4) // 3)

    if 'middle' in stages:
        py('src/weights.py')
        py('src/letter_floor.py')
        py('src/transition.py')

    if 'seam' in stages:
        py('src/seam_weights.py')
        run(build('seam', 'src/seam.cpp'), '128')

    if 'cross' in stages:
        py('cross/basis.py')
        py('cross/graph.py')
        with (temp / 'cases.txt').open('rb') as stream:
            run(build('flow2', 'cross/flow.cpp'), stdin=stream)
        py('cross/ranges.py')
        py('cross/infinite.py')
        py('cross/seam_geom.py')
        with (temp / 'seam.txt').open('rb') as stream:
            run(build('seam2', 'cross/seam_check.cpp'), stdin=stream)


def main():
    if not __debug__:
        raise RuntimeError('Enable Python assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-only', action='store_true', help='check SHA256SUMS and stop')
    parser.add_argument('stages', nargs='*', help='default is all of ' + ', '.join(STAGES))
    args = parser.parse_args()
    if any(x not in STAGES for x in args.stages) or (args.stages and args.check_only):
        parser.error('choose --check-only or any of ' + ', '.join(STAGES))
    fingerprints()
    if args.check_only:
        return
    stages = [s for s in STAGES if not args.stages or s in args.stages]
    with tempfile.TemporaryDirectory(prefix='stars-') as name:
        replay(stages, Path(name))
    print('VERIFIED', *stages, flush=True)


if __name__ == '__main__':
    main()
