"""Adversarial and exhaustive finite checks. Run via verify.py or as a script."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
from random import Random
from math import pi,atan
from collections import defaultdict
from geography import read
import durations
import bounds
import services
import arithmetic
import thresholds

def clocks():
    count=0
    paths=0
    for n in range(2,8):
        for prefix in product((0,1,2,None),repeat=n-2):
            values=(0,)+prefix+(2,)
            partial={t:v for t,v in enumerate(values) if v is not None}
            s=durations.clock(partial)
            L=s['L']; U=s['U']
            free=[]; local=[]
            for completion in product(range(3),repeat=values.count(None)):
                missing=iter(completion)
                z=[x if x is not None else next(missing) for x in values]
                t=next(i for i,x in enumerate(z) if x>=1)
                u=z.index(2)
                free.append(u-t)
                if min(z[t:L+1])>=1 and min(z[u:U+1])==2:
                    local.append(u-t)
                paths+=1
            for model,cases in [('free',free),('local',local)]:
                assert min(cases)==s[model+'_min'] and max(cases)==s[model+'_max'],(partial,model)
            count+=1
    for expected,z in [('absent',{}),('left',{0:1,2:2}),('both',{0:1}),('right',{0:0,3:1})]:
        assert durations.clock(z)['state']==expected
    assert durations.clock({0:0,1:2,2:0})['upper_dip']==1
    assert durations.clock({0:0,1:2})['free_max']==0
    assert durations.clock({0:0,2:0,3:1,8:2})['free_min']==0
    assert durations.clock({0:0,2:0,3:1,8:2})['local_min']==1
    return count,paths

def exact_segments(boxes):
    # Independent optimisation by enumerating all partitions and checking every ordered pair.
    # A run containing i before j is invalid if upper_i < lower_j.
    best=len(boxes)
    for cuts in product((0,1),repeat=len(boxes)-1):
        if sum(cuts)>=best: continue
        allowed=True
        for a in range(len(boxes)):
            for b in range(a+1,len(boxes)):
                if boxes[a][1]<boxes[b][0] and not any(cuts[a:b]):
                    allowed=False
                    break
            if not allowed: break
        if allowed: best=sum(cuts)
    return best

def segments():
    # Enumerate all values at integer endpoints. If a real witness exists the floor map
    # preserves bounds with integral endpoints and never adds an increase.
    pairs=[(x,y) for x in range(3) for y in range(x,3)]
    n=0
    for m in range(1,6):
        for boxes in product(pairs,repeat=m):
            _,cuts=bounds.solve(boxes)
            expected=min(sum(a<b for a,b in zip(path,path[1:])) for path in product(*(range(l,u+1) for l,u in boxes)))
            assert expected==len(cuts)
            n+=1
    gen=Random(19801991)
    for _ in range(400):
        m=gen.randrange(1,10)
        boxes=[sorted((Q(gen.randrange(100),gen.randrange(1,25)),Q(gen.randrange(100),gen.randrange(1,25)))) for _ in range(m)]
        assert len(bounds.solve(boxes)[1])==exact_segments(boxes)
    assert bounds.solve([])==([],[])
    assert bounds.solve([(1,2),(2,3)])[1]==[]
    assert len(bounds.solve([(1,2),(2,3),(3,4)])[1])==1
    assert list(bounds.chains({0,1,2,3,4,7,9},2))==[[0,2,4],[1,3],[7,9]]
    assert bounds.calculate({1:Q(1),2:Q(2),3:Q(3)},1,20)[3:]==(0,1)
    q={0:Q(1),1:Q(9,4),2:Q(81,16)}
    assert bounds.calculate(q,1,20)[3:]==(0,1)
    assert thresholds.drops(q,1)=={Q(1):2,Q(9,4):1,Q(81,16):0}
    return n

def publications(data):
    for t in (0,.1,1,2,100):
        assert abs(arithmetic.tail(t,1)-(1-2*atan(t)/pi))<1e-12
    assert abs(arithmetic.critical(93)-1.985801814)<1e-7
    for x in read(data/'employment_test.csv'):
        f=float(x['F'])
        assert arithmetic.tail((f+.005)**.5,93)<arithmetic.tail((f-.005)**.5,93)
    # Numerical grid check against interior and endpoint optimisers, including a zero US cell.
    raw={(r['category'],int(r['year'])):(int(r['persons']),int(r['usa_m'].replace('-','0')),int(r['revenue_m']))
         for r in read(data/'philippines.csv')}
    seen=0
    for c,y in raw:
        if y!=2012: continue
        a,b=raw[c,y],raw[c,y+1]
        for k in (1,1.25,2,4,16):
            (lo,u),(hi,v)=services.optimize(a,b,k)
            grid=[1/k+(k-1/k)*j/4000 for j in range(4001)]
            samples=[services.value(b,j)-services.value(a,j) for j in grid]
            assert lo-1e-6<=min(samples)<=lo+.5 and hi+1e-6>=max(samples)>=hi-.5
            assert abs(services.value(b,u)-services.value(a,u)-lo)<1e-6
            assert abs(services.value(b,v)-services.value(a,v)-hi)<1e-6
            seen+=1
    return seen

def primary(table):
    def load(name): return list(read(table/(name+'.csv')))
    cases=load('bsp_ledger')
    for obs in load('bsp_witness'):
        split=[]; overall=[]
        for t in ('2012','2013'):
            amounts=[]
            for row in cases:
                if row['r']!=obs['r'] or row['year']!=t: continue
                n,x,y,h,k=[Q(row[v]) for v in ('persons','usa_m','revenue_m','assigned_exact','r')]
                assert h*(y-x)*k==(n-h)*x
                if row['category']=='industry':
                    overall.append(h)
                else:
                    amounts.append(h)
            assert len(amounts)==5
            split.append(sum(amounts))
        assert abs(float(split[1]-split[0])-float(obs['category_change']))<1e-8
        assert abs(float(overall[1]-overall[0])-float(obs['national_change']))<1e-8
        if obs['r']=='2':
            assert round(split[1]-split[0])==-9383 and round(overall[1]-overall[0])==16504
    assert len(cases)==48
    for a in load('saturation'):
        if a['sample']=='both':
            assert a['feasible']=='0' and int(a['windows'])=={'worker':454,'resident':618}[a['unit']]
    three={x['measure']:int(x['complete']) for x in load('support') if x['start']=='1'}
    assert three=={'pc':17,'tractor':5,'line':47,'power':64}
    assert sum(int(x['n']) for x in load('states'))==154
    t=[x for x in load('states') if x['pc']==x['tractor']=='complete']
    assert len(t)==1 and t[0]['n']=='0'
    assert [x['recorded_min'] for x in load('website')]==['67','10']
    assert [x['certain'] for x in load('censored_counts') if x['at_least']=='5']==['0','0','0','0','0','1','14']
    w={x['sample']:x for x in load('window_stats') if x['older']=='tractor'}
    for mode,count in [('date',100),('band',21),('date_band',12)]:
        assert int(w[mode]['n'])==count==int(w[mode]['pc_ahead'])
    assert w['date_last']['pc_ahead']=='99'
    for x in load('joint'):
        assert int(x['separate'])<=int(x['joint'])<=int(x['observed'])<=int(x['edges'])
    s={(x['unit'],x['lag']):x for x in load('joint') if x['sample']=='balanced' and x['rate']=='20'}
    for x in load('thresholds'):
        if x['sample']=='all' and x['kind']=='equal':
            assert x['lower_at_20']==s[x['unit'],x['lag']]['joint_share']
    assert s['worker','5']['joint']=='139' and s['resident','5']['joint']=='193'
    assert [x['fits_rounding'] for x in load('implied')]==['0','1','1','1','1','1']
    assert all(int(x['error'])==0 for x in load('bsp_check') if x['field']=='persons')
    assert sum(int(x['resident_narrow']) for x in load('calendar_change'))==44
    assert sum(int(x['worker_narrow']) for x in load('calendar_change'))==42

def run(data,table):
    assert __debug__, 'use Python with assertions enabled'
    n,c=clocks()
    m=segments()
    g=publications(data)
    primary(table)
    print(f'{n} incomplete/complete calendars ({c} completions), {m} small interval systems, '
          f'400 seeded rational cases, {g} optimisation grids and numerical targets passed.')

if __name__=='__main__':
    root=Path(__file__).resolve().parent
    run(root/'data',root/'tables')
