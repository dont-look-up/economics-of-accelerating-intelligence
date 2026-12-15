"""Optional exact check from source bytes kept outside the distributed package."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from hashlib import sha256,sha1
import csv
from pathlib import Path
from blind import read


def source_check(root,source):
    for r in read(root/'inputs.csv')+read(root/'employment-input.csv'):
        data=(source/r['file']).read_bytes()
        assert len(data)==int(r['bytes']) and sha256(data).hexdigest()==r['sha256']
        if r['git_blob']:
            tag=b'blob '+str(len(data)).encode()+b'\x00'
            assert sha1(tag+data).hexdigest()==r['git_blob']
    target=root/'data'
    frame={r['code']:r for r in read(source/'frame.csv')}
    actual=read(target/'frame.csv')
    for r in actual:
        for field,value in r.items():
            assert frame[r['code']][field]==value,(r['code'],field,value)
    print('Source checksums passed, including four object IDs and',len(actual),'modern rows')
    names={r['name']:r['code'] for r in read(target/'countries.csv')}
    fields={'pc':'computer','tractor':'ag_tractor','line':'telephone','power':'elecprod','net':'internetuser'}
    technology={v:{} for v in fields}
    states=defaultdict(Counter)
    seen=set()
    maxyear=0
    with (source/'historical-adoption-of-technology.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            ident=r['country_name'],int(r['year'])
            assert ident not in seen
            seen.add(ident)
            code=names[ident[0]]
            if not code: continue
            y=ident[1]
            p=Q(r['xlpopulation'])*1000 if r['xlpopulation'] else None
            assert p is None or p>0
            for v,field in fields.items():
                if v=='net' and code!='USA': continue
                num=Q(r[field]) if r[field] else None
                assert num is None or num>=0
                if num is not None and p is not None:
                    k='paired'
                    technology[v][code,y]=(num*(1 if v=='power' else 1000),p)
                    maxyear=max(maxyear,y)
                elif num is not None: k='only_series'
                elif p is not None: k='only_people'
                else: k='neither'
                states[code,v][k]+=1
    assert len(seen)==len(names)*259
    for r in read(target/'coverage.csv'):
        c=states[r['code'],r['measure']]
        assert all(c[k]==int(r[k]) for k in ('only_series','only_people','neither','paired'))
    for k,raw in technology.items():
        obs=read(target/(k+'.csv'))
        assert len(obs)==len(raw)
        first={}
        for (c,y),(num,pop) in sorted(raw.items()):
            first.setdefault(c,pop)
        for r in obs:
            c,y=r['code'],int(r['year'])
            m,p=raw[c,y]
            assert m==Q(r['activity_index'])*first[c] and p==Q(r['people_index'])*first[c],(k,c,y)
        print('exact matched observations',k,len(obs))
    print('Calendar and source keys',len(seen),'latest valid pair',maxyear)
    for field,(ylimit,lo,hi) in {'pc':(1990,10,150),'tractor':(1990,1,10),
                                'power':(1990,2,4.5),'line':(1994,50,250)}.items():
        m,p=technology[field]['USA',ylimit]
        numeric=float(m)/(1e12 if field=='power' else 1e9)
        assert lo<=numeric<=hi and 200_000_000<=p<=300_000_000
    assert ('USA',1990) not in technology['line']
    workers=defaultdict(dict)
    with (source/'employment.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            c,y=r['area_code'],int(r['year'])
            if r['area_type']!='country' or c not in names.values() or not 1991<=y<=2001: continue
            if r['sex']!='total' or r['provisional']!='false' or not r['employment_thousands']: continue
            assert r['sector'] not in workers[c,y]
            workers[c,y][r['sector']]=1000*Q(r['employment_thousands'])
    kept={}
    for key,r in workers.items():
        if any(k not in r for k in ('total','agriculture','industry','services')): continue
        discrepancy=r['total']-r['agriculture']-r['industry']-r['services']
        if abs(discrepancy)>max(3,r['total']/10000): continue
        f,n=r['agriculture'],r['total']-r['agriculture']
        if min(n,f)>0: kept[key]=f,n
    known=read(target/'labour.csv')
    assert set(kept)=={(r['code'],int(r['year'])) for r in known},len(kept)
    for r in known:
        key=r['code'],int(r['year'])
        f,n=kept[key]
        assert Q(r['nonfarm_over_farm'])==n/f
        for v,den,col in [('pc',n,'pc_per_1000_nonfarm'),('tractor',f,'tractor_per_1000_farm')]:
            value=technology[v].get(key)
            if value is None: assert r[col]==''
            else: assert Q(r[col])==value[0]/den
    print('Workforce ratios and device conversions',len(known))


if __name__=='__main__':
    import sys
    source_check(Path(sys.argv[1]),Path(sys.argv[2]))
