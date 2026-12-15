"""Direct employment responses in two business survey programmes."""
import math
from datetime import date
from itertools import product
from common import box, rows, factors, vertices, weighted, close


def difference_se(s1, s2, s0):
    # Under adding up, Var(p+ + p-) = Var(p0).
    if not abs(s1-s2) <= s0 <= s1+s2:
        raise ValueError('Incompatible covariance triangle')
    cov = (s0*s0 - s1*s1 - s2*s2)/2
    return cov, math.sqrt(s1*s1+s2*s2-2*cov)


def united_states(out):
    rates = out.sheet('us_incidence', 'wave weight period change_pp balance_pp break_even_ratio')
    errors = out.sheet('us_precision', 'weight balance_pp covariance_pp2 correlation se_pp '
                       'normal_low normal_high se_independent se_unrestricted_upper '
                       'balance_min balance_max se_min se_max envelope_min envelope_max')
    for r in rows('us_attribution'):
        x, y, z = [float(r[k]) for k in ('up', 'down', 'same')]
        close(x+y+z, 100)
        d = x-y
        rates(r['wave'], r['weight'], r['period'], x+y, d, x/y)
        if not r['se_up']:
            continue
        a, b, c = [float(r['se_'+k]) for k in ('up', 'down', 'same')]
        cov, se = difference_se(a, b, c)
        # All 8 corners satisfy the triangle inequalities. By convexity the full
        # box is feasible. The radicand is monotone in each positive coordinate.
        se_values = [difference_se(*triple)[1] for triple in
                     product(*(box(v, 0.005) for v in (a, b, c)))]
        ranges = [i-j for i, j, _ in vertices([x, y, z], 0.05)]
        errors(r['weight'], d, cov, cov/(a*b), se, d-1.96*se, d+1.96*se,
               math.hypot(a, b), a+b, min(ranges), max(ranges), min(se_values), max(se_values),
               min(ranges)-1.96*max(se_values), max(ranges)+1.96*max(se_values))
    data = {r['status']: r for r in rows('us_outcomes')}
    profile = out.sheet('us_profiles', 'outcome printed recomputed min_mean max_mean rounding_possible '
                        'raw_user_gap_pp indicator_pp indicator_se_pp profile_mean_pp')
    statuses = ['yes', 'no', 'unknown']
    shares = [float(data[k]['share']) for k in statuses]
    allowed = vertices(shares, 0.05)
    for r in rows('us_controls'):
        name = r['outcome']
        x = [float(data[k][name]) for k in statuses]
        published = float(data['all'][name])
        allowed_means = [weighted(x, w) for w in allowed]
        low = min(allowed_means)-0.05
        high = max(allowed_means)+0.05
        profile(name, published, weighted(x, shares), low, high,
                int(low <= published+0.05 and high >= published-0.05), x[0]-x[1],
                float(r['use_indicator_pp']), 100*float(r['use_indicator_se_unit']),
                float(r['mean_pct']))


def shift(d, n):
    """The instrument fieldwork dates are never February 29."""
    return d.replace(year=d.year+n)


def windows(a, b):
    # Calendar windows are half-open. Interviews may occur anywhere in collection.
    plan = [date.fromisoformat(a[k]) for k in ('from', 'to')]
    follow = [date.fromisoformat(b[k]) for k in ('from', 'to')]
    overlap = [(min(shift(d, 1), t) - max(d, shift(t, -1))).days
               for d, t in product(plan, follow)]
    return min(overlap), max(overlap)


def canada(out):
    wave = {(int(r['year']), int(r['quarter'])): r for r in rows('ca_waves')}
    use = {k: float(r['yes']) for k, r in wave.items()}
    schedule = out.sheet('ca_windows', 'origin overlap_min_days overlap_max_days actual_less_plan_pp '
                         'undecided_conversion_pct actual_less_prior_pp')
    for t in (2024, 2025):
        p = wave[t, 3]
        f = wave[t+1, 2]
        delta = use[t+1, 2] - use[t, 3]
        schedule(t, *windows(p, f), delta, 100*delta/float(p['unsure']), use[t+1, 2]-use[t, 2])
    outcome = {}
    shares = out.sheet('ca_direct', 'year quarter item use_pct conditional_pct equivalent_pct '
                       'known_pct known_equivalent_pct')
    changes = out.sheet('ca_direct_change', 'quarter item conditional_change_pp frame_change_pp '
                        'adoption_pp conditional_pp')
    stress = out.sheet('ca_direct_stress', 'year balance_erasing_missing_pct '
                       'minimum_task_no_fall_pct minimum_task_same_pct')
    for row in rows('ca_responses'):
        y, q = int(row['year']), int(row['quarter'])
        vals = {k: float(v) for k, v in row.items() if k not in ('year', 'quarter') and v}
        vals['balance'] = vals['up'] - vals['down']
        vals['any'] = vals['up'] + vals['down']
        close(vals['any'] + vals['same'] + vals.get('unknown', 0), 100)
        if q == 2:
            vals['substantial'] = vals['moderate'] + vals['large']
            close(vals['substantial'] + vals['small'] + vals['none'], 100)
            d = abs(vals['balance'])
            stress(y, 100*d/(100+d), max(0, vals['substantial']-vals['down']),
                   max(0, vals['substantial']+vals['same']-100))
        u = use[y, q]
        for k, value in vals.items():
            eq = u*value/100
            known = known_eq = None
            if q == 3 and k in ('up', 'down', 'any', 'balance', 'same'):
                known = 100*value/(100-vals['unknown'])
                known_eq = u*known/100
            shares(y, q, k, u, value, eq, known, known_eq)
            outcome[y, q, k] = (value, eq, known, known_eq)
    for y, q, k in outcome:
        if y == 2024:
            c0 = outcome[y, q, k][0]
            c1 = outcome[y+1, q, k][0]
            changes(q, k, c1-c0, *factors(use[y, q], use[y+1, q], c0, c1))
    check = out.sheet('ca_plan_match', 'origin item base previous plan next_observed next_less_plan_pp '
                      'next_less_previous_pp plan_error_advantage_pp')
    for y, q, k in outcome:
        if (y, q) != (2024, 3) or (y+1, 2, k) not in outcome:
            continue
        for col, base in enumerate(('conditional', 'equivalent', 'known', 'known_equivalent')):
            plan = outcome[y, 3, k][col]
            if plan is None:
                continue
            prior = outcome[y, 2, k][col % 2]
            later = outcome[y+1, 2, k][col % 2]
            check(y, k, base, prior, plan, later, later-plan, later-prior,
                  abs(later-prior)-abs(later-plan))
    sizes = {r['id']: float(r['yes_pct']) for r in rows('ca_use') if r['year']=='2026'}
    recent = out.sheet('ca_training', 'size item use_pct conditional_pct equivalent_pct')
    for r in rows('ca_training_2026'):
        for k in ('employee_training', 'executive_training', 'hire_skilled', 'consultant'):
            if r[k]:
                u = sizes[r['size']]
                p = float(r[k])
                recent(r['size'], k, u, p, u*p/100)
