"""Rebuild the support transition, from K=56 through K=1022. No primary module imports."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from graph import state,layout,letter,lines,literal,root
from math import comb
from collections import Counter
from functools import cache
sys.setrecursionlimit(6000)
if not __debug__:raise RuntimeError()
word=literal(root/'src/transition.py','WORD')
raw={(x['K'],x['state']):x for x in lines('low10')}
stats=Counter()
@cache
def row(n):
    t=[1]
    for i in range(n):t.append(t[-1]*(n-i)//(i+1))
    return t
def C(n,j):return row(n)[j] if n>=j else 0
@cache
def reserve(n,j):
    if n<j or not j:return 0
    # smallest z consistent with 3z>=R+4(a+b), z>=Delta_max+2a and z>=2b.
    a,b=reserve(n-1,j-1),reserve(n-2,j-1)
    z=max(C(n-1,j-1)+2*a,2*b,(C(n,j)+4*(a+b)+2)//3)
    assert z>=reserve(n-1,j) if n-1>=j else True
    return z
def test_signs(g,s,labels,k0,j0,J,w,totals,pat):
    Y=[i for i,(k,_) in enumerate(labels) if k in ((0,2) if s=='R' else (1,))]
    split=([0,3] if s=='R' else [2])
    def bit(k,v,l):
        if not l:return 0
        return int(k in split)^int((j0-l)%2 if v==-2 else
                  0 if v==-1 else (int(pat[k*15+v],16)&l).bit_count()%2)
    codes=[sum(bit(k,v,l)<<i for i,(k,v) in enumerate(labels)) for l in range(J+2)]
    ym=sum(1<<i for i in Y);allmask=(1<<len(labels))-1
    for j,mass in enumerate(w,1):
        total=totals[j]
        assert total==sum(mass)
        @cache
        def wt(mask):
            val=0
            while mask:
                i=mask&-mask;val+=mass[i.bit_length()-1];mask-=i
            return val
        y=wt(ym);x=total-y
        assert 3*y>=total and x>=y
        if j>=5:
            v=wt(codes[j]&ym);z=wt(codes[j])-v
            if 2*max(v,y-v,z,x-z)>total or 4*(min(v,y-v)+min(z,x-z))<total:return False
        # Compare every possible relation of actual Y parities, even when not needed.
        pairs=((a,b) for a in range(1,J+2) for b in range(a)) if j<=4 else ((j,b) for b in range(1,J+2) if b!=j)
        for a,b in pairs:
            d=codes[a]^codes[b]
            for mask in (d,d^ym):
                z=min(wt(mask),wt(allmask^mask))
                if 3*z<total if j<=4 else (z<<j)<(j-1)*total:return False
    return True
def check(K,s,by):
    d=K//2;isroot=s=='R';k0=2 if isroot else 1
    low=K<180
    if low:
        item=raw[K,s];p,m,J=item['p'],item['cut'],10
    else:
        p=16 if isroot else 19
        m=(K+2)//3;J=(K-1).bit_length()+3
    M,A=layout(K,s,p)
    assert A[k0] and max(A[k0])>=2*m-2
    H=state(K,s); W=[sum(C(h,j) for h in H) for j in range(d+1)]
    v=[None]+[[r[j] for r in by] for j in range(1,d+1)]
    side=[2*(a[0]+a[2])>=W[j] for j,a in enumerate(v) if j] if isroot else [4*j>K for j in range(1,d+1)]
    assert sorted(side)==side
    j0=side.index(True)+1
    assert J+5<=j0<=m-2 and m<d-1
    if low:assert j0==item['j0']
    mark=A[k0] if low else A[k0][:1]
    if not low:
        batches=M+[mark];tags=[(k,-1) for k in range(len(M))]+[(k0,-2)]
        for k,T in enumerate(A):
            z=T[(k==k0):]
            if z:
                count=min(15,sum(h>=2*m-2 for h in z));assert count
                for b in range(count):
                    u=z[b::count];assert max(u)>=2*m-2
                    batches.append(u);tags.append((k,b))
        assert Counter(h for g in batches for h in g)==Counter(h for t in H for h in range(t))
        weights=[[sum(C(h,j-1) for h in g) for g in batches] for j in range(1,J+2)]
        which=next(i for i,pat in enumerate(word) if test_signs(batches,s,tags,k0,j0,J,weights,W,pat))
        stats['word'+str(which)]+=1
    locked=[0];sumlock=sumw=0
    for j in range(1,d+1):
        r=W[j];a,b,c,e=v[j];t=1<<j
        assert a+b+c+e==r
        assert min(b+e,c)*1000>=135*r
        if isroot:
            assert a*K==j*r and 350*r<=1000*(a+c)<=661*r
            if j<j0:assert 100*max(v[j])<=46*r and 100*(min(a,c)+min(b,e))>=28*r
            else:assert 100*c>=14*r and 1000*(b+e)>=339*r
        else:
            assert min(1000*a-260*r,1000*b-345*r,1000*c-135*r)>=0 and 1000*max(v[j])<=490*r
            if j<j0:assert c*1000>=256*r
        if j>=j0:assert 4*W[j-1]<=5*r<=15*W[j-1]
        if j0-1<=j<=j0+1:
            if isroot:
                assert (240 if j<j0 else 260)*r<=1000*a<=300*r and 250*r<=1000*b<=300*r
                assert 480*r<=1000*(a+c)<=540*r
            else:assert c*1000>=255*r
        if J<=j<=j0+1:
            tag=sum(C(h,j-1) for h in mark)
            if j>=j0-1:assert tag*32<=r and t*tag>=2*r
            if j<j0:
                primary=sum(C(h,j-1) for h in M[k0])
                assert t*min(tag,primary)>=(j-1)*r
                if isroot and (j0-j)%2:assert 4*(min(a+tag,c-tag)+min(b,e))>=r
            stats['tag']+=1
        used=[]
        for k,u in enumerate(M):
            real=sum(C(h,j-1) for h in u)
            z=reserve(max(A[k]),j-1) if j>m and A[k] else 0
            assert 0<=z<=real<=v[j][k]
            used.append(v[j][k]-real+z)
        if m-1<=j<=m+2:
            assert 128*used[0]<=a and 128*used[2]<=c
            assert 128*(used[1]+sum(used[3:]))<=b+e
        locked.append(sum(used));sumlock+=sum(used);sumw+=r
        if j>J:
            lhs=(t//4-2)*17*(27*W[j-1]-(200*locked[j-1] if j>=m else 0))
            den=3*t//4-3
            assert lhs*den>=5000*(2*t+2)*(sumw+(den*sumlock if j>=m else 0))
            stats['bulk']+=1
    stats['states']+=1
if __name__=='__main__':
    # Upward Pascal sweep multiplies each letter polynomial by (1+x) before adding next atom.
    for s in 'RXTDG':
        by=[[0]*514 for _ in 'ABCD']
        for K in range(1,1023):
            for r in by:
                for j in range(min(K,512),1,-1):r[j]+=r[j-1]
            for ch in letter(s,K-1):by[ord(ch)-65][1]+=1
            if K>=56 and not K%2:check(K,s,by)
        print(s,stats,flush=True)
    assert stats['states']==2420 and stats['bulk']==622690 and stats['tag']==307092
