"""Replay the finite star-forest bridge using only the two-way credit rule.
Default mode uses the Python standard library.  Optional --fast calls F5.
"""
import json,sys
from fractions import Fraction
from collections import Counter
from functools import lru_cache
from math import comb
from pathlib import Path

TOOLS=Path(__file__).resolve().parents[1]
WORK=TOOLS/'data'
sys.path.insert(0,str(TOOLS/'src'))
from block_flow import from_spec


@lru_cache(None)
def credit(d,j,m):
    assert 0<=j<=d and m<2*d
    if not j or m<=5 or j>m:
        return 0
    a=0 if m==2*d-1 else credit(d-1,j-1,m-1)
    b=credit(d-1,j-1,m-2)
    x=sum(comb(h,j-1) for h in range(m-1,-1,-2))
    y=comb(m,j)-x
    return max(credit(d,j,m-1),Fraction(x+y+4*(a+b),3), x+2*a-y,y+2*b-x)


def verify(graph,oracle=None):
    diag=8
    # v2 small theorems and previously checked finite proofs.
    proved={(d,(2*d+i,)) for d in range(3,9) for i in (0,1)}
    for f in ('twelve','fourteen','sixteen'):
        for r in json.loads((WORK/(f+'.json')).read_text(encoding='utf-8-sig')):
            proved.add((r['d'],tuple(r['T'])))
    stats=Counter()
    for r in graph:
        d,T,G,runs,anchors=(r[k] for k in ('d','T','groups','runs','anchors'))
        assert 4<=d<=diag+1 and T and G and len(G)==len(anchors)
        assert all(type(t) is int and t>=0 for t in T)
        assert Counter(h for t in T for h in range(t))==Counter(h for U in G for h in U)
        q=d-1
        for b,U in zip(anchors,G):
            assert U and all(type(t) is int and t>=0 for t in U)
            assert not Counter(b)-Counter(U)
            assert (q,tuple(b)) in proved if b else max(U)<=5
            m=max(Counter(U)-Counter(b),default=0)
            if m<=5:continue
            assert m<2*q
            for j in range(1,q+1):
                left=sum(comb(t,j) for t in b)
                right=credit(q,j,m)
                assert left>=right,(q,b,m,j,left,right)
                stats['credit']+=1
        spec=from_spec(d=d,T=T,groups=G,runs=runs)
        if oracle is None:
            assert not spec.verify(),(d,T)
            stats.update(spec.stats)
        else:
            assert not oracle.paired(spec.ws[1:],runs),(d,T)
            stats.update(oracle.stats)
        stats['nodes']+=1
        proved.add((d,tuple(T)))
        if T==[2*d]:
            proved.add((d,(2*d+1,)))
            diag=max(diag,d)
        print("PASS",d,T,flush=True)
    assert diag>=11
    for code in ('0','13','14','24','33'):
        assert (11,tuple(22-int(x) for x in code)) in proved
    print('DIAGONAL THROUGH',diag,'TOTALS',dict(stats),flush=True)
    return proved

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions.")
    graph=json.loads((WORK/'base11.json').read_text(encoding='utf8'))
    if '--fast' in sys.argv:
        from fast import Oracle
        with Oracle() as oracle:verify(graph,oracle)
    else:verify(graph)
