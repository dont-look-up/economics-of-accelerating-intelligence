"""Brazilian TIC Empresas coverage, denominators and changes by size."""
from common import rows, vertices, factors, mean, box
from itertools import product


def eligibility(r):
    a, b = r['it_yes'], r['it_no']
    s = r['specialist_if_no']
    bounds = vertices([r['it_'+k] for k in ('yes', 'no', 'unknown', 'missing')], 0.5)
    if s is None:
        return a, a, min(v[0] for v in bounds), max(v[0] for v in bounds)
    gates = [yes + no*f/100 for (yes, no, _, _), f in product(bounds, box(s, 0.5))]
    return a+b*s/100, a+(100-a)*s/100, min(gates), max(gates)


def reconstruct(out):
    frame = {}
    gates = out.sheet('br_route', 'year size whole_pct gate_pct complement_gate_pct gate_min '
                      'gate_max use_inside_pct use_inside_min use_inside_max')
    reach = out.sheet('br_reach', 'year size kind use_pct conditional_pct frame_pct rounding_min '
                      'rounding_max')
    change = out.sheet('br_change', 'size kind change_pp rounding_min rounding_max use_pp '
                       'conditional_pp')
    terms = out.sheet('br_route_change', 'size use_change_pp gate_pp inside_pp outside_2024_pct '
                      'reversal_pct reversal_min reversal_max')
    types = ('hr', 'workflow', 'movement')
    groups = ('10-49', '50-249', '250+')
    calculated = {}
    for row in rows('br_enterprises'):
        year, size = int(row['year']), row['size']
        values = {k: float(v) if v else None for k, v in row.items() if k not in ('year', 'size')}
        gate, comp, low, high = eligibility(values)
        use = values['ai']
        u0, u1 = box(use, 0.5)
        conditional = 100*use/gate
        assert u1 <= low
        gates(year, size, use, gate, comp, low, high, conditional, 100*u0/high, 100*u1/low)
        frame[year, size] = (values, gate, conditional, low, high)
        for kind in types:
            c = values[kind]
            lo, hi = box(c, 0.5)
            item = (use*c/100, u0*lo/100, u1*hi/100)
            calculated[year, size, kind] = item
            reach(year, size, kind, use, c, *item)
    for year in sorted({k[0] for k in frame}):
        for kind in types:
            pool = [calculated[year, size, kind] for size in groups]
            item = tuple(mean(column) for column in zip(*pool))
            calculated[year, 'equal', kind] = item
            # Equal weighting by size is applied to products, not to both factors separately.
            use = mean([frame[year, size][0]['ai'] for size in groups])
            reach(year, 'equal', kind, use, 100*item[0]/use, *item)
    components = {}
    for size in ('all', *groups):
        a, q0, i0, qlo, qhi = frame[2024, size]
        b, q1, i1, _, _ = frame[2025, size]
        gap = b['ai'] - a['ai']
        terms(size, *factors(q0, q1, i0, i1), 100-q0, 100*gap/(100-q0),
              100*(gap-1)/(100-qlo), 100*(gap+1)/(100-qhi))
        for kind in types:
            d, use, cond = factors(a['ai'], b['ai'], a[kind], b[kind])
            _, lo0, hi0 = calculated[2024, size, kind]
            _, lo1, hi1 = calculated[2025, size, kind]
            components[size, kind] = (d, lo1-hi0, hi1-lo0, use, cond)
            change(size, kind, *components[size, kind])
    for kind in types:
        cols = zip(*(components[size, kind] for size in groups))
        change('equal', kind, *(mean(c) for c in cols))
