"""Rational enclosures of five fixed deficit schedules. No external libraries."""
from math import comb
from collections import Counter
from functools import lru_cache
KMIN=56
KINF=128
L=52
S=1<<60
DEF={'R':(0,),'A':(-1,), 'X':(1,3), 'T':(1,4),'D':(2,4),'G':(3,3)}
SEED={'R':'ARXD','X':'RXD','T':'RXD','D':'DTG','G':'DDG'}
PREF={
 'R':list('ABCDCDBDBD'),
 'X':'- A B BC BC CC AC AB AB AB AB CC CC'.split(),
 'T':'- A B C BB BC BB CC AC CC AA AA AA'.split(),
 'D':'- - B A CC AB AA BC BC BB AB CC CC'.split(),
 'G':'- - - AB CC AB BC AB CC AC BB AB BC'.split()}
@lru_cache(None)
def code(st,l):
    p=PREF[st]
    if l<len(p):return p[l].replace('-','')
    if st=='R':return 'BDCBCCDBDC'[(l-len(p))%10]
    q=2*(l-len(p))%10
    return 'BACBACBACB'[q:q+2]
def load(K,st,j):
    w=[0]*4
    for l in range(K-j+1):
        num=comb(K-1-l,j-1)
        for g in code(st,l):w[ord(g)-65]+=num
    assert sum(w)==sum(comb(K-u,j) for u in DEF[st])
    return w

def structural():
    for s,p in PREF.items():
        letters=[code(s,k) for k in range(len(p)+20)]
        for l,t in enumerate(letters):
            assert len(t)==sum(u<=l for u in DEF[s])
        for i,seed in enumerate(SEED[s]):
            initial=Counter(l-1 for l,t in enumerate(letters) for _ in range(t.count(chr(i+65))))
            assert not Counter(DEF[seed])-initial
            assert min(initial-Counter(DEF[seed]))>min(DEF[seed]) if initial-Counter(DEF[seed]) else True
def ce(a,b):return -(-a//b)
@lru_cache(None)
def series(st,g):
    small=tuple(code(st,l).count(g) for l in range(L))
    z=[code(st,l).count(g) for l in range(L,L+10)]
    mu=sum(z)
    sums=[10*sum(z[:j])-j*mu for j in range(11)]
    return small,mu,min(sums),max(sums)
def estimates(x0,x1,z0,z1):
    # Input endpoints and outward rounded bounds are in units of 1/S.
    p=q=S
    U=[p];V=[q]
    f=[];g=[]
    for l in range(L+1):
        den=S-l*z1
        assert den>x1
        a=x0*S//(S-l*z0)
        b=ce(x1*S,den)
        f.append(p*a//S)
        g.append(ce(q*b,S))
        p=p*(S-b)//S
        q=ce(q*(S-a),S)
        U.append(p);V.append(q)
    result={}
    for st in PREF:
        low=sum(U[i] for i in DEF[st])
        high=sum(V[i] for i in DEF[st])
        vals=[]
        for ch in 'ABCD':
            small,mu,mn,mx=series(st,ch)
            lw=sum(e*w for e,w in zip(small,f))+(mu*U[L]+mn*g[L])//10
            hi=sum(e*w for e,w in zip(small,g))+ce(mu*V[L]+mx*g[L],10)
            vals.append((max(0,lw*S//high),ce(hi*S,low)))
        result[st]=vals
    gap=1
    if 100*x0<=28*S and 100*x1>=26*S:
        gap=sum(U[l]-(l+1)*g[l] for l in range(L) if code('R',l) in ('A','C'))-L*V[L]
    return result,gap

def hypotheses(x0,x1,vals,gap,explain=False):
    if gap<=0:return "slope"
    for st,row in vals.items():
        (a,A),(b,B),(c,C),(e,E)=row
        if st=='R':
            if not (1000*(a+c)>=350*S and 1000*(A+C)<=661*S):return 'root.y'
            if 100*x0<26*S and 2*(A+C)>=S:return 'root.lo'
            if 100*x1>28*S and 2*(a+c)<=S:return 'root.hi'
            if 2*(a+c)<=S:
                if 100*max(A,B,C,E)>46*S:return 'root.cap'
                if 100*(min(a,c)+min(b,e))<28*S:return 'root.split'
            if 2*(A+C)>=S:
                if 100*c<14*S:return 'root.c'
        else:
            if 1000*a<260*S:return st+'.a'
            if 1000*b<345*S:return st+'.b'
            if 1000*c<135*S:return st+'.c'
            if 1000*max(A,B,C)>490*S:return st+'.cap'
            if 4*x0<=S and 1000*c<256*S:return st+'.low-c'
    return None

def finite():
    count=0
    for K in range(KMIN,KINF,2):
        prev=0
        for j in range(1,K//2+1):
            vals={}
            for st in PREF:
                w=load(K,st,j)
                vals[st]=[(a*S//sum(w),ce(a*S,sum(w))) for a in w]
                if st=='R':
                    s=int(2*(w[0]+w[2])>=sum(w));assert s>=prev
                    prev=s
            k=hypotheses(j*S//K,ce(j*S,K),vals,1)
            if k:print('finite issue',K,j,k,vals[k[0]] if k[0] in vals else vals['R']);return False
            count+=1
    print('finite pairs',count,flush=True)
    return True

def infinite():
    rect=0
    stack=[(0,S//2,0,ce(S,KINF),0)]
    while stack:
        x,y,z,t,d=stack.pop()
        vals,gap=estimates(x,y,z,t)
        k=hypotheses(x,y,vals,gap)
        if not k:
            rect+=1;continue
        if d>=38:
            print('unbounded issue',k,x/S,y/S,z/S,t/S,[[round(q/S,8) for q in pair] for pair in vals.get(k[0],vals['R'])]);return False
        if (y-x)>max(1,2*y*(t-z)//S):
            mid=(x+y)//2
            stack.extend(((x,mid,z,t,d+1),(mid,y,z,t,d+1)))
        else:
            mid=(z+t)//2
            stack.extend(((x,y,z,mid,d+1),(x,y,mid,t,d+1)))
    print('dyadic rectangles',rect,flush=True)
    return True

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions")
    structural()
    f=finite()
    u=infinite()
    assert f and u
