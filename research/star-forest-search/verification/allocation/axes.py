"""Two alternating directions and a free column. Total weight is scaled to 4."""
from itertools import product
from fractions import Fraction as F

def verify():
    n=0
    for a,b in [(0,0),(2,0),(0,2),(2,1),(1,2)]:
        for x,y,z in product(range(4),range(4),range(2)):
            p=[a*((x>>(i%2))&1)+b*((y>>((i+i//2)%2))&1)+(4-a-b)*z for i in range(4)]
            L=p[::-1]*4
            R=p*4
            assert max(F(sum(L[:r]),r) for r in range(5,9))<=min(
                F(sum(min(4,2*v) for v in R[:s]),s) for s in range(5,9))
            for r in range(1,5):
                assert r*sum(v>0 for v in p)>=sum(L[:r])
                for s in range(r,3*r+4):
                    assert sum(max(0,(r+s)*v-4*r) for v in L[:r])<=sum(
                        min(4*r,(r+s)*v) for v in R[:s])
                    n+=1
    return n
if __name__=='__main__':
    print(verify())
