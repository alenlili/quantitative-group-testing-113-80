"""Unnormalised exact rational majorants for free-column charges."""
from fractions import Fraction as Q
from math import comb
import json

def table(last):
    prev=[0]*4
    for d in range(4,last+1):
        n=2*d
        cur=[0]
        for j in range(1,d+1):
            y=prev[j-1]
            cur.append(max(Q(comb(n-1,j)+4*y,3),
                           Q(comb(n-2,j)+8*y,3),
                           comb(n-2,j-1),2*y,comb(n-3,j-1)+2*y))
        yield d,cur
        prev=cur

def verify():
    rho=Q(31,80)
    peak=(Q(0),0,0)
    count=0
    for d,row in table(15):
        for j,c in enumerate(row):
            F=comb(2*d,j)
            if c>rho*F:
                raise ArithmeticError((d,j))
            peak=max(peak,(Q(c,F),d,j))
            count+=1
    print(json.dumps({"cases":count,"largest":[str(peak[0]),*peak[1:]]},
                       sort_keys=True))

if __name__=="__main__":
    verify()
