"""Additional tests for one- and two-cut intervals. Uses integer intervals."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import weights as w
from weights import S,ce,load,PREF
from math import comb

def bounds(x,y,vals,gap):
    # Invoked only for K>=128; the switch lies in .26.. .28.
    if 1000*y>=252*S and 1000*x<=296*S:
        (a,A),(b,B),(c,C),_=vals['R']
        if 1000*a<240*S or 1000*A>300*S or 4*b<S or 10*B>3*S:return 'root.corner'
        if 1000*(a+c)<480*S or 1000*(A+C)>540*S:return 'root.sum'
    if 1000*y>=242*S and 1000*x<=266*S:
        for s in 'XTDG':
            if 1000*vals[s][2][0]<255*S:return s+'.corner'
    return None

def direct():
    cnt=0
    for K in range(56,128,2):
        for s in PREF:
            j0=K//4+1
            if s=='R':
                while 2*sum(load(K,s,j0)[::2])<comb(K,j0):j0+=1
                assert 2*sum(load(K,s,j0-1)[::2])<comb(K,j0-1)
            for j in (j0-1,j0,j0+1):
                a,b,c,e=load(K,s,j);z=a+b+c+e
                if s=='R':
                    assert (240 if j<j0 else 260)*z<=1000*a<=300*z
                    assert 250*z<=1000*b<=300*z
                    assert 480*z<=1000*(a+c)<=540*z
                else:
                    assert 255*z<=1000*c
                cnt+=1
    print('switch rows',cnt)

if __name__=='__main__':
    if not __debug__:raise RuntimeError("Enable assertions")
    direct()
    w.hypotheses=bounds
    assert w.infinite()
