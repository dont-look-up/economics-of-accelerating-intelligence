"""Reconcile the independently ordered, serialized G4 tables. No model imports."""
from decimal import Decimal as D
from pathlib import Path
import csv

G=Path(__file__).resolve().parents[1]
MODES={'age':'A','revealed':'B','hidden':'C'}


def rows(path):
    with path.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def compare():
    ref=rows(G/'review/hidden/frontier.csv')
    ours=rows(G/'disclosure/robust.csv')
    cases={(x['target'],x['case'],D(x['tolerance_pp']),int(x['budget'])):x for x in ref}
    assert len(ref)==len(cases)==len(ours)==888
    for x in ours:
        y=cases.pop((x['target'],MODES[x['mode']],D(x['error']),int(x['budget'])))
        assert x['minimizers']==y['multiplicity']
        assert x['best'].replace('+',' ')==y['disclosures']
        for i,j in [('diameter','width_pp'),('prior_plan','transferred_pp')]:
            assert abs(D(x[i])-D(y[j]))<=D('5.05e-11'),(x,y)
    assert not cases
    print('G4 agreement across 888 cells, including multiplicities and transfers.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Reconciliation requires enabled assertions')
    compare()
