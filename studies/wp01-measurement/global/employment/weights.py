"""WP01-G 2024 employment restrictions. Local files only, Python 3.10+."""
import csv, hashlib, sys, itertools
from decimal import Decimal
from pathlib import Path
from fractions import Fraction as F

HERE=Path(__file__).resolve().parent
# In the released layout frame.csv and the bins belong to the parent study.
G=HERE.parent
if not __debug__:
    raise RuntimeError('Run with assertions enabled (no -O or PYTHONOPTIMIZE)')
SHA='b631ba9f4cd6206b08a8384d276098e1980e3360a4fa918ef15c25ee94cfb707'
ROSTER='6abbf93b04637de38c6a2ca03e74e3bc2102343ba172ec0dbfe7f9d222e6ae9a'
LEVELS='4332f7e89b31af3864cdf349fa47a5335278fc96b802564b819c4a955d69ca82'
DIFF='7c9ce0adef794703f32b9e3ad64a81751fd58e228af5dd2d4a09f3cd20e0b648'
INC_DIFF='b3ba76ab4310309b2de1e5fe61f6058e71a1084273689c42db2cfdaa72c81711'
INC='X11 X12 X14 X15 X16 X94 X37 X38 X39'.split()
BY_INCOME = [(('X10',), (None,'X11','X12',None)),
             (('X17','X18','X19','X20'), ('X14','X15','X16',None)),
             (('X36',), ('X94','X37','X38','X39'))]
ORDER = ('Low income','Lower middle income','Upper middle income','High income')

def read(path,sha=None):
    if sha: assert hashlib.sha256(path.read_bytes()).hexdigest()==sha, path.name
    with path.open(encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def roster():
    reg={r['region']:r['members'].split() for r in read(HERE/'roster.csv',ROSTER)}
    assert len(reg)==20 and len(set().union(*reg.values()))==sum(map(len,reg.values()))==189
    return reg

def extract(path):
    reg=roster()
    out=[['code','persons','detail']]
    for r in read(path,SHA):
        if (r['year'],r['sex'],r['sector'])!=('2024','total','total'): continue
        k=r['area_code']
        if r['area_type']=='country' or k in INC+['X01'] or r['area'] in reg:
            v=Decimal(r['employment_thousands'])*1000
            assert v==int(v)>0 and r['provisional']=='false'
            out.append([k,str(int(v)),r['area'] if r['area'] in reg else ''])
    return out

def write(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f: csv.writer(f,lineterminator='\n').writerows(rows)

def inputs():
    reg=roster()
    df=read(HERE/'levels.csv',LEVELS)
    data={r['code']:int(r['persons']) for r in df}
    assert len(df)==len(data)==175+20+9+1
    geo={r['code']:reg[r['detail']] for r in df if r['detail']}
    assert len(geo)==20
    f={r['code']:r for r in read(G/'data/frame.csv','e60cccc0eb94eb3474beb565523802fea29b8558dd0bba16b99bda82918d4ad3')}
    bins={r['code']:r['bin'] for r in read(G/'results/members.csv','58ff066bb1e56cadadd1a2bfa13b3bbf5dc8b092d8ed38ca38428c2bef68beb1')}
    labels={k for k in f if f[k]['label']}
    groups={'labels':labels,'matched':set(bins),**{b:{k for k in bins if bins[k]==b} for b in ('low','high')}}
    countries=set().union(*reg.values())
    assert labels-countries=={'GUF'} and [len(a) for a in groups.values()]==[147,141,35,35]
    known={k:v for k,v in data.items() if not k.startswith('X')}
    assert len(known)==175 and set(known)<=set(f)
    assert groups['high']<=known.keys()  # required by the ratio extrema proof
    assert set(known)<=countries and data['X01']==int(f['WLD']['employment'])
    for k in f.keys()-{'WLD'}: assert int(f[k]['employment'] or 0)==known.get(k,0)
    return data,geo,groups,known,f

def restrictions():
    data,geo,groups,known,f=inputs()
    audit=[['cell','persons','direct_n','direct_sum','residual','missing','rounding_radius_persons']]
    def residual(k,codes):
        obs=[known[i] for i in codes if i in known]
        rem=tuple(sorted(set(codes)-known.keys()))
        v=data[k]-sum(obs)
        radius=(1+len(obs))/2
        assert v>=0 if rem else abs(v)<=radius
        audit.append([k,data[k],len(obs),sum(obs),v,' '.join(rem),radius])
        return v,rem
    reg={k:residual(k,c) for k,c in geo.items()}
    w=residual('X01',sum(geo.values(),[]))
    assert abs(sum(data[k] for k in geo)-data['X01'])<=10.5
    assert len(w[1])==14
    block={}
    for region,ids in BY_INCOME:
        codes=sum([geo[k] for k in region],[])
        inc={k:('Lower middle income' if k=='ESH' else f[k]['wdi_income_group']) for k in codes}
        assert all(inc.values())
        for group,key in zip(ORDER,ids):
            subset=[k for k in codes if inc[k]==group]
            if key: block[key]=residual(key,subset)
            else: assert not subset or subset==['SDN']
    split=reg.copy()
    for i,j,solo in [('X10','X11','ESH'),('X17','X16','GNQ'),('X36','X94','SYR')]:
        v,codes=reg[i]
        a,other=block[j]
        assert other==(solo,) and 0<a<v
        split[i]=v-a,tuple(k for k in codes if k!=solo)
        split[j]=a,other
    assert split['X36']==block['X37']
    assert split['X17'][0]+split['X18'][0]==block['X14'][0]
    cases={'direct':[], 'world':[w], 'geography':[x for x in reg.values() if x[1]],'crossed':[x for x in split.values() if x[1]]}
    for name,p in cases.items():
        if p:
            assert sorted(k for v,c in p for k in c)==list(w[1])
            # At displayed centres the nine incomplete regions fall five persons short.
            assert sum(v for v,c in p)-w[0]==(0 if name=='world' else -5)
    return audit,cases,groups,known,data['X01'],f

def vertices(blocks):
    for choice in itertools.product(*(keys for v,keys in blocks)):
        yield {key:v for key,(v,_) in zip(choice,blocks)}

def metrics(weights,groups,world,f):
    out={}
    for name,g in groups.items():
        m=sum(weights.get(k,0) for k in g)
        x,y=[sum(weights.get(k,0)*F(f[k][col]) for k in sorted(g))/m for col in ('q1_26','q2_26')]
        out[name]={'persons':m,'coverage_pct':F(100*m,world),'q1_pct':x,'q2_pct':y,'change_pp':y-x}
    l,h=out['low'],out['high']
    out['tails']={'gap_change_pp':h['change_pp']-l['change_pp'],
                  'ratio_change_pct':100*(h['q2_pct']*l['q1_pct']/(h['q1_pct']*l['q2_pct'])-1)}
    return out

def report_version(f):
    """Parallel reading of the PDF. Never overwrite the original panel."""
    alt = {k: row.copy() for k, row in f.items()}
    for r in read(HERE/'report_differences.csv', DIFF):
        row = alt[r['code']]
        assert F(row['q1_26']) == F(r['csv_q1'])
        assert F(row['q2_26']) == F(r['q2_both'])
        row['q1_26'] = r['pdf_q1']
    return alt

def grouping_test():
    """Diagnostic only. The income column on the live ILO web page fails closure."""
    data, geo, _, known, f = inputs()
    inc = {i: ('Lower middle income' if i == 'ESH' else f[i]['wdi_income_group'])
           for regions, _ in BY_INCOME for j in regions for i in geo[j]}
    assert len(inc) == 66
    for row in read(HERE/'grouping_differences.csv', INC_DIFF):
        assert inc[row['code']] == row['wdi_income_group']
        inc[row['code']] = row['ilo_web_group']
    rows = [['cell','group','direct_n','missing','web_residual','radius','necessary_check']]
    for regions, ids in BY_INCOME:
        for level, key in zip(ORDER, ids):
            if key:
                codes = {i for j in regions for i in geo[j] if inc[i] == level}
                missing = sorted(codes - known.keys())
                count = len(codes) - len(missing)
                residual = data[key] - sum(known.get(i,0) for i in codes)
                radius = (1+count)/2
                passed = residual >= -radius if missing else abs(residual) <= radius
                rows.append([key, level, count, ' '.join(missing), residual, radius,
                             'pass' if passed else 'fail'])
    return rows

def sensitivity(cases, groups, known, world, f):
    """Joint extrema over weights and a uniform, independent rate error box."""
    out = [['source','case','radius_pp','metric','min','max','min_witness','max_witness']]
    for source, panel in [('csv', f), ('pdf', report_version(f))]:
        for case, blocks in {'equal': [], **cases}.items():
            base = dict.fromkeys(groups['labels'], 1) if case == 'equal' else known
            stats = [metrics(base | v, groups, world, panel) for v in vertices(blocks)]
            for radius in (F(0), F(1, 20)):
                vals = {}
                for sign in (-1, 1):
                    r = sign * radius
                    for i, row in enumerate(stats, 1):
                        l, h = row['low'], row['high']
                        # For either tail contrast all four derivatives have fixed signs.
                        a, b = h['q1_pct']-r, l['q1_pct']+r
                        c, d = h['q2_pct']+r, l['q2_pct']-r
                        assert min(a,b,c,d) > 0
                        record = {'gap_change_pp': (c-d)-(a-b),
                                  'ratio_change_pct': 100*(c*b/(a*d)-1)}
                        if case != 'equal':
                            for name in ('labels','matched'):
                                record[name+'_change_pp'] = row[name]['change_pp'] + 2*r
                        for key, v in record.items():
                            vals.setdefault(key, []).append((v, case+str(i)))
                for key, entries in vals.items():
                    lo, x = min(entries, key=lambda a: a[0])
                    hi, y = max(entries, key=lambda a: a[0])
                    out.append([source, case, f'{float(radius):.2f}', key,
                                f'{float(lo):.10f}', f'{float(hi):.10f}', x, y])
    return out

def generate():
    audit,cases,groups,known,world,f=restrictions()
    bounds=[['case','sample','metric','min','max','min_witness','max_witness']]
    masses=[['case','code','label','matched','tail','direct','min_persons','max_persons']]
    wit=[['id','case','nonzero_residual_allocations']]
    for case,blocks in cases.items():
        V=list(vertices(blocks))
        stats=[metrics(known|v,groups,world,f) for v in V]
        names=[case+str(i+1) for i in range(len(V))]
        for idx,v in zip(names,V): wit.append([idx,case,' '.join(f'{k}:{v[k]}' for k in sorted(v))])
        for k in sorted(groups['labels']-known.keys()):
            vals=[v.get(k,0) for v in V] if blocks and k!='GUF' else []
            tag=next((x for x in ('low','high') if k in groups[x]),'')
            masses.append([case,k,f[k]['label'],int(k in groups['matched']),tag,'',min(vals,default=''),max(vals,default='')])
        for group,d in stats[0].items():
            for field in d:
                vals=[s[group][field] for s in stats]
                lo,hi=min(vals),max(vals)
                fmt=lambda z:str(z) if field=='persons' else f'{float(z):.10f}'
                bounds.append([case,group,field,fmt(lo),fmt(hi),names[vals.index(lo)],names[vals.index(hi)]])
    return {'audit.csv':audit,'bounds.csv':bounds,'missing.csv':masses,'allocations.csv':wit,
            'sensitivity.csv':sensitivity(cases,groups,known,world,f),
            'grouping_test.csv':grouping_test()}

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--extract':
        write(HERE/'levels.csv',extract(Path(sys.argv[2])))
    elif len(sys.argv)!=1: raise SystemExit('usage: weights.py [--extract PATH/TO/employment.csv]')
    for file,rows in generate().items(): write(HERE/file,rows)
