"""Construct additive hypothetical ledgers. Never replace the published BSP observations."""
from fractions import Fraction as Q
from math import floor
from geography import read
from durations import number,emit
from services import aggregate

def run(data,dest):
    source=list(read(data/'philippines.csv'))
    categories=['contact','transcription','animation','software','other']
    years=[2012,2013]
    raw={(int(row['year']),row['category']):row for row in source}
    values={}
    for t in years:
        for c in categories+['industry']:
            obs=raw[t,c]
            x=Q(obs['usa_m'].replace('-','0'))
            e=Q(obs['exports_m'])
            y=Q(obs['revenue_m'])
            n=Q(obs['persons'])
            u,b,z=x,e,y
            if t==2012 and c in categories:
                if c!='animation': u-=Q(1,4)
                if c!='transcription': z+=Q(1,4)
            if t==2013 and c in categories:
                b-=Q(1,5)
            assert max(abs(x-u),abs(e-b),abs(y-z))<Q(1,2)
            assert 0<=u<=b<=z and u<z and n>0
            values[t,c]=(n,u,z,b)
        total=values[t,'industry']
        for i in range(4):
            assert total[i]==sum(values[t,c][i] for c in categories)
        assert abs(100*total[1]/total[3]-Q(raw[t,'industry']['us_export_pct']))<Q(1,20)
    def amount(c,t,r):
        n,x,y,_=values[t,c]
        return n*x/(x+r*(y-x))
    def a(t,r):
        return sum(amount(c,t,r) for c in categories)
    def change(r):
        return a(2013,r)-a(2012,r)
    def bisect(fn):
        left,right=Q(1),Q(2)
        assert fn(left)>0>fn(right)
        for _ in range(60):
            m=(left+right)/2
            if fn(m)>0: left=m
            else: right=m
        return right
    pairs=[[values[t,c][:3] for t in years] for c in categories]
    first=bisect(lambda k:aggregate(pairs,float(k))['stable_min'])
    second=bisect(change)
    outer=next(Q(row['break_even']) for row in read(dest/'bsp_thresholds.csv')
        if (row['basis'],row['measure'],row['rule'])==('categories','adverse','stable'))
    below=Q(floor(outer*1000),1000)
    above=Q(floor(second*1000)+1,1000)
    assert below<outer<first<=second<above and change(above)<0
    emit(dest,'bsp_bracket',[dict(outer_box=number(outer),ledger_categories=number(first),
        ledger_common=number(second),outward_low=number(below),outward_high=number(above),
        feasible_change=number(change(above)))])
    cells=[]; results=[]
    for ratio in [Q(1,2),Q(1),above,Q(2)]:
        implied=[]
        for t in years:
            h=a(t,ratio)
            for c in categories+['industry']:
                n,x,y,e=values[t,c]
                assigned=amount(c,t,ratio)
                if x:
                    assert x*(n-assigned)/((y-x)*assigned)==ratio
                else:
                    assert assigned==0 and t==2012 and c=='animation'
                cells.append(dict(r=str(ratio),year=t,category=c,persons=str(n),
                    usa_m=str(x),exports_m=str(e),revenue_m=str(y),
                    assigned_exact=str(assigned),assigned=number(assigned)))
            n,x,y,e=values[t,'industry']
            implied.append(x*(n-h)/((y-x)*h))
            assert amount('industry',t,implied[-1])==h
        results.append(dict(r=str(ratio),category_start=number(a(2012,ratio)),
            category_end=number(a(2013,ratio)),category_change=number(change(ratio)),
            national_change=number(amount('industry',2013,ratio)-amount('industry',2012,ratio)),
            national_r_2012=number(implied[0]),national_r_2013=number(implied[1]),
            national_r_change=number(implied[1]-implied[0])))
    assert change(Q(1,2))>0>change(Q(2))
    emit(dest,'bsp_ledger',cells)
    emit(dest,'bsp_witness',results)
