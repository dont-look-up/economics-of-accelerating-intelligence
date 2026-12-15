"""Derive the plotted and tabulated comparisons from the archived calculations."""
from fractions import Fraction as Q
from math import log,exp,prod
from pathlib import Path
import tempfile, unittest
from analyze import HERE, MONTHS, MARKETS, BASE, I, C, F, D, MEDIAN, ALL, records, output
from bridge import change

NAMES = {'pre':'2022 Q1 to Q3','main':'Quarter','half':'Six months','year':'One year',
         'two_years':'Two years','oct_year':'Year to October'}
LONG = {'AU':'Australia','CA':'Canada','DE':'Germany','FR':'France','GB':'United Kingdom','US':'United States'}


def num(x,n=2):
    return '$'+format(float(x),f'.{n}f')+'$'


def pick(rows,**keys):
    row, = (r for r in rows if all(r[k]==v for k,v in keys.items()))
    return row


def lines(dest,name,rows):
    (dest/(name+'.tex')).write_text(''.join(' & '.join(a)+r' \\'+'\n' for a in rows))


def bracket(r,hi='hi',lo='lo'):
    if not r[hi]:
        return 'none'
    if r.get('status')=='open':
        return '$0^{+}$'
    assert 0<=float(r[hi])-float(r[lo])<.00001
    return num(50*(float(r[lo])+float(r[hi])))


def generate(dest):
    dest.mkdir(parents=True,exist_ok=True)
    read = lambda p:list(records(HERE/(p+'.csv')))
    raw = read('results/paths')
    d = {(r['month'],r['market'],r['series']):r for r in raw}
    assert len(d)==82*6*2
    means = {}
    for t in ['new','total']:
        for k in ['software','installation','national','log_ratio']:
            values = [sum(log(float(d[m,r,t][k])) if k!='log_ratio' else float(d[m,r,t][k])
                          for r in MARKETS)/6 for m in MONTHS]
            center = sum(values[MONTHS.index(i)] for i in BASE)/3
            means[t,k] = [100*exp(x-center) for x in values]
    panel = []
    for j,m in enumerate(MONTHS):
        sp,ins,nt,rat = [means['new',k][j] for k in ['software','installation','national','log_ratio']]
        assert abs(rat-sp/ins*100)<1e-7
        row = dict(t=j,month=m,software=sp,install=ins,national=nt,ratio=rat,stock=means['total','log_ratio'][j])
        row.update({k:float(d[m,k,'new']['rebased']) for k in MARKETS})
        panel.append(row)
    output(dest/'paths.csv',panel)
    roll = [r for r in read('results/rolling') if r['series']=='new' and r['comparator']==I]
    assert len(roll)==74
    output(dest/'rolling.csv',[dict(t=MONTHS.index(r['end_last']),value=r['pct']) for r in roll])
    countries,rank = read('results/markets'),read('results/ranks')
    a = []
    for k in MARKETS:
        get = lambda name,comp=I:pick(countries,window=name,comparator=comp,series='new',market=k)
        y = get('main')
        a.append([LONG[k],num(get('pre')['pct']),*(num(y[j]) for j in ['software_pct','comparator_pct','pct']),
                  num(get('main',C)['pct']),num(get('main',F)['pct']),
                  num(pick(rank,market=k,window='main',series='new')['percentile'])])
    lines(dest,'countries',a)
    wins = read('results/windows')
    comp = []
    for j,x in zip([I,C,F,ALL,MEDIAN,'Accounting','Administrative Assistance',D],
                   ['Installation','Construction','Production','National','Other median','Accounting','Administration','Driving']):
        r = [pick(wins,window=w,comparator=j,series=s) for w in ['pre','main'] for s in ['new','total']]
        t = r[2]
        comp.append([x,*(num(v['pct']) for v in r),t['negative']+'/'+t['n'],num(t['loo_min_pct']),num(t['loo_max_pct'])])
    lines(dest,'comparison',comp)
    a = []
    for key in [f'yoy_{y}' for y in range(2021,2027)]+['2021base','2022q1base','main','2023base','final','event']:
        t = pick(wins,window=key,comparator=I,series='new')
        a.append([t['start'],t['end'],*(num(t[k]) for k in ('software_pct','comparator_pct','pct')),
                  num(pick(wins,window=key,series='total',comparator=I)['pct']),t['negative']+'/6'])
    lines(dest,'calendar',a)
    ct = [r for r in read('delays/continuous') if float(r['log_error'])==0]
    m = []
    for r in ct:
        if r['window']!='pre':
            continue
        t = pick(ct,window='main',max_lag=r['max_lag'],tv=r['tv'])
        m.append([r['max_lag'],num(r['tv']),*(num(v[k]) for v in (r,t) for k in ('low_bound_pct','high_bound_pct')),
                  num(r['log_radius_hi'],4),num(t['log_radius_hi'],4)])
    lines(dest,'stationary',m)

    cuts = read('cohorts/cutoffs')
    ff = read('floors/separation')
    a = []
    for label in NAMES:
        g = lambda wt='equal',L='3',omit='':pick(cuts,weight=wt,window=label,max_lag=L,omit=omit)
        omit = [float(g(omit=k)['hi']) for k in MARKETS if g(omit=k)['hi']]
        band = ((num(100*min(omit))+' to '+num(100*max(omit))) if len(omit)==6 else
                num(100*omit[0])+' (one)' if len(omit)==1 else 'none')
        a.append([NAMES[label],bracket(g()),bracket(g('days')),band,'--' if label=='pre' else bracket(g(L='6'))])
    lines(dest,'cohort',a)
    aa = []
    for name in NAMES:
        f = [r for r in ff if r['weight']=='equal' and r['window']==name and r['max_lag']=='3' and not r['omit']]
        assert [float(r['floor']) for r in f]==[0,.25,.5,.75,.9,1]
        aa.append([NAMES[name]]+[bracket(r,'high','low') for r in f])
    lines(dest,'floors',aa)
    a = []
    allq = read('bridge/any_share')
    for name in NAMES:
        get = lambda tag: [Q(r['upper']) for r in allq if r['weight']=='equal' and r['window']==name and r['max_lag']==tag]
        y = get('3')
        vals = [change(prod(y)/v,5) for v in y]
        z = get('6')
        a.append([NAMES[name],num(change(prod(y),6)),num(min(vals)),num(max(vals)),num(change(max(y),1)),
                  num(change(prod(z),6)) if z else '--'])
    lines(dest,'allq',a)
    sel = [r for r in read('bridge/common') if r['window']=='main' and r['weight']=='equal' and r['max_lag']=='3']
    m = read('bridge/monthly')
    f = read('cohorts/assignment')
    a = []
    for r in sel:
        u = pick(f,window='main',weight='equal',max_lag='3',q=r['q'])
        if float(r['q'])<1:
            v = pick(m,window='main',q=r['q'])
            initial = [num(v['high']),num(u['maximum'])]
        else:
            initial = [r'$+\infty$',r'$+\infty$']
        a.append([num(r['q']),*initial,*(num(r[k]) for k in ['free_min','free_max','tied_min','tied_max'])])
    lines(dest,'shared',a)
    v = [r for r in read('floors/volume') if r['weight']=='equal' and r['floor']=='0.9000000000' and
         r['max_lag']=='3' and r['window'] in ('main','half','year') and float(r['tv'])<=.20]
    data = []
    for r in v[:6]:
        a = dict(tv=float(r['tv'])*100)
        for label in ['main','half','year']:
            a[label]=pick(v,tv=r['tv'],window=label)['maximum']
        data.append(a)
    output(dest/'separation.csv',data)
    eff = read('labels/audit/log_effects')
    lines(dest,'coefficients',[[r['column'],num(r['log_coefficient'],3),num(r['se'],3),
                                *(num(r[k]) for k in ('percent','low','high'))] for r in eff])
    z = [r for r in read('labels/audit/transfer') if not float(r['rounding'])]
    parts = []
    for p in [303,377,406,420,493]:
        qs = [r for r in z if round(1000*float(r['p']))==p]
        assert len(qs)==4
        parts.append([num(p/10,1)]+[num(100*float(r['low']))+' to '+num(100*float(r['high'])) for r in qs])
    lines(dest,'transfer',parts)


class Exhibits(unittest.TestCase):
    def test_typeset(self):
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root)
            generate(dest)
            collect = lambda p:{v.name:v.read_bytes() for v in p.iterdir() if v.is_file()}
            self.assertEqual(collect(dest),collect(HERE/'exhibits'))


if __name__=='__main__':
    generate(HERE/'exhibits')
