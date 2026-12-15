"""Update the level of each frozen shape with the same short history."""
from __future__ import annotations
from math import fsum
from pathlib import Path
import argparse
from data import inputs,panel,lag,dates,save
from shapes import raw,smooth,shape
from pressure import mean,terms,partitions

MODELS=('level','cap','q1','q4','q16')
CLOCKS={'paired':(0,0),'both_two':(2,2),'ratio_two':(2,0)}


def weight(x,w):
    if w is None or not w.c: return 1.
    if w.q is None: return min(1.,x/w.c)
    return shape(w.c/x,w.q)


def scale(history,weights,loss):
    assert history and len(history)==len(weights)
    if loss=='flow':
        a=sum(r.hits for r in history)/fsum(r.risk*v for r,v in zip(history,weights))
    elif loss=='lad':
        total=fsum(weights)
        pairs=sorted((r.y/v,v) for r,v in zip(history,weights))
        z=0.
        for a,v in pairs:
            z+=v
            if z>=total/2: break
    else: raise ValueError(loss)
    return min(a,1.),int(a>1.)


def all_scores(rows,year,keep,history,clock,loss,models):
    dx,dp=CLOCKS[clock]
    info={r.t:r for r in rows}
    scored=[]
    miss=[]
    for date in keep:
        back=[lag(date,k+dp) for k in range(1,history+1)]
        pressure=[lag(d,dx) for d in back]
        if any(s not in info for s in [lag(date,dx)]+back+pressure):
            miss.append(date)
            continue
        y=[info[s] for s in back]
        w={'t':date,'p':info[date].y}
        for model in MODELS:
            u=models[model]
            old=[weight(info[m].x,u) for m in pressure]
            a,c=scale(y,old,loss)
            w[model]=a*weight(info[lag(date,dx)].x,u)
            w['clip'+model]=c
            w['static'+model]=u.predict(info[date].x) if u else models['base']
            assert 0<=w[model]<=1
        if loss=='flow':
            assert abs(w['level']-sum(t.hits for t in y)/sum(t.risk for t in y))<1e-12
        else:
            assert w['level']==sorted(r.y for r in y)[(history-1)//2]
        scored.append(w)
    return scored,miss


def report(rows,where):
    detail=[]
    records=[]
    matched=[]
    sensitivity=[]
    exclusions=[]
    for year in (2007,2019):
        train=[r for r in rows if int(r.t[:4])<=year]
        test=[r.t for r in rows if int(r.t[:4])>year]
        models={f'q{q}':smooth(train,q) for q in (1,4,16)}
        models.update(level=None,cap=raw(train)['cap'],
                      base=sum(r.hits for r in train)/sum(r.risk for r in train))
        for history in (3,12):
            for loss in ('flow','lad'):
                tab={}
                for clock in CLOCKS:
                    sample,missing=all_scores(rows,year,test,history,clock,loss,models)
                    tab[clock]=sample
                    exclusions.append((year,history,loss,clock,len(test),len(sample),'|'.join(missing)))
                    if history==3 and clock=='paired' and loss=='flow':
                        detail.extend([year,w['t'],w['p']]+[w[k] for k in MODELS] for w in sample)
                eligible=set.intersection(*({r['t'] for r in vals} for vals in tab.values()))
                for clock,trial in tab.items():
                    for restriction in ('own','shared'):
                        pool=trial if restriction=='own' else [r for r in trial if r['t'] in eligible]
                        key=(year,history,loss,clock,restriction)
                        byyear=sorted(set(w['t'][:4] for w in pool))
                        for model in MODELS:
                            changes=[]
                            cuts=[]
                            for period,take in partitions(pool,year):
                                if not take:
                                    records.append((*key,model,period,0,*([None]*10)))
                                    if period not in ('all','ex2020_21'): changes.append(None)
                                    continue
                                _,mae,rmse,peak=terms(take,model)
                                ref=terms(take,'level')[1]
                                frozen=terms(take,'static'+model)[1]
                                f0=terms(take,'staticlevel')[1]
                                # Frozen gap + relative gain from updating each arm = adaptive gap.
                                assert abs((frozen-f0)+(mae-frozen)-(ref-f0)-(mae-ref))<1e-12
                                if period not in ('all','ex2020_21'): changes.append(mae-ref)
                                count=sum(r['clip'+model] for r in take)
                                records.append((*key,model,period,len(take),mae,rmse,peak,count,
                                                ref,mae-ref,frozen,frozen-f0,mae-frozen,ref-f0))
                            for y in byyear:
                                keep=[r for r in pool if r['t'][:4]!=y]
                                cuts.append(terms(keep,model)[1]-terms(keep,'level')[1])
                            gaps=[d for d in changes if d is not None]
                            good=sum(d<-1e-8 for d in gaps)
                            accepted=int(good==len(changes) and max(cuts)<-1e-8)
                            sensitivity.append((*key,model,len(pool),len(changes),len(gaps),good,
                                                len(cuts),sum(d<-1e-8 for d in cuts),
                                                min(cuts),max(cuts),accepted))
                    usual={r['t']:r for r in tab['paired']}
                    common=[x for x in trial if x['t'] in eligible]
                    now=[usual[x['t']] for x in common]
                    for model in MODELS:
                        for rule,opts in (('matched',common),('own',trial)):
                            gap=terms(opts,model)[1]-terms(opts,'level')[1]
                            base=terms(now,model)[1]-terms(now,'level')[1]
                            matched.append((year,history,loss,clock,rule,model,len(opts),
                                            len(now),gap,base,gap-base))
    save(where,'timed','through date p '+' '.join(MODELS),detail)
    head='through months loss lag sample law '
    save(where,'updates',head+'phase n mae rmse maximum clipped average gap fixed fixed_gap updating update_base',records)
    save(where,'delayed','through months loss lag sample law n matched gap on_time change',matched)
    save(where,'adaptive_decisions',head+'n phases available gains deletions wins low high pass',sensitivity)
    save(where,'outages','through months loss lag tests kept missing',exclusions)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    report(panel(*inputs())[0],p.parse_args().output)
