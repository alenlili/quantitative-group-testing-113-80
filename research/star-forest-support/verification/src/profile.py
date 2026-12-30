"""Integer and rational proof for the four-direction height profile F4.

Each entry bounds the whole family of heights at most 2d-u. No independent
per-rank choice of direction is allowed. Run with python -I -S -B.
"""
from math import comb
from fractions import Fraction as F

U = 7
LAST = 300
SCALE = 1 << 30
ALPHA = [F(a,100) for a in (0,20,27,34,42,50,68,98)]
START = [0,7,7,7,7,11,17,26]


def ceildiv(a,b):
    return -(-a//b)


def next_profile(d,prev,pascal):
    # pascal[h][i] = SCALE * binom(h,i); supplied by a short Pascal sweep
    rows = [[0]*(U+1) for _ in range(d+1)]
    for j in range(1,d+1):
        old = prev[j-1]
        new = rows[j]
        for u in range(U,0,-1):
            k = 2*d-u
            if k<j or k<=5:
                continue
            total = pascal[k][j]
            if u==U:
                a,b=old[u-1],old[u]
                assert a>=b
                new[u]=max(ceildiv(total+4*(a+b),3),
                           pascal[k-1][j-1]+2*a)
                continue
            ys = [old[min(u-1+i,U)] for i in range(4)]
            charge = sum(ys)
            w = [sum(pascal[h][j-1] for h in range(k-i-1,-1,-4))
                 for i in range(4)]
            assert sum(w)==total
            p,r,q,s = [a+b for a,b in zip(w,ys)]
            x,y = p+q,r+s
            if j<=4:
                z=max(ceildiv(total+4*charge,3),
                      2*(charge-x)+total,2*(charge-y)+total)
            else:
                z=max(2*(charge-x)+total,
                      ceildiv(3*(charge-y)+total,2),
                      2*(charge-2*y)+total,
                      2*max(p,r,q,s)-total,
                      ceildiv(4*(charge-min(p,q)-min(r,s))+total,3),
                      ceildiv((charge<<j)+total*(j-1),(1<<j)-j+1))
            assert z>=charge
            new[u]=max(z,new[u+1])
    return rows


def finite():
    v = [[0]*(U+1) for _ in range(4)]
    pascal=[]
    peaks=[(F(0),0,0) for _ in range(U+1)]
    checked=0
    for d in range(4,LAST+1):
        while len(pascal)<2*d+1:
            h=len(pascal)
            row=[SCALE]+[0]*LAST
            if h:
                for j in range(1,min(h,LAST)+1):
                    row[j]=pascal[h-1][j]+pascal[h-1][j-1]
            pascal.append(row)
        v=next_profile(d,v,pascal)
        for j in range(1,d+1):
            upper = 0
            for u in range(U,0,-1):
                k=2*d-u
                if d==LAST:
                    factor = ALPHA[u] if j>=5 else F(1)
                    upper=max(upper,factor*pascal[k+1][j])
                    assert v[j][u]<=upper,(d,j,u,v[j][u],upper)
                if d>=START[u]:
                    checked+=1
                    whole=pascal[k+1][j]
                    assert v[j][u]<=whole,(d,j,u)
                    a=peaks[u][0]
                    if v[j][u]*a.denominator>whole*a.numerator:
                        peaks[u]=(F(v[j][u],whole),d,j)
    print("finite",checked,"envelope base",LAST,flush=True)
    for u,(p,d,j) in enumerate(peaks[1:],1):
        print("u",u,"from",START[u],"peak",str(p),"at",d,j)


def tail():
    K=590
    M=2000
    err=F(1,K-1)
    maxima=[(F(-10),0,0) for _ in range(U+1)]
    tests=0
    for step in range(int(M*(F(1,2)+F(U,2*K)))+1):
        lo,hi=F(step,M),F(step+1,M)
        l,q=1-hi,1-lo
        H=1-lo*K/(K+1)
        top=[H*(q**i/(1+l+l*l+l**3)+err) for i in range(4)]
        bot=[l*(l**i/(1+q+q*q+q**3)-err) for i in range(4)]
        for u in range(1,U+1):
            def y(i):
                a=min(u+i-1,U)
                if a==0:
                    return 0
                return max(ALPHA[r]*hi*(q+F(1,K))**(r-u+1)
                           for r in range(a,U+1))
            ys=[y(i) for i in range(4)]
            if u==U:
                vals=[(H+4*(ys[0]+ys[1]))/3,hi*H+2*ys[0]]
            else:
                B=sum(ys)
                up=[a+b for a,b in zip(top,ys)]
                dn=[a+b for a,b in zip(bot,ys)]
                X,Y=dn[0]+dn[2],dn[1]+dn[3]
                s=F(5,64) if lo<F(20,K) else F(19,1<<20)
                # L+2Y : discard the two negative virtual contributions.
                vals=[2*(B-X)+H,(3*(B-Y)+H)/2,
                      2*(B-Y)+H-2*(bot[1]+bot[3]),
                      2*max(up)-l,
                      (4*(B-min(dn[0::2])-min(dn[1::2]))+H)/3,
                      (B+s*H)/(1-s)]
            tests+=len(vals)
            assert max(vals)<=ALPHA[u],(u,step,vals)
            maxima[u]=max(maxima[u],max((a-ALPHA[u],step,i)
                                        for i,a in enumerate(vals)))
    print("tail inequalities",tests)
    for u,(margin,step,i) in enumerate(maxima[1:],1):
        print("u",u,"minimum margin times 1000000 (floor)",
              (-margin*1000000)//1,"cell",step,"term",i+1)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    finite()
    tail()
