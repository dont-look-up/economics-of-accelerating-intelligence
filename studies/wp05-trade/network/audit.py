"""Additional checks and figure inputs for WP05/T3. Exact arithmetic until export."""
from fractions import Fraction as F
from network import read, save, source, buyers, quantity, interval, allocation

def surveys():
    rows = read("margins.csv")
    cols = {u: [source(r) for r in rows if r['unit'] == u] for u in ('USD_bn', 'INR_crore')}
    old, new = cols['INR_crore']
    d0, d1 = cols['USD_bn']
    ratio = (new['total'] / d1['total']) / (old['total'] / d0['total'])
    checks, aff = [], []
    for m, extra, file in zip((old, new), read('supplement.csv'),
                              ('affiliate_prior.csv', 'affiliate.csv'), strict=True):
        year = extra['period']
        x = {k:F(v) for k,v in extra.items() if k != 'period'}
        assert m['total'] == m['computer'] + m['BPO'] + x['engineering']
        assert m['offsite'] == m['mode1'] + x['final_m2']
        assert m['total'] == m['offsite'] + x['final_m4']
        assert x['final_with_m3'] == m['total'] + x['final_m3']
        residual = m['respondent_total'] - sum(x['reported_m'+k] for k in '124')
        assert residual == m['respondent_total'] + x['final_m3'] - x['reported_with_m3']
        checks.append(dict(period=year,firm_pct=100*x['respondents']/x['contacted'],
                           exports_pct=100*m['respondent_total']/m['total'],
                           bpo_pct=100*m['respondent_bpo']/m['BPO'],
                           other_bpo_pct=100*x['other_bpo']/m['BPO'],
                           reported_activity_less_modes=residual,final_activity_less_modes=0))
        hosts = {r['host']:{k:F(v) for k,v in r.items() if k!='host'} for r in read(file)}
        assert hosts['all']['local'] == x['final_m3']
        for k, f in [('local','local'),('reverse_to_India','to_India')]:
            v = [hosts[i][k] for i in ('US','UK')]
            for j, amount in zip(buyers,v+[hosts['all'][k]-sum(v)],strict=True):
                assert amount >= 0
                aff.append(dict(period=year,flow=f,host=j,INR_crore=amount,
                                share_pct=100*amount/hosts['all'][k]))
    save('coverage.csv',checks)
    save('affiliate_comparison.csv',aff)
    result = []
    for item in ('mode1','offsite'):
        low = interval(new['total'], new['combined'], new[item])[0]
        high = interval(old['total'], old['combined'], old[item])[1]
        floor = low-high
        usd_min = interval(d1['total'],d1['combined'],d1[item])[0] - d0['combined']
        # Fixed active cells. Six displayed margins each rounded to nearest 1 or .1.
        result.append(dict(item=item,floor_INR_crore=floor,floor_USD_bn=usd_min,
                     rounded_INR_lower=floor-3,rounded_INR_upper=floor+3,
                     rounded_USD_lower=usd_min-F(3,10),rounded_USD_upper=usd_min+F(3,10),
                     fx_break_pct=100*(low/high-1),implied_fx_change_pct=100*(ratio-1),
                     at_total_rates_USD_bn=low*d1['total']/new['total']-high*d0['total']/old['total'],
                     reassign_current_gap_pct=100*floor/new['imputed_total'],
                     reassign_both_gaps_pct=100*floor/(old['imputed_total']+new['imputed_total']),
                     reassign_current_combined_pct=100*floor/new['combined']))
    save('diagnostics.csv',result)
    # Explicit feasible 2x2 tables for each sharp INR change endpoint.
    witness = []
    for item in ('mode1','offsite','BPO'):
        for end in ('lower','upper'):
            for i,m in enumerate((old,new)):
                g,t,v = m['combined'],m['total'],m[item]
                cell = interval(t,g,v)[i if end == 'upper' else 1-i]
                table = (cell,g-cell,v-cell,t-g-v+cell)
                assert min(table)>=0 and sum(table)==t
                witness.append(dict(classification=item,change=end,period=rows[i]['period'],
                                    group_yes=cell,group_no=g-cell,rest_yes=v-cell,rest_no=t-g-v+cell))
    save('witnesses.csv',witness)
    return new

def frontiers(m):
    us,uk,rest = [m[j] for j in buyers]
    b = m['BPO']
    c0 = b/m['total']
    target = F(90,77)
    cap_high = (target - F(65,100))*b/(F(45,100)*uk+F(65,100)*rest)
    cap_low = (F(125,100) - target)*b/(F(5,100)*uk+F(10,100)*rest)
    # Knife edges and all possible changes of active capacities.
    knots = sorted({c0,b/(us+uk),b/us,b/(rest+uk),b/rest,cap_low,cap_high,F(1)})
    out = []
    for c in knots:
        row = dict(cap_pct=100*c)
        for name,q in quantity.items():
            for high in (False, True):
                s = allocation(m,q,c,high)
                Q = sum(z*j for z,j in zip(s,q))/100
                key = ('A' if name == 'diffusion' else 'B')+('_high' if high else '_low')
                row[key] = 77*Q-90
        if c==cap_high: assert row['B_high']==0
        if c==cap_low: assert row['A_low']==0
        out.append(row)
    save('frontier.csv',out)
    cut = []
    for name,q in quantity.items():
        Q = sum(m[j]*y for j,y in zip(buyers,q))/(100*m['total'])
        for alpha in (F(1),F(1,2)):
            for margin in (F(3,10),F(3,5),F(9,10)):
                for theta in (0,1):
                    net = alpha-theta*margin
                    surplus = 42+43*alpha-(60+30*alpha)/Q
                    cut.append(dict(demand=name,owner=alpha,margin=margin,theta=theta,
                             order_factor=Q,delta_per_fee=-net*Q,
                             critical_fee=surplus/net if net else '',
                             strict_gain_if='below' if net>0 else 'above' if net<0 else 'fee_independent'))
    save('fee_limits.csv',cut)


def currency_check(rows):
    # Conditional on exact displayed INR and independently nearest-rounded USD.
    selections = {
        'selected': ('total','US','UK','BPO','computer','offsite','mode1',
                     'respondent_total','respondent_bpo'),
        'mode1': ('total','US','UK','mode1'),
        'offsite': ('total','US','UK','offsite'),
    }
    results = []
    for label, fields in selections.items():
        for i in range(2):
            n, d = (source(rows[h]) for h in (i, i+2))
            assert rows[i]['period']==rows[i+2]['period']
            lo, lk = max(((n[j]/100)/(d[j]+F(1,20)), j) for j in fields)
            hi, hk = min(((n[j]/100)/(d[j]-F(1,20)), j) for j in fields)
            results.append(dict(scope=label,period=rows[i]['period'],
                        lower_INR_per_USD=lo,lower_field=lk,upper_INR_per_USD=hi,
                        upper_field=hk,feasible=int(lo<=hi)))
    save('currency_check.csv',results)

def us_measurement(m):
    # Conditional bounds if only the US share of national BPO is released.
    uk = m['UK']/m['BPO']
    target = F(90,77)
    left = (F(130,100)-F(20,100)*uk-target)/F(65,100)
    right = (F(130,100)-target)/F(65,100)
    assert 0 < left < right < 1-uk
    assert min(m['rest'],m['US'])>=m['BPO']
    rows=[]
    for s in (0,left,right,1-uk,m['US']/m['total'],1):
        uk_max = min(uk,1-s)
        qhi = F(130,100)-F(65,100)*s
        qlo = qhi-F(20,100)*uk_max
        rows.append(dict(us_share_pct=100*s,uk_max_pct=100*uk_max,
                         delta_low=77*qlo-90,delta_high=77*qhi-90))
    save('us_share.csv',rows)

def adoption(m):
    """Ex post check against an outside manual contract at its old unit profit."""
    out = []
    for name,q in quantity.items():
        s0 = tuple(m[j]/m['total'] for j in buyers)
        for sort in ('lo', 'common', 'hi'):
            s = s0 if sort=='common' else allocation(m,q,F(1),sort=='hi')
            Q = sum(w*v for w,v in zip(s,q))/100
            for fee in (8,20):
                profit = (43-fee)*Q
                out.append(dict(demand=name,sort=sort,fee=fee,order_factor=Q,
                     export_profit=profit,change_vs_old=profit-30,
                     break_even_manual_volume=profit/30,adopt_at_old_profit=int(profit>30)))
    save('adoption.csv',out)

if __name__=='__main__':
    latest = surveys()
    currency_check(read('margins.csv'))
    frontiers(latest)
    us_measurement(latest)
    adoption(latest)
