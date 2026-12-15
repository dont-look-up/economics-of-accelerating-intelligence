"""Post hoc scale diagnostic on the eleven pairs of disjoint years."""
from itertools import product
from pathlib import Path
from extend import BASE, GROUPS, AGES, read_data, write, keys, level_ratio
import argparse


def run(folder):
    if not __debug__:
        raise RuntimeError("Run Python with assertions")
    folder.mkdir(parents=True,exist_ok=True)
    dates,values=read_data()
    def pair(k,i,err):
        # The common denominator 40 cancels from all products.
        return sum(max(0,min(2000,values[k][z]+err)) for z in (i,i-6))
    out=[]
    for g,a in product(GROUPS,AGES):
        h,l,m,n=keys(g,a)
        for i in range(dates.index('2022-01'),len(dates)-45):
            j=i+45
            def metric(err):
                up=[pair(k,t,err) for k,t in [(h,j),(l,i),(m,i),(n,j)]]
                dn=[pair(k,t,-err) for k,t in [(h,i),(l,j),(m,j),(n,i)]]
                return level_ratio(up,dn)
            out.append([g,a,dates[i],dates[j],metric(0),metric(-1),metric(1)])
    write(folder,'annual_scale','group ref start end ratio_pct ratio_lo ratio_hi',out)
    print('annual ratio checks',len(out))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--out',type=Path,default=BASE/'results')
    run(cli.parse_args().out)
