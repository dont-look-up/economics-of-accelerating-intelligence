"""Interface between the stored scenario definitions and the numerical core."""
from __future__ import annotations

import csv
import io
import itertools
import math
import subprocess
from pathlib import Path
from dataclasses import dataclass, replace, astuple

ROOT=Path(__file__).resolve().parent
SPAN=(6,12,24,60,120,240)


@dataclass(frozen=True)
class Params:
    T:int=12
    D:float=.1
    B:float=.06
    h:float=.25
    w:float=1.
    k:float=1.
    z:float=0.
    r:float=0.
    beta:float=.5
    tau:float=3.
    rho:float=0.
    eta:float=0.
    q:int=1
    variant:int=0
    common:float=0.
    technical:int=0
    epsilon:float=1.
    n:float=.003
    share:float=1.


BASE=Params()
NAMED={
    'reference':BASE,
    'fixed':replace(BASE,beta=0,tau=0),
    'instant':replace(BASE,beta=1,tau=0),
    'lag':replace(BASE,beta=1,tau=6),
    'scale':replace(BASE,rho=1),
    'thick':replace(BASE,rho=4),
    'tasks':replace(BASE,eta=.06),
    'duration':replace(BASE,z=.12,k=.5),
    'priority':replace(BASE,w=1.6),
    'repeat':replace(BASE,r=2),
    'combined':replace(BASE,w=1.6,z=.12,k=.5,r=2,rho=1,eta=.06),
}


def compile_model(exe):
    subprocess.run(['c++','-O3','-ffp-contract=off','-std=c++17','-Wall','-Wextra','-pedantic',
                    str(ROOT/'solver.cpp'),'-o',str(exe)],check=True)


def cases():
    return {f'{k}_{T}':replace(p,T=T) for k,p in NAMED.items() for T in SPAN}


def parse(reader):
    ids={}
    for row in reader:
        key=row.pop('case')
        assert None not in row and key not in ids
        s=row.pop('status')
        if s=='ok':
            r={k:float(v) for k,v in row.items()}
            assert all(math.isfinite(v) for v in r.values())
            assert r['tail_bound']<1e-11 and r['identity']<3e-9
            ids[key]=r
        elif s=='failed':
            ids[key]=None
        else: raise ValueError(s)
    return ids


def batch(exe,stage,panel,per=16,save=False,blind=None):
    line=[]
    for k,v in panel.items():
        assert not (',' in k or ' ' in k)
        line.append(' '.join(map(str,[k,per,int(save),*astuple(v)])))
    path=stage/'trace.csv'
    p=subprocess.run([str(exe.resolve()),str(path)],input='\n'.join(line)+'\n',
                     capture_output=True,text=True,check=True)
    keys=parse(csv.DictReader(io.StringIO(p.stdout)))
    assert list(keys)==list(panel)
    if blind is not None: blind.write_text(p.stdout,encoding='utf8')
    fails={row.split(' ',1)[0]:row.split(' ',1)[1] for row in p.stderr.splitlines()}
    assert set(fails)=={k for k,v in keys.items() if v is None}
    traces={}
    if save:
        with path.open(newline='') as f:
            for row in csv.DictReader(f):
                key=row.pop('case')
                t=int(row.pop('month'))
                traces.setdefault(key,{})[t]={k:float(v) for k,v in row.items()}
        for k in traces: assert len(traces[k])==301
    return keys,traces,fails


if __name__=='__main__':
    stage=ROOT/'build'
    stage.mkdir(exist_ok=True)
    exe=stage/'solver'
    compile_model(exe)
    rows,_,fails=batch(exe,stage,cases(),16,False,stage/'blind.csv')
    if fails: print(fails)
    for k in NAMED:
        a,b=[rows[k+'_'+str(t)] for t in (12,60)]
        if a is None or b is None: continue
        print(k,*(f'{a[n]-b[n]:+.8f}' for n in ('W','incumbent','ordinary','peak')))
