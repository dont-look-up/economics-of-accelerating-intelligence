"""Reconcile the two sealed numerical runs at common scales."""
from batch import ROOT,NAMED,SPAN
from collections import defaultdict
import csv
from pathlib import Path

NAMES={'base':'reference','fixed':'fixed','exact':'instant','delayed':'lag','response1':'scale',
       'response4':'thick','direct':'tasks','impairment':'duration','priority':'priority',
       'repeat':'repeat','combined':'combined'}
JOINS={'lifetime':{'ordinary':'ordinary','exposed':'incumbent','total':'W'},
       'month60':{'ordinary':'B60','exposed':'X60','total':'U60'},
       'end':{'ordinary':'Bend','exposed':'Xend','total':'Uend'},
       'extremes':{'max_ordinary':'Bpeak','max_total':'peak','max_exposed':'Xpeak','min_ordinary':'Bmin'},
       'detail':{'repeats':'repeats','wedge':'dispersion','recruitment':'capacity','composition':'effort'}}


def compare(main,verbose=False):
    assert set(main)=={k+'_'+str(t) for k in NAMED for t in SPAN}
    limits=defaultdict(list)
    for file,names in JOINS.items():
        seen=set()
        with (ROOT/'review/first'/(file+'.csv')).open() as stream:
            for r in csv.DictReader(stream):
                key=NAMES[r['case']]+'_'+r['T']
                assert key not in seen
                seen.add(key)
                for here,there in names.items():
                    target=float(r[here])*(-1 if there in ('Bmin','effort') else 1)
                    observed=float(main[key][there])
                    limits[there].append((abs(observed-target),key,observed,target))
        assert seen==set(main)
    peak=max(max(v) for v in limits.values())
    if verbose:
        for k,v in limits.items(): print(k,*max(v))
        print(len(limits)*len(main),'comparisons')
    if peak[0]>1e-7: raise ValueError(peak)
    return limits


def blind():
    with (ROOT/'initial/blind.csv').open() as f: return {r['case']:r for r in csv.DictReader(f)}


if __name__=='__main__':
    compare(blind(),True)
