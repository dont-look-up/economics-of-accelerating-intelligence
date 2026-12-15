"""Rebuild synthetic extensions, field dictionary, figure data and TeX table rows."""
import csv
from dataclasses import replace
from decimal import Decimal
from io import StringIO
from math import inf, isfinite, log
from pathlib import Path

import vintage
import near
import mixture
import finance
import milestones
from audit import finance_bounds

BASE=Path(__file__).resolve().parent


def delayed_threshold(m,x,n=48):
    """The last RK stage uses the delayed observation at T-L, including that endpoint."""
    return x[max(0,len(x)-1-m.L*n)]**m.q


def thresholds():
    for m in vintage.CASES:
        if isfinite(m.F):
            continue
        x,y=vintage.solve(m)
        H=delayed_threshold(m,x)
        U=x[-1]**m.q
        row=dict(q=m.q,tau=m.tau,L=m.L,mu=m.mu,H=H,U=U)
        for key,F in (('equal',H),('twice',2*H),('terminal',2*U)):
            z,k=vintage.solve(replace(m,F=F))
            row[key+'_x']=max(abs(a-b) for a,b in zip(x,z,strict=True))
            row[key+'_K']=max(abs(a-b) for a,b in zip(y,k,strict=True))
            if key!='equal':
                w=vintage.solve(replace(m,F=F,smooth_floor=True))[0]
                row[key+'_smooth']=log(x[-1]/w[-1])
        yield row


def euler():
    for m in vintage.CASES:
        if m.q>=1 and m.tau==1 and m.mu==1:
            a=vintage.solve(m)[0][-1]
            b=vintage.euler(m)
            yield dict(q=m.q,F=m.F,x25=a,euler2048=b,abs_log_difference=abs(log(a/b)))


def local_contrasts():
    for name in near.KINDS:
        row=near.exact(name,'.1')
        h=float(row['h'])
        m=vintage.Model(q=1.,F=inf,tau=2,L=2,k=.4,h=h,p=2.,mu=1.)
        a,b=vintage.solve(m,n=2048,T=3)
        x,K=vintage.solve(replace(m,F=float(row['threshold'])-.1),n=2048,T=3)
        dk=b[-1]-K[-1]
        dx=a[-1]-x[-1]
        yield dict(case=name,deficit=.1,loss_K=dk,loss_x=dx,
                   err_K=abs(dk-float(row['loss_K'])),err_x=abs(dx-float(row['loss_x'])))


def trajectories():
    """Ex post illustration of rolling, forward-looking doubling times.
    All four paths sampled on exact dates. A separate check rejects right censoring.
    """
    a,b=[mixture.integrate(mixture.Site(1.25,F,0.),256) for F in (8.,inf)]
    c,d,e=[finance.integrate(finance.Budget(beta),256) for beta in (.2,1.,.4)]
    for j in range(81):
        t=j/4
        values=[mixture.hitting_time(p,t) for p in (a,b,c,d,e)]
        if None in values:
            raise ArithmeticError('unreported censoring')
        yield dict(year=t,cap8=values[0],base=values[1],threshold_spending=values[2],
                   proportional=values[3],subcritical=values[4])


def all_tables():
    return dict(thresholds=list(thresholds()),euler=list(euler()),
                local=list(near.examples()),local_rk=list(local_contrasts()),
                detection=list(near.detection()),mixture=[mixture.summarize(m) for m in mixture.SCENARIOS],
                critical=[mixture.critical(m) for m in mixture.SCENARIOS if m.q==1 and m.F==inf],
                finance=[finance.summary(m) for m in finance.CASES],
                finance_checks=list(finance.checks()),duration=list(finance.horizons()),
                finance_bounds=[finance_bounds(m.beta,m.rho) for m in finance.CASES],
                timing=list(trajectories()),milestones=list(milestones.records()))


def as_text(v):
    if isinstance(v,Decimal):
        return f'{v:.19g}'
    if isinstance(v,float):
        return f'{v:.14g}'
    return '' if v is None else str(v)


def tabulate(rows,delimiter=','):
    out=StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator='\n',delimiter=delimiter)
    writer.writeheader()
    for row in rows:
        if row.keys()!=rows[0].keys():
            raise ValueError('nonrectangular table')
        writer.writerow({k:as_text(v) for k,v in row.items()})
    return out.getvalue()


def original(name):
    with (BASE/f'synthetic_{name}.csv').open() as f:
        return list(csv.DictReader(f))


def printed(tables):
    """Publication rows. All rounding occurs after computation."""
    def tex(values):
        return ''.join(' & '.join(row)+r' \\'+'\n' for row in values)

    def shown(x,places=3):
        if x is None:
            return r'$>$55-$t$'
        if x==inf:
            return r'$\infty$'
        if x==-inf:
            return r'$-\infty$'
        return f'{x:.{places}f}'

    result={}
    histories=[]
    for F in ('8','inf'):
        rows=[r for r in original('paths') if (r['q'],r['F'],r['tau'],r['mu'])==('1.25',F,'1','1')]
        histories.append([shown(float(F),0)]+[shown(float(r['x'])) for r in rows])
    result['history']=tex(histories)
    checks=tables['finance_checks']
    result['derivative']=tex([[shown(d['beta'],1),shown((1-d['lam'])/2,3),
                               shown(d['target'],6),shown(d['observed'],6),
                               shown(next(u['observed'] for u in checks
                                          if d['beta']==u['beta'] and u['t']==1000),6)]
                              for d in checks if d['t']==25])
    sensitivity=[]
    for first,second,label in [('0','0','Hard restrictions'),('0','1','Smooth production'),
                               ('1','0','Smooth efficiency'),('1','1','Both smooth')]:
        values=[r['x25'] for r in original('sensitivity')
                if (r['smooth_floor'],r['smooth_min'])==(first,second)]
        sensitivity.append([label]+[shown(float(v)) for v in values])
    result['smooth']=tex(sensitivity)
    result['finance']=tex([[shown(r['beta'],1),shown(r['rho'],1),shown(r['lam']),
                            shown(r['x25']),shown(r['H0']),shown(r['H10']),shown(r['H20']),
                            shown(r['H_limit'])] for r in tables['finance']])
    result['mix']=tex([[shown(r['q'],2),shown(r['F'],0),shown(r['w'],2),
                        shown(r['x25']),shown(r['H0']),shown(r['H20']),
                        shown(r['H_limit']),shown(r['double_log_rate'],4)]
                       for r in tables['mixture'] if r['q'] in (1.,1.25) and
                       ((r['F']==inf and r['w']!=.1) or
                        (r['q']==1.25 and r['F']==8. and r['w'] in (0.,.5)))])
    result['detection']=tex([[r['case'].capitalize(),r'$'+r['measurement']+'$']+
                              [r'---' if v['deficit_at_overlap'] is None
                               else shown(v['deficit_at_overlap'],6) for v in tables['detection']
                               if r['measurement']==v['measurement'] and r['case']==v['case']]
                             for r in tables['detection'] if r['bound']==Decimal('.001')])
    result['duration']=tex([[str(r['duration']),shown(r['x25']),shown(s['x25']),
                             shown(r['annual100'],2),shown(s['annual100'],2)]
                            for r,s in zip(tables['duration'][::2],tables['duration'][1::2],strict=True)])
    result['order']=tex([[r['case'].capitalize(),str(r['j']),shown(r['order_K'],5),
                          shown(r['ratio_K'],5),
                          shown(r['order_x'],5) if r['order_x'] is not None else '---',
                          shown(r['ratio_x'],5) if r['ratio_x'] is not None else '---']
                         for r in tables['local'] if r['j'] in (1,6,12)])
    labels=['Uncapped','Ceiling of eight',r'$q=1$, uncapped',
            r'$\beta=0.2$',r'$\beta=0.4$',r'$\beta=1$']
    sets=[{r['D']:r for r in tables['milestones'] if r['project']==key}
          for key in milestones.PROJECTS]
    result['milestones']=tex([[label,shown(a[4.]['t4']),shown(a[4.]['W4']),
                                 str(a[5.]['missed']),shown(a[5.]['sum_wait']),
                                 shown(a[5.]['W4'])]
                                for label,a in zip(labels,sets,strict=True)])
    return result


def logplot(local):
    by_key={(r['case'],r['j']):r for r in local}
    for j in range(13):
        p,q=(by_key[k,j] for k in ('capacity','contact'))
        yield dict(j=j,deficit=p['deficit'],capacity_K=p['loss_K'],capacity_x=p['loss_x'],
                   contact_K=q['loss_K'],contact_x=q['loss_x'])


def artifacts(tables):
    out={f'synthetic_{name}.csv':tabulate(rows) for name,rows in tables.items()}
    out['synthetic_logplot.csv']=tabulate(list(logplot(tables['local'])))
    out.update({f'tables/{name}.tex':body for name,body in printed(tables).items()})
    return out
