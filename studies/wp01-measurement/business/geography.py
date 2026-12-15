"""Geographic scale of host economies, never a survey coverage estimate."""
import csv
from decimal import Decimal
from common import ROOT


def reconstruct(out):
    with (ROOT/'coverage.csv').open(encoding='utf8', newline='') as f:
        source = {r['code']: r for r in csv.DictReader(f)}
    own = sorted(set(source) - {'WLD'})
    scale = out.sheet('coverage', 'set countries population_pct employment_pct gdp_pct')
    groups = [('all', own), ('headcount', ['CAN','USA'])]
    for k in own:
        groups.extend([(k, [k]), ('drop_'+k, [s for s in own if s != k])])
    for name, codes in groups:
        shares = []
        for variable in ('population','employment','gdp'):
            total = sum(Decimal(source[k][variable]) for k in codes)
            world = Decimal(source['WLD'][variable])
            shares.append(float(100*total/world))
        scale(name,'+'.join(codes),*shares)
