"""Post hoc historical calibration and half-year decomposition, offline."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import argparse
from extend import BASE, GROUPS, AGES, read_data, write, keys


def run(folder):
    if not __debug__:
        raise RuntimeError("Run Python with assertions")
    folder.mkdir(parents=True,exist_ok=True)
    dates,x=read_data()
    primary=dates.index('2022-11')
    history=list(range(11,primary-45))
    current=list(range(dates.index('2022-01'),primary+1))
    assert len(history)==146 and len(current)==11
    # Match the least informative of the two age comparisons, with
    # a conservative 0.4 point allowance even when a level is 0.0.
    def level(g,a,t):
        h,l,u,v=keys(g,a)
        return Q(x[h][t]-x[l][t]-x[u][t]+x[v][t],20)
    def six(g,a,t):
        return level(g,a,t+45)-level(g,a,t)
    def year(g,a,t):
        return (six(g,a,t)+six(g,a,t-6))/2
    def pair(g,t):
        return tuple(year(g,a,t) for a in AGES)
    def bound(g,t):
        return max(pair(g,t))+Q(2,5)
    halves,parts,annual,episodes,plot=[],[],[],[],[]
    labels=[primary-6,primary,primary+39,primary+45]
    def split(row):
        s0,s1,t0,t1=row
        values=[t0-s0,t1-s1,(s1-s0)/2,(t0-t1)/2,(t0+t1-s0-s1)/2]
        assert sum(values[1:4])==values[4]
        return [*row,*values]
    for k,col in x.items():
        parts.append([k,*split([Q(col[i],20) for i in labels])])
    for g,a in product(GROUPS,AGES):
        halves.append([g,a,*split([level(g,a,i) for i in labels])])
    for g in GROUPS:
        for sample,starts in [('prior',history),('focus',current)]:
            neg=blocks=cal=ncal=0
            for pos,i in enumerate(starts):
                value=bound(g,i)
                annual.append([sample,g,dates[i],dates[i+45],*pair(g,i),value,int(value<0)])
                neg+=int(value<0)
                block=starts[pos:pos+11]
                if len(block)<11:
                    continue
                limit=max(bound(g,j) for j in block)
                jan=dates[i].endswith('-01')
                episodes.append([sample,g,dates[i],dates[block[-1]],dates[block[-1]+45],
                                 int(jan),limit,int(limit<0)])
                blocks+=int(limit<0)
                ncal+=int(jan)
                cal+=int(jan and limit<0)
            print(g,sample,'dates',neg,len(starts),'runs',blocks,len(starts)-10,'Jan',cal,ncal)
    for p,i in enumerate(current):
        plot.append([p+1,*[year(g,a,i) for g,a in product(GROUPS,AGES)]])
    labels=' may22 nov22 feb26 aug26 early late baseline_shift endpoint_shift annual'
    write(folder,'halves','group ref'+labels,halves)
    write(folder,'cells','series'+labels,parts)
    write(folder,'years','period group start end T_m T_o upper_both negative_both',annual)
    write(folder,'runs','period group first last last_end jan max_upper all_negative',episodes)
    write(folder,'yearplot','month helc_m helc_o code_m code_o hehc_m hehc_o',plot)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=BASE/'results')
    run(cli.parse_args().out)
