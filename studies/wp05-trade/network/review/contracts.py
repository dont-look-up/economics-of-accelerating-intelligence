"""Reviewer counterexamples. The order vectors and common mix are assumptions."""
from fractions import Fraction as F
from itertools import product
from independent import (get_path, data, partition, PATTERNS, adoption, quantity,
                         vertices, receipts, qlimits, fmt)


def payoffs(s, volumes, theta, separate, fee=8, margin=F('.6')):
    """Exact ledger per 100 initial sales, domestic exporter, passive stakes."""
    gain = [(43-fee)*q-30 for q in volumes]
    bundled = sum(a*b for a, b in zip(gain, s)) > 0
    switches = tuple((g > 0 if separate else bundled) for g in gain)
    profit = wages = resident = F(0)
    for weight, q, enabled in zip(s, volumes, switches):
        if not enabled:
            continue
        profit += weight*((43-fee)*q-30)
        wages += weight*(42*q-60)
        resident += weight*receipts(q, F(fee, 100), 1, margin, theta)
    returned = sum(x*q for x, q, on in zip(s, volumes, switches) if on)*theta*margin*fee
    assert profit+wages+returned == resident
    return switches, profit, wages, resident


def run(base):
    r = data(base)['INR_crore'][1]
    dest = partition(r)[0]
    s = tuple(d/r['total'] for d in dest)
    vols = PATTERNS['diversion']
    k = dest[1]/r['BPO']
    print('Pattern B, fee 8, passive stakes, common mix, Q if adopted everywhere')
    print(fmt((*s, quantity(s, 'diversion'))))
    for theta in (0, 1):
        joint, split = [payoffs(s, vols, theta, flag) for flag in (False, True)]
        assert joint[0] == (True, True, True) and split[0] == (False, True, True)
        assert joint[-1] < 0 < split[-1]
        assert split[1]-joint[1] == s[0]*(30-35*vols[0]) > 0
        print('Theta', theta, 'changes in exporter profit, wages, resident income')
        print('Bundled ', fmt(joint[1:]))
        print('Separate', fmt(split[1:]))
    print('Private gain from permitting separate adoption', fmt((split[1]-joint[1],)))
    # Choices are constant on this box. The extrema are attained on its corners.
    shocks = product([F('-.01'), F('.01')], repeat=3)
    shifted = [tuple(q+x for q, x in zip(vols, z)) for z in shocks]
    for separate, choice in [(False, joint[0]), (True, split[0])]:
        rows = [payoffs(s, q, theta, separate) for q in shifted for theta in [0, 1]]
        assert all(row[0] == choice for row in rows)
        lo, hi = min(x[-1] for x in rows), max(x[-1] for x in rows)
        assert (lo > 0 if separate else hi < 0)
        print('Order perturbations +/-0.01 and theta in [0,1], separate', separate, fmt((lo, hi)))
    v = vertices(r, F(1))
    assert min(dest[0], dest[2]) >= r['BPO']
    assert (1-k, k, F(0)) in v and (0, 0, 1) in v
    c = [F('81.8')*q-90 for q in vols]
    assert (c[1], c[2]) == (F('-.02'), F('16.34'))
    for x in v:
        assert payoffs(x, vols, 1, True)[-1] == c[1]*x[1]+c[2]*x[2]
    y = [payoffs(x, vols, 1, True)[-1] for x in v]
    assert (min(y), max(y)) == (k*c[1], c[2])
    # For fixed US u, UK spans [0,min(k,1-u)]. The lower bound first
    # crosses zero before the kink 1-k. All-US yields zero.
    cross = 1-(c[2]-c[1])*k/c[2]
    assert 0 < cross < 1-k
    assert payoffs((cross, k, 1-cross-k), vols, 1, True)[-1] == 0
    print('Theta 1, no cap, separate, lower, upper, US share cutoff, UK factor at zero')
    print(fmt((min(y), max(y), cross, 90/F('81.8'))))
    critical = F(6, 7)
    assert not adoption(critical, F('.08'))
    # Any Q here is reached along the edge with no UK BPO.
    assert vols[0] < critical < vols[2]
    print('Theta 1, no cap, bundled, infimum excluded, maximum included')
    print(fmt((receipts(critical, F('.08'), 1, F('.60'), 1), max(y))))
    x = (F('.24'), F(0), F('.76'))
    assert all(share*r['BPO'] <= d for share, d in zip(x, dest))
    low, high = [payoffs(x, vols, 1, False, f) for f in (8, 20)]
    assert low[-1] > 0 and not any(high[0])
    q = quantity(x, 'diversion')
    print('US 24%, UK 0%, rest 76%, Q, fee 8 actual, fee 20 conditional, fee 20 actual')
    print(fmt((q, low[-1], receipts(q, F('.20'), 1, F('.60'), 1), high[-1])))
    # Private high-fee rejection relies on a hard ceiling on the order response.
    assert not adoption(F('1.30'), F('.20')) and adoption(F('1.31'), F('.20'))
    print('High-fee concentration in rest, break-even Q, proportional increase from 1.30 (%)')
    print(fmt((F(30, 23), 100*(F(30, 23)/F('1.30')-1))))
    # Alternate purchasing coalition, foreign provider, passive investors receive
    # the other Indian claims. The internalized claim is included in theta.
    lam, fee, mu = F('.30'), F('.20'), F('.60')
    qs = qlimits(r, F(1), 'expansion')
    profit = lambda q: 100*(q*(F('.43')-fee+lam*mu*fee)-F('.30'))
    for q in qs:
        assert adoption(q, fee, internal=lam) and not adoption(q, fee)
        assert profit(q) > 0 and receipts(q, fee, 1, mu, lam) < 0
    print('High fee in pattern A, 30% internalized, private profit range, resident range at theta .30')
    print(fmt((*map(profit, qs), *(receipts(q, fee, 1, mu, lam) for q in qs))))


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(get_path())
