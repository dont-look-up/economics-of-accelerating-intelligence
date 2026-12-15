"""Join the 2025 paper's Table 2 flags to later repeated paths by identifier."""
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
import csv,io

HOME=Path(__file__).resolve().parent
G=HOME.parent


def rows(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def get():
    flagged={}
    for row in rows(HOME/'flags.csv'):
        for k in row['codes_with_marker'].split():
            if k in flagged:
                raise ValueError(f'duplicate marker {k}')
            flagged[k]=D(row['share_2025_pct'])
    return flagged


def compare():
    flags=get()
    panel={x['code']:x for x in rows(G/'data/frame.csv') if x['label']}
    bins={x['code']:x['bin'] for x in rows(G/'results/members.csv')}
    assert len(panel)==147 and len(bins)==141
    paths=defaultdict(set)
    for k,x in panel.items():
        paths[tuple(D(x[t]) for t in ('h1_25','h2_25','q1_26','q2_26'))].add(k)
    cells=[v for v in paths.values() if len(v)>1]
    assert set(flags)==set().union(*cells)
    marks=defaultdict(set)
    for k,v in flags.items():
        marks[v].add(k)
    assert set(map(frozenset,marks.values()))==set(map(frozenset,cells))
    # Different displays, a tolerance check rather than a rounding rule.
    assert max(abs(D(panel[k]['h1_25'])-x) for k,x in flags.items())<=D('.05')
    s=io.StringIO()
    w=csv.writer(s,lineterminator='\n')
    w.writerow('sample variable labels marked valid marked_valid denominator numerator marked_pct'.split())
    groups={'all':set(panel),'matched':set(bins),
            **{g:{k for k in bins if bins[k]==g} for g in ['low','middle','high']}}
    for label,members in groups.items():
        for mass in ('labels','population','age','employment','gdp'):
            wt={k:1 if mass=='labels' else D(panel[k][mass]) for k in sorted(members)
                if mass=='labels' or panel[k][mass]}
            a=sum(v for k,v in wt.items() if k in flags)
            b=sum(wt.values())
            w.writerow([label,mass,len(members),len(members & flags.keys()),len(wt),
                        len(wt.keys()&flags.keys()),b,a,f'{100*a/b:.8f}'])
    return s.getvalue()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print(compare(),end='')
