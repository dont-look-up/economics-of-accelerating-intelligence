"""Run python3 network.py. Inputs from RBI. All conditional calculations exact."""
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
BASE=Path(__file__).resolve().parent
def read(name):
    with (BASE/name).open() as f:
        return list(csv.DictReader(f))

def save(name,rows):
    with (BASE/name).open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        wr.writeheader()
        for row in rows:
            wr.writerow({k:f"{float(v):.8f}" if isinstance(v,F) else v for k,v in row.items()})

def source(row):
    d={k:F(v) for k,v in row.items() if k not in ('period','unit')}
    d['combined']=d['US']+d['UK']
    d['rest']=d['total']-d['combined']
    d['nonBPO']=d['total']-d['BPO']
    d['imputed_bpo']=d['BPO']-d['respondent_bpo']
    d['imputed_total']=d['total']-d['respondent_total']
    return d

def interval(t,*a):
    return max(F(0),sum(a)-(len(a)-1)*t),min(a)

def historical():
    obs=read('margins.csv')
    levels=[];bounds=[]
    for unit in ('INR_crore','USD_bn'):
        a,b=[source(r) for r in obs if r['unit']==unit]
        for k in a:
            levels.append(dict(unit=unit,item=k,initial=a[k],final=b[k],change=b[k]-a[k],
                growth_pct=100*(b[k]-a[k])/a[k],share_total_change_pct=100*(b[k]-a[k])/(b['total']-a['total'])))
        for j,h in product(('US','UK','combined','rest'),('BPO','offsite','mode1','computer+offsite')):
            (l,u),(v,w)=[interval(y['total'],y[j],*(y[g] for g in h.split('+'))) for y in (a,b)]
            bounds.append(dict(unit=unit,buyer=j,classification=h,old_lo=l,old_hi=u,new_lo=v,new_hi=w,
                               min_change=v-u,max_change=w-l))
    save('growth.csv',levels);save('bounds.csv',bounds)
    rows=read('affiliate.csv')
    save('affiliate_derived.csv',[dict(host=r['host'],local_share_pct=100*F(r['local'])/F(rows[-1]['local']),
           reverse_share_pct=100*F(r['reverse_to_India'])/F(rows[-1]['reverse_to_India'])) for r in rows])
    return source(obs[1])

buyers=('US','UK','rest')
quantity={'diffusion':(125,120,115),'dominance':(65,110,130)}
def allocation(d,q,cap,high):
    x=[F(0)]*3
    remain=d['BPO']
    for i in sorted(range(3),key=q.__getitem__,reverse=high):
        x[i]=min(remain,cap*d[buyers[i]])
        remain-=x[i]
    if remain>0: raise ValueError('infeasible cap')
    return tuple(z/d['BPO'] for z in x)

# All streams per 100 original BPO. Nonresident supplier profits go to US owners.
def ledger(s,q,fee,margin,owner,theta,base=False):
    s=tuple(map(F,s))
    if base:q=(100,)*3;fee=0
    p,w=(100,60) if base else (95,42)
    vol=sum(a*b for a,b in zip(s,q))/100
    spent=[a*b*p/100 for a,b in zip(s,q)]
    profit=vol*(p-w-10-fee)
    service=vol*fee
    rent=margin*service
    wages=vol*w
    india=wages+owner*profit+theta*rent
    usa=(1-owner)*profit+(1-theta)*rent
    legacy=10*vol
    provider_labor=service-rent
    assert min(profit,service,rent,india,usa,provider_labor)>=0
    assert sum(spent)==india+usa+legacy+provider_labor
    return dict(order_factor=vol,paid_US=spent[0],paid_UK=spent[1],paid_rest=spent[2],
        gross_sales=sum(spent),legacy=legacy,india_wages=wages,india_firm_profit=profit,fee_flow=service,
        upstream_labor=provider_labor,upstream_profit=rent,india_resident=india,us_equity=usa,
        net_US=usa-spent[0],net_UK=-spent[1],net_rest=legacy+provider_labor-spent[2])

def simulate(d):
    rows=[];sens=[]
    for name,fee,c,mu,own in product(quantity,(8,20),(30,40,60,100),(30,60,90),(50,100)):
        q=quantity[name]
        cap,margin,owner=map(lambda a:F(a,100),(c,mu,own))
        for sort in ('lo','common','hi'):
            s=tuple(d[j]/d['total'] for j in buyers) if sort=='common' else allocation(d,q,cap,sort=='hi')
            ini=ledger(s,q,fee,margin,owner,0,True)
            post=ledger(s,q,fee,margin,owner,0)
            delta=post['india_resident']-ini['india_resident']
            rr=post['upstream_profit']
            key=dict(demand=name,fee=fee,cap=cap,margin=margin,owner=owner,sort=sort)
            sens.append(dict(**key,order_factor=post['order_factor'],delta_wages=post['india_wages']-ini['india_wages'],
                delta_gross=post['gross_sales']-ini['gross_sales'],resident_theta0=delta,
                resident_theta1=delta+rr,break_even_theta=-delta/rr))
            if c==100 and mu==60 and own==100:
                for t in ('baseline',0,1):
                    line=ini if t=='baseline' else ledger(s,q,fee,margin,owner,t)
                    rows.append(dict(**key,stage_or_theta=t,US_BPO=s[0],UK_BPO=s[1],other_BPO=s[2],**line))
    save('sensitivity.csv',sens);save('ledger.csv',rows)
if __name__=='__main__':simulate(historical())
