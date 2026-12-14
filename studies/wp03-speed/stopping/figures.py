"""Coordinates used by the TeX figures. No external graph package required."""
from math import exp, log
import argparse
from tempfile import TemporaryDirectory
from pathlib import Path
from compare import read, write, close, SAVED, BETA
from gains import Gain, source

def figures(folder):
    x=read(SAVED/'trajectories.csv')
    records=[]
    for s,f in zip(x[0:121],x[121:242]):
        assert s['year']==f['year'] and s['speed']=='0.3' and f['speed']=='1'
        records.append(dict(year=float(s['year']),slow=100*float(s['waiting']),
                            fast=100*float(f['waiting']),s_exit=100*float(s['left'])/.315,
                            f_exit=100*float(f['left'])/.315))
    write(folder/'queue.csv',records)
    def row(speed):
        p,=[v for v in read(SAVED/'paths.csv') if v['rule']=='refit' and v['load']=='1'
            and v['n']=='40' and float(v['speed'])==speed]
        return float(p['B']),float(p['CU'])+.42*float(p['CD'])
    bs,cs=row(.3)
    bf,cf=row(1)
    switch=log((.1*bf-cf)/(.1*bs-cs))/BETA
    assert abs(switch-1.8374553253)<1e-8
    records=[]
    for i in range(221):
        d=i/20
        z=exp(-BETA*d)
        records.append(dict(year=d,benefit=.10*(z*bf-bs),cost=z*cf-cs,
                            net=.10*(z*bf-bs)-z*cf+cs))
    write(folder/'delay.csv',records)
    r,=[r for r in source() if r['clock']=='mean']
    K=Gain(float(r['delay']))
    cost=float(r['dC'])
    records=[]
    for i in range(101):
        e=i*.005
        lo,hi,_=K.band(e)
        records.append(dict(epsilon=100*e,lo=lo,hi=hi,net5=hi*.05-cost,net10=hi*.10-cost))
    write(folder/'envelope.csv',records)
    records=[]
    for i in range(1,151):
        x=i*.15
        h=K.kernel_time(x)
        records.append(dict(time=x,share=100*(1-exp(-x))/(1+9*exp(-x)),h=h))
    write(folder/'kernel.csv',records)

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--write',action='store_true')
    if args.parse_args().write:
        figures(SAVED)
    else:
        with TemporaryDirectory() as td:
            figures(Path(td))
            for name in ('queue','delay','envelope','kernel'):
                a,b=(read(p/(name+'.csv')) for p in (SAVED,Path(td)))
                assert len(a)==len(b) and all(all(close(v,y[k]) for k,v in x.items())
                                              for x,y in zip(a,b))
        print('Four figures checked.')
