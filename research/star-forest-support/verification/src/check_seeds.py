"""Replay star-forest pair seeds, without the discovery solver.
The exhaustive verifier is intended for small instances.
"""
from collections import Counter
from pathlib import Path
import json, sys
from math import comb
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_intervals


def check(path, full=True):
    # Karpelevitch v2, Theorem 1.3, and Section 6.2 through d=7
    diag = 7
    pair = 4
    for spec in json.loads(Path(path).read_text(encoding='utf8')):
        d,T,G,runs = (spec[k] for k in ('d','T','groups','runs'))
        assert 5 <= d <= diag+1
        assert T in ([2*d-1,2*d-2], [2*d])
        q=d-1
        assert pair >= q and diag >= q
        assert Counter(h for t in T for h in range(t))==Counter(h for U in G for h in U)
        # Each call to the extension lemma uses only diagonals < q.
        basis=[(2*q+1,), (2*q,), (2*q-1, 2*q-2)]
        for U in G:
            assert U
            if max(U)<=5:
                continue
            for b in basis:
                V=Counter(U)
                V.subtract(b)
                if min(V.values())<0:continue
                if max(V.elements(),default=0)>=2*q:continue
                assert all(80*sum(comb(t,j) for t in b)>=31*comb(2*q,j)
                           for j in range(1,q+1))
                break
            else:
                raise AssertionError(U)
        if full:
            rows=[word[i%len(word)] for count,word in runs for i in range(count)]
            stats=check_intervals.verify(d,T,G,rows)
        else:
            sys.path.insert(0,str(Path(__file__).resolve().parent))
            import block_flow
            verifier=block_flow.from_spec(**spec)
            assert not verifier.verify()
            stats=dict(verifier.stats)
        print('PASS',d,T,stats,flush=True)
        if len(T)==1:diag=max(diag,d)
        else:pair=max(pair,d)
    print('verified through d =',diag,'pair seeds through d =',pair,flush=True)
    return diag,pair


if __name__=="__main__":
    if not __debug__: raise RuntimeError('Use normal assertions')
    args=sys.argv[1:]
    check(args[0] if args else Path(__file__).resolve().parents[1]/'data'/'sixteen.json',
          full='--blocks' not in args)
