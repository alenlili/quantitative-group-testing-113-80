"""C++ companion of block_flow with optional row windows. Single process."""
from collections import Counter
from pathlib import Path
import os, subprocess, sys
from bisect import bisect_right

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from block_flow import Chords as Reference

BINARY = HERE/('f5.exe' if os.name=='nt' else 'f5')


class Oracle:
    def __init__(self, binary=BINARY):
        self.p=subprocess.Popen([str(binary)],stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,text=True,
                                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    def close(self):
        if self.p.stdin and not self.p.stdin.closed:
            self.p.stdin.close()
        self.p.wait()
        self.p.stdout.close()
        if self.p.returncode:
            raise RuntimeError(f'Flow process exited {self.p.returncode}')
    def __enter__(self):
        return self
    def __exit__(self,*args):
        self.close()

    def verify(self,d,g,terms,runs,*,limit=1,only=None):
        """terms = (j, bit_index, weight, lower, upper) in full parent rows.
        Every pair contributes a row with given mask and its complementary row.
        Only a non-None 'only' restricts the active-rank range to one [i,j].
        """
        if not __debug__:raise RuntimeError('Enable assertions')
        assert 1<=d<=28 and 1<=g<=62 and 1<=limit<=10000
        n=2<<d
        win={0,n}
        records=[]
        mass=0
        for j,k,w,low,high in terms:
            assert all(type(t) is int for t in (j,k,w,low,high))
            assert 1<=j<=d and 0<=k<g and w>=0
            assert 0<=low<=(1<<j)<=high<=n and low%2==high%2==0
            if w:
                records.append((j,k,w,low,high))
                win.update((low,high))
                mass+=w
        assert mass<1<<62
        zones=sorted(win)
        points=sorted(win|{1<<j for j in range(1,d+1)})
        idx=0
        at=0
        batches=[]
        for pairs,word in runs:
            assert type(pairs) is int and pairs>0 and len(word)>0
            assert all(type(x) is int and 0<=x<1<<g for x in word)
            offset=0
            stop=at+2*pairs
            assert stop<=n
            while at<stop:
                end=min(stop,points[idx+1])
                cnt=(end-at)//2
                size=min(len(word),cnt)
                part=[word[(offset+i)%len(word)] for i in range(size)]
                zone=zones[bisect_right(zones,at)-1]
                band=max(0,at.bit_length()-1)
                batches.append((band,zone,cnt,size,*part))
                offset+=cnt
                at=end
                if at==points[idx+1]:idx+=1
        assert at==n and sum(b[3] for b in batches)<=2500
        if only is not None:assert 1<=only[0]<=only[1]<=d
        header=(d,g,limit,len(records),len(batches),*(only or (0,0)))
        payload=' '.join(str(v) for r in [header,*records,*batches] for v in r)
        print(payload,file=self.p.stdin,flush=True)
        data=self.p.stdout.readline()
        if not data:raise RuntimeError('Flow process stopped')
        it=iter(map(int,data.split()))
        self.stats={k:next(it) for k in ('covered','even','direct','mixed','split')}
        out=[]
        for _ in range(next(it)):
            a,b,mask,hi,lo,cnt=[next(it) for k in range(6)]
            gap=(hi<<64)+lo
            assert gap>0 and gap%2==0
            sel=tuple(sorted((next(it),next(it)) for i in range(cnt)))
            out.append((a,b,sel,gap//2,mask))
        assert next(it,None) is None
        if not out and not only:
            assert self.stats['covered']+self.stats['even']==(n*n-4)//3
        return out

    def paired(self,weights,runs,*,limit=1,only=None):
        d,g=len(weights),len(weights[0])
        assert all(len(w)==g for w in weights)
        terms=[(j,k,w,0,2<<d) for j,ws in enumerate(weights,1) for k,w in enumerate(ws)]
        result=self.verify(d,g,terms,runs,limit=limit,only=only)
        return [(a,b,tuple(u for _,u in z),gap,m) for a,b,z,gap,m in result]


class Chords:
    """Uses one helper while verify executes. Use Oracle for repeated search."""
    def __init__(self,weights,runs):
        self.ws=list(weights)
        self.runs=list(runs)
    def verify(self,*,limit=1,filters=None):
        if (filters is not None or len(self.ws)>28 or len(self.ws[0])>62
            or sum(map(sum,self.ws))>=1<<62 or not BINARY.is_file()
            or sum(len(w) for _,w in self.runs)>1600):
            ref=Reference(self.ws,self.runs)
            out=ref.verify(limit=limit,filters=filters)
            self.stats=ref.stats
            return out
        with Oracle() as oracle:
            out=oracle.paired(self.ws,self.runs,limit=limit)
            self.stats=oracle.stats
            return out
