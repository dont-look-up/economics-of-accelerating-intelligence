"""Match common equities through three wrappers and bound allocation to types."""
from __future__ import annotations

from datetime import date
from common import CORE, F, HALF, PCT, PROVIDERS, TYPES, panel, require
from placement import greedy, min_cap, optimize


def all_funds(out):
    us = panel('us_nport', 'date', 'ticker')
    schedules = panel('us_schedules', 'date', 'ticker')
    systems = panel('cl_system', 'date')
    funds = panel('cl_funds', 'date', 'fund')
    dates = list(systems)
    require(len(dates) == 7 and dates == sorted(dates), 'Date support')
    required = {(d, j) for d in dates for j in CORE}
    require(set(schedules) == required and set(us) == required | {(d, 'VTV') for d in dates},
            'US support')
    require(set(funds) == {(d, t) for d in dates for t in [*TYPES, 'All']}, 'Fund support')
    for j in (*CORE, 'VTV'):
        require(len({(us[d,j]['series'], us[d,j]['class_id']) for d in dates}) == 1,
                'Identifier changed for ' + j)
    snapshots = {}
    for i, d in enumerate(dates):
        s = systems[d]
        f = {t: funds[d, t] for t in TYPES}
        system = funds[d, 'All']
        v = F(s['total_usd'])
        direct = F(system['direct'])
        x = {j: F(s[j]) for j in PROVIDERS if s[j]}
        require(set(CORE + ('VTV',)) <= set(x), 'Common panel')
        require(us[d, 'VTV']['search'] == 'no_match', 'VTV status changed')
        c = {t: F(row['etf']) for t, row in f.items()}
        h = sizes(f)
        hm = {t: v*F(row['monthly_clp'])/int(system['monthly_clp']) for t, row in f.items()}
        require(sum(x.values()) <= sum(c.values()), 'Named columns exceed capacity')
        audit_margins(d, s, system, f, h, hm, out)
        a, alt, bounds, prices = {}, {}, {}, []
        for j in CORE:
            r, u = us[d, j], schedules[d, j]
            sc = int(u['usd_scale'])
            val, nav = F(u['nvda_value']), F(u['net_assets'])
            alt[j] = val/nav
            p0 = val*sc/F(u['nvda_shares'])
            matched = r['search'] == 'matched'
            if matched:
                require(r['nvda_pct'] and r['nvda_usd'] and r['nvda_shares'], 'Holding gap')
                val, nav = F(r['nvda_usd']), F(r['net_assets_usd'])
                a[j] = val/nav
                p = val/F(r['nvda_shares'])
                prices.append(p)
                require(abs(a[j]*100-F(r['nvda_pct'])) < F(1, 10**9),
                        'Filed percent ' + d + j)
                require(abs(p-p0)*F(u['nvda_shares']) <= sc*HALF,
                        'N-PORT / schedule prices ' + d + j)
                precision = PCT
            else:
                require(r['search'] == 'retrieval_gap' and not r['nvda_usd'], 'Schedule basis')
                a[j], p, precision = alt[j], p0, 1
            bounds[j] = (val, nav, precision)
            delay = (date.fromisoformat(r['filed'])-date.fromisoformat(d)).days
            require(delay > 0, 'Disclosure date')
            out.add('matched', 'date ticker primary filing_days x_mn primary_pct schedule_pct '
                    'primary_price schedule_price primary_mn schedule_mn difference_mn',
                    d, j, 'N-PORT' if matched else 'schedule', delay, x[j], 100*a[j],
                    100*alt[j], p, p0, a[j]*x[j], alt[j]*x[j], (a[j]-alt[j])*x[j])
        require(prices and len(set(prices)) == 1, 'Matched price identity on ' + d)
        for j in CORE:
            u = schedules[d, j]
            require(abs(prices[0]*int(u['nvda_shares'])-int(u['nvda_value'])*int(u['usd_scale']))
                    <= HALF*int(u['usd_scale']), 'Schedule cross-price ' + d + j)
        item = {j: x[j]*a[j] for j in CORE}
        gross = sum(item.values())
        total_alt = sum(x[j]*alt[j] for j in CORE)
        low_alt = sum(x[j]*min(alt[j], a[j]) for j in CORE)
        high_alt = sum(x[j]*max(alt[j], a[j]) for j in CORE)
        named = sum(x[j] for j in CORE)
        out.add('exposure', 'idx date core_mn etf_mn direct_mn total_mn '
                'all_sch_mn min_choice max_choice stock_mn times_direct '
                'erosion_pct premium5 discount5 gross_bp one_tenth_mn one_tenth_bp '
                'core_pct_etf etf_pct_fund',
                i, d, named, int(system['etf']), direct, v, total_alt, low_alt, high_alt,
                gross, gross/direct, 100*(1-direct/gross), gross/F('1.05'), gross/F('.95'),
                10000*gross/v, gross/10, 1000*gross/v, 100*named/F(system['etf']),
                100*F(system['etf'])/v)
        for j in CORE:
            out.add('omit', 'date ticker alone_mn omit_mn direct_mn alone_gt omit_gt '
                    'omit_erode_pct largest_component largest_wrapper',
                    d, j, item[j], gross-item[j], direct, item[j]>direct, gross-item[j]>direct,
                    100*(1-direct/(gross-item[j])), item[j] == max(item.values()),
                    x[j] == max(x[l] for l in CORE))
        for width in (HALF, F(1)):
            wl = {j:(b-width*p)/(n+width*p) for j, (b, n, p) in bounds.items()}
            wh = {j:(b+width*p)/(n-width*p) for j, (b, n, p) in bounds.items()}
            low = {j: (x[j]-width)*wl[j] for j in CORE}
            high = {j: (x[j]+width)*wh[j] for j in CORE}
            # Combine adverse display error with positive price premium.
            gap = lambda value: value/F('1.05')-(direct+width)
            out.add('displays', 'date width min_mn max_mn gap_after_premium '
                    'weakest_alone_gap weakest_omission_gap largest_direct '
                    'max_alt_pct_change',
                    d, width, sum(low.values()), sum(high.values()), gap(sum(low.values())),
                    gap(min(low.values())), gap(sum(low.values())-max(low.values())),
                    direct+width, 100*max(gross-low_alt, high_alt-gross)/gross)
            envelope(d, x, c, f, wl, wh, width, out)
        allocate(d, x, a, c, h, hm, gross, out)
        snapshots[d] = dict(x=x, a=a, alt=alt, c=c, h=h, gross=gross, price=prices[0],
                            total=v, direct=direct)
    for u, v in [*zip(dates, dates[1:]), (dates[0], dates[4]), (dates[1], dates[5])]:
        changes(snapshots, u, v, out)
    return snapshots


def sizes(f, width=F()):
    """Positive width raises the ratio-based amount, negative width reduces it."""
    width = F(width)
    return {t: (F(row['foreign_equity'])+width)*100/(F(row['foreign_equity_pct'])-width/10)
            for t, row in f.items()}


def audit_margins(d, s, total, f, h, hm, out):
    discrepancy = {field: sum(int(row[field]) for row in f.values())-int(total[field])
                   for field in ('direct', 'etf', 'foreign_equity', 'foreign_t8', 'monthly_clp')}
    for field in discrepancy:
        require(abs(discrepancy[field]) <= 3, 'Unreconciled row ' + field + d)
    overall = F(s['total_usd'])
    out.add('reconcile', 'date direct_gap etf_gap equity_gap foreign_t8_gap clp_gap '
            'domestic_foreign_less_total t8_less_foreign equity_ratio_less_total '
            'max_relative_deviation_pct',
            d, *discrepancy.values(), int(s['domestic'])+int(s['foreign'])-overall,
            int(total['foreign_t8'])-int(s['foreign']), sum(h.values())-overall,
            100*max(abs(h[t]/hm[t]-1) for t in TYPES))
    for t in TYPES:
        q = f[t]
        check = F(q['foreign_t8'])*100/F(q['foreign_pct'])
        out.add('type_sizes', 'date type etf direct h_mn h_half_lo h_half_hi h_full_lo '
                'h_full_hi monthly_scaled t8_foreign_based monthly_inside_half',
                d, t, int(q['etf']), int(q['direct']), h[t], sizes(f,-HALF)[t], sizes(f,HALF)[t],
                sizes(f,-1)[t], sizes(f,1)[t], hm[t], check,
                sizes(f,-HALF)[t] <= hm[t] <= sizes(f,HALF)[t])


def changes(data, earlier, later, out):
    l, r = data[earlier], data[later]
    parts = {}
    for j in CORE:
        x0, x1, a0, a1 = l['x'][j], r['x'][j], l['a'][j], r['a'][j]
        parts[j] = ((x1-x0)*(a1+a0)/2, (a1-a0)*(x0+x1)/2, x1*a1-x0*a0)
    combined = tuple(map(sum, zip(*parts.values())))
    require(combined[-1] == r['gross']-l['gross'], 'Bridge sum')
    for item, (size, weight, change) in [*parts.items(), ('All', combined)]:
        require(size + weight == change, 'Bridge')
        out.add('changes', 'earlier later ticker wrapper_mn weight_mn total_mn opposing',
                earlier, later, item, size, weight, change, size*weight < 0)


def scenarios():
    yield 'none', None
    for s in ('single', 'provider'):
        for k in (F('0.05'), F('0.10')):
            yield s, k


def allocate(d, raw, a, c, h, hm, gross, out):
    for model in ('base', 'monthly', 'expanded'):
        x = {j: w for j, w in raw.items() if model == 'expanded' or j in (*CORE, 'VTV')}
        size = hm if model == 'monthly' else h
        for scheme, k in scenarios():
            for group in (('CDE', *TYPES) if model == 'base' else ('CDE',)):
                endpoints = []
                for sense in ('min', 'max'):
                    result = optimize(x, a, c, size, group, sense, scheme, k)
                    if result is None:
                        break
                    value, z = result
                    if scheme == 'none':
                        require(value == greedy(x, a, c, group, sense), 'Greedy contrast')
                    endpoints.append(value)
                    if model == 'base' and group == 'CDE':
                        for t in TYPES:
                            out.add('witness', 'date rule cap bound type VUG VOO IVV VTV '
                                    'other stock_in_type',
                                    d, scheme, k, sense, t, *(str(z[t, j]) for j in (*CORE,'VTV')),
                                    str(c[t]-sum(z[t, j] for j in x)), sum(a[j]*z[t, j] for j in a))
                row = [None]*7
                if len(endpoints)==2:
                    lo, hi = endpoints
                    require(0 <= lo <= hi <= gross, 'Bounds order')
                    row = [lo, hi, 100*lo/gross, 100*hi/gross, lo == 0,
                           lo <= gross/2 <= hi, hi == gross]
                out.add('allocation', 'date model rule cap target feasible lo_mn hi_mn '
                        'lo_pct hi_pct zero half all',
                        d, model, scheme, k, group, len(endpoints)==2, *row)
        for rule in ('single','provider'):
            for members in ('ABCDE','AB','CDE'):
                k, subset = min_cap(x, a, c, size, rule, members)
                trial = k if k is not None else F(100)
                result = optimize(x, a, c, size, 'CDE', 'max', rule, trial, members)
                require((result is None)==(k is None), 'Cap feasibility')
                if result is not None:
                    require(members=='ABCDE' or result[0] == (gross if members=='CDE' else 0),
                            'Threshold assignment')
                    require(k>0 and optimize(x,a,c,size,'CDE','max',rule,k-F(1,10**10),members)
                            is None, 'Threshold minimality')
                out.add('threshold', 'date model rule allowed feasible critical_pct exact_k cut',
                        d, model, rule, members, k is not None, 100*k if k is not None else None,
                        str(k) if k is not None else None, '+'.join(subset))


def envelope(d, raw, c, f, wl, wh, width, out):
    """Conservative outer bounds under independent last-digit deviations."""
    low = {j: raw[j]-width for j in (*CORE, 'VTV')}
    high = {j: raw[j]+width for j in low}
    c_low = {t: val-width for t, val in c.items()}
    c_high = {t: val+width for t, val in c.items()}
    min_s = sum(wl[j]*low[j] for j in CORE)
    max_s = sum(wh[j]*high[j] for j in CORE)
    for rule, k in scenarios():
        wide = (c_high, sizes(f,width), 'CDE')
        tight = (c_low, sizes(f,-width), 'CDE')
        lo = optimize(low, wl, *wide, 'min', rule, k)
        hi = optimize(low, wh, *wide, 'max', rule, k)
        feasible = optimize(high, wh, *tight, 'max', rule, k)
        # Dropping up to 2*width per priced column can only lower the minimum.
        # Restore all drops to the objective to bound the maximum conservatively.
        if lo is None or hi is None:
            require(feasible is None, 'Nested display boxes')
            result = [None]*4
        else:
            lower = lo[0]/max_s
            upper = min(F(1), (hi[0]+sum(wh.values())*2*width)/min_s)
            floor = optimize(high, wh, *tight, 'min', rule, k)
            result = [100*lower, 100*upper, floor is not None and floor[0] == 0,
                      feasible is not None and feasible[0] == max_s]
        out.add('rounding', 'date width rule cap feasible_optimistic feasible_pessimistic '
                'outer_lo_pct outer_hi_pct zero_always all_always',
                d, width, rule, k, lo is not None, feasible is not None, *result)
