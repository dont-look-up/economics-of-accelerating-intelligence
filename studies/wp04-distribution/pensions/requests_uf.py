"""Chile. Request maxima, weights, counterexamples and early cash."""
from __future__ import annotations

from datetime import date
from math import ceil, floor

from common import F, HALF, PCT, read, panel, require

BANDS = ('below35', '35to350', '350to1500', 'above1500')
CUTS = (F(0), F(35), F(350), F(1500))
GRID = (F('-.01'), F('-.001'), F('.001'), F('.01'))


def value(b):
    return min(b, max(F(35), min(b/10, F(150))))


def cash(w, early=F()):
    """early is the share of the second instalment received by the horizon."""
    return w if w <= 35 else w*(1+early)/2


def run(out):
    data = panel('cl_requests', 'band')
    status = panel('cl_status', 'kind', 'status')
    n = {k:int(r['n']) for k,r in data.items()}
    means = [int(data[b]['mean_clp']) for b in BANDS]
    known = sum(n[b] for b in BANDS)
    miss = n['unknown']
    require(known+miss == n['All'] == int(status['requested','All']['n']), 'Requests')
    counts = [n[b] for b in BANDS]
    for k,r in data.items():
        require(abs(F(100*n[k], n['All']) - F(r['share_pct'])) <= F('.05'), 'Shares '+k)
    for kind in ('requested','paid'):
        subset = [r for (a,b), r in status.items() if a==kind and b!='All']
        total = status[kind, 'All']
        people = sum(int(r['n']) for r in subset)
        required_value = people * int(total['mean_clp'])
        items = sum(int(r['n'])*int(r['mean_clp']) for r in subset)
        require(people == int(total['n']), 'Status counts')
        out.add('status', 'version persons printed_mean reconstructed_mean '
                'weighted_difference_clp compatible_nearest_peso',
                kind, people, total['mean_clp'], F(items,people),
                items-required_value, abs(items-required_value) <= people)
    for b in ('active','pending_pension','pensioner','survivor','All'):
        a,p = (status[k,b] for k in ('requested','paid'))
        na,np = int(a['n']),int(p['n'])
        out.add('paid', 'status request_n paid_n gap_n request_mean paid_mean '
                'request_total_clp paid_total_clp',
                b, na, np, na-np, a['mean_clp'], p['mean_clp'],
                na*int(a['mean_clp']), np*int(p['mean_clp']))
    active = [status['requested',x] for x in ('active','pending_pension')]
    tot = int(status['working_paper','active']['n'])
    require(sum(int(r['n']) for r in active)==tot, 'Active pooling')
    part = sum(int(r['n'])*int(r['mean_clp']) for r in active)
    expected = int(status['working_paper','active']['mean_clp'])
    out.add('status', 'version persons printed_mean reconstructed_mean '
            'weighted_difference_clp compatible_nearest_peso',
            'pooled_active',tot,expected,F(part,tot),part-tot*expected,abs(part-tot*expected)<=tot)

    # The full withdrawal plus the ten-percent segment have unit local
    # elasticity. The other segments have zero interior slope.
    slope_count = counts[0]+F(counts[2],10)
    elastic_count = counts[0]+counts[2]
    values = [c*m for c,m in zip(counts, means)]
    paid = sum(values)
    cash_elastic = values[0]+values[2]
    total = int(data['All']['mean_clp'])*n['All']
    unknown_resid = total-paid
    survivor = status['requested','survivor']
    extra = miss - int(survivor['n'])
    require(extra>0 and unknown_resid>0, 'Missing stratum')
    extra_value = unknown_resid-int(survivor['n'])*int(survivor['mean_clp'])
    ratio_sum = sum(c*F(data[b]['mean_pct']) for c,b in zip(counts, BANDS))
    ratio_error = F(counts[1]+counts[3],20)
    for denom, size in [('known',known), ('all_zero_missing',n['All'])]:
        lo = (ratio_sum-ratio_error)/size
        hi = (ratio_sum+ratio_error)/size
        for source, printed in [('release',F(data['All']['mean_pct'])),
                                ('companion',F(status['working_paper','All']['mean_pct']))]:
            out.add('ratio_check', 'denominator version published_pct weighted_pct '
                    'display_lo_pct display_hi_pct compatible',
                    denom, source, printed,ratio_sum/size,lo,hi,
                    lo<=printed+F('.05') and hi>=printed-F('.05'))
    delta = (n['All']+known)*HALF
    out.add('unclassified', 'total_n known_n missing_n survivor_n residual_n '
            'known_value_clp total_value_clp residual_value_clp residual_mean_lo '
            'residual_mean_hi residual_less_survivors_mean',
            n['All'],known,miss,int(survivor['n']),extra,paid,total,unknown_resid,
            (unknown_resid-delta)/miss,(unknown_resid+delta)/miss,F(extra_value,extra))
    report = lambda name, mid, low, high: out.add(
        'local', 'metric known all_low all_high', name, mid, low, high)
    report('slope_by_person',slope_count/known,slope_count/n['All'],
           (slope_count+miss)/n['All'])
    report('elasticity_by_person', F(elastic_count,known),F(elastic_count,n['All']),
           F(elastic_count+miss,n['All']))
    report('elasticity_by_value_stylised',F(cash_elastic,paid),F(cash_elastic,total),
           F(cash_elastic+unknown_resid,total))
    report('depletion_share', F(counts[0],known),F(counts[0],n['All']),
           F(counts[0]+miss,n['All']))
    # First instalment only under full draws. Missing value is allowed in
    # either an unsplit slope-one band or an unsplit flat band for outer bounds.
    first_elastic = values[0]+F(values[2],2)
    first = values[0]+values[1]+F(values[2]+values[3],2)
    report('early_elasticity_by_value_stylised',first_elastic/first,
           first_elastic/(first+unknown_resid),(first_elastic+unknown_resid)/(first+unknown_resid))

    uf = read('../extra/uf')
    for r in uf:
        day = date.fromisoformat
        require((day(r['end'])-day(r['start'])).days+1==int(r['days']), 'UF days')
    umin = min(F(r['minimum_uf']) for r in uf)
    umax = max(F(r['maximum_uf']) for r in uf)
    requests_test(data, counts, umin, umax, out)
    max_envelope(counts, miss, values, umin, umax, out)
    finite(counts, miss, data[BANDS[1]], out)
    examples(out)
    overlap(counts, known, miss, out)


def requests_test(data, counts, umin, umax, out):
    marks = {r['date']:F(r['clp_per_uf']) for r in read('../extra/endpoints')}
    require(min(marks.values())==umin and max(marks.values())==umax, 'UF anchors')
    for i, cap in ((1,35),(3,150)):
        count = counts[i]
        require(count%2, 'Odd count needed for median')
        m = int(data[BANDS[i]]['mean_clp'])
        med = int(data[BANDS[i]]['median_clp'])
        high, low = (count+1)//2, count//2
        # Allow half-peso display rounding in the two statistics. The
        # supplied daily UF is in CLP to the cent. Also stress one peso of
        # individual unit rounding on top of the nominal lower support.
        for haircut, margin in ((F(),0),(F(),1),(PCT,1)):
            lower = cap*umin*(1-haircut)-margin
            upper = cap*umax*(1+haircut)+margin
            med_lo, med_hi, mean_hi = med-HALF, med+HALF, m+HALF
            min_mean = (low*lower+high*max(lower,med_lo))/count
            max_mean = (low*upper+high*min(upper,med_hi))/count
            compatible = (lower<=med_hi and med_lo<=upper and
                          min_mean<=mean_hi and m-HALF<=max_mean)
            deficit = max(F(),min_mean-mean_hi)
            # A departure from full draw can lose at most 99 percent of the
            # nominal lower support for this bound (one-percent minimum).
            # We use the reduction in the LOWER SUPPORT, not the maximum
            # realized difference at the highest possible UF.
            lower_partial = max(F(),cap*umin*(1-haircut)*PCT-margin)
            need = ceil(count*deficit/(lower-lower_partial))
            require(need<=low, 'Median construction')
            necessary = max(F(),1-((count*mean_hi-high*med_lo)/low+margin)/(cap*umin))
            out.add('cap_test','uf_amount repricing individual_margin support_lo '
                    'support_hi mean median min_mean_if_full max_mean_if_full '
                    'compatible min_incompatible_n min_incompatible_pct min_erosion_pct '
                    'first_day_full',
                    cap, haircut, margin, lower,upper,m,med,min_mean,max_mean,compatible,
                    need,F(100*need,count),100*necessary,cap*marks['2020-07-30'])


def max_envelope(n, missing, actual, umin, umax, out):
    # Maximum requested UF, not actual requested CLP. No elasticity
    # consequence for chosen requests follows from the maximum alone.
    a0 = n[2]*35
    a1 = n[0]*35+n[2]*150
    fixed = n[1]*35+n[3]*150
    demand = sum(actual)
    for scenario in ('bands','plus_no_overdraw'):
        lo = a0
        if scenario=='plus_no_overdraw':
            # Receipt may be partial. Its aggregate must not exceed its
            # contemporary maximum, using the largest conversion rate.
            lo = (actual[0]-n[0]*HALF)/umax+max(a0,(actual[2]-n[2]*HALF)/umax)
            require(all((actual[i]-n[i]*HALF)<=n[i]*cap*umax
                        for i,cap in ((0,35),(1,35),(2,150),(3,150))),
                    'No-overdraw aggregate check')
        for extra in (0,missing):
            limit = 150*extra
            out.add('max_schedule','scenario unknown_n responsive_lo_uf responsive_hi_uf '
                    'flat_uf elasticity_lo elasticity_hi requested_clp_known',
                    scenario,extra,lo,a1,fixed,F(lo,lo+fixed+limit),
                    F(a1+limit,a1+limit+fixed),demand)


def branches(early):
    # Each pair encodes y = slope*b + intercept, on its own segment.
    return ((F(1), F()),(F(),F(35)),((1+early)/20,F()),(F(),75*(1+early)))


def extrema(group, rate, early):
    """Sharp segment infimum and supremum in UF, including one-sided limits.

    Only nonempty interiors are used. The knots 35, 350 and 1500 are
    assigned to their lower branch, which agrees at all except 350. In
    particular, the endpoint at 350 is on the single-payment branch.
    """
    q = 1+rate
    edge = CUTS + (F(10000),)
    b = branches(early)
    vals = []
    for j in range(4):
        left = max(edge[group],edge[j]/q)
        right = min(edge[group+1],edge[j+1]/q)
        if left<right:
            a0,c0 = b[group]
            a1,c1 = b[j]
            vals.extend((a1*q-a0)*x+c1-c0 for x in (left,right))
    require(vals, 'Empty segment')
    return min(vals),max(vals)


def finite(n, missing, plateau, out):
    total = sum(n)
    lowhalf = n[1]//2
    highhalf = n[1]-lowhalf
    med = F(plateau['median_pct'])/100
    mean = F(plateau['mean_pct'])/100
    for rate in GRID:
        q = 1+rate
        require(35/q<350 and 350/q<1500 and 1500/q<10000, 'Neighbouring knots')
        for horizon, early in [('first',F()),('both',F(1))]:
            mm = [extrema(j,rate,early) for j in range(4)]
            low,high = [sum(x*p[i] for x,p in zip(n,mm)) for i in (0,1)]
            for j, (a,b) in enumerate(mm):
                out.add('finite_by_band','change horizon band inf_uf sup_uf',
                        rate,horizon,BANDS[j],a,b)
            out.add('finite','change horizon known_min_uf known_max_uf known_min_per_person '
                    'known_max_per_person missing_included_min missing_included_max',
                    rate,horizon,low,high,low/total,high/total,
                    low+missing*min(a for a,b in mm),high+missing*max(b for a,b in mm))
            if horizon=='first':
                if rate>0:
                    crossing = -mm[1][1]  # the plateau also contains non-crossers
                    jump = 35-F(35,2)*q
                    require(crossing==0 and jump>0, 'Upward jump')
                    threshold = floor(high/jump)+1
                    denom = n[1]
                    threshold_bound = lowhalf
                else:
                    jump = 35-F(35,2)/q
                    threshold = floor(-low/(jump-mm[2][0]))+1
                    denom = n[2]
                    threshold_bound = denom
                out.add('crossers','change at_risk_n min_jump_abs_uf sufficient_n '
                        'sufficient_share_pct median_ceiling_if_available',
                        rate,denom,jump,threshold,F(100*threshold,denom),
                        threshold_bound if rate>0 else None)
        # R=35/B, conditional on taking exactly 35. For a loss, R>q
        # crosses 35. The other high-half ratios are >= the lower median
        # bound and the low half is at least 0.1.
        if rate < 0:
            medlo = med-F('0.0005')
            meanhi = mean+F('0.0005')
            bound = min(lowhalf, floor((n[1]*meanhi-lowhalf*F('.1')-highhalf*medlo)/(q-medlo)))
            out.add('plateau','change knot n max_crossers max_share_pct',rate,35,
                    n[1],bound,F(100*bound,n[1]))
        else:
            out.add('plateau','change knot n max_crossers max_share_pct',rate,350,
                    n[1],lowhalf,F(100*lowhalf,n[1]))
            # Two compatible ratio distributions. Both match n, mean and
            # median exactly, before considering any other cross-tab.
            for label,r0 in [('none',F('.20')),('half',F('.10005'))]:
                r1 = (mean*n[1]-med-r0*lowhalf)/lowhalf
                require(F('.1')<r0<med<r1<1, 'Plateau moments')
                persons = [(lowhalf,35/r0),(1,35/med),(lowhalf,35/r1)]
                count = sum(w for w,b in persons if b*q>350)
                require(count==(0 if label=='none' else lowhalf), 'Crossing count')
                first = sum(w*(cash(value(b*q))-35) for w,b in persons)
                full = sum(w*(value(b*q)-35) for w,b in persons)
                out.add('plateau_examples','change case n_low ratio_low median ratio_high '
                        'crossers first_delta_uf total_delta_uf',
                        rate,label,lowhalf,r0,med,r1,count,first,full)


def examples(out):
    for b in (F(349),F(350),F(351)):
        for rate in GRID:
            initial = value(b)
            maximum = value(b*(1+rate))
            for label,pct,amount in (
                    ('max',100,maximum),
                    ('fixed_if_continuous',None,min(initial,maximum)),
                    ('best_early',*max(((k,maximum*k/100) for k in range(1,101)),
                                       key=lambda z:(cash(z[1]),z[1])))):
                out.add('payment_choice','balance change choice pct_of_new_max '
                        'initial_first initial_total new_first new_total '
                        'early_delta total_delta foregone',
                        b,rate,label,pct,cash(initial),initial,cash(amount),amount,
                        cash(amount)-cash(initial),amount-initial,maximum-amount)
            if b==350 and rate>0:
                break_even = 70/maximum-1
                require(cash(maximum,break_even)==35, 'Timing threshold')
                for early in (F(),HALF,break_even,F(1)):
                    out.add('early','change second_share first_cash early_change',
                            rate,early,cash(maximum,early),cash(maximum,early)-35)
    require(value(F(350))==35 and cash(value(F(351)))==F('17.55'), 'Payment cut')


def overlap(counts, known, missing, out):
    n = known+missing
    eligible = counts[0]+counts[2]
    for share in (F('.1'),F('.25'),HALF,F('.75'),F(1)):
        subset = floor(n*share)
        minimum = max(0,eligible-(n-subset))
        maximum = min(subset,eligible+missing)
        out.add('overlap','illustrative_share n min_responsive max_responsive '
                'min_fraction max_fraction',share,subset,minimum,maximum,
                F(minimum,subset),F(maximum,subset))
