"""Independent internal CHAT checks from the frozen transformed inputs.

Run with the chapter root as the argument. No chapter code imports. All eligibility
and sign decisions use integers or Fractions through the final comparison.
"""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import product
import argparse
import csv
import hashlib
import math
from pathlib import Path
from statistics import median

TESTS=(Q(1,4),Q(1,2),Q(1),Q(2))
OLD=('tractor','line','power')
UNITS=('pc',)+OLD
ALL=UNITS+('net',)
NUMBERS=('population','employment','gdp')


def read(file):
    with file.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def dump(file,header,rows):
    with file.open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            assert len(row)==len(header.split())
            writer.writerow(row)


def load(root):
    for line in (root/'INPUTS.sha256').read_text().splitlines():
        digest,name=line.split('  ',1)
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,name
    d=root/'data'
    world={r['code']:r for r in read(d/'frame.csv')}
    labels=read(d/'countries.csv')
    cases={r['code'] for r in labels if r['method']!='out'}
    assert cases < set(world) and len(cases)==sum(r['method']!='out' for r in labels)
    series={v:{c:{} for c in cases} for v in ALL}
    scale={}
    for v in ALL:
        for r in read(d/(v+'.csv')):
            c,y=r['code'],int(r['year'])
            assert y not in series[v][c] and 1750<=y<=2008
            a,p=Q(r['activity_index']),Q(r['people_index'])
            assert p>0 and a>=0 and abs(a/p-Q(r['intensity']))<=Q(1,10**12)
            series[v][c][y]=a/p
            scale[v,c,y]=p
    for r in read(d/'coverage.csv'):
        y=series[r['measure']][r['code']]
        assert len(y)==int(r['paired'])
        assert sum(int(r[k]) for k in ('paired','neither','only_series','only_people'))==259
        assert (not y) or (min(y),max(y))==(int(r['start']),int(r['end']))
    return world,series,scale


def calendar(observed,persist):
    """Exact support via three groups of states, summarised by event dates or lags.
    The first group has yet to cross, the second has crossed only the lower mark,
    and the third already knows its duration. A recorded fall after confirmation
    cannot undo an earlier first passage.
    """
    assert observed and observed[min(observed)]==0 and 2 in observed.values()
    low=min(y for y,m in observed.items() if m>=1)
    high=min(y for y,m in observed.items() if m==2)
    never=True
    underway=set()
    complete=set()
    for y in range(min(observed),high+1):
        options={observed[y]} if y in observed else {0,1,2}
        if 2 in options:
            complete.update(y-t for t in underway)
            if never: complete.add(0)
        elif persist:
            complete.clear()
        if not ((1 in options) or (0 in options and (not persist or y>low))):
            underway.clear()
        if never and 1 in options:
            underway.add(y)
        never=never and 0 in options
    assert complete and (high-low) in complete
    return complete


def enumerate_small():
    checks=0
    for n in range(2,9):
        for middle in product([-1,0,1],repeat=n-2):
            seq=[0,*middle,2]
            recorded={i:m for i,m in enumerate(seq) if m!=-1}
            lobs=next(i for i,m in enumerate(seq) if m>0)
            hobs=n-1
            any_gap=set()
            prop=set()
            for assignment in product([0,1,2],repeat=seq.count(-1)):
                fill=iter(assignment)
                full=[v if v!=-1 else next(fill) for v in seq]
                low=next(i for i,x in enumerate(full) if x>0)
                high=full.index(2)
                any_gap.add(high-low)
                if min(full[low:lobs+1])>=1 and min(full[high:hobs+1])==2:
                    prop.add(high-low)
            assert calendar(recorded,False)==any_gap
            assert calendar(recorded,True)==prop
            checks+=2
    return checks


def event(x,limit):
    if not x: return ('absent',None,None,None,None,None,None,None,None,None)
    m={y:int(v>=limit)+int(v>=4*limit) for y,v in x.items()}
    f=min(m)
    lo=min((y for y,v in m.items() if v>0),default=None)
    hi=min((y for y,v in m.items() if v==2),default=None)
    left=m[f]>0
    desc='left_and_right' if left and hi is None else 'left' if left else 'right' if hi is None else 'eligible'
    back1=None if lo is None else int(any(y>lo and v==0 for y,v in m.items()))
    back2=None if hi is None else int(any(y>hi and v<2 for y,v in m.items()))
    if desc!='eligible': return desc,lo,hi,None,None,None,None,None,back1,back2
    unrestricted=calendar(m,False)
    local=calendar(m,True)
    assert local<=unrestricted
    return desc,lo,hi,hi-lo,min(unrestricted),max(unrestricted),min(local),max(local),back1,back2


def difference(previous,pc):
    a,b=previous,pc
    if a[0]!='eligible' or b[0]!='eligible': return None
    return (a[3]-b[3],a[4]-b[5],a[5]-b[4],a[6]-b[7],a[7]-b[6])


def central(x,step=1):
    return sorted((y,x[y+5]/v,v/step,all(y+t in x for t in range(6)))
                  for y,v in x.items() if y+5 in x and step<=v<step*4 and x[y+5]>0)


def spans(x):
    return {y:x[y+5]/v for y,v in x.items() if v>0 and x.get(y+5,0)>0}


def middle_sign(ratios):
    seq=sorted(ratios)
    n=len(seq)
    return (seq[(n-1)//2]*seq[n//2])>1


def five_year(series,c,measure):
    a=series['pc'][c]
    b=series[measure][c]
    scale=100 if measure=='power' else 1
    first=central(a)
    second=central(b,scale)
    if first and second:
        y,r,ai,af=first[0]
        t,s,bi,bf=second[0]
        matched=max(ai,bi)<=min(ai,bi)*Q(5,4)
        for name,keep in [('band',True),('near',matched),('band_full',af and bf)]:
            if keep: yield name,y,t,r,s,r>s,r>=4,s>=4,math.log(float(r/s))
    ap,bp=spans(a),spans(b)
    both=sorted(ap.keys()&bp.keys())
    if not both: return
    inband=[y for y in both if 1<=a[y]<4 and scale<=b[y]<4*scale]
    full=[y for y in both if all(y+t in a and y+t in b for t in range(6))]
    for name,windows in [('first',both),('last',both[-1:]),('shared_band',inband),('shared_full',full)]:
        if not windows: continue
        y=windows[0]
        r,s=ap[y],bp[y]
        yield name,y,y,r,s,r>s,r>=4,s>=4,math.log(float(r/s))
    ratios=[ap[y]/bp[y] for y in both]
    yield 'median',None,None,None,None,middle_sign(ratios),None,None,median(math.log(float(v)) for v in ratios)


def counts(keys,frame,pairs):
    groups=Counter(frame[c]['region'] for c in keys)
    assert '' not in groups
    for name in ('country','region',*NUMBERS):
        weight={}
        for c in keys:
            if name=='country':
                weight[c]=Q(1)
            elif name=='region':
                weight[c]=Q(1,groups[frame[c]['region']])
            elif frame[c][name]:
                weight[c]=Q(frame[c][name])
        if not weight: continue
        top=max(weight.values())
        total=sum(weight.values())
        reach=total/Q(frame['WLD'][name]) if name in NUMBERS else None
        for threshold in (1,5):
            values=[sum(w for c,w in weight.items() if pairs[c][j]>=threshold)/total for j in range(5)]
            yield (name,threshold,len(weight),len({frame[c]['region'] for c in weight}),
                   ','.join(sorted(c for c,w in weight.items() if w==top)),
                   None if reach is None else round(float(reach),9),*(round(float(y),9) for y in values))


def analyse(root,out):
    out.mkdir(parents=True,exist_ok=True)
    frame,data,scale=load(root)
    cells=sorted(data['pc'])
    print('source label matches',len(cells),'short-calendar checks',enumerate_small())
    assert all(y<=2003 for field in data.values() for v in field.values() for y in v)
    prepared={}
    paired={}
    event_rows=[]
    contrasts=[]
    weights=[]
    fixed=[]
    for t,v,c in product(TESTS,UNITS,cells):
        step=t*(100 if v=='power' else 1)
        x=data[v][c]
        e=event(x,step)
        prepared[v,t,c]=e
        event_rows.append((v,t,c,*e))
        if e[0]=='eligible':
            other={y:x[y]*scale[v,c,y]/scale[v,c,e[1]] for y in x}
            fixed.append((v,t,c,*event(other,step)))
    for t,v in product(TESTS,OLD):
        b,e=data[v],data['pc']
        active={}
        for c in cells:
            y=difference(prepared[v,t,c],prepared['pc',t,c])
            if y is not None:
                active[c]=y
                contrasts.append((v,t,c,*y))
        paired[v,t]=active
        for row in counts(active,frame,active): weights.append((v,t,'full',*row))
        if t==1:
            print(v,len(active),'regional n',len({frame[c]['region'] for c in active}))
            for cv in (1,5): print('minimum years',cv,'counts marked, unrestricted lo hi, local lo hi',
                                   [sum(int(y[j]>=cv) for y in active.values()) for j in range(5)])
            if v=='tractor': print('centre complete members',' '.join(active))
    all3=set.intersection(*(set(paired[v,Q(1)]) for v in OLD))
    for v in OLD:
        all4=set.intersection(*(set(paired[v,t]) for t in TESTS))
        for t in TESTS:
            active=paired[v,t]
            for label,subset in [('all4',all4),('drop_us_cn',set(active)-{'USA','CHN'}),
                                 ('drop_de_ru',set(active)-{'DEU','RUS'}),
                                 ('all3',all3 if t==1 else set())]:
                for row in counts(subset,frame,active): weights.append((v,t,label,*row))
            for field in NUMBERS:
                valid={c for c in active if frame[c][field]}
                if valid:
                    largest=max(valid,key=lambda c:(Q(frame[c][field]),c))
                    for row in counts(valid-{largest},frame,active):
                        if row[0]==field: weights.append((v,t,'drop_top',*row))
    header='measure threshold code state first_lo first_hi marked gap_lo gap_hi local_lo local_hi back_lo back_hi'
    dump(out/'events.csv',header,event_rows)
    dump(out/'fixed.csv',header,fixed)
    dump(out/'pairs.csv','measure threshold code mark gap_min gap_max persistent_min persistent_max',contrasts)
    dump(out/'shares.csv','measure threshold subset weight at_least n regions max_weight reach mark gap_min gap_max persistent_min persistent_max',weights)
    web=[]
    for v,target in [('line',70),('net',10)]:
        x=data[v]['USA']
        f=min(x)
        a=min(y for y in x if x[y]>=10)
        b=min(y for y in x if x[y]>=500)
        website=(v,f,float(x[f]),a,b,b-a,abs(b-a-target)<=2,int(f==a))
        print('US website',website)
        web.append(website)
    dump(out/'web.csv','measure first_year first_value mark10 mark500 elapsed within_tolerance left_censored',web)
    windows=[]
    for v,c in product(OLD,cells):
        for kind,y,t,r,s,fast,da,db,gap in five_year(data,c,v):
            windows.append((v,kind,c,y,t,r,s,int(fast),None if da is None else int(da),
                            None if db is None else int(db),format(gap,'.14g')))
    dump(out/'growth.csv','measure sample code pc_start other_start pc_factor other_factor faster pc_ge4 other_ge4 ln_gap',windows)
    for v in OLD:
        for k in ('band','near','band_full','first','last','median','shared_band','shared_full'):
            w=[r for r in windows if r[0]==v and r[1]==k]
            if not w:
                print(v,k,'empty')
            else:
                print(v,k,len(w),sum(z[7] for z in w),round(median(float(z[-1]) for z in w),6))
    phase=[]
    phase_ok=defaultdict(set)
    base=paired['tractor',Q(1)]
    for p,c in product(range(5),cells):
        def trimmed(v): return {y:x for y,x in data[v][c].items() if y%5==p}
        trimmed_pair=difference(event(trimmed('tractor'),1),event(trimmed('pc'),1))
        if trimmed_pair:
            phase_ok[p].add(c)
            phase.append((p,c,base.get(c,(None,))[0],trimmed_pair[0],int(c in base)))
    dump(out/'phase.csv','phase code base_mark thinned_mark both_eligible',phase)
    print('thinning, phase support',[(p,len(phase_ok[p]),len(phase_ok[p]&base.keys())) for p in range(5)])
    print('all phase intersection',sorted(set.intersection(set(base),*(phase_ok[p] for p in range(5)))))
    return windows


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('root',type=Path)
    args.add_argument('--out',type=Path,default=Path('first'))
    opts=args.parse_args()
    analyse(opts.root,opts.out)
