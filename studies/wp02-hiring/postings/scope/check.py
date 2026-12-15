"""Check the arithmetic and the population keys of the four scope examples."""
import csv
from decimal import Decimal as D
from pathlib import Path

with Path(__file__).with_name('observations.csv').open() as source:
    rows = list(csv.DictReader(source))
key = lambda r: (r['country'], r['sector'], r['indicator'], r['period'])
assert len({key(r) for r in rows}) == len(rows) == 29
assert all(r['url'].startswith('https://') and r['locator'] and None not in r for r in rows)

def series(country, indicator, periods, unit, sector=None):
    panel = {r['period']:r for r in rows if r['country'] == country
             and r['indicator'] == indicator and (not sector or r['sector'] == sector)}
    assert sorted(panel) == list(periods)
    assert {r['unit'] for r in panel.values()} == {unit}
    return [D(panel[t]['value']) for t in periods]

years = ['2021','2022','2023','2024','2025']
h,s = [series('US', k, years, 'thousand annual NSA') for k in ['gross_hires','total_separations']]
balance = [a-b for a,b in zip(h,s)]
assert balance == [264,117,-136,-68,-59]
print('US Information hires minus separations (thousands)', *balance)
a,b = [series('SG','avg_monthly_recruits',years[-3:],'% employees',k)
       for k in ['SSIC J62-63','all covered industries']]
gap = [x-y for x,y in zip(a,b)]
assert gap == [D('.2'), D('.1'), D('.2')]
print('Singapore difference in rates (pp)', *gap)
for name,unit,target in [('Hours actually worked','million quarterly SA','1.235'),
                         ('Quarterly hours worked per job','hours/job SA','-0.432')]:
    x,y = series('AU',name,['2026Q1','2026Q2'],unit)
    change = round(100*(y/x-1),3)
    assert change == D(target)
    print('Australia',name,'percent change',change)
u,o = (series('IN',k,['2023-24'],'percent')[0] for k in ['US destination share','off-site share'])
assert (max(u+o-100,0), min(u,o)) == (44,54)
print('India US and off-site overlap if reported shares were exact',max(u+o-100,0),min(u,o))
