"""Six small tight heads and an alternate integer/rational witness for F4."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from graph import literal,root
from math import comb,lcm
from functools import cache
from fractions import Fraction as F
from itertools import product

def small(k,n,sets):
    c=lcm(*range(1,n+1))
    def H(k,x):return sum(comb(k,j)*min(x,2**j) for j in range(k+1))
    cap=[H(k,i) for i in range(n+1)]
    L=[]
    for pos in sets:
        chosen=[i for i in range(n) if i+1 in pos]
        other=[i for i in range(n) if i+1 not in pos]
        assert len(chosen)==len(other)
        L.append([(sum(1<<t for t in chosen[:i]+other[:j]),H(k-1,i)+H(k-1,j)+H(k-1,i+j))
                  for i,j in product(range(len(chosen)+1),repeat=2)])
    @cache
    def envelope(m,b):
        # Pool adjacent violators on the indicator vector without computing hull vertices.
        pools=[]
        for i in range(b):
            w=(m>>i)&1;z=1
            while pools and pools[-1][0]*z<=pools[-1][1]*w:
                v,u=pools.pop();w+=v;z+=u
            pools.append((w,z))
        i=0;result=[]
        for w,z in pools:
            result.append((i,i+z,w*(c//z)));i+=z
        return result
    stack=[(n,0,cap[-1],L)]
    visits=0
    while stack:
        d,x,t,rows=stack.pop()
        assert d>0
        visits+=1
        bound=[min(cap[j],t-x*(d-j)) for j in range(d+1)]
        live=[]
        for gen in rows:
            left=[(m&((1<<d)-1),rhs) for m,rhs in gen if
                  sum((bound[b]-bound[a])*v for a,b,v in envelope(m&((1<<d)-1),d))//c>rhs]
            if not left:break
            live.append(left)
        else:
            for end in range(t//d,max(x,t-cap[d-1])-1,-1):
                stack.append((d-1,end,t-end,[[(m,b-end*((m>>(d-1))&1)) for m,b in r] for r in live]))
    print('heads',k,n,visits,flush=True)

def finite():
    # 2^-25 quantum vs 2^-30 of the original verifier. Verify actual post-round inequalities.
    S=1<<25
    alpha=[0,20,27,34,42,50,68,98]
    prev=[[0]*8 for _ in range(4)]
    bins=[[0]*301 for _ in range(601)]
    sums=[[0]*301 for _ in range(601)]
    for h in range(601):
        for j in range(min(h,300)+1):
            bins[h][j]=(bins[h-1][j]+bins[h-1][j-1]) if j else S
            sums[h][j]=bins[h][j]+(sums[h-4][j] if h>=4 else 0)
    tests=0
    for d in range(4,301):
        cur=[[0]*8 for _ in range(d+1)]
        for u in reversed(range(1,8)):
            k=2*d-u
            if k<=5:continue
            for j in range(1,min(d,k)+1):
                atom=bins[k][j]
                pay=[prev[j-1][min(7,u+i-1)] for i in range(4)]
                if u==7:
                    a,b=pay[:2];assert a>=b
                    z=max((atom+4*a+4*b+2)//3,bins[k-1][j-1]+2*a)
                    assert 4*(z-a-b)>=z+atom and z>=2*b
                else:
                    P,R,Q,T=[pay[i]+sums[k-1-i][j-1] for i in range(4)]
                    X=P+Q; Y=R+T; count=X+Y
                    assert count==sum(pay)+atom
                    if j<=4:
                        free=max(X-Y,Y-X,(count+2)//3)
                        assert 4*free>=count+free and 2*(free+min(X,Y))>=count+free
                    else:
                        free=max(Y-X,(X-2*Y+1)//2,2*max(P,R,Q,T)-count,
                                 (count-4*(min(P,Q)+min(R,T))+2)//3,
                                 (count*(j-1)+(1<<j)-j)//((1<<j)-j+1))
                        w=count+free
                        assert (1<<j)*free>=w*(j-1) and 2*(X+free)>=w and 3*(Y+free)>=w
                        assert 2*max(P,R,Q,T)<=w and 4*(free+min(P,Q)+min(R,T))>=w
                    z=max(cur[j][u+1],free+sum(pay))
                cur[j][u]=z
                if d>=27 and u<=4:assert z<=bins[k+1][j];tests+=1
                if d==300:
                    assert z*100<=max((alpha[v] if j>=5 else 100)*bins[2*d-v+1][j] for v in range(u,8))
        prev=cur
    print('F4 alternate finite witness (u=1..4, d>=27)',tests,flush=True)
def tail():
    alpha=[F(x,100) for x in (0,20,27,34,42,50,68,98)]
    M=2500
    # k>=595. Use 594 to avoid sharing the published grid.
    K=594
    total=0
    for n in range(1+int((F(1,2)+F(7,2*K))*M)):
        x=F(n,M);y=x+F(1,M);r=1-x;l=1-y
        H=1-x*F(K,K+1)
        bottom=[l*(l**i/sum(r**a for a in range(4))-F(1,K-1)) for i in range(4)]
        top=[H*(r**i/sum(l**a for a in range(4))+F(1,K-1)) for i in range(4)]
        for u in range(1,8):
            def cost(i):
                b=min(7,u+i-1)
                if b==0:return 0
                return max(alpha[v]*y*(r+F(1,K))**(v-u+1) for v in range(b,8))
            z=alpha[u]
            if u==7:
                assert 3*z>=H+4*(cost(0)+cost(1)) and z>=y*H+2*cost(0)
            else:
                pay=[cost(i) for i in range(4)]
                free=z-sum(pay)
                vals=[w+p for w,p in zip(bottom,pay)]
                X=vals[0]+vals[2];Y=vals[1]+vals[3]
                assert 2*(free+X)>=z+H and 3*(free+Y)>=z+H
                assert 4*(free+min(vals[::2])+min(vals[1::2]))>=z+H
                assert 2*max(v+p for v,p in zip(top,pay))<=z+l
                assert free>=(z+H)*(F(5,64) if x< F(20,K) else F(19,2**20))
            total+=1
    print('F4 rational tail cells including height classes',total)
if __name__=='__main__':
    for (k,n),sets in literal(root/'src/check_balanced.py','G').items():small(k,n,sets)
    finite();tail()
