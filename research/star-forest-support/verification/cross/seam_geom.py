"""Independent band geometry with all four mixed growth terms expanded by degree."""
from collections import Counter
from functools import cache
from itertools import product,combinations_with_replacement as sq
from pathlib import Path
import sys
if not __debug__: raise RuntimeError()
T=128
def bands(root,sparse,q,cut,t):
    # Reconstruct absolute signs from i, not anchored at first observed pair.
    log=t.bit_length()-1
    j0=log+sparse-1
    cols=4+int(root) if sparse else 3
    full=(1<<cols)-1
    mask=(1<<(3+int(root)))-1
    prev=None
    for e in range(q+1):
        a,b=t*(1<<e)//2,t*(1<<e)
        for i in range(a//2+1,b//2+1):
            if e<sparse:
                h=(i-1).bit_length()
                marked=0
                if i==2**h:marked=h+1
                if i==2**(h-1)+1:marked=h
                m=(mask if h%2 else 0)^( (5 if root else 2) if i%2 else 0)
                if marked:m^=9 if root else 4
                clone=(m>>(2 if root else 1))&1
                clone^=int(marked==j0-1)
                m|=clone<<(3+int(root))
            elif i==a//2+1:
                # The individual clone follows C (root) or B in the old region.
                m=0 if prev is None else prev^5^((1<<(3+int(root))) if sparse and root else 0)
            else:
                m=prev^4^((1<<(3+int(root))) if sparse and root else 0)
            prev=m
            if i==t//4+1:base=m
            val=(m^base)+int(2*i<=cut*t//4)*32
            yield val
            yield val^full

def endpoints(lo,hi,isright):
    # One representative for each endpoint residue of a band interior.
    i=lo+isright;j=hi+isright
    assert j-i>=12
    for k in range(3):
        yield (i+k,),(lo,)
        yield (j-k-1,),(hi,)
    for r in range(4):
        a=i+3+r
        last=a+4*((j-4-a)//4)
        yield tuple(sorted(set((a,last)))),(lo,hi)
def pieces(a,b,cut,right,extra):
    parts=sorted({a,b}|{x for x in (cut,extra) if a<x<b})
    for u,v in zip(parts,parts[1:]):yield from endpoints(u,v,right)
def modes():
    for r in (0,1):
        for s,q in ((1,1),(1,2),(2,2)):yield r,s,q,0
    for q,cs in ((1,[3,6]),(2,[3,6,12]),(1,[-1]),(2,[-1])):
        for c in cs:yield 0,0,q,c

def prepare(f,idx,r,s,q,c):
    mask=[None]+[list(bands(r,s,q,c,T*k)) for k in (1,2,4)]
    # relative first bit of clone differs on first sparse pair; the whole-bit
    # renaming above is harmless, including on the old side
    @cache
    def point(a,b,k):
        t=T*(1<<(k-1))
        edges=[a,t]+([2*t] if q==2 else [])+[b]
        cnt=Counter()
        for j,(u,v) in enumerate(zip(edges,edges[1:])):
            cnt.update((j,x) for x in mask[k][u-t//2:v-t//2])
        assert sum(cnt.values())==b-a
        return cnt
    left=list(pieces(T//2,T,c*T//4,0,0))
    right=list(pieces(T*(1<<(q-1)),T*(1<<q),c*T//4,1,192 if idx==6 else 0))
    assert sorted(set(z for a,_ in left for z in a)) and len(left) in (10,20)
    ns=0
    for (xs,dx),(ys,dy) in product(left,right):
        if not c and xs[0]%2==ys[0]%2==0:continue
        if c>0 and not xs[0]<c*T//4<ys[0]:continue
        P=[point(x,y,1) for x,y in product(xs,ys)]
        V=[]
        for i,j in product(dx,dy):
            step=None
            for x,y in product(xs,ys):
                a=point(x,y,1)
                b=point(x+i,y+j,2)
                d=point(x+3*i,y+3*j,3)
                now=b-a
                assert a+now==b and a+now+now+now==d
                if step is None:step=now
                assert now==step
            for k in range(q+1):
                for m in range(3+r+int(bool(s))):
                    assert sum(v*(-1 if (u>>m)&1 else 1) for (z,u),v in step.items() if z==k)==0
            V.append(step)
        if len(V)==4: assert V[0]+V[3]==V[1]+V[2]
        print(idx,r,s,q,c,len(P),len(V),file=f)
        for row in P+V:
            print(len(row),*(x for key,v in row.items() for x in (*key,v)),file=f)
        ns+=1
    print('geometry',idx,ns,flush=True)
if __name__=='__main__':
    with (Path.cwd()/'seam.txt').open('w',encoding='ascii') as f:
        for i,args in enumerate(modes()):prepare(f,i,*args)
