"""Service alternatives on the fixed DivEMT orders, arithmetic in exact fractions."""
import csv
import sys
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def read(f):
    with (ROOT/f).open(encoding='utf8', newline='') as r:
        return list(csv.DictReader(r))

def run(path):
    grid = []
    quotes = read('prices/chart.csv')
    wages = read('data/prices.csv')
    meter, = (F(d['value'])/10**6 for d in wages if d['source']=='Cloud' and d['parameter']=='nmt')
    for order in read('tables/baskets.csv'):
        if order['group'] not in ('ara','vie') or order['engine'] != 'pe1':
            continue
        c, = (r for r in quotes if r['target']==order['group'])
        w = int(order['words'])
        h = (F(order['h'])-F(order['e']))/3600000
        assert h > 0
        tariff = meter * int(order['chars'])
        for alt in ('one','TP','TEP'):
            for wage in wages:
                if wage['source'] != 'OEWS': continue
                v = F(wage['value'])
                b = (v*h-tariff)/w
                d = dict(direction=order['group'],sample=order['sample'],service=alt,
                         wage=wage['parameter'],ceiling=float(b))
                for k,eps in zip(('low','mid','high'),(-F(1,200),F(0),F(1,200))):
                    p = F(c[alt])+eps
                    q = F(c['PEMT'])-eps
                    gap = p-q
                    x = (w*gap+tariff)/h
                    assert (v>=x) == (b>=gap)
                    for name,t in [('gap',gap),('cut_pct',100*gap/p),('critical',x),
                                   ('contribution',w*(b-gap)),('cover',int(v>=x))]:
                        d[name+'_'+k] = float(t) if isinstance(t,F) else t
                assert d['critical_low'] < d['critical_mid'] < d['critical_high']
                grid.append(d)
    assert len(grid)==2*3*5*7
    with path.open('w',encoding='utf8',newline='') as f:
        wr = csv.DictWriter(f,grid[0].keys(),lineterminator='\n')
        wr.writeheader()
        for d in grid: wr.writerow({k:format(x,'.10f') if isinstance(x,float) else x for k,x in d.items()})

if __name__=='__main__':
    run(Path(sys.argv[1]))
