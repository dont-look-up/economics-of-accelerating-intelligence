"""F2 excerpt of the joint referee script. Only the relative input path changed."""
from decimal import Decimal as D, getcontext
from itertools import product, permutations
from pathlib import Path
import csv
getcontext().prec=40
BASE=Path(__file__).resolve().parent.parent

def read(path):
    with (BASE/path).open() as fp:
        return list(csv.DictReader(fp))

def close(a,b):
    if abs(D(a)-D(b))>D("0.000000000501"):
        raise ValueError((a,b))

def income():
    wage=[D(v)/100 for v in (8,13,19,25,35)]
    assignments=list(permutations(range(5)))
    rows=read('synthetic_income.csv')
    assert len(rows)==54
    counter=ties=positive=negative=ambiguous=0
    for r in rows:
        m,e,l,b=[D(r[k]) for k in ('markup','elasticity','payout','budget')]
        prices=m*D('.55')
        scale=prices**(-e-b)
        margin=prices-D('.55')
        group=[D('.004')*(a+l*d) for a,d in zip([0,0,3,7,90],[0,5,15,30,50])]
        cash0=D('.8')+D('.2')*sum(group)
        cash1=D('.42')+margin*sum(group)
        q=prices**(-e)
        gni=D('.42')+margin*D('.8')
        for field,v in [('real_gdp_pct',q*D('.87')),('nominal_gni_pct',q*gni/D('.96')),
                        ('real_cash_pct',scale*cash1/cash0),('wage_real_pct',scale*D('.42')/D('.8'))]:
            close(r[field],100*(v-1))
        assert prices>=b*cash1
        close((prices-b*cash1)-(D('.13')+(1-b)*cash1)-D('.2')*margin,
              D('.40')*(1-l)*margin)
        results=[]
        for a in assignments+[None]:
            port=[group[t] for t in a] if a else [sum(group)/5]*5
            v0=[D('.8')*w+D('.2')*g for w,g in zip(wage,port)]
            v1=[scale*(D('.42')*w+margin*g) for w,g in zip(wage,port)]
            close(sum(v1),scale*cash1)
            close(sum(v0),cash0)
            ties+=v0.count(min(v0))>1
            j=v0.index(min(v0))
            results.append((100*(sorted(v1)[2]/sorted(v0)[2]-1),100*(min(v1)/min(v0)-1),
                            100*(v1[j]/v0[j]-1),sum(y<x for x,y in zip(v0,v1))))
        for field,values in zip(('median','bottom','initial_low','losses'),zip(*results)):
            s=values[:-1]
            for key,number in zip(('min','max','sorted','reverse','equal'),(min(s),max(s),s[0],s[-1],values[-1])):
                close(r[field+'_'+key],number)
        for k,side in [('low','min'),('high','max')]:
            idx=assignments.index(tuple(int(i)-1 for i in r['witness_'+k]))
            close(results[idx][0],r['median_'+side])
        lo,hi=D(r['median_min']),D(r['median_max'])
        positive+=lo>0
        negative+=hi<0
        ambiguous+=lo<=0<=hi
        counter+=(D(r['real_gdp_pct'])>0 and hi<0)
    print('F2: rows, ties for initial minimum, always +, always -, straddling, real GDP up with strictly negative maximum median',len(rows),ties,positive,negative,ambiguous,counter)
    rates=[34,78,95]
    vals=[D('81.5'),D('217.4'),D('2138.2')]
    wc=[D('.5'),D('.4'),D('.1')]
    totals=[w*v*f/100 for w,v,f in zip(wc,vals,rates)]
    print('stock sums and portions',sum(totals),[float(v/sum(totals)) for v in totals])
    print('aggregate HFCS excluded if each income bin has 10% exposed, pp:',sum(D(w)*max(0,D('10')-D(h))/100 for w,h in zip([20,20,20,20,10,10],['3','4.2','8','13.8','19.2','31.7'])))


if __name__ == '__main__':
    income()
