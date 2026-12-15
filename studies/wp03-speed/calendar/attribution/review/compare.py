"""Post-freeze checks on all six C6 output tables. No chapter code is imported."""
import csv
from decimal import Decimal as D
from pathlib import Path
from blind import HERE, DATES, NCOHORT,NSTART, KAPPA,SIGNED,LABELS

REFS={'full':'full','early':'pre08'}
BY_NAME={'U_to_E':'UE','N_to_E':'NE','U_split':'UU_noE','N_split':'NU_noE'}
TOP_TOL=D('1e-10')
PRINT_TOL=D('4e-12')

def rows(folder,file):
    with (folder/(file+'.csv')).open(newline='',encoding='utf8') as f:
        data=list(csv.DictReader(f))
    assert data and all(None not in r and None not in r.values() for r in data)
    return data

def index(observations,keys):
    out={tuple(r[k] for k in keys):r for r in observations}
    assert len(observations)==len(out)
    return out

def sign(x):
    x=D(x)
    return int(x>TOP_TOL)-int(x< -TOP_TOL)

def read_mask(mask):
    # The chapter orders UE, NE, U_split, N_split. Blind order groups by origin.
    return (mask&9)|((mask&2)<<1)|((mask&4)>>1)

def run(folder):
    frozen=HERE/'first'
    waits=rows(frozen,'waits')
    assert len(waits)==NCOHORT
    statements=[r for r in rows(frozen,'vertices') if r['factorisation']=='first_E']
    vertices=index(statements,['reference','start'])
    assert len(vertices)==NSTART*2
    parts={k:index(rows(frozen,'parts_'+k+'_first_E'),['start','channel']) for k in REFS.values()}
    sums=index([r for r in rows(frozen,'summary') if r['factorisation']=='first_E'],
               ['reference','sample','channel'])
    assert all(len(d)==NSTART*4 for d in parts.values())
    assert len(sums)==16
    def vals(ref,t):
        return {name:D(parts[ref][t,code]['term']) for name,code in BY_NAME.items()}
    def leaders(ref,t):
        return '|'.join(name for name,code in BY_NAME.items() if parts[ref][t,code]['dominant']=='1')
    def expectation(name):
        if name=='kernel':
            for i,(x,y) in enumerate(zip(SIGNED,KAPPA)):
                yield dict(offset=i,signed_sixtieths=x,curvature_sixtieths=y)
        elif name=='curve':
            w=[D(t['wait']) for t in waits]
            for i,row in enumerate(waits):
                assert row['cohort']==DATES[i]
                delta=w[i-1]+w[i+1]-2*w[i] if 0<i<len(w)-1 else '.'
                yield dict(birth=row['cohort'],wait=w[i],second_diff=delta)
        elif name in ('channels','masks'):
            for baseline,k in REFS.items():
                for t in DATES[:NSTART]:
                    v=vertices[k,t]
                    entry=dict(baseline=baseline,start=t)
                    if name=='masks':
                        for i in range(16):
                            entry['mask_'+str(i)]=D(v[f'v{read_mask(i):02}'])
                    else:
                        entry.update(base_gap=D(v['v00']),actual=D(v['v15']),
                                     U_to_E_alone=D(v['v01']),leader=leaders(k,t))
                        for chapter,code in BY_NAME.items():
                            row=parts[k][t,code]
                            for suffix,f in [('','term'),('_lo','minimum'),('_hi','maximum')]:
                                entry[chapter+suffix]=D(row[f])
                    yield entry
        elif name=='summary':
            for baseline,k in REFS.items():
                for sample in ('all','material'):
                    for chapter in (*BY_NAME,'U_to_E_alone'):
                        row=dict(baseline=baseline,sample=sample,channel=chapter)
                        if chapter in BY_NAME:
                            r=sums[k,sample,BY_NAME[chapter]]
                            row.update(n=r['n'],largest=r['largest'],agree=r['same'],zero=r['zero'],
                                       mean_abs=D(r['mean_abs']),mean_signed=D(r['average']),
                                       order_both_signs=r['both_signs'],min=D(r['min']),max=D(r['max']))
                        else:
                            sub=[e for (t,c),e in parts[k].items() if c=='UE' and (sample=='all' or e['material']=='1')]
                            v=[D(e['only']) for e in sub]
                            row.update(n=len(v),largest='.',agree=sum(sign(e['gap'])==sign(e['only']) for e in sub),
                                       zero=sum(sign(x)==0 for x in v),mean_abs=sum(map(abs,v))/len(v),
                                       mean_signed=sum(v)/len(v),order_both_signs='.',min=min(v),max=max(v))
                        yield row
        elif name=='reference':
            for t in DATES[:NSTART]:
                a,b=vals('full',t),vals('pre08',t)
                # In this file base_gap is the observed full-calendar comparison.
                row=dict(start=t,base_gap=D(vertices['full',t]['v15']),
                         switch_leader=int(leaders('full',t)!=leaders('pre08',t)),
                         max_shift=max(abs(a[c]-b[c]) for c in BY_NAME))
                for c in BY_NAME:
                    row['sign_switch_'+c]=int(sign(a[c])*sign(b[c])==-1)
                yield row
        else:
            raise KeyError(name)

    keys={'kernel':['offset'],'curve':['birth'],'channels':['baseline','start'],
          'masks':['baseline','start'],'summary':['baseline','sample','channel'],'reference':['start']}
    totals=[]
    for file,columns in keys.items():
        expected=list(expectation(file))
        actual=rows(folder,file)
        left=index([{k:str(x) if k in columns else x for k,x in row.items()} for row in expected],columns)
        right=index(actual,columns)
        assert left.keys()==right.keys(),file
        count=numeric=0
        error=D(0)
        for key,proposed in left.items():
            record=right[key]
            assert record.keys()==proposed.keys(),(file,key,record.keys(),proposed.keys())
            for field,value in proposed.items():
                reported=record[field]
                if isinstance(value,D):
                    dev=abs(value-D(reported))
                    assert dev<=PRINT_TOL,(file,key,field,value,reported)
                    error=max(error,dev)
                    numeric+=1
                else:
                    assert str(value)==reported,(file,key,field,value,reported)
                count+=1
        totals.append((file,len(actual),count,numeric,error))
    return totals

def report(folder):
    result=run(folder)
    print('file,rows,fields_checked,decimal_fields,max_abs_difference')
    for file,n,count,numeric,error in result:
        print(f'{file},{n},{count},{numeric},{error}')
    print('all',sum(v[1] for v in result),sum(v[2] for v in result),sum(v[3] for v in result),
          max(v[-1] for v in result),sep=',')

if __name__=='__main__':
    import sys
    if not __debug__: raise RuntimeError('Assertions required')
    report(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parent)
