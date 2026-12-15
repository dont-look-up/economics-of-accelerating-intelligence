"""Derived stress checks on assigned portfolios and annual payment timing."""
from common import BN, CORE, F, HALF, PCT, PROVIDERS, TYPES, panel, read, require
from exposure import sizes
from placement import min_cap


def classification(data, out):
    # Test provider aggregation at each date on both portfolio denominators.
    rows = panel('cl_funds','date','fund')
    for d,p in data.items():
        f = {t: rows[d,t] for t in TYPES}
        for driver in ('ratio','monthly'):
            for width in (F(),HALF,F(1)):
                x = {j:w-width for j,w in p['x'].items()}
                c = {t:w+width for t,w in p['c'].items()}
                h = (sizes(f,width) if driver=='ratio' else
                     {t:(p['total']+width)*(int(f[t]['monthly_clp'])+width)
                         /(int(rows[d,'All']['monthly_clp'])-width) for t in TYPES})
                k, subset = min_cap(x,p['a'],c,h,'provider',TYPES)
                vg = sum(v for j,v in x.items() if PROVIDERS[j]=='VG')
                budget = sum(min(w*5*PCT,c[t]) for t,w in h.items())
                require(k is not None and (vg<=budget or k>5*PCT),'Cap stress')
                out.add('brand','date denominator favourable_width vg_mn '
                        'ceiling_mn deficit_mn min_cap_pct binding',
                        d,driver,width,vg,budget,max(0,vg-budget),100*k,'+'.join(subset))
    for row in read('jp_portfolio'):
        p = data[row['date']]
        units = int(row['nv_shares'])
        usd = p['price']
        fx = F(row['usd_jpy'])
        value = F(row['nv_value'])*F(row['scale_yen'])
        for width in (HALF,F(1)):
            for price in (F(),PCT*width):
                low = units*(usd-price)*(fx-PCT*width)
                high = units*(usd+price)*(fx+PCT*width)
                delta = BN*width/10
                out.add('yen_prices','date ratio_width stock_price_radius '
                        'stock_check_min_bn stock_check_max_bn residual_gap_bn compatible',
                        row['date'],width,price,low/BN,high/BN,
                        max(F(),low-value-delta,value-delta-high)/BN,
                        low<=value+delta and high>=value-delta)
    hist = read('../extra/checks')
    require(len(hist)==2 and hist[0]['isin']==hist[1]['isin'] and
            hist[0]['as_of']==hist[1]['as_of'],'Historical security match')
    change = F(hist[1]['pct_assets'])-F(hist[0]['pct_assets'])
    for width in (HALF,F(1)):
        out.add('manager_example','date asset_pp_gap width lower_gap upper_gap',
                hist[0]['as_of'],change,width,change-2*width*PCT,change+2*width*PCT)
    for row in read('../extra/provider_item'):
        val = sum(int(row[t]) for t in TYPES)
        ab = sum(int(row[t]) for t in 'AB')
        out.add('provider_note','date label amount_k percent_a_b',
                row['asof'],row['provider_label'],val,F(ab*100,val))


def response(horizon, lag, divisor, debit_fee=F()):
    """Exactly one extra UF at time zero, unchanged cheques for lag months.
    The annual withdrawal rate is 1/divisor. With a fee charged on top,
    gross incremental payments and the fee both reduce principal.
    """
    months = max(0,horizon-lag)
    factor = 1+debit_fee
    whole, remainder = divmod(months,12)
    carry = (1-factor/divisor)**whole*(1-factor*remainder/(12*divisor))
    payment = (1-carry)/factor
    return payment, payment*debit_fee, carry


def simulate(horizon, lag, divisor, fee):
    balance, cash, charges = F(1), F(), F()
    for m in range(lag,horizon):
        if (m-lag)%12 == 0:
            pay = balance/(12*divisor)
        cash += pay
        charges += pay*fee
        balance -= pay*(1+fee)
    require(cash+balance+charges==1,'Ordinary payment conservation')
    return cash,charges,balance


def retirement(data,out):
    rules = {r['quantity']:F(r['value']) for r in read('../extra/ordinary')}
    require(rules['month_rule']==12, 'Months per annual calculation')
    cases = (6,12,24,60)
    for d in (10,15,20):
        for ell in range(13):
            for h in cases:
                for charge in (F(), PCT*rules['fee_pct']):
                    pay,fee,remaining = response(h,ell,d,charge)
                    require((pay,fee,remaining)==simulate(h,ell,d,charge),'Annual cash')
                    out.add('annual','divisor lag months fee_pct payments '
                            'charge_amount still_funded',d,ell,h,100*charge,pay,fee,remaining)

    # A per-type average is deliberately not imputed to a manager portfolio.
    p = data['2026-03-31']
    require(sum(p['x'][j] for j in CORE)<=p['c']['C'], 'C capacity')
    d = 15
    capital, earnings = 1000, 30
    for kind, share in [('system', p['gross']/p['total']),
                        ('type_C_if_all',p['gross']/p['h']['C'])]:
        for sign in (-1,1):
            s = share*F(sign,10)
            delta = s*capital
            for h in cases:
                for ell in (0,6,12):
                    pay,fee,left = response(h,ell,d)
                    paid = pay*delta
                    out.add('account','scenario shock months unchanged '
                            'wealth_uf programmed_uf scheduled_residual_uf '
                            'active_ordinary_uf loss_of_earnings_uf programmed_pct_gap',
                            kind,F(sign,10),h,ell,delta,paid,left*delta,0,
                            h*earnings,100*paid/(h*earnings))
            # An eligibility gate (statutory rates, synthetic conversion and earnings).
            gate = max(rules['threshold_uf'], earnings*PCT*rules['threshold_rate_pct'])
            threshold = gate*12*d
            other = threshold/(1+s)
            out.add('entry_gate','scenario shock pay_average_uf divisor min_pension_uf '
                    'baseline_threshold_uf changed_threshold_uf crossing_width_uf '
                    'unrestricted_6_month_scale_uf',
                    kind,F(sign,10),earnings,d,gate,threshold,other,abs(threshold-other),6*gate)
            for shift in (-PCT, F(), PCT):
                before = F(capital,12*d)
                after = before*(1+s)/(1+shift)
                for benefit_offset in (F(),HALF,F(1)):
                    out.add('conversion','scenario shock divisor_change offset '
                            'monthly_before monthly_after monthly_difference '
                            'available_change_6m',kind,F(sign,10),shift,
                            benefit_offset,before,after,after-before,
                            6*(after-before)*(1-benefit_offset))
            # If a gain is unwound after cheques have been paid, selling fund
            # units pro rata and selling cash while preserving the shocked
            # stock position yield different remaining balances.
            for prior in (0,6):
                for affected in (0,12):
                    # prior are fixed cheques before the first reset.
                    baseline = capital-prior*F(capital,12*d)
                    exposed = baseline+delta
                    base_paid = baseline*affected/(12*d)
                    paid = exposed*affected/(12*d)
                    difference = paid-base_paid
                    reference = baseline-base_paid
                    for regime in ('pro_rata', 'fixed_units'):
                        settled = ((exposed-paid)/(1+s) if regime=='pro_rata'
                                   else exposed-paid-delta)
                        residual = settled-reference
                        if regime == 'fixed_units':
                            require(residual==-difference, 'Fixed units')
                        else:
                            require(residual==F(prior*capital,12*d)*s/(1+s)
                                    *(1-F(affected,12*d)), 'Proportionate sale')
                        out.add('reversal','scenario shock fixed_first affected '
                                'liquidation difference_uf remaining_gap_uf next_month_uf',
                                kind,F(sign,10),prior,affected,regime,difference,
                                residual,residual/(12*d))


def run(data,out):
    classification(data,out)
    retirement(data,out)
