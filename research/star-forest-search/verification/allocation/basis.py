"""Bootstrap records, credit verification and the small-support anchors."""
from family import *
import json
from pathlib import Path

@cache
def bank(q,j):
    if q<=3 or j<=0:return F(0)
    n=2*q
    v=bank(q-1,j-1)
    return max((comb(n-1,j)+4*v)/3,(comb(n-2,j)+8*v)/3,
               F(comb(n-2,j-1)),2*v,comb(n-3,j-1)+2*v)
def direct():
    count=0
    for q in range(4,16):
        for j in range(1,q+1):
            assert isinstance(bank(q,j),F)
            assert bank(q,j)<=F(31,80)*comb(2*q,j)
            assert bank(q,j)<=comb(2*q-2,j)+comb(2*q-3,j)
            count+=1
    return count
def seeds():
    raw=json.loads(Path(__file__).with_name('seeds.json').read_text('ascii'))
    known={q:{(2*q,),(2*q+1,)} if q<=4 else set() for q in range(3,9)}
    for q,H,G,runs in raw:
        n=2**(q+1)
        assert 4<=q<=8 and len(G)<=6 and H and all(0<=x<=2*q for x in H)
        assert Counter(t for h in H for t in range(h))==Counter(v for g in G for v in g)
        for g in G:
            def ok(B):
                if Counter(B)-Counter(g):return False
                s=Counter(g)-Counter(B)
                if max(s,default=0)<=5:return True
                return (max(s)<2*q-2 and
                        all(sum(comb(h,j) for h in B)>=bank(q-1,j) for j in range(1,q)))
            assert any(ok(b) for b in known[q-1]|{()}),(q,H,g)
        p=[v[t%len(v)]for m,v in runs for t in range(m)]
        assert 2*len(p)==n and all(0<=x<2**len(G) for x in p)
        yield (q,len(G),*p,*(sum(comb(h,j-1)for h in g)for j in range(1,q+1)for g in G))
        known[q].add(tuple(H))
        if H==[2*q]:known[q].add((2*q+1,))
    assert all((2*q,) in known[q] for q in range(5,9))
    assert {(15,12),(14,13)}<=known[8]
