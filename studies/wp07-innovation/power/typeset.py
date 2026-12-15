"""Generate typesetting rows and plotting coordinates from audited rational values."""
from fractions import Fraction as F


def tables(t,number,csv_text):
    out={}
    def tex(name,rows):
        out['tables/'+name+'.tex']=''.join(' & '.join(map(str,v))+r' \\'+'\n' for v in rows)
    def plot(name,rows):
        out['tables/'+name+'.csv']=csv_text(rows)
    def num(x,k=2):
        return number(x,k,True)
    def gw(x,k=1):
        return num(F(x)/1000,k)
    def select(key,**terms):
        return [r for r in t[key] if all(r[k]==x for k,x in terms.items())]
    def one(key,**terms):
        r,=select(key,**terms)
        return r
    rows=[]
    for label,identifier,clock in [('Ireland, year','IE25','civil'),
                                   ('Ireland, Q4 (24 h/day)','IE25Q4','calendar'),
                                   ('Ireland, Q4 (civil)','IE25Q4','civil'),
                                   ('Singapore, year','SG24','civil')]:
        v=one('blocks',id=identifier,clock=clock)
        rows.append([label,num(v['hours'],0),gw(v['mwh'],0),num(v['mean_mw'],3),v['cap_mw'],
                     gw(v['excess_lower_mwh']),gw(v['excess_upper_mwh'])])
    tex('anchor',rows)
    rows=[]
    for v in select('thresholds',edition=2025,clock='civil'):
        y=v['year']
        caps=[str(k['cap_mw']) for k in select('cells',year=y,always_extra=1)]
        rows.append([y,num(v['mean_mw']),num(v['q_max_mw']),num(v['mean_max_mw']),
                     num(v['block_peak_min_mw']),num(v['gap_robust_mw']),', '.join(caps) or '---'])
    tex('intervals',rows)
    rows=[]
    for v in range(2021,2026):
        r=select('revisions',next_edition=v)
        changes=[a[f'q{i}_revision_mwh'] for a in r for i in range(1,5)]
        rows.append([f'{v-1}--{str(v)[2:]}',len(r),sum(x>0 for x in changes),changes.count(0),
                     sum(x<0 for x in changes),gw(max(changes),0),
                     sum(x['civil_annual_flips'] for x in r),sum(x['civil_q_flips'] for x in r)])
    tex('versions',rows)
    tex('growth',[[f"{r['base']}--{str(r['end'])[2:]}",gw(r['dc_change_mwh'],0),
                   gw(r['other_change_mwh'],0),gw(r['net_change_mwh'],0),
                   num(r['dc_growth_pct']),num(r['other_growth_pct']),num(r['share_of_net_pct'])]
                  for r in select('growth',edition=2025)])
    tex('stress',[[v['cap_mw'],gw(v['annual_only_central_mwh'],2),gw(v['q4_central_mwh'],3),
                   gw(v['min_over_rounding_mwh'],3),gw(v['max_bounded_mwh'],2)]
                  for v in select('stresses',clock='civil',assumed_peak_mw=1100)])
    tex('sg',[[v['change_pct'],gw(v['energy_mwh'],0),num(v['mean_mw']),gw(v['lower_mwh']),
               gw(v['upper_mwh'])] for v in select('singapore',cap_mw=700)])
    tex('mobility',[[('Ireland Q4' if r['id']=='IE25Q4' else 'Singapore'),
                      num(r['a_mw'],0),gw(r['original_max_mwh']),
                      gw(r['immediate_fixed_max_mwh']),gw(r['immediate_variable_max_mwh']),
                      gw(r['window_max_mwh'])]
                     for r in select('mobility',clock='civil',mean_host_mw=100,rho=F(1,5),
                                     host_ratio=F(6,5))
                     if r['id']!='IE25' and r['a_mw'] in (0,350,450)])
    tex('destination',[[num(r['mean_host_mw']),gw(r['min_fixed_low_mwh'],3),
                         gw(r['min_fixed_high_mwh'],3),gw(r['min_targeted_low_mwh'],3),
                         gw(r['min_targeted_high_mwh'],3),gw(r['max_fixed_mwh']),
                         gw(r['max_variable_mwh'])] for r in select('destination',clock='civil')])
    rows=[]
    for r in select('efficiency',clock='civil',id='SG24'):
        if r['share']==0 and r['volume_multiplier']!=1:
            continue
        ref=one('efficiency',clock='civil',id='IE25Q4',share=r['share'],
                volume_multiplier=r['volume_multiplier'])
        rows.append([num(r['share']*100,0),num(r['volume_multiplier']),num(r['load_multiplier'],4),
                     gw(ref['min_mwh'],2),gw(ref['max_mwh']),gw(r['min_mwh'],2),gw(r['max_mwh'])])
    tex('efficiency',rows)
    rows=[]
    for r in select('trend',series='centres',clock='civil'):
        year=r['year']
        # An error bar is an outer rounding margin for each local departure.
        rows.append(dict(year=year,gap=r['gap_mw'],err=r['outer_upper_mw']-r['gap_mw'],
                         raw=one('thresholds',edition=2025,clock='civil',year=year)['gap_mw']))
    plot('trend',rows)
    rows=[]
    for r in t['tariff'][1:]:
        rows.append(dict(year=r['year'],centre=r['dc_growth_pct'],large=r['tariff_growth_pct']))
    plot('tariff',rows)
    rows=[]
    for r in select('seasons',clock='civil',year=2025):
        vals={'quarter':r['quarter']}
        for prefix in ('dc','residual','total'):
            name=prefix+'_mean_mw'
            mean=sum(v[name]*v['hours'] for v in select('seasons',clock='civil',year=2025))/8760
            vals[prefix]=r[name]-mean
        rows.append(vals)
    plot('seasons',rows)
    rows=[]
    for r in select('stresses',clock='civil',cap_mw=900):
        rows.append(dict(peak=r['assumed_peak_mw'],low=F(r['min_bounded_mwh'])/1000,
                         high=F(r['max_bounded_mwh'])/1000))
    plot('peaks',rows)
    tex('gains',[[v['increment_mw'],num(v['lower_mwh'],0),num(v['upper_mwh'],1)]
                 for v in select('gains',clock='civil',scope='joint')])
    rows=[]
    for r in select('deferral',clock='civil'):
        v=one('windows',clock='civil',cap_mw=r['cap_mw'])
        rows.append([r['cap_mw'],gw(v['quarter_window_min_mwh'],2),gw(v['quarter_window_max_mwh'],2),
                     gw(r['deferred_min_mwh'],2),gw(r['deferred_max_mwh'],2)])
    tex('deferral',rows)
    return out
