"""Uniform root C floor, and separation of the low prefix from the seam."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import weights as w
from transition import State,STATES,TOOLS

def floor(x,y,vals,gap):
    if 1000*vals['R'][2][0]<135*w.S:return 'root C'

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    w.hypotheses=floor
    assert w.finite() and w.infinite()
    items=[json.loads(s) for s in (TOOLS/'data'/'low10.jsonl').read_text().splitlines()]
    for q in items:
        x=State(q['K'],q['state'],q['p'],q['cut'],q['d'])
        assert x.j0>=x.J+5
    for K in range(180,1024,2):
        assert K//4>=(K-1).bit_length()+8
    print("PASS separation")
