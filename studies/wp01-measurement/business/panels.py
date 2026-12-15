"""Matched-stock attribution and binary path support. No imputed panel."""
from fractions import Fraction
from itertools import product
from math import comb
from common import rows, close


def counts(n, p):
    # Rates in percentage points with one decimal. Include both tie conventions.
    m = round(10*p)
    return tuple(x for x in range(n+1) if abs(2000*x - 2*m*n) <= n)


def reference(entrants, leavers):
    n = entrants + leavers
    tail = sum(comb(n, j) for j in range(min(entrants, leavers)+1))
    return float(min(1, Fraction(2*tail, 2**n)))


def paths(n, first, last, enters, exits, middle_max, middle_min=0):
    """Group all 8-cell histories by temporary and returning users.

    010 and 101 each account for one entry and one exit. Of those who
    only switch once any number may already have switched at the middle wave.
    Ranges below are for the displayed group, not independent cross-group budgets.
    """
    assert last-first == enters-exits
    for temp in range(min(enters, exits)+1):
        for ret in range(min(enters, exits)-temp+1):
            doubles = temp+ret
            gain, loss = enters-doubles, exits-doubles
            never, always = n-first-temp-gain, first-ret-loss
            if min(never, always) < 0:
                continue
            fixed = always + temp
            lo = max(fixed, middle_min)
            hi = min(fixed+gain+loss, middle_max)
            if hi < lo:
                continue
            # j = 011, k = 110. A distinct choice of (j,k) is a full count vector.
            vectors = sum(max(0, min(loss, hi-fixed-j)-max(0, lo-fixed-j)+1)
                          for j in range(gain+1))
            assert vectors > 0
            yield (temp, ret, never, always, gain, loss, gain+loss+doubles, lo, hi, vectors)


def decompose(n0, n1, x0, x1, m, z0, z1):
    """m is common firm count, z are active in the matched subset."""
    w0, w1 = m/n0, m/n1
    a0, a1 = 100*z0/m, 100*z1/m
    b0, b1 = 100*(x0-z0)/(n0-m), 100*(x1-z1)/(n1-m)
    total = 100*(x1/n1 - x0/n0)
    for label, fraction in [('early', 0), ('symmetric', 0.5), ('late', 1)]:
        w = (1-fraction)*w0 + fraction*w1
        direct = w*(a1-a0)
        remainder = (1-w)*(b1-b0)
        weight = (w1-w0)*((1-fraction)*(a1-b1)+fraction*(a0-b0))
        close(total, direct + remainder + weight)
        yield label, (100*w, total, direct, remainder, weight, 100*direct/total,
                      50*total/(a1-a0))


def reconstruct(out):
    raw = {(r['scope'], r['field']): float(r['value']) for r in rows('china')}
    count = out.sheet('cn_counts', 'sample wave n printed_pct first_numerator last_numerator '
                                  'compatible_count implied_pct')
    active = {}
    for scope, year in [('full', 2024), ('full', 2025), ('full', 2026),
                        ('paired', 2024), ('paired', 2026)]:
        n = int(raw[scope, ('n_' + str(year)) if scope == 'full' else 'n'])
        pct = raw[scope, 'use_' + str(year)]
        options = counts(n, pct)
        if len(options) != 1:
            raise ValueError(f'Update the reconstruction for nonunique counts {scope}, {year}, {options}')
        count(scope, year, n, pct, min(options), max(options), len(options), 100*options[0]/n)
        active[scope, year] = n, options[0]
    n0, x0 = active['full', 2024]
    nm, xm = active['full', 2025]
    n1, x1 = active['full', 2026]
    m, z0 = active['paired', 2024]
    _, z1 = active['paired', 2026]
    b, s0, s1, e, l = [int(raw['balanced', k]) for k in
                       ('n', 'active_2024', 'active_2026', 'entries', 'exits')]
    assert n0+nm+n1 == raw['study', 'three_wave_records']
    assert b <= m <= raw['study', 'at_least_two_waves']
    assert all(0 <= z-s <= m-b for z, s in ((z0, s0), (z1, s1)))
    cohorts = out.sheet('cn_groups', 'sample n0 n1 active0 active1 rate0 rate1 change_pp weight0_pct '
                                     'weight1_pct midpoint_pp')
    for name, pop0, pop1, num0, num1 in [
            ('full', n0, n1, x0, x1), ('paired', m, m, z0, z1),
            ('balanced', b, b, s0, s1), ('endpoints_only', m-b, m-b, z0-s0, z1-s1),
            ('unmatched', n0-m, n1-m, x0-z0, x1-z1)]:
        a, c = 100*num0/pop0, 100*num1/pop1
        cohorts(name, pop0, pop1, num0, num1, a, c, c-a, 100*pop0/n0, 100*pop1/n1,
                (c-a)*(pop0/n0+pop1/n1)/2)
    contributions = out.sheet('cn_decomposition', 'basis allocation weight_pct full_change_pp paired_pp '
                              'unmatched_pp reweight_pp paired_share_pct half_weight_pct')
    # The continuous comparison treats printed rates as exact, allowing fractional people.
    for source, values in [('integer', [x0, x1, z0, z1]),
                           ('rates', [n*raw[c, 'use_'+str(y)]/100
                                      for c, y, n in [('full', 2024, n0), ('full', 2026, n1),
                                                      ('paired', 2024, m), ('paired', 2026, m)]])]:
        a, d, p, q = values
        for scheme, terms in decompose(n0, n1, a, d, m, p, q):
            contributions(source, scheme, *terms)
    pert = out.sheet('cn_count_stress', 'n_active0 n_active1 paired_active0 paired_active1 '
                     'paired_pct_early paired_pct_symmetric paired_pct_late')
    for a, d, p, q in product(*(range(k-1, k+2) for k in (x0, x1, z0, z1))):
        assert 0 <= a-p <= n0-m and 0 <= d-q <= n1-m
        pert(a, d, p, q, *(r[-2] for _, r in decompose(n0, n1, a, d, m, p, q)))
    path_groups = out.sheet('cn_paths', 'temporary returners never always endpoint_entry endpoint_exit '
                            'ever_switched middle_min middle_max path_vectors')
    support = set()
    for path in paths(b, s0, s1, e, l, min(b, xm), max(0, xm-(nm-b))):
        path_groups(*path)
        support.add(path[4:6])
    rest0, rest1, rest = z0-s0, z1-s1, m-b
    remaining = {(rest1-k, rest0-k) for k in range(max(0, rest0+rest1-rest), min(rest0, rest1)+1)}
    joint = {(g+u, h+v) for (g, h), (u, v) in product(support, remaining)}
    switches = out.sheet('cn_switches', 'sample entry exit discordant sign_probability')
    for group, pairs in [('balanced', support), ('endpoints_only', remaining), ('paired', joint)]:
        for up, down in sorted(pairs):
            switches(group, up, down, up+down, reference(up, down))
