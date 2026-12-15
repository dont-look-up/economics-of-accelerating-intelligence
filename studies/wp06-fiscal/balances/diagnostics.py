"""F2. Additional calendar diagnostics and primary-table arithmetic."""
import csv
import math
from decimal import Decimal as D
import fiscal_pace as f
from pair_bounds import ROOT, save, require


def source_checks():
    with (ROOT/'inputs.csv').open() as fp:
        vals = {r['id']: D(r['value']) for r in csv.DictReader(fp)}
    out = []

    def add(name, value, unit):
        out.append(dict(quantity=name, value=value, unit=unit))

    for cc in ('de', 'au'):
        wedge = sum(vals[k+'_'+cc] for k in ('tax', 'employee', 'employer'))
        require(wedge == vals['wedge_'+cc], "OECD components")
        add('tax_wedge_'+cc, wedge, 'percent of labour cost')
        add('claim_scale_'+cc, vals['dsr_'+cc]/100, 'fraction for stress design only')
    for year in ('24', '25'):
        u, e, w, a = [vals[k+year] for k in ('u', 'e', 'w', 'a')]
        require(u >= e and w >= a and u-e >= w-a, "BLS subcounts")
        bound = u-e-(w-a)
        add('unclassified_20'+year, u-e, 'thousand families')
        add('identified_inactive_20'+year, w-a, 'thousand families')
        add('both_unemployed_upper_20'+year, bound, 'thousand families')
        add('upper_share_20'+year, 100*bound/u, 'percent of families with an unemployed spouse')
        add('rounded_upper_share_20'+year, 100*(bound+2)/(u+D('.5')),
            'percent allowing half-thousand rounding per cell')
    add('population_mismatch_2025', vals['persons']-2*vals['couples'], 'thousand persons')
    require(vals['persons'] != 2*vals['couples'], "population mismatch diagnostic")
    net = -vals['dk_wage']-vals['dk_transfers']
    require(net == vals['dk_loss'], "Danish transfer arithmetic")
    add('dk_net_loss', net, 'months of ex ante disposable income')
    add('us_payment', 100*vals['us_payment'], 'percentage points per 1 percent reduction')
    return out


def path(c, n, offset):
    state = (0., 0., 0.)
    out = []
    for t in range(f.HORIZON):
        state, obs = f.step(c, state, c.D/n if offset <= t < offset+n else 0.)
        x, u, transfer, call, loss, raw, clipped, premium, cw, co, err = obs
        out.append((x, u, transfer, call, premium, cw, state[0], raw, clipped))
    return out


def contrasts():
    c = f.Case(.30, .054, 'guarantee', .5, 1, .004)
    slow = path(c, 20, 0)
    results, plot = [], []
    for offset in (0, 8, 16):
        fast = path(c, 4, offset)
        diff = [[a-b for a,b in zip(l,r)] for l,r in zip(fast,slow)]
        for n in (2,4,8,20,40,80,4000):
            sums = [math.fsum(x) for x in zip(*diff[:n])]
            area, u, t, h, premium = sums[:5]
            direct = f.F*u+t+h+premium
            boundary = -diff[n-1][6] + c.levy_lag*f.K*diff[n-1][0]
            resid = abs((f.K-f.I-f.B*c.eta)*area-direct-boundary)
            require(resid < 1e-12, "finite identity")
            results.append(dict(offset=offset, horizon=n, area=area, labor_fiscal=f.F*u,
                                transfers=t, calls=h, premium=premium, direct=direct,
                                closing=diff[n-1][6], carry=c.levy_lag*f.K*diff[n-1][0],
                                boundary=boundary, residual=resid))
        if offset == 0:
            for n in range(1,121):
                plot.append(dict(N=n, fast_open=fast[n-1][0], slow_open=slow[n-1][0],
                                 fast_call=fast[n-1][3], slow_call=slow[n-1][3],
                                 fast_workers=fast[n-1][5], slow_workers=slow[n-1][5],
                                 area=math.fsum(r[0] for r in diff[:n])))
    return results, plot


def summary():
    with (ROOT/'synthetic_pace.csv').open() as fp:
        src = list(csv.DictReader(fp))
    pos = zero = neg = short_pos = 0
    for a,b in zip(src[::2], src[1::2]):
        require(list(a.items())[:6] == list(b.items())[:6], 'pair alignment')
        require(a['quarters']=='4' and b['quarters']=='20', 'pair order')
        gap = float(a['area']) - float(b['area'])
        pos += gap > 1e-9
        neg += gap < -1e-9
        zero += abs(gap) <= 1e-9
        short_pos += float(a['area20']) > float(b['area20'])
    out = dict(paths=len(src), positive=pos, negative=neg, zero=zero, positive20=short_pos)
    for key in ('accounting_error','sum_error','tail_bound'):
        out[key] = max(float(r[key]) for r in src)
    return [out]


if __name__ == '__main__':
    checks = source_checks()
    windows, plot = contrasts()
    tab = summary()
    save('source_checks.csv', checks)
    save('window.csv', windows)
    save('trajectory.csv', plot)
    save('summary.csv', tab)
    print(len(checks), "source calculations and", len(windows), "finite contrasts verified")
