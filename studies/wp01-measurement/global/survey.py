"""Two Eurostat surveys, two different reporting units. Cached cells only."""
import argparse
import csv
import itertools
from decimal import Decimal
from math import sqrt
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree as ET
import zipfile

from analyze import read, write
from prepare import checked, save

HERE = Path(__file__).resolve().parent
EU = dict(zip("Belgium Bulgaria Czechia Denmark Germany Estonia Ireland Greece Spain France Croatia Italy Cyprus Latvia Lithuania Luxembourg Hungary Malta Netherlands Austria Poland Portugal Romania Slovenia Slovakia Finland Sweden".split(),
              "BEL BGR CZE DNK DEU EST IRL GRC ESP FRA HRV ITA CYP LVA LTU LUX HUN MLT NLD AUT POL PRT ROU SVN SVK FIN SWE".split()))
CODES = {**EU, 'Albania':'ALB','Norway':'NOR','Switzerland':'CHE','Montenegro':'MNE',
         'Serbia':'SRB','Bosnia and Herzegovina':'BIH','Türkiye':'TUR','North Macedonia':'MKD'}
SIZES = ['small','medium','large']


def named(book, titles):
    """Read only cached cell values of two known, hash-checked OOXML files."""
    with zipfile.ZipFile(book) as z:
        texts = [''.join(t.text or '' for t in s.iter() if t.tag.endswith('}t'))
                 for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        xml = ET.fromstring(z.read('xl/workbook.xml'))
        links = {e.attrib['Id']:e.attrib['Target'] for e in ET.fromstring(
            z.read('xl/_rels/workbook.xml.rels'))}
        out = {}
        for sheet in xml.findall('.//{*}sheet'):
            name = sheet.get('name')
            if name not in titles:
                continue
            rid, = [v for k,v in sheet.attrib.items() if k.endswith('}id')]
            data = {}
            target = links[rid]
            path = target[1:] if target.startswith('/') else 'xl/'+target
            for cell in ET.fromstring(z.read(path)).findall('.//{*}c'):
                val = cell.findtext('{*}v')
                if val is not None:
                    data[cell.get('r')] = texts[int(val)] if cell.get('t')=='s' else val
            out[name] = data
    if set(out)!=set(titles):
        raise ValueError('worksheet missing')
    return out


def num(s):
    if s == ': (C)':
        return None
    d = Decimal(s.removesuffix(' (b)'))
    if abs(d-d.quantize(Decimal('.01'))) > Decimal('0.0000001') or not 0<=d<=100:
        raise ValueError('not a 2-decimal percent')
    return f"{d:.2f}"


def prepare(folder,dest):
    w = named(checked(folder,'eu_persons.xlsx'),['Figure 1 - map','Table 1',
              'Figure 2 - population groups','Figure 3 - purposes'])
    x = named(checked(folder,'eu_firms.xlsx'),['Figure 2'])['Figure 2']
    m,t = w['Figure 1 - map'],w['Table 1']
    p,u = w['Figure 2 - population groups'],w['Figure 3 - purposes']
    assert m['C8']=='2025' and 'last 3 months' in m['B10'] and x['D6']=='2025'
    raw = []
    for label,iso in sorted(CODES.items(),key=lambda pair:pair[1]):
        def row(sheet,col,idx):
            matches = [str(i) for i in idx if sheet.get(col+str(i),'').strip().removesuffix(' (¹)')==label]
            if len(matches)>1:
                raise ValueError('duplicate label')
            return matches[0] if matches else ''
        i,j,k = row(m,'A',range(12,46)),row(x,'B',range(9,43)),row(t,'B',range(7,40))
        def cell(sheet,c,r):
            return num(sheet[c+r]) if r else None
        raw.append(dict(code=iso,label=label,eu=int(label in EU),person_row=i,firm_row=j,
                        size_row=k,persons=cell(m,'B',i),firms=cell(x,'D',j),
                        firms_later=cell(t,'C',k),small=cell(t,'D',k),medium=cell(t,'E',k),
                        large=cell(t,'F',k),flag=('2025 break' if iso=='NLD' else
                                              'some confidential' if iso=='MNE' else '')))
    save(dest/'europe.csv',raw)
    levels = []
    for idx,age in enumerate(['16–74','16–24','25–34','35–44','45–54','55–64','65–74']):
        pr,ur = str(6 if idx==0 else 7+idx),str(6+idx)
        if idx and age.replace('–',' to ') not in u['B'+ur]:
            raise ValueError('age mismatch')
        levels.append(dict(age=age,user_cell='C'+pr,use=num(p['C'+pr]),
                           work_cell='D'+ur,work_given_user=num(u['D'+ur])))
    save(dest/'eu_age.csv',levels)


def ranks(x):
    return [1+sum(v<t for v in x)+(x.count(t)-1)/2 for t in x]


def centered(x):
    mu = mean(x)
    return [v-mu for v in x]


def dot(x,y):
    return sum(a*b for a,b in zip(x,y))


def correlation(x,y):
    a,b = centered(x),centered(y)
    denom = sqrt(dot(a,a)*dot(b,b))
    return dot(a,b)/denom if denom else None


def residuals(x,z):
    a,b = centered(x),centered(z)
    slope = dot(a,b)/dot(b,b) if dot(b,b) else 0
    return [u-slope*v for u,v in zip(a,b)]


def sign(x):
    return (x>0)-(x<0)


def supplement(dest, data_dir=HERE/'data'):
    data = read(data_dir/'frame.csv')
    with (data_dir/'europe.csv').open(encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    frame = {}
    for r in rows:
        k = r['code']
        if k in frame:
            raise ValueError('duplicate economy')
        entry = frame[k] = {}
        if k in data and data[k]['gdp'] and data[k]['population']:
            entry['income'] = data[k]['gdp']/data[k]['population']
        if k in data and data[k]['label']:
            entry.update({d:data[k][d] for d in ('h1_25','h2_25')})
        entry.update({v:Decimal(r[v]) for v in ['persons','firms','firms_later']+SIZES if r[v]})
    eu = set(EU.values())
    main = {k for k in eu if 'h1_25' in frame[k] and 'firms' in frame[k] and 'persons' in frame[k]}
    outside = {k for k in frame if all(v in frame[k] for v in ('h1_25','persons','firms','income'))}
    comparisons = [('h1_25','persons'),('h2_25','persons'),('h1_25','firms'),('h2_25','firms'),
                   ('persons','firms'),('persons','small'),('persons','large'),
                   ('small','large'),('h1_25','small'),('h1_25','large')]
    stats, orders, pair_rows = [],[],[]
    for name,pool in [('complete_EU',main),('without_NL',main-{'NLD'}),
                      ('EU27',eu),('extended',outside)]:
        for x,y in comparisons:
            if name=='EU27' and (x.startswith('h') or y.startswith('h')):
                continue
            ks = sorted(pool)
            if not all(all(v in frame[k] for v in (x,y,'income')) for k in ks):
                raise ValueError(f'panel mismatch {name} {x} {y}')
            values = [[frame[k][v] for k in ks] for v in [x,y,'income']]
            a,b,z = [ranks(v) for v in values]
            n = len(ks)
            top = [set(sorted(ks,key=lambda k:(-frame[k][v],k))[:n//4]) for v in (x,y)]
            con=dis=left=right=both=0
            base = dict(sample=name,x=x,y=y)
            for i,j in itertools.combinations(range(n),2):
                sx,sy = sign(a[i]-a[j]),sign(b[i]-b[j])
                if sx==sy==0:
                    both+=1
                elif sx==0:
                    left+=1
                elif sy==0:
                    right+=1
                elif sx==sy:
                    con+=1
                else:
                    dis+=1
                # Pairs for subsets are reconstructible by exact restriction.
                if name in ('extended','EU27'):
                    pair_rows.append(dict(**base,i=ks[i],j=ks[j],sx=sx,sy=sy))
            assert con+dis+left+right+both == n*(n-1)//2
            def omitted(i):
                return correlation(*[ranks(v[:i]+v[i+1:]) for v in values[:2]])
            loo = [omitted(i) for i in range(n)]
            valid = [v for v in loo if v is not None]
            norm=sqrt((con+dis+left)*(con+dis+right))
            for i,k in enumerate(ks):
                orders.append(dict(**base,code=k,rank_x=a[i],rank_y=b[i],rank_gdp=z[i],
                                   top_x=int(k in top[0]),top_y=int(k in top[1]),rho_without=loo[i]))
            stats.append(dict(**base,n=n,concordant=con,discordant=dis,tie_x=left,tie_y=right,tie_both=both,
                top_n=n//4,overlap=len(top[0]&top[1]),tau_b=(con-dis)/norm if norm else None,
                rho=correlation(a,b),partial=correlation(residuals(a,z),residuals(b,z)),
                rho_min=min(valid,default=None),rho_max=max(valid,default=None)))
    dest.mkdir(parents=True,exist_ok=True)
    for filename,s in [('survey',stats),('ranks',orders),('pairs',pair_rows)]:
        write(dest/(filename+'.csv'),s)
    age = []
    with (data_dir/'eu_age.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            pct,cond=map(Decimal,[r['use'],r['work_given_user']])
            e=Decimal('0.005')
            age.append(dict(age=r['age'],use=pct,work_given_user=cond,work_population=pct*cond/100,
                            rounding_min=(pct-e)*(cond-e)/100,rounding_max=(pct+e)*(cond+e)/100))
    write(dest/'work.csv',age)
    audit = []
    for k,v in sorted(frame.items()):
        if 'firms' in v and 'firms_later' in v:
            audit.append(dict(code=k,matched=int(k in main),
                firms_display_difference=v['firms_later']-v['firms'],
                large_minus_small=v['large']-v['small'] if 'large' in v and 'small' in v else None))
    write(dest/'survey_checks.csv',audit)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--extract', type=Path, help='Directory of matching workbook originals')
    parser.add_argument('--out',type=Path,default=HERE/'results')
    args=parser.parse_args()
    if args.extract:
        prepare(args.extract,args.out)
    else:
        supplement(args.out)
