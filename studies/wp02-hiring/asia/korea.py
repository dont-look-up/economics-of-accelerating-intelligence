"""Korean repeated cross-sections. Counts are in thousands. Rates in percent."""
from itertools import permutations, product
from math import prod
from tables import rows, write, index, midpoint, require, same

BINS = ['LT3', '3to6', '6to12', '12to24', '24to36', 'GE36']
CUTS = [3, 6, 12, 24, 36]
YEARS = tuple(range(2017, 2027))
GROUPS = ['below', 'tertiary']
AGES = ['15', '20', '25']


def add_check(dest, year, label, total, parts, radius=.5):
    gap = sum(parts) - total
    limit = radius * (1 + len(parts))
    require(abs(gap) <= limit, (year, label, gap, limit))
    dest.append(dict(may=year, check=label, parts_minus_total=gap,
                     nearest_rounding_allowance=limit))


def inspect(r, check, age='15_29', radius=.5):
    y = r['may']
    require(0 < r['N'] < r['U'] < r['G'], r)
    require(0 < r['R'] <= r['W'] <= r['H'] <= r['G'], r)
    require(r['R'] <= r['E'] <= r['H'], r)
    require(all(r[b] >= 0 for b in BINS), r)
    for field, parts in [
        ('G', ['H', 'N']), ('G', ['E', 'U']), ('W', ['left', 'R']),
        ('W', BINS), ('G', ['below_G', 'tertiary_G']),
        ('N', ['below_N', 'tertiary_N']), ('H', ['below_H', 'tertiary_H']),
        ('below_G', ['below_H', 'below_N']),
        ('tertiary_G', ['tertiary_H', 'tertiary_N'])
    ]:
        add_check(check, y, age + '_' + '+'.join(parts) + '_vs_' + field,
                  r[field], [r[p] for p in parts], radius)


def rates(g, u, n):
    return dict(nonemployment=100*u/g, never=100*n/g,
                experienced_out=100*(u-n)/g, gap=100*(2*n-u)/g)


def corner_ranges(r, width):
    """Conservative independent rounding box. Repeated appearances share a value."""
    samples = [rates(r['G']+a, r['U']+b, r['N']+c)
               for a, b, c in product((-width, width), repeat=3)]
    return {key: (min(v[key] for v in samples), max(v[key] for v in samples))
            for key in samples[0]}


def level(r, age):
    g, w, n, u, p = (r[k] for k in ['G', 'W', 'N', 'U', 'P'])
    result = dict(may=r['may'], age=age, G=g, E_reported=r['E'], E_implied=g-u,
                  never_count=n, experienced_out_count=u-n,
                  still_first_wage_count=r['R'], other_employed_count=g-u-r['R'],
                  outside_leavers_count=r['T']-(g-u), employed_youth_pct=100*r['T']/p,
                  leavers_pct=100*g/p, **rates(g, u, n),
                  employed_pct=100*(g-u)/g, first_wage_pct=100*w/g,
                  first_other_pct=100*(r['H']-w)/g,
                  still_of_wage_pct=100*r['R']/w, still_of_all_pct=100*r['R']/g,
                  other_employed_pct=100*(g-u-r['R'])/g,
                  below_never_pct=100*r['below_N']/r['below_G'],
                  tertiary_never_pct=100*r['tertiary_N']/r['tertiary_G'])
    same(result['never']+result['experienced_out']+result['still_of_all_pct']+
         result['other_employed_pct'], 100)
    return result


def compare(a, b, age='15_29', width=.5):
    box0, box1 = corner_ranges(a, width), corner_ranges(b, width)
    center, alt = [], []
    for r in [a, b]:
        center.append(rates(r['G'], r['U'], r['N']))
        alt.append(rates(r['G'], r['G']-r['E'], r['G']-r['H']))
    out = []
    for key in center[0]:
        diff = center[1][key]-center[0][key]
        low, high = box1[key][0]-box0[key][1], box1[key][1]-box0[key][0]
        require(low <= diff <= high, key)
        out.append(dict(age=age, start=a['may'], end=b['may'], indicator=key,
                        change_pp=diff, rounding_min=low, rounding_max=high,
                        alternative_pp=alt[1][key]-alt[0][key]))
    same(out[0]['change_pp'], out[1]['change_pp'] + out[2]['change_pp'])
    same(out[3]['change_pp'], out[1]['change_pp'] - out[2]['change_pp'])
    return out


def decomposition(a, b):
    def factors(r):
        return [r['P'], r['G']/r['P'], (r['G']-r['U'])/r['G']]
    x, y = factors(a), factors(b)
    # Six orderings of the three factors, with the last split linearly.
    pop = completion = multiplier = 0.
    for order in permutations(range(3)):
        now = x.copy()
        for i in order:
            before = prod(now)
            now[i] = y[i]
            if i == 0:
                pop += (prod(now)-before)/6
            elif i == 1:
                completion += (prod(now)-before)/6
            else:
                multiplier += now[0]*now[1]/6
    differences = compare(a, b)
    never, exp = [-multiplier*differences[i]['change_pp']/100 for i in [1, 2]]
    leavers = (b['G']-b['U'])-(a['G']-a['U'])
    actual = b['T']-a['T']
    same(pop + completion + never + exp, leavers)
    same(never+exp, multiplier*(y[2]-x[2]))
    return dict(start=a['may'], end=b['may'], all_employed_change=actual,
                leavers_employed_change=leavers, reported_leavers_change=b['E']-a['E'],
                population=pop, leaver_share=completion, never=never,
                experienced_out=exp, outside=actual-leavers)


def waits(r):
    seen = 0
    for c, column in zip(CUTS, BINS):
        seen += r[column]
        yield dict(may=r['may'], cutoff=c, observed=seen,
                   of_wage_pct=100*seen/r['W'], of_leavers_pct=100*seen/r['G'],
                   wage_of_leavers_pct=100*r['W']/r['G'],
                   conditional_mean_months=r['mean_months'])


def wait_changes(a, b):
    for i, (x, y) in enumerate(zip(waits(a), waits(b)), 1):
        first, second = midpoint(x['wage_of_leavers_pct']/100, x['of_wage_pct'],
                                 y['wage_of_leavers_pct']/100, y['of_wage_pct'])
        overall = y['of_leavers_pct']-x['of_leavers_pct']
        same(first+second, overall)
        # Conservative range treating the c-bin sum as rounded cell by cell.
        low = 100*((y['observed']-.5*i)/(b['G']+.5) -
                   (x['observed']+.5*i)/(a['G']-.5))
        high = 100*((y['observed']+.5*i)/(b['G']-.5) -
                    (x['observed']-.5*i)/(a['G']+.5))
        yield dict(start=a['may'], end=b['may'], cutoff=x['cutoff'],
                   conditional_change=y['of_wage_pct']-x['of_wage_pct'],
                   all_change=overall, all_low=low, all_high=high,
                   reach_contribution=first, timing_contribution=second)


def strata(r, measure):
    if measure == 'N':
        vals = [(g, r[g+'_N'], r[g+'_G']) for g in GROUPS]
    else:
        vals = [(g, r[measure+'_'+g], r['P_'+g]) for g in AGES]
    total = sum(den for _, _, den in vals)
    return {g: (den/total, 100*num/den) for g, num, den in vals}


def composition(a, b, totals, measure):
    x, y = strata(a, measure), strata(b, measure)
    delta = dict(start=a['may'], end=b['may'], measure=measure)
    within, between = 0., 0.
    details = []
    for g in x:
        mix, rate = midpoint(*x[g], *y[g])
        within += rate
        between += mix
        details.append(dict(**delta, group=g, weight0=x[g][0], weight1=y[g][0],
                            rate0=x[g][1], rate1=y[g][1], within=rate, mix=mix))
    den = 'G' if measure == 'N' else 'P'
    u, v = totals[a['may']], totals[b['may']]
    change = 100*(v[measure]/v[den]-u[measure]/u[den])
    reconcile = change-within-between
    require(abs(reconcile) < .15, (measure, reconcile))
    return dict(**delta, published_change=change, within=within,
                composition=between, reconciliation=reconcile), details


def run(out):
    original = index('kr_15_29')
    wider = index('kr_15_34')
    direct = index('kr_ages')
    five = index('kr_five_year')
    checks, levels, changes, mixes, parts = [], [], [], [], []
    require(tuple(original) == tuple(five) == YEARS, 'years')
    require(tuple(wider) == tuple(direct) == (2025, 2026), 'older years')
    for r in rows('kr_edition_checks'):
        for k in ['G', 'E', 'U', 'H', 'N']:
            same(r[k], original[r['may']][k])
    fixed = []
    for y, r in original.items():
        inspect(r, checks)
        levels.append(level(r, '15_29'))
        rates_by_age = dict(may=y)
        for k in ['P', 'G', 'T']:
            add_check(checks, y, '5yr_'+k, r[k], [five[y][k+'_'+i] for i in AGES])
        for k in ['G', 'T']:
            now, base = strata(five[y], k), strata(five[2022], k)
            rates_by_age[k+'_raw'] = 100*r[k]/r['P']
            rates_by_age[k+'_std2022'] = sum(base[g][0]*now[g][1] for g in AGES)
        fixed.append(rates_by_age)
    intervals = [(y, y+d) for d in (1, 4) for y in YEARS if y+d <= YEARS[-1]]
    for s, t in intervals:
        changes.extend(compare(original[s], original[t]))
        for k in ['N', 'G', 'T']:
            data = original if k == 'N' else five
            total, details = composition(data[s], data[t], original, k)
            mixes.append(total)
            parts.extend(details)
    older = {}
    for y in wider:
        for k in ['P', 'T']:
            wider[y][k] = direct[y]['wide_'+k]
        inspect(wider[y], checks, '15_34')
        older[y] = {k: wider[y][k]-original[y][k] for k in original[y]
                    if k not in ['may', 'edition', 'mean_months']}
        older[y]['may'] = y
        inspect(older[y], checks, '30_34', 1)
        for k in ['P', 'T', 'G']:
            add_check(checks, y, 'older_direct_'+k, wider[y][k],
                      [original[y][k], direct[y]['direct_'+k]])
        levels += [level(wider[y], '15_34'), level(older[y], '30_34')]
    for tag, data in [('youth', original), ('older', older)]:
        g0, g1 = (data[y]['G'] for y in [2025, 2026])
        add_check(checks, 2026, tag+'_published_delta_G',
                  direct[2026][tag+'_change_G'], [g1, -g0], .5 if tag=='youth' else 1)
    for group, name, width in [(wider, '15_34', .5), (older, '30_34', 1.)]:
        changes.extend(compare(group[2025], group[2026], name, width))
    write(out, 'kr_margins', checks)
    write(out, 'kr_age_profile', fixed)
    write(out, 'kr_levels', levels)
    write(out, 'kr_changes', changes)
    write(out, 'kr_employment', (decomposition(original[s], original[t])
                                 for s, t in intervals))
    write(out, 'kr_composition', mixes)
    write(out, 'kr_groups', parts)
    write(out, 'kr_waits', (d for r in original.values() for d in waits(r)))
    write(out, 'kr_wait_changes', (d for s, t in intervals
                                  for d in wait_changes(original[s], original[t])))
