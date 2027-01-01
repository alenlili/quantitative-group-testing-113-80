"""All unbounded numerical conditions, using only integer and rational arithmetic."""
from charts import *
from itertools import accumulate
from math import prod, gcd
from collections import defaultdict

def differences(X):
    while X:
        yield X[0]
        X=[y-x for x,y in zip(X,X[1:])]
def lowrow(i,k,j):
    w=weights(i,k,j)
    if j==4:
        return tuple(24*x for x in w)+(sum(total(i,k,r)*2**r for r in range(1,4)),)
    if j==5:
        h=cut(i,k)
        x=len(T[i])*comb(h,5)+sum(comb(h,l)for l in range(5))
        return w+(x,pressure(i,k))
    return w+(0,)
def rays(i,j):
    for k in range(18,98,2):
        yield k,lowrow(i,k,j)
    omega={'R':150,'X':240,'D':60,'Q':60}[i]
    assert (cut(i,98+omega)-cut(i,98))*len(T[i])%3==0
    assert (omega-cut(i,98+omega)+cut(i,98))%len(period[i])==0
    for k in range(98,98+omega,2):
        rows=[lowrow(i,k+l*omega,j) for l in range(j+1)]
        for u in zip(*(differences(list(x)) for x in zip(*rows))):
            yield k,u
def low():
    tables=defaultdict(dict)
    n=0
    for i in T:
        for j in range(1,5):
            for k,w in rays(i,j):
                H,E,P=signs(i,k)
                g=len(w)-4
                code=tuple(x+((E[h]<<g) if h<24 else 0) for h,x in enumerate(H))+tuple(P)
                assert min(w)>=0 and sum(w[:-1])>0
                e=gcd(*w)
                v=tuple(x//e for x in w[:g][::-1]+w[g:])
                tables[1<<j,len(w)-1,code][v]=None
                n+=1
    # Growing budget families (Theorem 16). Scale the simplex by 10^5.
    H,E,P=signs('X',28)
    code=tuple(x+((E[h]<<3) if h<24 else 0) for h,x in enumerate(H))+tuple(P)
    for j in range(1,5):
        alpha=F(14,25)**j
        for beta in [(34,33,33),(36,36,28)]:
            center=[(1-alpha)*x/100 for x in reversed(beta)]+[alpha/3]*3
            v=[int(x*100000)-10 for x in center]
            for h in range(6):
                ray=v.copy()
                ray[h]+=100000-sum(v)
                tables[1<<j,6,code][tuple(ray)+(100 if j==4 else 0,)]=None
    for (t,g,code),L in tables.items():
        yield (t,g,len(L),*code)
        for v in L:yield v
def small():
    n=0
    for i in T:
        for k in range(18,98,2):
            y=F(0)
            b=F(pressure(i,k),32)
            for j in range(5,k//2+1):
                w=weights(i,k,j)
                assert not memberships(i,k,j,w),(i,k,j,w)
                W=sum(w)
                c=donor(i,k)
                d=locked(i,k,j)
                assert d<=w[c]
                if j==5:
                    if i!='R' or k>=28:
                        assert (7*d<=2*w[c] if c==1 else 100*d<=9*W)
                    assert 100*b<=27*W
                else:
                    assert 5*d<=w[c]
                    if 5*y>W or 4*(y+b)>W:
                        assert (i,k,j) in [('R',18,9),('X',18,9),('D',18,9),('D',20,10)]
                        assert 25*(y+b)<=8*W
                y+=F(d*W,w[c])
                n+=1
    return n
def edge5():
    count=0
    for i in T:
        for k,v in rays(i,5):
            if k<98:continue
            w=v[:-2];d,B=v[-2:];U=sum(w)
            assert min(v)>=0 and U>0 and not memberships(i,k,5,w)
            c=donor(i,k)
            assert 100*B<=27*32*U and 12*w[c]>=U and d<=w[c]
            assert (7*d<=2*w[c] if c==1 else 100*d<=9*U)
            count+=1
    return count

L=28
theta=F(57,100)
@cache
def data(i,r):
    assert len(prefix(i,98))<=L and 98-cut(i,98)>=L
    p=len(period[i])
    c=donor(i,98)
    def coeff(l,v):
        return sum(r[ord(x)-65]-v for x in label(i,98,l) if x!='-')
    A=[coeff(l,r[-1]) for l in range(L+p)]
    mu=F(sum(A[L:]),p)
    lo=min([0]+list(accumulate(x-mu for x in A[L:])))
    Z=[coeff(l,r[c]) for l in range(L,L+p)]
    a=max(F(0),F(sum(Z),p))
    b=max([F(0)]+[x-(j+1)*a for t in range(p)
           for j,x in enumerate(accumulate(Z[t:]+Z[:t]))])
    return A[:L],mu,lo,a,b
def floor_form(i,r,k,j):
    A,mu,lo,a,b=data(i,r)
    bound=sum(v*comb(k-1-l,j-1) for l,v in enumerate(A))
    return (bound+mu*comb(k-L,j)+lo*comb(k-L-1,j-1)
            - a*theta**j*comb(k,j)-b*theta**(j-1)*comb(k-1,j-1))
def diagonal(i,r,d,loan):
    k=2*d
    A,mu,lo,a,b=data(i,r)
    raw=floor_form(i,r,k,d)/comb(k,d)
    raw-=a*(theta**49-theta**d)+b*(theta**48-theta**(d-1))/2
    if loan: raw-=F(1,1000)
    return raw*prod(range(k-L,k+1))
@cache
def G(k,j,s):
    return s*theta**j*comb(k,j)+sum(theta**l*comb(k,l)for l in range(j))
def load(i,k,j):
    return total(i,k,j)-60*sum(G(k,l,len(T[i]))for l in range(j))
def interior():
    count=0
    # Prove the diagonal scalar estimates, decreasing from d=49.
    assert 5*99*(4+1)*((1+theta)/2)**98<F(1,1000)
    assert 60*99*(4+49)*((1+theta)/2)**98<F(1,5)
    assert F(101,99)*F(54,53)*((1+theta)/2)**2<1
    for i in T:
        c=donor(i,98)
        base=tuple(int(s==c) for s in range(len(anchors[i])))+(0,)
        for r in ineq(i,6)+(base,):
            loan=r==base
            def test(k,j):
                return floor_form(i,r,k,j)-(5*G(k,j,len(T[i])) if loan else 0)
            assert min(test(98,j) for j in range(6,50))>=0
            assert min(differences([test(k,6) for k in range(98,105)]))>=0
            assert min(differences([diagonal(i,r,d,loan) for d in range(49,49+L+2)]))>=0
            count+=1
        assert min(load(i,98,j) for j in range(6,50))>=0
        assert min(differences([load(i,k,6) for k in range(98,105)]))>=0
    return count
def balance():
    for i in T:
        for k in (18,20,28):
            H,E,P=signs(i,k)
            for A,g,S in [(H,len(anchors[i]),(2,4,8,16,24,32)),
                          (E,3,(2,4,8,16,24)),(P,len(anchors[i]),(32,))]:
                assert all(0<=x<2**g for x in A)
                for t in S:
                    assert all(2*sum((x>>j)&1 for x in A[:t])==t for j in range(g))
            assert P==P[::-1]
if __name__=='__main__':
    assert __debug__
    balance()
    print("small high ranks",small(),"rank 5 rays",edge5(),"Pascal bounds",interior())
