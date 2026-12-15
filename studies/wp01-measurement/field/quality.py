"""Audit aggregate experimental summaries and stress tests. Python 3.10+."""
from argparse import ArgumentParser
from fractions import Fraction as Q
from itertools import product
import json
from math import exp, sqrt
from pathlib import Path
from statistics import NormalDist

from destinations import dump, load, EVENTS
from extensions import benefits

ROOT=Path(__file__).resolve().parent
H=json.loads((ROOT/'acceptance/inputs.json').read_text())['H01']
F=json.loads((ROOT/'survey/inputs.json').read_text())['F07']
T=json.loads((ROOT/'trials.json').read_text())
Z=1.96
ARMS=('GPT','overview')


def bonferroni(m):
    return NormalDist().inv_cdf(1-0.05/(2*m))


def counts(include_level):
    names=('control',)+ARMS
    t=T['H01_table2']
    # Include both endpoints when an exact half-unit tie occurs.
    n=[t[g][0] for g in names]
    eligible=[[i for i in range(j+1) if abs(Q(i,j)-Q(str(t[g][1])))<=Q(1,200)]
               for j,g in zip(n,names)]
    matches=[]
    for k in product(*eligible):
        p=[Q(i,j) for i,j in zip(k,n)]
        if include_level and abs(p[0]-Q(str(H['control_correct'])))>Q(1,2000):
            continue
        if any(abs(p[0]-w-Q(str(H[g][2])))>Q(1,2000) for g,w in zip(ARMS,p[1:])):
            continue
        matches.append(k)
    return matches


def audit():
    strict=counts(True)
    relaxed=counts(False)
    if strict or len(relaxed)!=1:
        raise ValueError('reconsider printed rounding conflict')
    n=[T['H01_table2'][name][0] for name in ('control',)+ARMS]
    N=sum(n)
    p=[k/j for k,j in zip(relaxed[0],n)]
    s=[sqrt(a*(1-a)*j/(j-1)) for a,j in zip(p,n)]
    var=[a*(1-a)/j for a,j in zip(p,n)]
    # A compatibility check only. The journal reports robust SEs.
    hc1=[sqrt((var[0]+b)*N/(N-3)) for b in var[1:]]
    for g,sd in zip(('control',)+ARMS,s):
        if abs(T['H01_table2'][g][2]-sd)>.005:
            raise ValueError('SD mismatch')
    if any(abs(H[name][3]-se)>.0005 for name,se in zip(ARMS,hc1)):
        raise ValueError('HC1 not compatible')
    for name in ARMS:
        if abs(H['control_seconds']-H[name][0]-T['H01_table2'][name][3])>.5:
            raise ValueError('time means')
    return dict(strict_nearest=strict,relax_control_level=relaxed[0],
                compatible_probability=p,binary_sample_SD=s,HC1_compatible=hc1)


def policies(error,target):
    if not 0<=target<=error<1 or error==0:
        raise ValueError('infeasible residual')
    return (error-target,1-target/error,1-target)


def screen(a,e0,e1,target,c,r,v):
    if min(c,r,v)<0:
        raise ValueError('negative cost')
    lo0,rnd0,hi0=policies(e0,target)
    lo1,rnd1,hi1=policies(e1,target)
    base=a-v-(e1-e0)*r
    return dict(required_base=base,ranked=base-c*(lo1-lo0),random=base-c*(rnd1-rnd0),
                informative_lo=base-c*(rnd1-lo0),informative_hi=base-c*(lo1-rnd0),
                unrestricted_lo=base-c*(hi1-lo0),unrestricted_hi=base-c*(lo1-hi0))


def detection():
    """Exact feasibility when only rho of checked errors can be fixed."""
    t=T['H01_table2']
    k=counts(False)[0]
    p=[Q(a,t[g][0]) for a,g in zip(k,('control',)+ARMS)]
    out=[]
    target=Q(1,10)
    for j,name in enumerate(ARMS,1):
        a=Q(str(H[name][0]))/60
        for edition in ('printed','count'):
            e0=1-(Q(str(H['control_correct'])) if edition=='printed' else p[0])
            e1=e0+Q(str(H[name][2])) if edition=='printed' else 1-p[j]
            threshold=max(1-target/e for e in (e0,e1))
            for rho in (Q(1,2),Q(3,4),Q(9,10),Q(1)):
                good=rho>=threshold
                m0,m1=[(e-target)/rho for e in (e0,e1)]
                if good!=(m0<=e0 and m1<=e1):
                    raise ArithmeticError('detection feasibility')
                base=a-30*(e1-e0)
                out.append(dict(arm=name,level=edition,detection=str(rho),
                            required=str(threshold),required_pct=float(100*threshold),
                            feasible=int(good),residual_floor=float(max(e0,e1)*(1-rho)),
                            ranked=float(base-15*(m1-m0)) if good else '',
                            random=float(base-15*(m1/e1-m0/e0)) if good else ''))
    return out


def gain(a,sa,d,sd,r,v,z):
    center=a-d*r-v
    widest=sa+r*sd
    return dict(gain=center,min_se=abs(sa-r*sd),max_se=widest,
                low=center-z*widest,high=center+z*widest)


def endpoints(p):
    checks,corners,policies_out=[],[],[]
    for j,name in enumerate(ARMS,1):
        sec,ssec,loss,sd=H[name]
        a,sa=sec/60,ssec/60
        for edition in ('printed','count'):
            p0=H['control_correct'] if edition=='printed' else p[0]
            d=loss if edition=='printed' else p[0]-p[j]
            row=dict(arm=name,level=edition)
            checks.append(dict(**row,correct0=p0,correct1=p0-d,
                 simple_release_pct=100*sec/H['control_seconds'],
                 discard_release_pct=100*(1-(1-sec/H['control_seconds'])*p0/(p0-d)),
                 break_even=a/d,break_even5=(a-5)/d,
                 fixed_lower_zero=(a-Z*sa)/(d+Z*sd),
                 joint_lower_zero=(a-bonferroni(4)*sa)/(d+bonferroni(4)*sd)))
            for r,v in product((0,30,60),(0,5)):
                fixed=gain(a,sa,d,sd,r,v,Z)
                multi=gain(a,sa,d,sd,r,v,bonferroni(4))
                corners.append(dict(**row,repair=r,increment=v,**fixed,
                                    simultaneous_low=multi['low'],simultaneous_high=multi['high']))
            for target,c,r in product((0,.05,.10),(0,5,15),(0,30,60)):
                policies_out.append(dict(**row,residual=target,inspection=c,repair=r,
                        **screen(a,1-p0,1-p0+d,target,c,r,0)))
    return checks,corners,policies_out


def standardize():
    b,s=F['ratings']['ineligible']
    B,S=F['ratings']['eligible']
    # For a joint rectangle the upper and lower supporting lines cross
    # at their own conditional shares. No covariance has been imputed.
    out=[]
    for what,z in [('plugin',0),('fixed',Z),('joint',bonferroni(2))]:
        def zero(c):
            return (b+c*s)/((b-B)+c*(s-S))
        out.append(dict(case=what,z=z,positive_below=zero(-z),negative_above=zero(z)))
    return out


def linear():
    out=[]
    def add(name,values,transform=False):
        b,s=values[:2]
        def f(v):
            return 100*(exp(v)-1) if transform else v
        out.append(dict(contrast=name,estimate=f(b),normal_low=f(b-Z*s),normal_high=f(b+Z*s),
                        linear_se=s,exp_pct=int(transform)))
    add('F02.resolutions',T['F02_table_II_col3'])
    for group in ('F05_table4','F06_table3'):
        for k,v in T[group].items():
            add(group+'.'+k,v,k=='log_duration')
    add('F07.retrial',T['F07_table2_retrial'])
    add('F07.retrial.eligible_day',T['F07_table3_eligible_retrial'])
    add('F07.retrial.eligible_hour',T['F07_tableA4_eligible_retrial'])
    for family in ('log_duration','ratings'):
        for k,v in F[family].items():
            add('F07.'+family+'.'+k,v,family=='log_duration')
    t=T['F11_table2']
    for k,v in t.items():
        if k!='column_key': add('F11.'+k,v)
    x,y=t['total_outlook'],t['outside_outlook']
    if x[2:]!=y[2:]:
        raise ValueError('sample incompatibility')
    add('F11.within_outlook_conditional_outer',(x[0]-y[0],x[1]+y[1]))
    return out


def solve_weights():
    """Independent reason the ten exact Danish center conditions fail."""
    data=load()
    for name,v in benefits().items(): data[name].update(v)
    g=[k for k in data if k!='all']
    n=len(g)
    A=[[Q(1)]*(n+1)]
    for k,avg in data['all'].items():
        A.append([Q((data[i][k]-avg)*(data[i]['saves'] if k in EVENTS else 1))
                  for i in g]+[Q(0)])
    if len(A)!=n: raise ValueError('expected a square system')
    original=[row[:] for row in A]
    for j in range(n):
        h=next(i for i in range(j,n) if A[i][j])
        A[h],A[j]=A[j],A[h]
        A[j]=[v/A[j][j] for v in A[j]]
        for i in range(n):
            if i!=j:
                A[i]=[a-A[i][j]*b for a,b in zip(A[i],A[j])]
    w=[r[-1] for r in A]
    if min(w)>=0 or any(sum(v*a for v,a in zip(w,row))!=row[-1] for row in original):
        raise ArithmeticError('revisit center infeasibility')
    return [dict(group=k,fraction=str(v),infeasible_pct=float(100*v)) for k,v in zip(g,w)]


def tidy_rows(rows):
    return [{k:(f'{v:.8f}' if type(v) is float else v) for k,v in r.items()} for r in rows]


def run(out):
    out.mkdir(exist_ok=True,parents=True)
    test=audit()
    checks,corners,policies_out=endpoints(test['compatible_probability'])
    t=T['F01_tables_B1_B5']
    test.update(B5_sum=sum(t['B5']),B1_in_target=t['B1'][1],
                B1_complete=t['B1'][2],B1_linked=t['B1'][3],
                z_two=bonferroni(2),z_four=bonferroni(4))
    test={k:[round(x,9) for x in v] if type(v) in (tuple,list) else round(v,9)
          for k,v in test.items()}
    (out/'audit.json').write_text(json.dumps(test,indent=2)+'\n')
    for name,rows in [('levels',checks),('gains',corners),('inspection',policies_out),
                      ('detection',detection()),('scenarios',standardize()),('contrasts',linear()),('weights',solve_weights())]:
        dump(out/(name+'.csv'),tidy_rows(rows))


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=ROOT/'results')
    run(p.parse_args().out)
