"""Regenerate the added results and plotting tables without network or packages."""
from pathlib import Path
import csv
from itertools import combinations, product
from fractions import Fraction as R
from dataclasses import replace

from algebra import (ZERO, ONE, YEAR, Q, CARE, CASH, BASE, FAIL, K, Values,
                     loss, unique_rows, reduced)
from allocation import (FLOOR, BREAK, OPEN, SWITCH, X, Y, cap_mix, shape, two_states,
                        finite, uniform, game, bound)
from incidence import reach, pass_through, maximin_row, local_slice

ROOT=Path(__file__).resolve().parent
VALUES=(ZERO,R(1,2),ONE,R(2))


def fmt(v):
    if isinstance(v,(R,float)):
        return f'{float(v):.12f}'
    return v


def dump(file,rows,plot=False):
    folder=ROOT/('figures' if plot else 'results')
    folder.mkdir(exist_ok=True)
    rows=list(rows)
    cols=list(rows[0])
    with (folder/(file+('.dat' if plot else '.csv'))).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,cols,delimiter=' ' if plot else ',',lineterminator='\n')
        w.writeheader()
        for row in rows:
            assert list(row)==cols
            w.writerow({k:fmt(v) for k,v in row.items()})


def encode(plan):
    return '|'.join(str(k)+'='+str(w) for k,w in sorted(plan.items()))


def decision(name,rows,all_rows=None):
    u,lb,ub=uniform(rows)
    val,plan,dual=game(rows)
    all_rows=rows if all_rows is None else all_rows
    assert bound(all_rows,u)==ub and val<=ub
    assert max(sum(w*p(x) for x,w in plan.items()) for p in all_rows.values())==val
    return dict(name=name,u=u,uniform=ub,cash=bound(all_rows,ZERO),care=bound(all_rows,ONE),
                district=val,mean=sum(x*w for x,w in plan.items()),
                worst_local=max(bound(all_rows,x) for x in plan),u_exact=str(u),
                lower_exact=str(lb),upper_exact=str(ub),district_exact=str(val),
                plan_exact=encode(plan),dual_exact=encode(dual))


def main_scenarios():
    for s,w in product((False,True),VALUES):
        name=('pool_' if s else 'monthly_')+str(w)
        yield decision(name,reduced(BASE,Values(w),s),unique_rows(BASE,Values(w),s))
    for name,vals,cases in [
        ('rejected_twice_gap',Values(ZERO,R(2)),BASE),
        ('rejected_twice_unit',Values(ONE,R(2)),BASE),
        ('loss_twice_unit',Values(lost=R(2)),BASE),
        ('failed_gap',Values(ZERO),BASE+FAIL),
        ('failed_unit',Values(),BASE+FAIL),
        ('access_interval',(Values(ZERO),Values(R(2))),BASE),
        ('idle_unit',Values(),BASE+tuple(replace(z,v=ZERO) for z in BASE)),
        ('no_displacement',Values(),tuple(z for z in BASE if not z.delta))]:
        yield decision(name,reduced(cases,vals),unique_rows(cases,vals))


def incidence_rows():
    for t in (ZERO,R(1,4),R(1,2),ONE):
        rows={i:pass_through(z,t) for i,z in enumerate(BASE)}
        d=decision('pass_'+str(t),rows)
        u=d['u']
        yield dict(**d,worst_gain=min(p.gain(u) for p in rows.values()),
                   best_state_oracle=max(p.best for p in rows.values()))


def floors():
    for name,cases in [('base',BASE),('add_failure',BASE+FAIL)]:
        rows={i:maximin_row(z) for i,z in enumerate(cases)}
        u,lb,ub=uniform(rows)
        robust,_,_=uniform(reduced(cases))
        val,plan,_=game(rows)
        yield dict(name=name,u=u,minimum_gain=-ub,district_gain=-val,
                   maximin_plan=encode(plan),regret_choice=robust,
                   regret_choice_minimum=-bound(rows,robust),
                   min_oracle=min(loss(z).best for z in cases))


def signals():
    fields=('c','m','v','h','delta','rho')
    for n in (1,2):
        for labels in combinations(fields,n):
            groups={}
            for i,z in enumerate(BASE):
                key=tuple(getattr(z,k) for k in labels)
                groups.setdefault(key,[]).append(z)
            pu=pm=ZERO
            choices=[]
            for key,cases in sorted(groups.items()):
                # Exact guarantee over these finite cells only.
                rows=reduced(tuple(cases))
                u,lb,ub=uniform(rows)
                val,_,_=game(rows)
                pu=max(pu,ub)
                pm=max(pm,val)
                choices.append(','.join(a+'='+str(b) for a,b in zip(labels,key))+' -> '+fmt(u))
            yield dict(signal='+'.join(labels),uniform=pu,district=pm,u_by_cell='|'.join(choices))


def caps():
    for L in sorted({FLOOR,BREAK,OPEN}|{R(i,100) for i in range(28,94)}):
        high,p,lb,ub,y,outer=cap_mix(L)
        yield dict(limit=L,high=high,p_high=p,mean=p*high+(1-p)*K,
                   regret=ub,weight_X=y,limit_exact=str(L),high_exact=str(high),
                   p_exact=str(p),weight_exact=str(y),outer_exact=str(outer),
                   lower_exact=str(lb),upper_exact=str(ub))


def counts():
    for n in range(1,21):
        val,h,i,j,u,low,vertex,hv,iv,jv=finite(n)
        yield dict(n=n,n_cash=h,n_knot=i,n_care=j,last=u,
                   regret=val,vertex=vertex,vertex_cash=hv,vertex_knot=iv,
                   vertex_care=jv,last_exact=str(u),lower_exact=str(low),
                   upper_exact=str(val),relaxed=cap_mix(OPEN)[3])


def allocations():
    for i,z in enumerate(BASE+FAIL):
        for u in (ZERO,K,ONE):
            p=loss(z)
            D,lo,hi=reach(z,u)
            yield dict(id=i,c=z.c,m=z.m,v=z.v,h=z.h,displaced_share=z.delta,
                       rho=z.rho,s=z.s,false_positive=z.f,u=u,knot=z.knot,
                       no_payment_or_waiver=D,no_assistance_low=lo,
                       no_assistance_high=hi,booked=YEAR*CARE*z.r*u,
                       waived=YEAR*z.old*u,new=YEAR*z.new*u,lost=YEAR*z.new*u*z.delta,
                       transfer=YEAR*CASH*z.r*(1-u),
                       gap_relief=loss(z,Values(ZERO)).gain(u),
                       value=p.gain(u),oracle=p.best,regret=p(u),
                       loss_twice=loss(z,Values(lost=R(2))).gain(u))


def checks():
    z=BASE[60]
    immediate=replace(z,m=ONE)
    no=Values(ZERO)
    priority=Values(ZERO,R(2))
    for name,a,weights in [('late',z,no),('now',immediate,no),
                           ('priority',immediate,priority)]:
        p=loss(a,weights)
        for key,u in [('cash',ZERO),('common_k',K),('care',ONE)]:
            yield dict(check=name+'_'+key,value=p.gain(u))
        yield dict(check=name+'_spread',value=p.gain(0)*(1-K)+K*p.gain(1))
    # Construct failure of corner sufficiency when quick payment is excluded.
    low=BASE[17]
    assert low.m==R(1,2) and low.h==R(1,4)
    middle=replace(low,c=low.c*low.m/low.flow)
    for name,a in [('low',low),('middle',middle),('high',replace(low,c=ONE))]:
        yield dict(check='fixed_wait_r_'+name,value=a.r)
        yield dict(check='fixed_wait_care_regret_'+name,value=loss(a,no)(ONE))
    yield dict(check='eta',value=FLOOR/OPEN)
    yield dict(check='cap_switch_share',value=SWITCH)
    yield dict(check='cap_break',value=BREAK)
    yield dict(check='max_rejected_replacement',value=max((1-z.rho)*z.old for z in BASE))
    yield dict(check='min_unwaived_all_care',value=min(Q-z.old for z in BASE))
    yield dict(check='max_unwaived_all_care',value=max(Q-z.old for z in BASE))


def make():
    assert shape()
    dump('dominance',(dict(id=i,weight_X=str(w),left_min=str(a),right_min=str(b))
                      for i,w,a,b in two_states()))
    dump('scenarios',main_scenarios())
    dump('incidence',incidence_rows())
    dump('minimum_gain',floors())
    dump('signals',signals())
    dump('ledger',allocations())
    dump('checks',checks())
    dump('ceilings',caps())
    dump('counts',counts())
    dump('local_slices',(dict(eta=e,mass_care=local_slice(e)[0],regret=local_slice(e)[1])
                         for e in sorted({FLOOR/OPEN}|{R(i,100) for i in range(101)})))
    step=sorted({K,SWITCH}|{R(i,200) for i in range(201)})
    dump('curves',(dict(u=u,early=loss(BASE[44],Values(ZERO)).gain(u),
                        late=loss(BASE[60],Values(ZERO)).gain(u),
                        x=X(u),y=Y(u),worst=max(X(u),Y(u))) for u in step),True)
    dump('ceiling',({k:r[k] for k in ('limit','regret','mean')} for r in caps()),True)
    dump('districts',({k:r[k] for k in ('n','regret','vertex','relaxed')} for r in counts()),True)
    from information import curve, vertex_table, verify
    assert verify()
    dump('alarm_vertices',vertex_table())
    dump('alarm',curve())
    dump('alarm',({k:r[k] for k in ('error','regret','common')} for r in curve()),True)
    # Separate source arithmetic. No data above depend on these published cells.
    from source_audit import contrasts,reconstruct
    dump('contrasts',contrasts())
    dump('denominators',(dict(key=k,value=v) for k,v in reconstruct().items()))


if __name__=='__main__':
    make()
