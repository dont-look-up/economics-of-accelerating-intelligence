"""Generate WP03-C exhibits only from saved study outputs and official targets.

Run with -B and no flags to compare. Pass --write to refresh after a checked change.
Plots use CSV column names and numeric axes. TeX rows omit headings.
"""
from pathlib import Path
from itertools import groupby
from math import fsum
from io import StringIO
import csv
import sys

D = Path(__file__).resolve().parent
OUT = D/'exhibits'
FILES = {}


def read(name):
    with (D/(name+'.csv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def table(name, rows):
    FILES[name+'.tex'] = ''.join(' & '.join(map(str,r))+r' \\'+'\n' for r in rows)


def plot(name, headers, rows):
    buf = StringIO()
    w = csv.writer(buf, lineterminator='\n')
    w.writerow(headers.split())
    w.writerows(rows)
    FILES[name+'.csv'] = buf.getvalue()


def fmt(x, n=3, scale=1):
    f = float(x)*scale
    return format(0 if abs(f)<0.5*10**(-n) else f, '.'+str(n)+'f')


def find(rows, **keys):
    r, = [r for r in rows if all(r[k]==str(v) for k,v in keys.items())]
    return r


def hull(pairs):
    """Monotone chain in E and U coordinates. N is residual."""
    def half(points):
        a=[]
        for x,y in points:
            while len(a)>1:
                u,v = a[-2]
                w,z = a[-1]
                if (w-u)*(y-v)>(z-v)*(x-u):
                    break
                a.pop()
            a.append((x,y))
        return a
    pts = sorted(set(pairs))
    return half(pts)[:-1]+half(reversed(pts))


def results():
    p=read('results/primary')
    assert len(p)==251
    curve=read('attribution/curve')
    assert len(curve)==310
    date={r['birth']:i for i,r in enumerate(curve)}
    for i,r in enumerate(p):
        assert date[r['start']]==i
        assert abs(sum(float(v['wait']) for v in curve[i:i+60])/60-float(r['slow_wait']))<1e-9
    plot('effects','i gap peak common interim',(
        (i,fmt(r['gap_wait'],7),fmt(r['gap_peak'],6,100),fmt(r['gap_at60'],6,100),
         fmt(r['gap_through60'],7)) for i,r in enumerate(p)))
    starts=['2004-10','2006-12']
    paths=read('results/paths')
    peakdates=[]
    for lab,start in zip(('early','late'),starts):
        sub=[r for r in paths if r['start']==start]
        assert len(sub)==119
        r=find(p,start=start)
        peaks=[max(sub,key=lambda z:float(z[k])) for k in ('slow','fast')]
        for k,z in zip(('slow','fast'),peaks):
            assert abs(float(z[k])-float(r[k+'_peak']))<1e-9
            assert abs(fsum(float(t[k]) for t in sub)-float(r[k+'_wait']))<2e-8
        peakdates.append([start]+[e for k,z in zip(('slow','fast'),peaks)
                                 for e in [z['month'],fmt(z[k],2,100)]]+
                         [fmt(r['slow_wait']),fmt(r['fast_wait'])])
        plot(lab,'i slow fast',((v['index'],fmt(v['slow'],6,100),fmt(v['fast'],6,100)) for v in sub))
    table('peaks',peakdates)
    y=[date[z] for z in starts]
    plot('cohorts','i early late',((i+1,)+tuple(fmt(curve[t+i]['wait'],7) for t in y) for i in range(60)))
    stats=read('results/summary')
    def cell(metric='wait',h=60,f=12,align='midpoint',mode='calendar'):
        return find(stats,metric=metric,age=h,duration=f,alignment=align,mode=mode)
    labels={'wait':'First wait','unemployed':'In U','inactive':'In N','net':'Excess out of work',
            'last':'Last age (pp)','peak':'Peak (pp)','at60':'At date 60 (pp)','through60':'Through date 60'}
    def statsline(r,s=1):
        return [fmt(r[k],3,s) for k in ('minimum','median','mean','maximum')]+[r['negative'],r['positive']]
    table('main',([v]+statsline(cell(k),100 if '(pp)' in v else 1) for k,v in labels.items()))
    table('clock',([h,f,a]+statsline(cell(h=h,f=f,align=a))+
                   [fmt(cell('peak',h,f,a)['minimum'],2,100)]
                   for h,f in [(6,12),(12,12),(24,12),(60,6),(60,12),(60,24)]
                   for a in (('midpoint',) if h<60 else ('start','midpoint','end'))))
    comparisons=[]
    for k,l in [('calendar','Observed'),('constant','Pooled'),('half','Half'),('one_half','One and a half'),
                ('exit_as_job','Leaving U'),('net','Excess')]:
        c=cell(k) if k=='net' else cell(mode=k)
        field={'calendar':'gap_wait','net':'gap_net'}.get(k,k+'_gap')
        opp=sum(float(r[field])*float(r['gap_wait'])<0 and abs(float(r[field]))>1e-10 for r in p)
        comparisons.append([l]+statsline(c)+[opp])
    table('rules',comparisons)
    ch=read('attribution/channels')
    gs=read('attribution/review/first/groups')
    rows=[]
    components=('U_to_E','N_to_E','U_split','N_split')
    for start in ['1999-03']+starts:
        r=find(ch,baseline='full',start=start)
        g=find(gs,reference='full',factorisation='first_E',start=start)
        assert abs(float(g['group_U'])+float(g['group_N'])-float(r['actual']))<1e-9
        rows.append([start]+[fmt(r[k]) for k in components]+[fmt(g['group_U']),fmt(g['group_N']),fmt(r['actual'])])
    table('contributions',rows)
    sums=read('attribution/summary')
    table('channels',([label,fmt(r['mean_abs']),r['largest'],r['agree'],r['order_both_signs'],
                       a['largest'],a['agree']]
                      for c,label in zip(components,('$p_U$','$p_N$','$s_U$','$s_N$'))
                      for r,a in [(find(sums,baseline='full',sample='all',channel=c),
                                   find(sums,baseline='full',sample='material',channel=c))]))
    plot('blocks','i u n',((i,fmt(r['group_U'],7),fmt(r['group_N'],7)) for i,r in enumerate(
        t for t in gs if t['reference']=='full' and t['factorisation']=='first_E')))
    table('radii',([fmt(r['radius'],1,100),r['negative'],r['includes_zero'],r['positive'],fmt(r['median_width'])]
                  for r in read('results/radii')))
    losses=read('results/loss')
    table('loss',([label]+[fmt(find(losses,method=m,period=v)['ue_mae']) for v in ('pre','shock','later')]+
                  [fmt(r[k]) for k in ('ue_mae','ue_rmse','two_rows_mae')]
                  for m,label in [('train','Training'),('lag_1','Previous'),('lag_3','Last three'),('lag_12','Last twelve')]
                  for r in [find(losses,method=m,period='test')]))


def surveys():
    points=[r for r in read('validation/points') if r['lag']=='0']
    for s in ['U','EU']:
        z=[(float(r['E'])*100,float(r['U'])*100) for r in points if r['initial'] in s]
        assert len(z)==len(s)*36
        plot('boundary'+s,'e u',((fmt(x,7),fmt(y,7)) for x,y in hull(z)))
        plot('points'+s,'e u',((fmt(x,7),fmt(y,7)) for x,y in z))
    targets=read('validation/targets')
    v=read('validation/results')
    plot('targets','e u',[(r['E_pct'],r['U_pct']) for r in targets if r['age']!='20to24'])
    rows=[]
    for r in targets:
        a=r['age']
        if a=='20to24':
            continue
        b=find(v,initial='U',lag=0,age=a)
        rows.append([a.replace('to','--').replace('plus','+'),r['persons_thousands']]+[r[k+'_pct'] for k in 'EUN']+
                    [fmt(b[k],2) for k in ('min_tv_pp','contamination_pct')]+
                    [fmt(find(v,initial=i,lag=j,age=a)['min_tv_pp'],2) for i,j in [('EU',0),('EUN',0),('U',1)]])
    table('targetfit',rows)
    waves=read('historical/results')
    t=read('historical/targets')
    def row(r,subset,field,age):
        return [r['survey'],r[age],r['E_pct'],r['U_pct'],r['N_pct']]+[
            fmt(find(subset,initial=i,lag=j)[field],2) for i,j in [('U',0),('EU',0),('U',1),('EU',1)]]
    tab=[row(r,[x for x in waves if x['wave']==r['wave']],'tv_pp','total_thousands') for r in t]
    tab.append(row(dict(targets[0],survey='2024-01'),[x for x in v if x['age']=='20plus'],'min_tv_pp','persons_thousands'))
    table('waves',tab)
    c=read('interruption/concentration')
    table('concentration',([i,lab]+[fmt(find(c,lag=i,target=t,objective=z)['bound_pct'],3)
                                    for z in ('min_dec','max_dec','min_peak')]
                          for i in (0,1) for t,lab in [('point','Scaled'),('round','Rounding set')]))
    q=read('persistence/reversals')
    g=read('persistence/grid')
    table('reversals',([fmt(r['theta'],2),fmt(s['med_slow'],3),fmt(s['med_fast'],3),s['zero'],
                        r['reversed'],r['new_opposite_over_tenth'],r['absolute_change_at_least_tenth'],
                        fmt(k['min_gap'],2,100)] for r in q for s,k in
                       [tuple(find(g,reference='linked',entry='arrival',age='60',theta=r['theta'],outcome=z)
                              for z in ('wait','peak'))]))
    a=read('adverse/threshold')
    table('limits',([r['family'],r['margin_pp'],
                     f"{(int(r['lower_k'])*10**7//int(r['denominator']))/10**7:.7f}",
                     f"{(-(-int(r['upper_k'])*10**7//int(r['denominator'])))/10**7:.7f}",r['witness_start']]
                    for r in a))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions')
    results()
    surveys()
    if sys.argv[1:]==['--write']:
        OUT.mkdir(exist_ok=True)
        for name,s in FILES.items():
            (OUT/name).write_bytes(s.encode())
    elif sys.argv[1:]:
        raise SystemExit('Use --write to renew exhibits or no flags to check')
    assert set(FILES)=={f.name for f in OUT.iterdir() if f.is_file() and not f.name.startswith('.')}
    for name,s in FILES.items():
        assert s.encode()==(OUT/name).read_bytes(),name
    print('WP03-C tables and chart data verified',len(FILES))
