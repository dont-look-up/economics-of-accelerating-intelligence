"""Run all dynamic experiments. Write reduced numerical panels and diagnostics."""
from __future__ import annotations

from batch import Params,SPAN,BASE,NAMED,ROOT,compile_model,cases,batch
from dataclasses import replace,asdict,astuple
from pathlib import Path
from itertools import product,combinations
from collections import Counter
from math import fsum,isfinite,log1p,exp
from tempfile import TemporaryDirectory
import csv
import argparse
import time
import lzma

DATES=(6,12,24,48,60,108,168,240,288)
METRICS=('W','incumbent','entrant','ordinary','first','diverted','repeats','missing','expansion',
         'effort','scale','alternative','new_tasks','match_bonus','dispersion','extra_hires',
         'capacity','W03','W07','inc03','inc07','foc03','foc07','impaired_hires','peak','Xpeak',
         'Bpeak','Bmin','U60','X60','B60','Uend','Xend','Bend')
NARROW=('W','incumbent','ordinary','peak','Bpeak','U60','repeats','effort','dispersion','scale','W03','W07')
PARTS=('mass','repeat_part','composition','mismatch','new_pool','capacity_target','new_tasks_adj','bonus')
KEEP=('W','incumbent','ordinary','peak','Xpeak','U60','Bpeak','W03','W07')
FACTORS=('D','B','h','beta','tau','w','duration','r','rho','eta')
STEPS=(1,4,8,16)


def fmt(v):
    if isinstance(v,float):
        assert isfinite(v)
        t=f'{v:.12f}'
        return '0' if t=='-0.000000000000' else t.rstrip('0').rstrip('.')
    return v


def dump(root,name,col,rows):
    path=root/name
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(col)
        for r in rows:
            assert len(r)==len(col),(name,r,col)
            out.writerow([fmt(x) for x in r])


def direction(v,band=1e-6):
    return 1 if v>band else -1 if v<-band else 0


def factorial():
    choices=((.03,.2),(.03,.12),(.125,.375),(0.,1.),(0.,6.),(1.,1.6),
             ((1.,0.),(.5,.12)),(0.,2.),(0.,2.),(0.,.06))
    out={}
    for bits in product((0,1),repeat=len(choices)):
        key=''.join(map(str,bits))
        d={k:choice[i] for k,choice,i in zip(FACTORS,choices,bits)}
        d['k'],d['z']=d.pop('duration')
        out[key]=replace(BASE,**d)
    return out


def rivals():
    d={}
    for B,D,h in product((.03,.06,.12),(.01,.1,.3),(.125,.25,.375)):
        d[f'size_{int(B*100)}_{int(D*100)}_{int(h*1000)}']=replace(BASE,B=B,D=D,h=h)
    for j in (0,1,2,4,16,64):
        d[f'curve_{j}']=replace(BASE,q=j)
    for w in ('reference','priority','combined','duration','repeat','scale','thick'):
        p=NAMED[w]
        d[w+'_cost']=replace(p,variant=1)
        d[w+'_heads']=replace(p,variant=2)
        if p.rho>0: d[w+'_onset']=replace(p,variant=3)
        d[w+'_common']=replace(p,w=1.,common=.6)
    for off,change in [('skill',{'k':1.,'z':0.}),('priority',{'w':1.}),('repeat',{'r':0.}),
                       ('scale',{'rho':0.}),('tasks',{'eta':0.}),('lag',{'tau':0.}),('track',{'beta':0.})]:
        d['omit_'+off]=replace(NAMED['combined'],**change)
    for j in (2,4,6,8):
        for name in ('reference','fixed','lag','instant'):
            d[f'small_{j}_{name}']=replace(NAMED[name],D=10.**(-j))
    for j in range(81):
        for base,name in ((BASE,'linear'),(NAMED['combined'],'all'),(NAMED['repeat'],'repeated')):
            d[f'rho_{name}_{j:02}']=replace(base,rho=j/20.)
    return d


def technical():
    cases={}
    for name,e,n,x in product(('reference','instant','duration','repeat','combined'),
                              (0.,1.,1.5,2.5),(0.,.003,.006),(0.,.5,1.)):
        # Expansion never displaces in this branch. Duplicate numerical paths are retained.
        label=f'tech_{name}_{int(10*e)}_{int(1000*n)}_{int(x*10)}'
        cases[label]=replace(NAMED[name],technical=1,epsilon=e,n=n,share=x)
    return cases


def both(ps):
    return {f'{k}_{T}':replace(p,T=T) for k,p in ps.items() for T in (12,60)}


def diff(a,b):
    return {k:a[k]-b[k] for k in a}


def parts(d,p):
    base=1.+p.beta
    return {'mass':2*(d['first']+d['diverted'])/(p.h*base),
            'repeat_part':2*d['repeats']/(p.h*base),
            'composition':-d['effort'],'mismatch':d['dispersion']/base,
            'new_pool':-d['scale']/base,'capacity_target':-d['alternative']/base,
            'new_tasks_adj':-d['new_tasks']/base,'bonus':-d['match_bonus']/base}


def max_err(a,b):
    return max(abs(a[k]-b[k]) for k in METRICS)


def run_grid(which,collection,exe,stage,where,fail_list):
    p=both(collection)
    first,_,gap=batch(exe,stage,p,4)
    fail_list.extend([which,k,4,reason] for k,reason in gap.items())
    outcome,_,gap=batch(exe,stage,p,8)
    fail_list.extend([which,k,8,reason] for k,reason in gap.items())
    # Refine when error or the coarse difference makes a W sign uncertain.
    def uncertain(key):
        f=key+'_12'
        s=key+'_60'
        if any(not d.get(i) for i in (f,s) for d in (first,outcome)): return True
        err=max(max_err(first[i],outcome[i]) for i in (f,s))
        gap=outcome[f]['W']-outcome[s]['W']
        delta=gap-(first[f]['W']-first[s]['W'])
        return err>2e-7 or (abs(gap)>1e-6 and abs(gap)-8*abs(delta)<=1e-6) or (
                abs(gap)<=1e-6 and abs(gap)+8*abs(delta)>=1e-6)
    components={}
    last=8
    for per in (16,32,64,128,256):
        todo={k:v for k,v in collection.items() if uncertain(k)}
        if not todo: break
        extra,_,g=batch(exe,stage,both(todo),per)
        fail_list.extend([which,k,per,reason] for k,reason in g.items())
        for k,v in extra.items():
            first[k]=outcome[k]
            outcome[k]=v
        last=per
    series=[]
    audits=[]
    path_stats=[]
    for k,setting in collection.items():
        f=k+'_12'
        s=k+'_60'
        if not outcome[f] or not outcome[s]:
            fail_list.append([which,k,last,'pair failure'])
            continue
        a,b=outcome[f],outcome[s]
        dur=int(a['steps'])
        assert dur==int(b['steps'])
        delta=diff(a,b)
        decomposition=parts(delta,setting)
        assert abs(sum(decomposition.values())-delta['W'])<2e-9
        err=max(max_err(first[v],outcome[v]) for v in (f,s))
        wagap=abs(delta['W']-first[f]['W']+first[s]['W'])
        same=direction(delta['W'])==direction(first[f]['W']-first[s]['W'])
        if uncertain(k): fail_list.append([which,k,dur,'accuracy review'])
        components[k]=delta
        for v in (f,s):
            t=outcome[v]
            path_stats.append((v,int(t['T']),dur,*(t[x] for x in NARROW),int(t['tail_end']),
                               t['tail_bound'],t['identity']))
        audits.append([k,dur,err,wagap,int(same),int(uncertain(k))])
        extra=(setting.epsilon,setting.n,setting.share) if setting.technical else ()
        series.append((k,*extra,*[delta[x] for x in NARROW],
                       *[decomposition[x] for x in PARTS],delta['entrant'],delta['first'],
                       delta['diverted'],delta['missing'],delta['capacity'],direction(delta['W'])))
    labels=('epsilon','retire','share') if which=='technical' else ()
    dump(where,which+'/pairs.csv',('case',*labels,*NARROW,*PARTS,'entrant','first','diverted',
                                  'missing','capacity','direction'),series)
    for j in range(0,len(path_stats),820):
        dump(where,which+f'/levels_{1+j//820}.csv',('case','T','steps',*NARROW,'stop','tail','identity'),
             path_stats[j:j+820])
    dump(where,which+'/precision.csv',('case','steps','max_change','W_change','same_sign','ambiguous'),audits)
    if which!='factorial':
        dump(where,which+'/settings.csv',('case',*asdict(BASE)),[(k,*astuple(v)) for k,v in collection.items()])
    if which=='factorial': block_effects(components,where)
    return components


def block_effects(d,where):
    profiles=[]
    if not d: raise ValueError('empty sweep')
    for key in KEEP:
        for i,factor in enumerate(FACTORS):
            a=[(r,r[:i]+'1'+r[i+1:]) for r in d if r[i]=='0']
            a=[(u,v) for u,v in a if v in d]
            effects=[d[v][key]-d[u][key] for u,v in a]
            states=Counter((direction(d[u][key]),direction(d[v][key])) for u,v in a)
            profiles.append((key,factor,len(a),min(effects),fsum(effects)/len(effects),max(effects),
                             sum(z<-1e-6 for z in effects),sum(z>1e-6 for z in effects),
                             states[-1,1],states[1,-1]))
    dump(where,'factorial/switches.csv',('metric','factor','pairs','min','equal_mean','max','down','up',
              'negative_to_positive','positive_to_negative'),profiles)
    signs=Counter(tuple(direction(row[k]) for k in ('W','incumbent','ordinary','peak','U60'))
                  for row in d.values())
    dump(where,'factorial/signs.csv',('total','incumbent','ordinary','peak','date60','n'),
         [(*k,n) for k,n in sorted(signs.items())])


def run_all(exe,stage,out,kinds):
    problems=[]
    for name,fun in [('factorial',factorial),('technical',technical),('rivals',rivals)]:
        if name not in kinds: continue
        start=time.time()
        d=run_grid(name,fun(),exe,stage,out,problems)
        print(name,len(d),Counter(direction(x['W']) for x in d.values()),
              'seconds',round(time.time()-start,2),'issues',len(problems),flush=True)
        dump(out,'issues.csv',('group','case','steps','issue'),problems)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('where',type=Path)
    p.add_argument('--kinds',nargs='+',default=['factorial','technical','rivals'])
    args=p.parse_args()
    with TemporaryDirectory() as temp:
        stage=Path(temp)
        exe=stage/'solver'
        compile_model(exe)
        run_all(exe,stage,args.where,args.kinds)
