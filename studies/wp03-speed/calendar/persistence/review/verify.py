"""Offline comparison against the main C4 and C3 tables. No files written."""
from contextlib import redirect_stdout
from decimal import Decimal as D
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from statistics import median
import sys

import certificate
import history as h
import missing
import sweep as s


def confirm(manifest):
    for row in (h.HERE/manifest).read_text(encoding='utf-8').splitlines():
        digest,name=row.split(maxsplit=1)
        assert sha256((h.HERE/name).read_bytes()).hexdigest()==digest,name


def replay(program,root,path):
    out=StringIO()
    with redirect_stdout(out):
        result=program(root)
    assert out.getvalue()==(h.HERE/path).read_text(encoding='utf-8'),path
    return result


def compare(root):
    confirm('FIRST.sha256')
    confirm('SHA256SUMS')
    h.check(root)
    origin,base,extremes=replay(h.summarize,root,'counts.txt')
    replay(missing.run,root,'missing.txt')
    print('Independent first pass for C4 and C3 reproduced exactly.')
    data,matrices=h.flows(root)
    starts=h.read(root,'persistence/starts.csv')
    grid=[r for r in h.read(root,'persistence/grid.csv') if
          (r['reference'],r['entry'],r['age'],r['outcome'])==('linked','arrival','60','wait')]
    observed={(D(r['theta']),r['start']):r for r in starts}
    assert len(starts)==len(observed)==len(base)*len(h.GRID) and len(grid)==len(h.GRID)
    discrepancy=[]
    for t in h.GRID:
        rows,_=h.history_rows(data,matrices,t)
        values=h.waits(rows,60)
        gaps=h.delta(values)
        for i,v in enumerate(gaps):
            old=observed[t,h.date_name(i)]
            slow=sum(values[i:i+60])/60
            fast=sum(values[i+24:i+36])/12
            for name,w in [('slow',slow),('fast',fast),('gap',v)]:
                discrepancy.append(abs(w-D(old[name])))
        r,=[g for g in grid if D(g['theta'])==t]
        for key,x in [('min_gap',min(gaps)),('med_gap',median(gaps)),('max_gap',max(gaps))]:
            discrepancy.append(abs(D(r[key])-x))
        for name,k in [('positive',1),('zero',0),('negative',-1)]:
            assert int(r[name])==sum(h.sign(x)==k for x in gaps)
        assert int(r['reverse'])==sum(h.sign(x)*h.sign(y)<0 for x,y in zip(base,gaps))
    assert max(discrepancy)<D('1e-10')
    print(f'{len(starts)} centered contrasts and levels, nine grid rows, peak discrepancy {max(discrepancy):.3E} months.')
    target=[r for r in h.read(root,'persistence/targets.csv') if r['reference']=='linked']
    checked={(D(r['theta']),r['survey'][:4]):D(r['tv_pp']) for r in target}
    observed={}
    for line in (h.HERE/'counts.txt').read_text(encoding='utf-8').splitlines():
        if line.startswith('DWS'):
            _,t,y,v=line.split(' | ')
            observed[D(t),y]=100*D(v)
    assert set(checked)==set(observed) and len(target)==len(observed)
    worst=max(abs(checked[key]-v) for key,v in observed.items())
    assert worst<D('1.1e-10')
    print(f'{len(observed)} survey distances, peak discrepancy {worst.normalize()} percentage points.')

    # Post-freeze checks include the target's 0.1-month outcome threshold.
    summary=json.loads((root/'persistence/continuous.json').read_text(encoding='utf-8'))
    original=h.read(root,'persistence/roots.csv')
    expected={(r['margin'],int(r['side']),r['start'],r['type'],
               int(r['left_abs']),int(r['right_abs']),int(r['denominator'])) for r in original}
    results=set()
    collected={key:set() for key in ('strict','tolerance','material')}
    margins={'strict':D(0),'tolerance':D('1e-9'),'material':D('.1')}
    denominator=2**35
    threshold=[]
    for side in (-1,1):
        edge,values,_=extremes[side]
        powers=s.polynomials(origin,edge,60)
        for t in (D(0),D('.25'),D('.5'),D('.75'),D(1)):
            rows,_=h.history_rows(data,matrices,side*t)
            direct=h.delta(h.waits(rows,60))
            assert max(abs(s.at(x,t)-v) for x,v in zip(powers,direct))<h.EPS
        for name,eps in margins.items():
            union,best,where,events,groups=s.sweep(powers,eps)
            collected[name]|=union
            target,=[r for r in summary[name]['sides'] if r['side']==side]
            assert (len(union),best,len(events),groups)==(target['ever'],target['simultaneous'],
                   target['interior_roots'],len(target['clusters']))
            if name=='strict':
                for i,v in enumerate(values):
                    if h.sign(v)==0:
                        assert all(edge[j][1][0]==1 for j in range(i,i+60))
                        results.add((name,side,h.date_name(i),'end',denominator,denominator,denominator))
            for a,b,i in events:
                results.add((name,side,h.date_name(i),'cross',int(a*denominator),int(b*denominator),denominator))
                if name=='tolerance':
                    threshold.append(f'threshold event | {side} | {h.date_name(i)} | {a:.12f} | {b:.12f}')
    assert len(original)==len(expected) and results==expected,sorted(results^expected)[:4]
    assert all(len(v)==summary[name]['union'] for name,v in collected.items())
    for path in ('sweep2.txt','continuous.txt'):
        rows=(h.HERE/path).read_text(encoding='utf-8').splitlines()
        assert threshold==[r for r in rows if r.startswith('threshold event')]
    print(f'{len(expected)} root and boundary records matched down to their exact dyadic brackets.')
    point,=[r for r in h.read(root,'interruption/results.csv') if
            (r['reference'],r['lag'],r['initial'],r['dates'],r['target'])==('pool','0','U','free','point')]
    first=(h.HERE/'missing.txt').read_text().splitlines()[0]
    lo,hi=map(D,first.split(' | ')[1:])
    assert D(point['lower_pp'])<=100*lo<100*hi<=D(point['upper_pp'])
    certificate.exact(root)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    compare(Path(sys.argv[1]) if len(sys.argv)>1 else h.HERE.parent)
