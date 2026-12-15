"""Reconcile selected reported financing figures. All arithmetic is local."""
import argparse
import csv
from decimal import Decimal as D
from pathlib import Path

HERE=Path(__file__).resolve().parent/'financing'
VINTAGES={'U1':('March','April','October'),
          'S1':('2025-26_budget','2025-26_revised','2026-27_plan'),
          'B1':('Dec_2025',)}
UNITS={'U1':'GBP bn','S1':'ZAR mn','B1':'percent'}
HALF={'U1':D('.05'),'S1':D('.5'),'B1':D('.05')}
ROWS={
'U1':[
    ('gross','central_cash gilt_due sukuk_due prior_purchases adjustment'),
    ('remit','gross -savings -green -other'),
    ('remit','gilts bills_net')],
'S1':[
    ('redeem','dom_due fx_due'),
    ('need','balance redeem eskom gfecra_net'),
    ('balances','cash misc'),
    ('funded','short long external balances'),
    ('funded','-need')]
}


def read():
    data={}
    with (HERE/'inputs.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            s,v=r['source'],r['vintage']
            assert v in VINTAGES[s] and r['unit']==UNITS[s]
            row=data.setdefault((s,v),{})
            assert r['item'] not in row
            if r['entry']=='dash':
                assert (s,v,r['item'],r['amount'])==('S1','2026-27_plan','eskom','0')
            else:
                assert r['entry']=='reported'
            row[r['item']]=D(r['amount'])
    assert len(data)==7 and sum(map(len,data.values()))==80
    return data


def split_bounds(x,y,total=100):
    """x outside y given their marginal shares on a common total."""
    if not 0<=x<=total or not 0<=y<=total:
        raise ValueError('inadmissible shares')
    return max(0,x-y),min(x,total-y)


def identities(data):
    for s,tests in ROWS.items():
        for v in VINTAGES[s]:
            a=data[s,v]
            for target,terms in tests:
                args=terms.split()
                value=sum(-a[t[1:]] if t.startswith('-') else a[t] for t in args)
                # A published dash treated as an exact zero receives no rounding allowance.
                count=1+len(args)-int(v=='2026-27_plan' and 'eskom' in args)
                allowed=HALF[s]*count
                residual=a[target]-value
                yield (s,v,UNITS[s],target,terms,a[target],value,residual,allowed,
                       'ok' if abs(residual)<=allowed else 'check')


def joint_rows(data):
    """Feasibility witnesses for repeated rounded totals, on these two trees only."""
    for s,tests in ROWS.items():
        root='remit' if s=='U1' else 'funded'
        kids={}
        for label,terms in tests:
            kids.setdefault(label,[]).append([(term.lstrip('-'),-1 if term.startswith('-') else 1)
                                             for term in terms.split()])
        for v in VINTAGES[s]:
            values=data[s,v]
            widths={k:HALF[s]*D('.98') for k in values}
            if v=='2026-27_plan': widths['eskom']=D(0)
            limits={}
            def interval(node):
                assert node not in limits
                lo,hi=values[node]-widths[node],values[node]+widths[node]
                for group in kids.get(node,[]):
                    spans=[sorted(sign*w for w in interval(term)) for term,sign in group]
                    lo=max(lo,sum(i for i,j in spans))
                    hi=min(hi,sum(j for i,j in spans))
                if lo>hi: raise ArithmeticError((s,v,node,lo,hi))
                limits[node]=(lo,hi)
                return limits[node]
            witness={}
            def allocate(node,value):
                lo,hi=limits[node]
                assert node not in witness and lo<=value<=hi
                witness[node]=value
                for group in kids.get(node,[]):
                    spans=[sorted(sign*w for w in limits[term]) for term,sign in group]
                    rest=value-sum(i for i,j in spans)
                    for (term,sign),(left,right) in zip(group,spans):
                        take=min(rest,right-left)
                        allocate(term,(left+take)*sign)
                        rest-=take
                    assert rest==0
            a,b=interval(root)
            allocate(root,(a+b)/2)
            assert set(witness)==set(values)
            for item,reported in values.items():
                v0=witness[item]
                assert abs(v0-reported)<=widths[item]
                yield s,v,UNITS[s],item,reported,v0,v0-reported,widths[item]


def write(out,name,head,rows):
    with (out/name).open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(head.split())
        writer.writerows(rows)


def run(out):
    data=read()
    out.mkdir(exist_ok=True,parents=True)
    checks=list(identities(data))
    write(out,'checks.csv','source vintage unit target signed_terms reported rebuilt residual allowance test',checks)
    witness=list(joint_rows(data))
    write(out,'witness.csv','source vintage unit item reported example change max_abs',witness)
    grouped={}
    for s,v,_,item,_,n,_,_ in witness:
        grouped.setdefault((s,v),{})[item]=n
    assert all(r[7]==0 for r in identities(grouped))
    revisions=[]
    for s,start,end in [('U1','April','October'),('S1','2025-26_budget','2025-26_revised')]:
        for item,n0 in data[s,start].items():
            n1=data[s,end][item]
            revisions.append((s,start,end,item,UNITS[s],n0,n1,n1-n0))
    write(out,'revisions.csv','source from to item unit initial end revision',revisions)
    shares=data['B1','Dec_2025']
    x,y=shares['floating'],shares['next12']
    d=HALF['B1']
    rows=[('reported',*split_bounds(x,y)),('allow_rounding',split_bounds(x-d,y+d)[0],
                                             split_bounds(x+d,y-d)[1])]
    write(out,'float_after_year.csv','basis low_percent high_percent',rows)
    errors=[r for r in checks if r[-1]!='ok']
    if errors: raise ArithmeticError(errors)
    print('Financing identities',len(checks),'within allowances,',
          sum(r[7]!=0 for r in checks),'nonzero residuals')


if __name__=='__main__':
    if not __debug__: raise RuntimeError('Enable assertions')
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=HERE)
    run(cli.parse_args().out)
