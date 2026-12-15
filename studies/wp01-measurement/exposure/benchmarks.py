"""Equal-denominator comparisons of two observable selectors, selected after inspection."""
from collections import Counter
from itertools import product, combinations
from pathlib import Path
import argparse
from inputs import ROOT, write
from analyze import load


def run(global_dir=None,folder=None):
    if not __debug__: raise RuntimeError('Enable assertions')
    d=load(global_dir)[0]
    S=[i for i in sorted(d) if d[i]['core'] and all(d[i].get(k) is not None
            for k in ['x','q2_26','gdppc','wc'])]
    rows=[]
    for key,clean,within in product(('gdppc','wc'),(False,True),(False,True)):
        ids=[i for i in S if not (clean and d[i]['marker'])]
        count=Counter()
        for i,j in combinations(ids,2):
            a,b=d[i],d[j]
            assert a['income'] and b['income']
            if within and a['income']!=b['income']: continue
            x,y,z=[a[k]-b[k] for k in ('x','q2_26',key)]
            if not (x and y and z): count['ties']+=1
            elif x*y>0: count['both' if z*y>0 else 'x_only']+=1
            else: count['alternative_only' if z*y>0 else 'neither']+=1
        rows.append(dict(selector=key,unflagged=clean,within_income=within,n=len(ids),
                         strict=sum(count.values())-count['ties'],
                         **{k:count[k] for k in ['ties','both','neither','x_only','alternative_only']}))
    folder=folder or ROOT/'extension'
    folder.mkdir(parents=True,exist_ok=True)
    write(folder/'head_to_head.csv',rows)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--global-dir',type=Path)
    cli.add_argument('--out',type=Path)
    ns=cli.parse_args()
    run(ns.global_dir,ns.out)
