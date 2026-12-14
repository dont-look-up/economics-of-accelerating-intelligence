"""Replay the solver, compare to reported results and stress the policy clock."""
from math import exp, log, isclose
from pathlib import Path
import csv
import argparse
import subprocess
import tempfile

ROOT=Path(__file__).resolve().parent
SAVED=ROOT/'results'
BETA=.04
# Target thresholds in Levy Yeyati (November 2026), Table 3.
# Each value uses the printed three decimals. The model outputs are separate.
TARGETS={
    .5:((.034,.055),(.089,.138)),
    1.:((.072,.120),(.110,.175)),
    2.:((.090,.155),(.100,.163)),
    4.:((.081,.145),(.085,.144)),
    6.:((.076,.136),(.078,.135))}
REFERENCE=(.07237,.1195,.11020)  # Table 8, first row
MODES=('printed','refit')
PAIRS=((.3,1.),(1.,2.))


def read(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def write(p,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:f'{x:.12g}' if isinstance(x,float) else x for k,x in row.items()})


def close(x,y):
    if x==y:
        return True
    try:
        return isclose(float(x),float(y),abs_tol=1e-8,rel_tol=1e-9)
    except ValueError:
        return False


def cost(r,xi):
    return r['CU']+(1-xi)*r['CD']


def clocks(s,f):
    """d>0 means a later start for the faster path."""
    gap=1/s['speed']-1/f['speed']
    return {'onset':0.,'half':log(9)*gap,'switch':log(f['B']/s['B'])/BETA,
            'mean':log(10)/.9*gap,'ninety':log(81)*gap}


def policy(s,f,d,xi):
    z=exp(-BETA*d)
    b=z*f['B']-s['B']
    c=z*cost(f,xi)-cost(s,xi)
    # Strict preference, g>=0. Separate equality at a finite crossing.
    if abs(b)<1e-11:
        crossing=''
        choice='all' if c<0 else 'none'
        b=0.
    else:
        crossing=c/b
        choice=('above' if crossing>=0 else 'all') if b>0 else ('below' if crossing>0 else 'none')
    return dict(delay=d,xi=xi,dB=b,dC=c,g_cross=crossing,prefer_fast=choice,
                gain0=-c,gain5=.05*b-c,gain10=.10*b-c)


def compute(directory):
    rows=read(directory/'paths.csv')
    data={}
    for row in rows:
        rec={k:(float(v) if k!='rule' else v) for k,v in row.items()}
        key=(int(rec['n']),rec['rule'],rec['load'],rec['speed'])
        assert key not in data and rec['mass_error']<1e-8 and rec['pending']<1e-8
        assert rec['V_residual']<1e-9 and 0<=rec['exit']<=1
        data[key]=rec
    assert len(data)==66
    diagnostics=[]
    alignment=[]
    for n in (40,80):
        for mode in MODES:
            for load,t in TARGETS.items():
                for i,(k,l) in enumerate(PAIRS):
                    s,f=(data[(n,mode,load,speed)] for speed in [k,l])
                    gw=policy(s,f,0,.58)['g_cross']
                    gy=policy(s,f,0,0)['g_cross']
                    CD=(f['CD']-s['CD'])/(f['B']-s['B'])
                    CU=(f['CU']-s['CU'])/(f['B']-s['B'])
                    assert abs(gw-CU-.42*CD)<1e-12 and abs(gy-CU-CD)<1e-12
                    dw=gw-t[i][0]
                    dy=gy-t[i][1]
                    row=dict(n=n,rule=mode,load=load,slow=k,fast=l,exit_s=s['exit'],
                             exit_f=f['exit'],exit_term=CD,wait_term=CU,gW=gw,gY=gy,
                             W_error=dw,Y_error=dy,W_half=int(abs(dw)<=.0005),Y_half=int(abs(dy)<=.0005))
                    diagnostics.append(row)
                    a=clocks(s,f)
                    assert 0<a['switch']<a['mean']<a['ninety']
                    for tag,delay in a.items():
                        for xi in (0.,.30,.58,.72):
                            p=policy(s,f,delay,xi)
                            for g in (0,.05,.1):
                                direct=exp(-BETA*delay)*(g*f['B']-cost(f,xi))-(g*s['B']-cost(s,xi))
                                assert abs(direct-(g*p['dB']-p['dC']))<1e-10
                            alignment.append(dict(n=n,rule=mode,load=load,slow=k,fast=l,clock=tag,**p))
    write(directory/'replication.csv',diagnostics)
    write(directory/'clocks.csv',alignment)
    errors=[]
    for n in (40,80):
        for mode in MODES:
            x,y=[r for r in diagnostics if r['n']==n and r['rule']==mode and r['load']==1]
            for label,actual,reference,precision,tolerance in (
                ('exit_s',x['exit_s'],.080,.0005,.005),
                ('exit_f',x['exit_f'],.260,.0005,.005),
                ('gY',x['gY'],REFERENCE[1],.00005,.002),
                ('gW',x['gW'],REFERENCE[0],.000005,.002),
                ('gW12',y['gW'],REFERENCE[2],.000005,.002)):
                e=actual-reference
                errors.append(dict(n=n,rule=mode,metric=label,estimate=actual,target=reference,
                                   error=e,half=precision,meets_print=int(abs(e)<=precision),
                                   tolerance=tolerance,meets_tolerance=int(abs(e)<=tolerance)))
            if mode=='refit':
                assert abs(x['exit_s']-.07966)<3e-8
                for speed in (.30,1.,2.):
                    p=data[n,mode,1.,speed]
                    q=data[n,'other_start',1.,speed]
                    assert max(abs(p[k]-q[k]) for k in ('exit','slope','CD','CU'))<1e-6
    write(directory/'precision.csv',errors)
    for mode in MODES:
        baseline=[x for x in diagnostics if x['rule']==mode and x['n']==40]
        fine=[x for x in diagnostics if x['rule']==mode and x['n']==80]
        print(mode,'table 3 at primary grid, within rounding',
              sum(x['W_half']+x['Y_half'] for x in baseline),'of 20. Worst error',
              max(abs(x[m]) for x in baseline for m in ['W_error','Y_error']))
        print('max grid changes for gW, gY, exit',
              *(max(abs(x[m]-y[m]) for x,y in zip(baseline,fine) for m in names)
                for names in (['gW'],['gY'],['exit_s','exit_f'])))
    print('focal reference thresholds, exits and second gW within material tolerance',
          sum(e['meets_tolerance'] for e in errors),'of',len(errors))


def check(directory,saved=SAVED):
    for name in ('paths','trajectories','refit','replication','precision','clocks'):
        a,b=(read(p/(name+'.csv')) for p in (directory,saved))
        assert len(a)==len(b) and a[0].keys()==b[0].keys(),name
        for i,(x,y) in enumerate(zip(a,b)):
            for k,v in x.items():
                assert close(v,y[k]),(name,i,k,v,y[k])


def audits(tmp):
    # The independent solver integrates the continuous-time system.
    # Require numerical replication of its own output, and a distinct
    # comparison to our time-step approximation.
    d=ROOT/'review/continuous'
    subprocess.run(['c++','-std=c++17','-O2','-Wall','-Wextra','-pedantic',
                    str(d/'audit.cpp'),'-o',str(tmp/'audit')],check=True)
    s=subprocess.check_output([tmp/'audit'],text=True)
    benchmark=(d/'out.txt').read_text()
    assert len(benchmark.split())==len(s.split())
    for x,y in zip(benchmark.split(),s.split()):
        assert close(x,y),(x,y)
    p=ROOT/'review/clock'
    log=subprocess.check_output(['python3','-B',p/'check.py'],text=True,cwd=p)
    ref=(p/'checks.txt').read_text()
    assert log.splitlines()[0]==ref.splitlines()[0]
    print('Independent RK4 audit replayed. Clock and analytic capacity checks passed.')
    lines=[x.split() for x in s.splitlines() if x.startswith('80 120 ')][:2]
    assert len(lines)==2
    ours=[r for r in read(tmp/'paths.csv') if r['n']=='80' and r['load']=='1'
          and r['rule']=='printed' and float(r['speed'])<=1]
    assert len(ours)==2
    for other,mine in zip(lines,ours):
        assert float(other[2])==float(mine['speed'])
        assert abs(float(other[-1])-float(mine['B']))<1e-7
        assert abs(float(other[-5])-float(mine['exit']))<.005


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='replace archived solver outputs')
    parser.add_argument('--fast',action='store_true',help='only recalculate contrasts from archived paths')
    args=parser.parse_args()
    if args.fast and args.write:
        parser.error('write requires the full solver')
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        if args.fast:
            for name in ('paths.csv','refit.csv','trajectories.csv'):
                (tmp/name).write_bytes((SAVED/name).read_bytes())
        else:
            subprocess.run(['c++','-std=c++17','-O3','-Wall','-Wextra','-pedantic',
                            str(ROOT/'solver.cpp'),'-o',str(tmp/'solver')],check=True)
            subprocess.run([tmp/'solver',tmp],check=True)
            audits(tmp)
        compute(tmp)
        if args.write:
            SAVED.mkdir(exist_ok=True)
            for p in tmp.glob('*.csv'):
                (SAVED/p.name).write_bytes(p.read_bytes())
        check(tmp)


if __name__=='__main__':
    main()
