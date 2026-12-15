"""Optional verified rebuild from exact public source files. No upstream code executed."""
from collections import Counter,defaultdict
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path
from hashlib import sha1,sha256
import urllib.request
from shutil import copyfile
from geography import match, save, read

ROOT=Path(__file__).resolve().parent
MEASURES = {'pc':'computer','tractor':'ag_tractor','power':'elecprod',
            'line':'telephone','net':'internetuser'}
PER = {k:D(1000) for k in MEASURES}
PER.update(power=D(1))
OLD = ('tractor','line','power')
STARTS = (D('.25'),D('.5'),D('1'),D('2'))
YEARSPAN = list(range(1750,2009))
def digest(source):
    for f in list(read(ROOT/'inputs.csv'))+list(read(ROOT/'employment-input.csv')):
        data = (source/f['file']).read_bytes()
        assert int(f['bytes'])==len(data) and sha256(data).hexdigest()==f['sha256'], f['file']
        if f['git_blob']:
            assert sha1(f'blob {len(data)}\x00'.encode('ascii')+data).hexdigest()==f['git_blob']

def fetch(folder):
    folder.mkdir(parents=True,exist_ok=True)
    for f in list(read(ROOT/'inputs.csv'))+list(read(ROOT/'employment-input.csv')):
        path = folder/f['file']
        source = f['source']
        if path.exists():
            raise FileExistsError(path)
        if not f['git_blob']:
            copyfile(ROOT/source,path)
        else:
            assert source.startswith('https://raw.githubusercontent.com/datasets/')
            with urllib.request.urlopen(source,timeout=90) as response:
                path.write_bytes(response.read(int(f['bytes'])+1))
    digest(folder)

def check_units(rows):
    us = {int(r['year']):r for r in rows if r['country_name']=='United States'}
    assert not us[1990]['telephone']
    assert min(abs(y-1990) for y,r in us.items() if r['telephone'])==4
    for year,field,mult,low,high in [
        (1990,'xlpopulation',1000,200e6,300e6),(1990,'elecprod',1,2e12,4.5e12),
        (1990,'ag_tractor',1,1e6,10e6),(1990,'computer',1,1e7,15e7),
        (1994,'telephone',1,5e7,25e7)]:
        assert low <= D(us[year][field])*mult <= high


def workforce(source,dest):
    """Derive sector denominators. Reconcile totals before using them."""
    frame={r['code'] for r in read(dest/'countries.csv') if r['code']}
    groups=defaultdict(dict)
    lookup={r['name']:r['code'] for r in read(dest/'countries.csv')}
    raw={(lookup[r['country_name']],int(r['year'])):r for r in read(source/'historical-adoption-of-technology.csv')}
    for r in read(source/'employment.csv'):
        k=(r['area_code'],int(r['year']))
        if (not 1991<=k[1]<=2001 or k[0] not in frame or r['area_type']!='country'
            or r['sex']!='total' or r['provisional']!='false'):
            continue
        assert not r['obs_status'] and r['sector'] not in groups[k]
        groups[k][r['sector']]=Q(D(r['employment_thousands']))*1000
    popbase={}; rows=[]; audit=[]
    for code in sorted(frame):
        flags=Counter(); worst=Q(0)
        for year in range(1991,2002):
            group=groups[code,year]
            if set(group)!={'agriculture','industry','services','total'}:
                flags['incomplete']+=1
                continue
            err=abs(sum(group.values())-2*group['total'])
            worst=max(worst,err)
            if err>max(3,group['total']/10000):
                flags['mismatch']+=1
                continue
            f=group['agriculture']
            n=group['total']-f
            if min(n,f)<=0:
                flags['nonpositive']+=1
                continue
            f0,n0=popbase.setdefault(code,(f,n))
            flags['valid']+=1
            pair=raw[code,year]
            pc=Q(pair['computer'])*1000/n if pair['computer'] and pair['xlpopulation'] else ''
            tr=Q(pair['ag_tractor'])*1000/f if pair['ag_tractor'] and pair['xlpopulation'] else ''
            rows.append(dict(code=code,year=year,nonfarm_over_farm=str(n/f),farm_index=str(f/f0),
                             nonfarm_index=str(n/n0),pc_per_1000_nonfarm=pc,tractor_per_1000_farm=tr))
        assert sum(flags.values())==11
        audit.append(dict(code=code,worst_people=str(worst),**{k:flags[k] for k in ('incomplete','nonpositive','mismatch','valid')}))
    save(dest/'labour.csv',rows[0].keys(),rows)
    save(dest/'reconciliation.csv',audit[0].keys(),audit)

def process(source,dest):
    digest(source)
    match(source,dest)
    workforce(source,dest)
    codes = {r['name']:r['code'] for r in read(dest/'countries.csv')}
    rows = list(read(source/'historical-adoption-of-technology.csv'))
    assert all(len(r)==113 and None not in r and r['year'].isdigit() for r in rows)
    assert len(rows)==len(set((r['country_name'],r['year']) for r in rows))==161*len(YEARSPAN)
    assert set(int(r['year']) for r in rows)==set(YEARSPAN)
    assert [(k,int(r['year'])) for r in rows if int(r['year'])>2003 for k,v in r.items()
            if v and k not in ('country_name','year')]==[('railline',2004)]
    check_units(rows)
    stats = []
    for field in ['xlpopulation',*MEASURES.values()]:
        records = [r for r in rows if r[field]]
        assert all(D(r[field]).is_finite() and D(r[field])>=0 for r in records)
        years = [int(r['year']) for r in records]
        stats.append(dict(field=field,n=len(records),start=min(years),end=max(years),
                     zeros=sum(D(r[field])==0 for r in records),
                     nonmember=sum(not codes[r['country_name']] for r in records),
                     year2003=sum(y==2003 for y in years),
                     year2004plus=sum(y>=2004 for y in years)))
    save(dest/'source_counts.csv',stats[0].keys(),stats)
    assert all(D(r['xlpopulation'])>0 for r in rows if r['xlpopulation'])
    bad = [r for r in rows if r['elecprod'] and int(r['year'])<1880]
    assert len(bad)==32 and all(r['country_name']=='South Yemen' and not r['xlpopulation'] for r in bad)
    assert {int(r['year']) for r in bad}==set(range(1750,1782))
    bycode=defaultdict(list)
    for r in rows:
        if (code:=codes[r['country_name']]):
            bycode[code].append(r)
    coverage=[]
    for tech,field in MEASURES.items():
        annual=[]
        for code in sorted(bycode):
            if tech=='net' and code!='USA':
                continue
            series=sorted(bycode[code],key=lambda r:int(r['year']))
            valid=[r for r in series if r[field] and r['xlpopulation']]
            coverage.append(dict(code=code,measure=tech,
                  neither=sum(not r[field] and not r['xlpopulation'] for r in series),
                  only_people=sum(not r[field] and bool(r['xlpopulation']) for r in series),
                  only_series=sum(bool(r[field]) and not r['xlpopulation'] for r in series),
                  paired=len(valid),zero=sum(D(r[field])==0 for r in valid),
                  start=valid[0]['year'] if valid else '',end=valid[-1]['year'] if valid else ''))
            if not valid:
                continue
            p0=D(valid[0]['xlpopulation'])*1000
            for r in valid:
                p=D(r['xlpopulation'])*1000
                load=PER[tech]*D(r[field])
                a,b=Q(load)/Q(p0), Q(p)/Q(p0)
                with localcontext() as ctx:
                    ctx.prec=34
                    value = load/p
                value_text=f'{value:.12f}'.rstrip('0').rstrip('.') or '0'
                limits = [v*k*(100 if tech=='power' else 1) for v in STARTS for k in (1,4)]+[D(10),D(500)]
                for limit in limits:
                    assert (D(value_text)>=limit)==(value>=limit)==(load>=limit*p)==(a>=Q(limit)*b)
                annual.append(dict(code=code,year=r['year'],intensity=value_text,
                                   activity_index=str(a),people_index=str(b)))
        assert annual
        save(dest/(tech+'.csv'),annual[0].keys(),annual)
    save(dest/'coverage.csv',coverage[0].keys(),coverage)
    for path in dest.glob('*.csv'):
        assert path.stat().st_size < 500000,path

if __name__=='__main__':
    from sys import argv
    process(Path(argv[1]),Path(argv[2]))
