"""Check archived endpoints and re-execute the complete integer audit."""
import csv
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import labels as a
from fractions import Fraction as F


def rows(key):
    with (a.HERE/'audit'/(key+'.csv')).open() as s:
        return list(csv.DictReader(s))


def witness(row,side):
    j,s = (int(row[x+'_'+side]) for x in ('junior','senior'))
    assert a.feasible(j,s)==4
    return j,s


def check():
    assert __debug__
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        _,pairs = a.run(d)
        tables = lambda folder:{x.name:x.read_bytes() for x in folder.glob('*.csv')}
        assert tables(d)==tables(a.HERE/'audit')
        assert len(pairs)==66405
        fits = [(j,s) for r in rows('diagonal') for j in [int(r['junior_correct'])]
                for s in range(int(r['min_senior_correct']),int(r['max_senior_correct'])+1)]
        assert fits==pairs
    for r in rows('log_effects'):
        assert round(-float(r['percent'])) in [14,15]
        assert abs((100+float(r['percent']))*(100+float(r['neutralizing_pct']))-10000)<1e-5
    for r in rows('transfer'):
        drift = F(r['allowance'])
        for k,sign in [('low',-1),('high',1)]:
            j,s = witness(r,k)
            p = F(r['p'])+sign*F(r['rounding'])
            z = a.interval(j,s,p,drift)[sign==1]
            assert abs(z-F(r[k]))<F(1,10**9)
            f,t = F(a.J-j,a.J),F(s,a.S)
            shift = p-((1-z)*f+z*t)
            assert abs(shift)<=drift and 0<=f+shift<t+shift<=1
    for r in rows('gaps'):
        p,q,e = [F(r[k]) for k in ('first','second','allowance')]
        for side in ('low','high'):
            j,s = witness(r,side)
            if r['laws']=='varying':
                xl,xh = a.interval(j,s,p,e)
                yl,yh = a.interval(j,s,q,e)
                value = yl-xh if side=='low' else yh-xl
            else:
                f,t = F(a.J-j,a.J),F(s,a.S)
                # Extremal vertices of the common-rate domain subject to fitting both shares.
                ratios = [(q-b)/(m-b)-(p-b)/(m-b) for b in [f-e,min(f+e,p)]
                          for m in [max(q,t-e),t+e]]
                value = min(ratios) if side=='low' else max(ratios)
            assert abs(value-F(r[side]))<F(1,10**9)
    # A synthetic example with known test reclassification.
    j,s = a.J-12345,a.S-12798
    z = F(2,5)
    p = (1-z)*F(a.J-j,a.J)+z*F(s,a.S)
    assert a.interval(j,s,p,0)==(z,z)
    assert a.compatible(735,1000,73) and a.compatible(735,1000,74)
    print('P6: five coefficient transforms, two integer counts and endpoint witnesses agree.')


if __name__=='__main__':
    check()
