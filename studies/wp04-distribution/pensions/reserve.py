"""Consolidate GPIF principal, retained earnings and cash. No participant imputation."""
from __future__ import annotations

from common import F, BN, HALF, panel, read, require


def run(snapshots, out):
    operating = ('cash_placement', 'cash_staff', 'cash_other_exp', 'cash_entrusted',
                 'cash_redemption', 'cash_recovery', 'cash_operating_receipt',
                 'cash_other_receipt')
    f = panel('jp_portfolio', 'fy')
    legal = read('jp_entity')
    opening = {k: int(v) for k, v in read('jp_opening')[0].items() if k != 'source'}
    official = panel('../extra/jp_settlement', 'fy')
    detail = panel('jp_accounts', 'fy','scheme')
    previous = {}
    stocks = []
    for fy, row in f.items():
        acc = {r['field']: int(r['fy'+fy]) for r in legal}
        rows = {}
        for account in ('Employees','National'):
            d = detail[fy,account]
            p = {k: int(v) for k,v in d.items() if k not in ('fy','scheme','source')}
            rows[account] = p
            residual = p['retained_close']-p['retained_open']-p['net_profit']+p['treasury']
            require(residual == 0, ('Retained earnings', account, fy))
            if account in previous:
                prev = previous[account]
                require(p['retained_open']==prev['retained_close'], ('Opening', account, fy))
                require(p['principal']==prev['principal']+p['entrusted']-p['redemption'],
                        ('Principal', account, fy))
            previous[account] = p

        def total(item):
            return sum(r[item] for r in rows.values())

        for field in ('principal', 'retained_open', 'retained_close', 'net_profit'):
            require(total(field)==acc[field], ('Split totals',fy,field))
        for field in ('entrusted','treasury','redemption'):
            require(total(field)==acc['cash_'+field]*(1 if field=='entrusted' else -1),
                    ('Cash split',fy,field))
        for scheme, p in [*rows.items(), ('All',{k: total(k) for k in rows['National']})]:
            gross = p['treasury']+p['redemption']
            out.add('pension_accounts', 'fy scheme profit treasury principal_out principal_in '
                    'outward_gross outward_net retained_change profit_minus_treasury '
                    'treasury_pct_current_profit treasury_pct_opening_retained',
                    fy, scheme, p['net_profit'], p['treasury'], p['redemption'], p['entrusted'],
                    gross, gross-p['entrusted'], p['retained_close']-p['retained_open'],
                    p['net_profit']-p['treasury'], F(100*p['treasury'],p['net_profit']),
                    F(100*p['treasury'],p['retained_open']))

        require(opening['cash_close']==acc['cash_open'] and
                opening['retained_close']==acc['retained_open'], ('Opening',fy))
        profit = acc['investment_income']+acc['misc_income']-acc['ordinary_cost']-acc['extra_loss']
        trust_change = acc['trust_assets']-opening['trust_assets']
        # Gross management income accrues in the trust. The cash receipt is
        # subtracted here because it has left the invested portion of assets.
        observed = (acc['investment_income']-acc['cash_placement']
                    -acc['cash_recovery']-acc['cash_operating_receipt'])
        balances = {
            'ordinary_revenue': acc['investment_income']+acc['misc_income'],
            'net_profit': profit,
            'principal': opening['principal']+acc['cash_entrusted']+acc['cash_redemption'],
            'retained_change': profit+acc['cash_treasury'],
            'retained_close': acc['retained_open']+profit+acc['cash_treasury'],
            'net_assets': acc['retained_close']+acc['capital'],
            'cash_subtotal': sum(acc[k] for k in operating),
            'cash_operations': acc['cash_subtotal']+acc['cash_treasury'],
            'cash_investing': acc['cash_tangible']+acc['cash_intangible'],
            'cash_change': sum(acc['cash_'+k] for k in ('operations','investing','financing','fx')),
            'cash_close': acc['cash_open']+acc['cash_change'],
            'cash_recovery': -acc['cash_treasury']-acc['cash_redemption'],
            'trust_assets': opening['trust_assets']+observed
        }
        for field, value in balances.items():
            out.add('entity_checks', 'fy field observed reconstructed gap_yen',
                    fy, field, acc[field], value, acc[field]-value)
            if field != 'trust_assets':
                require(value==acc[field], ('Financial bridge', fy, field))
        temporary = (trust_change-profit-acc['cash_treasury']
                     -acc['cash_entrusted']-acc['cash_redemption'])
        previous_extra = opening['trust_assets']-opening['principal']-opening['retained_close']
        current_extra = acc['trust_assets']-acc['principal']-acc['retained_close']
        require(temporary==current_extra-previous_extra, 'Trust / fiscal balance bridge')
        o = official[fy]
        require(abs(acc['investment_income']-F(row['gross_bn'])*BN) <= BN//20, 'Gross figure')
        require(abs(acc['trust_assets']-F(row['aum_bn'])*BN) <= BN//20, 'Reported size')
        require(abs(profit-F(o['managed_profit_bn'])*BN) <= BN//20, 'MHLW figure')
        net_sum = F(profit, BN)+F(o['special_profit_bn'])
        all_rounded = F(o['all_profit_bn'])
        require(abs(net_sum-all_rounded)<=F('.055'), 'Ministry aggregation')
        require(abs(F(o['managed_trn'])+F(o['special_trn'])-F(o['all_trn']))<=F('.15'),
                'Ministry asset aggregation')
        out.add('trust', 'fy opening_yen gain_yen net_profit_yen gain_less_profit_yen '
                'retained_gain_yen principal_change_yen timing_other_yen trust_change_yen '
                'trust_close_yen unbridged_yen income_bn other_return_bn '
                'wider_prelim_bn wider_settlement_bn managed_net_pct combined_net_pct '
                'gross_pct',
                fy, opening['trust_assets'], acc['investment_income'], profit,
                acc['investment_income']-profit, acc['retained_change'],
                acc['principal']-opening['principal'], temporary, trust_change, acc['trust_assets'],
                trust_change-observed, row['income_bn'], F(row['gross_bn'])-F(row['income_bn']),
                row['broader_bn'], F(o['all_trn'])*1000, o['managed_pct'], o['all_pct'],
                row['return_pct'])
        stocks.append(security(row, acc['trust_assets'], snapshots[row['date']], out))
        opening = acc
    stock_bridge(stocks, out)
    dividends(stocks[-1], snapshots[stocks[-1]['date']], out)


def security(row, total, us, out):
    d = row['date']
    u = F(row['nv_shares'])
    fx = F(row['usd_jpy'])
    scale = int(row['scale_yen'])
    m = F(row['nv_value']) * scale
    eq = F(row['foreign_equity']) * scale
    tenth = F(row['tenth']) * scale
    tsmc = F(row['tsmc_value'])*scale if row['tsmc_value'] else None
    price = m/u
    p = us['price']
    check = u*p*fx
    # ¥100m and ¥0.1bn displays both have this half unit.
    tolerance = BN//20 + u*p*F(1,200)
    out.add('securities', 'date shares marked_bn implied_yen us_price_usd fx_reference '
            'fx_implied check_bn difference_bn display_tolerance_bn compatible '
            'rank tenth_bn tsmc_bn listed_foreign_bn portfolio_foreign_bn '
            'pct_list pct_broader_foreign pct_trust pct_broader '
            'shock_bn shock_bp_trust',
            d,u,m/BN,price,p,fx,price/p,check/BN,(m-check)/BN,tolerance/BN,
            abs(m-check)<=tolerance,row['nv_rank'],tenth/BN,tsmc/BN if tsmc else None,
            eq/BN,row['broader_eq_bn'],100*m/eq,100*m/(BN*F(row['broader_eq_bn'])),
            100*m/total,100*m/(BN*F(row['broader_bn'])),m/(10*BN),1000*m/total)
    for shock in (-1, F('-0.10'), F('0.10'), F(0)):
        out.add('stress', 'date system unit shock direct_mark_effect fund_effect_bp '
                'mark_after current_worker_cash_fixed current_retiree_cash_fixed',
                d,'GPIF','JPY_bn',shock,shock*m/BN,10000*shock*m/total,
                (1+shock)*m/BN,0,0)
        out.add('stress', 'date system unit shock direct_mark_effect fund_effect_bp '
                'mark_after current_worker_cash_fixed current_retiree_cash_fixed',
                d,'AFP','USD_mn',shock,shock*us['gross'],10000*shock*us['gross']/us['total'],
                (1+shock)*us['gross'],0,None)
    return dict(date=d,units=u,price=price,amount=m,fx=fx,usd=p,tenth=tenth,tsmc=tsmc)


def stock_bridge(stocks, out):
    l, r = stocks
    q0, q1 = l['units'],r['units']
    p0,p1 = l['price'],r['price']
    change = r['amount']-l['amount']
    quantity = (q1-q0)*(p0+p1)/2
    value = (p1-p0)*(q0+q1)/2
    require(quantity+value==change, 'Security decomposition')
    for q,p in [(q0,p1),(q1,p0)]:
        require((q1-q0)*p+(p1-p0)*q==change, 'Ordering')
    midpoint = (q0+q1)/2
    usd = midpoint*(r['usd']-l['usd'])*(l['fx']+r['fx'])/2
    fx = midpoint*(r['fx']-l['fx'])*(l['usd']+r['usd'])/2
    difference = value-usd-fx
    require(difference == midpoint*((p1-r['usd']*r['fx'])-(p0-l['usd']*l['fx'])),
            'Currency identity')
    out.add('jp_changes','earlier later units_pct total_bn quantity_bn valuation_bn '
            'repricing_old_units_bn repricing_new_units_bn usd_component_bn fx_component_bn '
            'residual_bn tsmc_min_rise_bn tsmc_min_after_half_bn',
            l['date'],r['date'],100*(q1/q0-1),change/BN,quantity/BN,value/BN,
            (p1-p0)*q0/BN,(p1-p0)*q1/BN,usd/BN,fx/BN,difference/BN,
            (r['tsmc']-l['tenth'])/BN,(r['tsmc']-l['tenth'])/BN-F('.1'))


def dividends(jp, us, out):
    # Same hypothetical units across dividend dates, no taxes or lending
    # adjustments, no verification of actual shares on the date of record.
    for d in read('../extra/dividends'):
        rate = F(d['usd'])
        for plan, units in [('GPIF',jp['units']), ('AFP',10**6*us['gross']/us['price'])]:
            out.add('cash_rate','fixed_units_date record payment plan usd_per_share '
                    'equivalent_shares gross_dollars bp_of_stock_mark zero_ai_case_usd',
                    jp['date'],d['record'],d['payment'],plan,rate,units,units*rate,
                    10000*rate/us['price'],0)
