"""WP05 T1. Deterministic two-location service chain with resident claims."""
import csv
from itertools import product
from math import isclose, isfinite
from pathlib import Path


def chain(e=2.25, f=0, b=.8, k=1, rho=0, labor=.55, fee=.25, mu=.4, margin=.8):
    values = (e, f, b, k, rho, labor, fee, mu, margin)
    if not all(map(isfinite, values)) or min(e, mu, fee) < 0 or min(k, labor) <= 0:
        raise ValueError("invalid cost or demand")
    if any(not 0 <= t <= 1 for t in (b, f, rho, margin)):
        raise ValueError("share outside [0,1]")
    adopt = labor + fee < 1
    l, z = (labor, fee) if adopt else (1., 0.)
    c = l + z
    q = k * c**(-e)
    wages = l*q
    exports = (1+mu)*c*q
    imports = z*q
    downstream = mu*c*q
    upstream = margin*imports
    gdp = wages + downstream
    y0 = 1 + (1-b)*mu
    y = wages + (1-b)*downstream + f*upstream
    foreign = b*downstream + imports - f*upstream
    threshold = (y0-wages-(1-b)*downstream)/upstream if upstream else None
    return dict(adopt=adopt, quantity=q, wage_bill=wages, exports=exports,
                imports=imports, downstream_profit=downstream, upstream_profit=upstream,
                domestic_va=gdp, resident_income=y, foreign_income=foreign,
                delta_va=gdp-1-mu, delta_resident=y-y0, f_star=threshold,
                delta_with_redeployment=y-y0+rho*max(0.,1-wages))


def grid():
    for e, f, b, k, rho in product((0., 1., 2., 2.25, 3.), (0., .25, 1.),
                                  (0., .8, 1.), (.8, 1.), (0., .8)):
        for cost_case, labor, fee in [('base',.55,.25),('parity',.75,.25)]:
            row = chain(e, f, b, k, rho, labor, fee)
            assert isclose(row['exports'],row['foreign_income']+row['resident_income'],
                           abs_tol=1e-10, rel_tol=0.)
            yield dict(case=cost_case, elasticity=e, resident_upstream=f,
                       foreign_downstream=b, demand=k, recovery=rho, **row)


if __name__ == '__main__':
    rows = list(grid())
    with Path(__file__).with_name('synthetic.csv').open('w',newline='') as stream:
        fields = list(rows[0])[:6] + ["wage_bill", "delta_va", "delta_resident",
                                     "f_star", "delta_with_redeployment"]
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({key: round(row[key],8) if isinstance(row[key],float)
                             else row[key] for key in fields})
