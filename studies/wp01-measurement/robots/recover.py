"""Alternate raw-data construction and broad manufacturing extension.

Python standard library. Input files must match construct.DIGEST.
Raw scores, O*NET records and occupational replication files are not released.
"""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal
import csv
from fractions import Fraction as Q
from itertools import combinations
from math import fsum
from pathlib import Path
from struct import unpack_from
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from construct import inputs
from analysis import csvrows

ROOT=Path(__file__).resolve().parent
TECH=('ai','robots')


def write(path,records):
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(records[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


def dataset(raw,columns):
    """Read selected fields at offsets using the little-endian Stata 118 map."""
    start=raw.index(b'<map>')+len(b'<map>')
    cuts=unpack_from('<14Q',raw,start)
    text=lambda v:v.rstrip(b'\x00').decode()
    names=raw[cuts[3]+10:cuts[4]-11]
    nvar=len(names)//129
    assert len(names)==129*nvar and raw[cuts[9]:cuts[9]+6]==b'<data>'
    specs=unpack_from('<'+'H'*nvar,raw,cuts[2]+16)
    schema={}
    width=0
    for i,kind in enumerate(specs):
        name=text(names[i*129:i*129+129])
        assert name not in schema and (kind<2046 or kind in [65527,65530])
        schema[name]=(width,kind)
        width+={65527:4,65530:1}.get(kind,kind)
    data,end=cuts[9]+6,cuts[10]-7
    assert (end-data)%width==0
    positions=[schema[name] for name in columns]
    for offset in range(data,end,width):
        yield tuple(unpack_from('<f',raw,offset+x)[0] if size==65527
                    else text(raw[offset+x:offset+x+size]) for x,size in positions)


def appendix(path):
    with ZipFile(path) as z:
        ns='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
        pool=[''.join(t.text or '' for t in p.iter(ns+'t'))
              for p in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        def read(j):
            rows=[]
            for row in ET.fromstring(z.read(f'xl/worksheets/sheet{j}.xml')).iter(ns+'row'):
                if row.get('r')=='1': continue
                data={}
                for cell in row.iter(ns+'c'):
                    value=cell.findtext(ns+'v')
                    data[cell.get('r')[0]]=pool[int(value)] if cell.get('t')=='s' else value
                rows.append((data['A'],data['B'],float(data['C'])))
            return rows
        return read(2),read(3)


def canonical(k):
    return ''.join(c for c in k.lower() if c.isalpha()).replace(
        'visualcolordetermination','visualcolordiscrimination')


def ability(path):
    ratings={canonical(r['ability']):int(Decimal(r['score'])*100) for r in csvrows('robot_weights.csv')}
    assert len(ratings)==52
    basis=sorted(ratings)
    scores=defaultdict(dict)
    for code,label,scale,v in dataset(path.read_bytes(),('onetsoccode','elementname','scaleid','datavalue')):
        label=canonical(label)
        assert label in basis and (label,scale) not in scores[code]
        scores[code][label,scale]=round(v*100)
    assert len(scores)==968
    # Exact rational coefficients of the 52 rounded totals per 6-digit job.
    byjob=defaultdict(list)
    for code,record in scores.items():
        assert len(record)==104
        numer=[record[a,'IM']*record[a,'LV'] for a in basis]
        byjob[code.split('.')[0]].append(numer)
    mix,alt,importance={}, {}, {}
    values=[ratings[k]/100 for k in basis]
    for job,variants in byjob.items():
        weights=[tuple(Q(w,sum(v)) for w in v) for v in variants]
        h=tuple(sum(items)/len(variants) for items in zip(*weights))
        assert sum(h)==1
        mix[job]=tuple(map(float,h))
        total=sum(map(sum,variants))
        alt[job]=fsum(w*s for w,s in zip(map(sum,zip(*variants)),values))/total
    for code,row in scores.items():
        den=sum(row[k,'IM'] for k in basis)
        v=fsum(s*row[k,'IM'] for k,s in zip(basis,values))/den
        job=code.split('.')[0]
        importance[job]=importance.get(job,0)+v/len(byjob[job])
    return mix,values,alt,importance


def parent(code):
    return '313-16' if code[:3] in ('313','314','315','316') else code[:3]


def hierarchy(path,codes):
    with ZipFile(path) as z: raw=z.read('oes_4dig_naics.dta')
    totals,titles,records={},{},defaultdict(dict)
    need=set(r['code']+'00' for r in csvrows('exposure.csv'))
    for k,title,j,name,group,n in dataset(raw,('naics','naics_title','occ_code','occ_title','o_group','tot_emp')):
        if not (k[0]=='3' or k in need): continue
        if group=='total':
            assert k not in totals
            totals[k]=int(n)
            titles[k]=title
        if group=='detailed':
            assert j not in records[k]
            assert n in ('**','') or n.isdigit()
            records[k][j]=(name,int(n) if n.isdigit() else None)
    published={r['code']:int(r['all_occupations']) for r in csvrows('manufacturing_totals.csv')}
    assert set(k[:3] for k in totals if k[0]=='3')==set(published)
    audits=[]
    for g,n in published.items():
        sector=sorted(k for k in totals if k[:3]==g)
        reconstructed=sum(totals[k] for k in sector)
        tolerance=5*(1+len(sector))
        if abs(reconstructed-n)>tolerance:
            raise ArithmeticError((g,n,reconstructed,tolerance))
        audits.append(dict(prefix=g,group=parent(g),oes=' '.join(sector),jobs=n,
                           sum_units=reconstructed,difference=reconstructed-n,tolerance=tolerance))
    broad={key:sorted(k for k in totals if parent(k)==key) for key in codes}
    merged=[k for li in broad.values() for k in li]
    assert len(merged)==len(set(merged)) and set(merged)=={k for k in totals if k[0]=='3'}
    return totals,titles,records,broad,audits


def rank(scores):
    keys=sorted(scores,key=scores.get)
    assert len(set(scores.values()))==len(keys)
    return {k:r for r,k in enumerate(keys,1)}


def calculate(folder,out):
    paths=inputs(folder)
    job_scores,published=appendix(paths['AIOE_DataAppendix.xlsx'])
    ai={k:x for k,title,x in job_scores}
    mix,ratings,variant,importance=ability(paths['abilities_2020.dta'])
    assert len(ai)==774 and set(ai)==set(mix)
    robots={k:fsum(u*v for u,v in zip(h,ratings)) for k,h in mix.items()}
    joint={k:(ai[k],robots[k]) for k in ai}
    accepted=defaultdict(list)
    for k,name,_ in job_scores:
        if 'all other' not in name.lower(): accepted[name.casefold()].append(k)
    proxy=tuple((x+y)/2 for x,y in zip(joint['15-1132'],joint['15-1133']))
    initial={r['code']:r for r in csvrows('exposure.csv')}
    codes=sorted({r['code'] for r in csvrows('manufacturing.csv')})
    totals,titles,cells,broad,audit=hierarchy(paths['oes_4dig_naics.zip'],codes)
    # The old workbook truncates some industry identifiers to four digits.
    # Disambiguate 3250 and 3320 by labels. Never collapse their keys in a dict.
    benchmark={}
    for k in sorted(totals):
        options=[(label,x) for j,label,x in published if j==k[:4]]
        if len(options)>1: options=[z for z in options if z[0]==titles[k]]
        if len(options)!=1: raise ValueError(('published benchmark key',k))
        benchmark[k]=options[0][1]
    jobs,info={},{}
    for k in totals:
        jobs[k]=sum(n for j,(_,n) in cells[k].items() if j in joint and n is not None)
        assert jobs[k]>0
    def avg(s,w): return fsum(x*n for x,n in zip(s,w))/sum(w)
    support=[(min(x),max(x)) for x in zip(*joint.values())]
    checks=[]
    for label,groups in [('detail',{g:[g+'00'] for g in initial}),('broad',broad)]:
        num,sc,lim,loads={},{},{},{}
        for g,parts in groups.items():
            entries=[(j,title,n) for k in parts for j,(title,n) in cells[k].items()]
            nref=sum(totals[k] for k in parts)
            pub=[(j,title,n) for j,title,n in entries if n is not None]
            link=[(j,n) for j,title,n in pub if j in joint]
            codes_j,sizes=zip(*link)
            direct=[(joint[j],n) for j,n in link]
            title_add=[(joint[accepted[t.casefold()][0]],n) for j,t,n in pub
                       if j not in joint and len(accepted[t.casefold()])==1]
            dev=[(proxy,n) for j,_,n in pub if j=='15-1256']
            assert all(len(accepted[t.casefold()])!=1 for j,t,n in pub if j=='15-1256')
            title=direct+title_add
            withdev=title+dev
            assert sum(sizes)==sum(jobs[k] for k in parts)
            num[g]=dict(oes_jobs=nref,published_detailed=sum(n for j,t,n in pub),
                   suppressed_cells=len(entries)-len(pub),matched_jobs=sum(sizes),
                   matched_soc=len(set(codes_j)),title_jobs=sum(n for _,n in title),
                   proxy_jobs=sum(n for _,n in withdev))
            loads[g]=tuple(avg(h,sizes) for h in zip(*(mix[j] for j in codes_j)))
            def mean(items,i):return fsum(v[i]*n for v,n in items)/sum(n for v,n in items)
            sc[g]={'ai':mean(direct,0),'robots':mean(direct,1),
                  'ai_published':avg([benchmark[k] for k in parts],[jobs[k] for k in parts]),
                  'ai_all_codes':mean(direct,0),'rob_all_codes':mean(direct,1),
                  'ai_proxy':mean(withdev,0),'rob_proxy':mean(withdev,1),
                  'ai_title':mean(title,0),'rob_title':mean(title,1),
                  'rob_variant':avg([variant[j] for j in codes_j],sizes),
                  'rob_importance':avg([importance[j] for j in codes_j],sizes)}
            if label=='detail':
                for j,p in enumerate(('ai','rob')):
                    sc[g][p+'_equal_occ']=fsum(v[j] for v,n in direct)/len(direct)
            else:
                # Equal occupation sensitivity weights each distinct matching code once.
                for j,p in enumerate(('ai','rob')):
                    sc[g][p+'_equal_occ']=fsum(joint[x][j] for x in sorted(set(codes_j)))/len(set(codes_j))
            if abs(fsum(v*r for v,r in zip(loads[g],ratings))-sc[g]['robots'])>1e-12:
                raise ArithmeticError('load construction')
            lim[g]={}
            for t,(a,b) in zip(TECH,support):
                p=sum(sizes)/nref
                lim[g][t]=(p*sc[g][t]+(1-p)*a,p*sc[g][t]+(1-p)*b)
        for field in next(iter(sc.values())):
            ranks=rank({g:values[field] for g,values in sc.items()})
            for g in groups: num[g][field+'_rank']=ranks[g]
        for t in TECH:
            for g in groups:
                num[g][t+'_forced_below']=' '.join(sorted(z for z in groups if lim[z][t][1]<lim[g][t][0]))
                assert all(abs(lim[z][t][1]-lim[g][t][0])>1e-10 for z in groups if z!=g)
        for i,j in combinations(groups,2):
            delta=abs(sc[i]['robots']-sc[j]['robots'])
            span=.005*fsum(abs(a-b) for a,b in zip(loads[i],loads[j]))
            if abs(delta-span)<1e-10: raise ValueError('check precision against rational scores')
            checks.append(dict(panel=label,i=i,j=j,round_order_fixed=int(delta>span)))
        if label=='detail':
            for g in groups:
                assert titles[g+'00']==initial[g]['title_oes']
                assert set(num[g])==set(initial[g])-{'code','title_oes'}
                for key,val in num[g].items():
                    if str(val)!=initial[g][key]:
                        raise ValueError(('original check',g,key,val,initial[g][key]))
        else:
            info=[dict(code=g,**num[g]) for g in groups]
    out.mkdir(parents=True,exist_ok=True)
    write(out/'hierarchy.csv',audit)
    write(out/'manufacturing_ranks.csv',info)
    write(out/'ability_rounding.csv',checks)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    calculate(args.source,args.output)
