"""Additional T3 diagnostics and allocation choices following internal review.

All inputs are cited in sources.md. All arithmetic here uses fractions. The
base T3 model continues to run unchanged in network.py and audit.py.
"""
from fractions import Fraction as F
from itertools import product
from network import read, save, source, buyers, quantity, interval


def constants():
    rows = read('comparators.csv')
    items = {r['item']: F(r['value']) for r in rows}
    assert len(items) == len(rows)
    return items


def restrict_universe(total, combined, m1, reported, reported_m1, upper):
    """Attain minimum or maximum reported overlap, using just two reported margins."""
    gap, rest_m1 = total-reported, m1-reported_m1
    assert 0 <= rest_m1 <= gap and 0 <= reported_m1 <= reported
    in_reported = min(reported, combined) if upper else max(0, combined-gap)
    in_gap = combined-in_reported
    pieces = []
    for label, T, D, M in [('reported', reported, in_reported, reported_m1),
                           ('gap', gap, in_gap, rest_m1)]:
        # Any feasible completion of the gap works. Choose its smallest overlap.
        cell = interval(T, D, M)[int(upper and label == 'reported')]
        block = cell, D-cell, M-cell, T-D-M+cell
        assert sum(block) == T and min(block) >= 0
        pieces.append((label, block))
    all_cells = [sum(v) for v in zip(*(block for _, block in pieces))]
    assert all_cells[0]+all_cells[1] == combined and all_cells[0]+all_cells[2] == m1
    return pieces


def population():
    rows = read('margins.csv')
    added, partitions, classes = [], [], []
    sup = read('supplement.csv')
    for row in rows:
        v = source(row)
        t, us, c = v['total'], v['US'], v['computer']
        low, high = interval(t, us, c)
        classes.append(dict(period=row['period'], unit=row['unit'], US=us, computer=c,
                            US_computer_lo=low, US_computer_hi=high,
                            share_of_computer_min_pct=100*low/c,
                            share_of_computer_max_pct=100*high/c))
        if row['unit'] != 'INR_crore':
            continue
        m = next(r for r in sup if r['period'] == row['period'])
        r1 = F(m['reported_m1'])
        limits = []
        for upper in (False, True):
            pieces = restrict_universe(t, v['combined'], v['mode1'], v['respondent_total'], r1, upper)
            limits.append(pieces[0][1][0])
            for group, (a, b, d, e) in pieces:
                partitions.append(dict(period=row['period'], reported_target='hi' if upper else 'lo',
                                       stratum=group, pair_M1=a, pair_other=b,
                                       rest_M1=d, rest_other=e))
        added.append((v, *interval(t, v['combined'], v['mode1']), *limits))
    save('classification.csv', classes)
    save('strata.csv', partitions)
    (old, lo0, hi0, rlo0, rhi0), (new, lo1, hi1, rlo1, rhi1) = added
    floor = lo1-hi0
    assert floor > 0
    coverage = 100*floor/old['total']
    change = floor/(old['total']+new['total'])
    # Reallocate up to change*T from the combined pair to other markets
    # in the second year, in the reverse direction in the first year.
    old_max = interval(old['total'],old['combined']+change*old['total'],old['mode1'])[1]
    new_min = interval(new['total'],new['combined']-change*new['total'],new['mode1'])[0]
    assert old_max == new_min
    fx = constants()
    ea, eb = fx['average_2024_25'], fx['average_2025_26']
    radius = F(1,20)
    save('coverage_stress.csv', [dict(
        unit='INR_crore', final_low=floor, final_high=hi1-lo0,
        restricted_report_low=rlo1-rhi0, restricted_report_high=rhi1-rlo0,
        omitted_old_for_zero=floor, omitted_old_pct=coverage,
        both_reassigned_pct_of_annual_totals=100*change, common_cell_at_equality=old_max,
        new_related_increment_pct_of_lower=100*floor/lo1,
        annual_rate_low_USD_bn=(lo1/(eb+radius)-hi0/(ea-radius))/100,
        annual_rate_high_USD_bn=(hi1/(eb-radius)-lo0/(ea+radius))/100)])
    g = fx['india_computer_domestic']+fx['india_computer_foreign']
    S = fx['india_us_all']
    assert 0 < g < S < 100-g
    # Compare separately. These are different populations and denominators.
    save('oecd_scope.csv', [dict(year=2024, US_all_pct=S, industry_pct=g,
                                 share_of_industry_US_min_pct=100*max(F(0),g+S-100)/g,
                                 share_of_industry_US_max_pct=100*min(g,S)/g)])
    return new


def affiliate():
    """Compare an alternative inclusion-exclusion computation with full-table witnesses."""
    base = read('review/reverse.csv')
    rows = read('review/reverse_bounds.csv')
    for row in rows:
        bounds = []
        for raw in base:
            g = {k:F(value) for k,value in raw.items() if k != 'period'}
            h = row['host_group']
            host = {'US': g['US'], 'UK': g['UK'], 'combined':g['US']+g['UK'],
                    'rest':g['total']-g['US']-g['UK']}[h]
            bounds.append(interval(g['total'], host, g[row['activity']]))
        (l,u),(v,w) = bounds
        assert [l,u,v,w,v-u,w-l] == [F(row[k]) for k in
                  ('old_lo','old_hi','new_lo','new_hi','min_change','max_change')]
    uk = {r['activity']:r for r in rows if r['host_group']=='UK'}
    decline = -F(uk['BPO']['all_activity_change'])
    assert decline > 0
    save('affiliate_check.csv', [dict(UK_decline=decline,
         UK_other_min_fall=-F(uk['other_services']['max_change']),
         UK_other_fall_min_pct=-100*F(uk['other_services']['max_change'])/decline,
         UK_BPO_fall_max_pct=-100*F(uk['BPO']['min_change'])/decline)])


def decisions(s, q, fee, factor, retire, stake, split):
    """Trade accounting per initial 100, full downstream resident ownership.

    The old technology is feasible in every market. Stake is the pre-existing
    downstream owner's fraction of foreign profit from these transactions.
    Attributing that stake to all residents once suffices for the country account.
    """
    assert sum(s)==1 and min(s) >= 0 and len(s)==len(q)==3
    assert factor > 0 and 0 <= retire <= min(fee,10) and 0 <= stake <= 1
    assert min(q) > 0
    mu = F(3,5)
    w = F(60)/factor
    margin = 85+retire-fee-w
    own_margin = margin+stake*mu*fee
    Q = sum(x*y for x,y in zip(s,q))
    bundle = own_margin*Q>30
    choices = tuple((own_margin*y>30 if split else bundle) for y in q)
    switched = sum((x for x,j in zip(s,choices) if j),F(0))
    automated = sum((x*y for x,y,j in zip(s,q,choices) if j),F(0))
    old = 1-switched
    sales = 100*old + 95*automated
    wages = 60*old+w*automated
    profit = 30*old+margin*automated
    legacy = 10*old+(10-retire)*automated
    upstream = fee*automated
    rent = mu*upstream
    reward = profit+stake*rent
    assert 0 <= switched <= 1 and reward >= 30 and min(sales,wages,profit,legacy,upstream) >= 0
    assert wages+legacy+profit+upstream == sales
    def country(theta):
        assert stake <= theta <= 1
        income = wages+profit+theta*rent
        assert income == sales-legacy-(1-mu)*upstream-(1-theta)*rent
        assert income == 90*old+(85+retire-fee+theta*mu*fee)*automated
        return income
    # Separate the hypothetical all-market offer from the chosen portfolio.
    # These reference conditions remain for one decision even when split=True.
    offer = own_margin*Q-30
    proposal_low = Q*(85+retire-fee+stake*mu*fee)-90
    proposal_high = Q*(85+retire-fee+mu*fee)-90
    assert reward-30 >= max(offer,F(0))
    if not split:
        assert reward-30 == max(offer,F(0))
        assert country(stake)-90 == (proposal_low if bundle else 0)
        assert country(1)-90 == (proposal_high if bundle else 0)
    den = 85+retire-fee+stake*mu*fee-30/Q
    assert den > 0
    return dict(US=int(choices[0]), UK=int(choices[1]), rest=int(choices[2]),
                initial_adopting_share=switched, Q_if_all=Q, adopted_output=automated,
                bundle_gain_needed_pct=100*(60/den-1), bundle_retirement_needed=30/Q-(own_margin-retire),
                bundle_offer_gain=offer, bundle_offer_delta_Y_stake=proposal_low,
                bundle_offer_delta_Y_full=proposal_high,
                sales=sales, wages=wages, exporter_profit=profit, legacy_spend=legacy,
                fee_spend=upstream, provider_profit=rent, private_gain=reward-30,
                delta_wages=wages-60, delta_Y_stake=country(stake)-90, delta_Y_full=country(1)-90)


def scenarios(latest):
    s = tuple(latest[h]/latest['total'] for h in buyers)
    benchmark = constants()['issues_per_hour_gain']
    rows = []
    for order, f in product(quantity, (8,20)):
        q = tuple(F(v,100) for v in quantity[order])
        g0 = F(10,7)
        changes = [('base',g0,0,0),
                   ('lower', 1+(benchmark-1)/100,0,0),
                   ('benchmark', 1+benchmark/100,0,0),
                   ('upper', 1+(benchmark+1)/100,0,0),
                   ('retire2',g0,2,0),
                   ('retire_max',g0,min(10,f),0),
                   ('control',g0,0,F('.3'))]
        for name, factor, retire, stake in changes:
            pair = []
            for split in (False,True):
                effects = decisions(s,q,f,factor,retire,stake,split)
                rows.append(dict(pattern='A' if order=='diffusion' else 'B',
                        fee=f, probe=name, separate=int(split), productivity_factor=factor,
                        retired_per_unit=retire, private_stake=stake, **effects))
                pair.append(effects)
            assert pair[0]['private_gain'] <= pair[1]['private_gain']
    save('decisions.csv',rows)


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    affiliate()
    scenarios(population())
