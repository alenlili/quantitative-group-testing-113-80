"""Separate enclosure of the degree distribution and explicit tail constants."""
from pathlib import Path
from fractions import Fraction as F
from functools import cache
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from graph import letter,state
if not __debug__: raise RuntimeError()
S=10**21
L=60
def up(a,b):return -(-a//b)
ST='RXTDG'

@cache
def pattern(s,i):
    a=[letter(s,l).count(i) for l in range(L+20)]
    assert a[L:L+10]==a[L+10:]
    density=sum(a[L:L+10])
    disc=[10*sum(a[L:L+r])-r*density for r in range(11)]
    return [(l,n) for l,n in enumerate(a[:L]) if n],density,min(disc),max(disc)

def certify(u,v,p,q):
    # Monotone factors at opposite corners. All outward rounding is integral.
    A=B=S
    tail=[]; atom=[]
    for l in range(L+1):
        assert S-v-l*q>0
        tail.append((A,B))
        atom.append((A*u//(S-l*p),up(B*v,S-l*q)))
        A=A*(S-v-l*q)//(S-l*q)
        B=up(B*(S-u-l*p),S-l*p)
    if 100*u<=28*S and 100*v>=26*S:
        if sum(tail[l][0]-(l+1)*atom[l][1] for l in range(L)
               if letter('R',l) in ('A','C'))<=L*tail[L][1]:return False
    for st in ST:
        denom=[sum(tail[-h][k] for h in state(0,st)) for k in (0,1)]
        box=[]
        for i in 'ABCD':
            cnt,den,mn,mx=pattern(st,i)
            low=sum(n*atom[l][0] for l,n in cnt)+(den*tail[L][0]+mn*atom[L][1])//10
            high=sum(n*atom[l][1] for l,n in cnt)+up(den*tail[L][1]+mx*atom[L][1],10)
            box.append((low*S//denom[1],up(high*S,denom[0])))
        (a,A),(b,B),(c,C),(e,E)=box
        if 1000*c<135*S:return False
        if st=='R':
            if 1000*(a+c)<350*S or 1000*(A+C)>661*S:return False
            if 100*u<26*S and 2*(A+C)>=S:return False
            if 100*v>28*S and 2*(a+c)<=S:return False
            if 2*(a+c)<=S and (100*max(A,B,C,E)>46*S or 100*(min(a,c)+min(b,e))<28*S):return False
            if 2*(A+C)>=S and 100*c<14*S:return False
            if 1000*v>=252*S and 1000*u<=296*S:
                if 100*a<24*S or 10*A>3*S or 4*b<S or 10*B>3*S or 100*(a+c)<48*S or 100*(A+C)>54*S:return False
        else:
            if 1000*min(a-260*S//1000,b-345*S//1000)<0 or 100*max(A,B,C)>49*S:return False
            if 4*u<=S and 1000*c<256*S:return False
            if 1000*v>=242*S and 1000*u<=266*S and 1000*c<255*S:return False
    return True
def allrect():
    stack=[(0,S//2,0,S//128,0)]
    count=area=0
    while stack:
        a,b,c,d,depth=stack.pop()
        if certify(a,b,c,d):
            count+=1;area+=(b-a)*(d-c);continue
        assert depth<45,(a,b,c,d)
        if (b-a)*S>(d-c)*b*4:
            mid=(a+b)//2
            stack.extend([(a,mid,c,d,depth+1),(mid,b,c,d,depth+1)])
        else:
            mid=(c+d)//2
            stack.extend([(a,b,c,mid,depth+1),(a,b,mid,d,depth+1)])
    assert area*256==S*S
    print('PASS whole continuous parameter rectangle; L=',L,'boxes',count)

def analytic():
    for st in ST:
        v=[0]*4
        for l in range(33):
            for i in range(4):v[i]+=letter(st,l).count('ABCD'[i])
            a,b,c,e=v
            if st=='R':
                assert abs(b-e)<=1 and 10*abs(a-c)<=4*sum(v)+6
            else:assert abs(a-c)<=5 and 10*b<=4*sum(v)+24
            if l>=13:assert any(('C' if st=='R' else 'B') in letter(st,l+j) for j in range(5))
        counts=[sum(letter(st,l).count(x) for l in range(20,30)) for x in 'ABCD']
        a,b,c,e=counts
        assert min(x for x in counts if x)>=3
        assert (b==e and 10*c<=4*sum(counts)) if st=='R' else (a==c and 10*b<=4*sum(counts))
    assert (1-F(52,1010))**15>F(45,100)
    assert (1-F(52,1021))**4>F(81,100)
    assert F(51*13,973)<F(7,10)
    assert F(15,1024)<=F(15,1000)
    assert F(3*16*15,2*972)<F(2,5) and F(3*16*4,2*972)<F(1,10)
    assert F(3*32*16,2*1992)<F(2,5) and F(3*32*4,2*1992)<F(1,10)
    assert F(4*14*17,4096-60)<F(2,5) and F(4*14*4,4096-60)<F(1,10)
    assert F(56*16,2048-15)<F(45,100)
    assert F(1,40)+F(1,1020)<F(3,100)
    assert F(3,4)*F(32,65)*F(99,100)>F(1,3)
    assert F(510*509,511*512)>F(99,100)
    assert F(3*32)*F(2,3)**39<F(14,10**6)
    assert F(5*1024)*F(2,3)**39<F(70,10**5)
    assert 3*(3+F(39,2)+16)<5*32
    assert (F(28)+F(1024,14))/(3*2**12-3)<F(84,10000)
    assert F(68,100)*F(1308,10000)*F(2**12-2,2**15+2)>F(11,1000)
    print('PASS periodic and large-parameter base inequalities')
if __name__=='__main__':
    analytic()
    allrect()
