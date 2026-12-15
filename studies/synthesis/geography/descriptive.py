"""Reporting support, preselected strata and visible omissions. No combined index."""
from collections import Counter, defaultdict
from itertools import permutations
from common import F, INPUT, make, dec, index, read, require
from cohorts import MASSES, G7, PRIMARY, EU, records
from primary import percent
from margins import ratio

MORE = {'COK':'Cook Islands', 'ESH':'Western Sahara', 'MSR':'Montserrat', 'NIU':'Niue',
        'TKL':'Tokelau', 'WLF':'Wallis and Futuna'}
ORDER = ['USA','CHN','DEU','EU_other','GBR','JPN','KOR','IND','SEA','LAC','SSA','ME','rest']
CORE = ['income','informal','age','services','ip','stocks','power','benefits']
AUX = ['ict','flow','outages','injury','insurance','youthE']


def region(c, k):
    if k in {'USA','CHN','DEU','GBR','JPN','KOR','IND'}:
        return k
    if k in EU:
        return 'EU_other'
    if k in c.groups['South-Eastern Asia']:
        return 'SEA'
    label = c.area.get(k, {}).get('region')
    if label == 'Latin America & Caribbean':
        return 'LAC'
    if label == 'Sub-Saharan Africa':
        return 'SSA'
    if k in c.groups['Arab States'] or k in {'IRN','ISR'}:
        return 'ME'
    return 'rest'


def history_why(r):
    if r is None:
        return 'unmapped'
    if int(r['joint_starts']):
        return 'paired'
    p, t = int(r['pc_starts']), int(r['old_starts'])
    return ('disjoint' if p and t else 'no_tractor' if p else 'no_PC' if t else 'neither')


def bucket(value, cutoff, yes, no):
    return '?' if value is None else (yes if value >= cutoff else no)


def name(c, k):
    a = c.area.get(k, {})
    return a.get('wdi') or a.get('label') or MORE[k]


def attributes(c):
    aux = defaultdict(dict)
    for row in records('bank'):
        k, code = row['code'], row['item']
        t = int(row['year'])
        if code not in aux[k] or aux[k][code][0] < t:
            aux[k][code] = (t, F(row['value']))
    stock = index(records('fdi'))
    historical = index(records('historical'))
    require({k for k, v in historical.items() if history_why(v) == 'paired'} == c.gate['H'], 'H reporting')
    meta, strata, profile = [], {}, []
    for k in sorted(c.codes):
        a, x = c.area.get(k, {}), c.X.get(k, {})
        n = name(c, k)
        t = 'observed' if k in c.gate['T'] else 'no_coefficient' if k in c.trade else 'outside'
        gates = ''.join(q for q in PRIMARY+'H' if k in c.gate[q])
        uyr, u = c.nat['U'].get(k, ('', None))
        iyr, i = c.nat['informal'].get(k, ('', None))
        ayr, injury = c.nat['injury'].get(k, ('', None))
        meta.append(dict(code=k, name=n, group=region(c,k), region=a.get('region',''),
                         model_group=c.detail.get(k,''), prior_model=int(k in c.model),
                         measured=''.join(v for v,m in zip('PEG',MASSES) if k in c.mass[m]),
                         gates=gates, main=int(k in c.main), strict=int(k in c.alternatives['strict']),
                         earlier_pool=a.get('shared_earlier',''),
                         X_quality=x.get('quality',''), X_year=x.get('year',''), T=t,
                         U_year=uyr, U_pct=dec(u,3), H=history_why(historical.get(k)),
                         informal_year=iyr, informal_pct=dec(i,3)))
        val = lambda key: aux[k].get(key, ('', None))[1]
        def quotient(a1, a2):
            top, bottom = val(a1), val(a2)
            if top is None or bottom is None or bottom <= 0:
                return None
            require(0 <= top <= bottom, k+' non-nested exports')
            return 100*top/bottom
        age_y, age_o = val('sp_pop_0014_to_zs'), val('sp_pop_65up_to_zs')
        age = '?' if age_y is None or age_o is None else {
            (False,False): 'neither', (True,False): 'young',
            (False,True): 'older', (True,True): 'both'}[age_y >= 25, age_o >= 15]
        serv = quotient('bx_gsr_nfsv_cd', 'bx_gsr_gnfs_cd')
        ict = quotient('bx_gsr_ccis_cd', 'bx_gsr_nfsv_cd')
        ipr, ipp = val('bx_gsr_royl_cd'), val('bm_gsr_royl_cd')
        ip = '?' if ipr is None or ipp is None else 'payer' if ipp > ipr else 'other'
        position = stock.get(k, {}).get('category', '')
        fdi = position if position in ('inward', 'outward') else '?'
        acc = val('eg_elc_accs_zs')
        oyr, outage = aux[k].get('ic_elc_outg_zs', ('', None))
        syr, si = aux[k].get('per_si_allsi_cov_pop_tot', ('', None))
        inflow = val('bx_klt_dinv_wd_gd_zs')
        youth = 100*F(c.model[k]['youthE'])/F(c.model[k]['E']) if k in c.model else None
        # The youth split is supplementary. Use its weighted modeled world benchmark.
        cutoff = 100*F(c.model['X01']['youthE'])/F(c.model['X01']['E'])
        b = dict(income=a.get('wdi_income_group') or '?',
                 informal=bucket(i,50,'half_or_more','under_half'), age=age,
                 services=bucket(serv,25,'quarter_or_more','under_quarter'),
                 ip=ip, stocks=fdi, power=bucket(acc,99,'near_universal','below_99'),
                 benefits=bucket(u,10,'ten_or_more','below_ten'),
                 ict=bucket(ict,10,'ten_or_more','below_ten'),
                 flow='?' if inflow is None else 'positive' if inflow > 0 else 'nonpositive',
                 outages=bucket(outage,50,'half_or_more','under_half'),
                 injury=bucket(injury,50,'half_or_more','under_half'),
                 insurance=bucket(si,25,'quarter_or_more','under_quarter'),
                 youthE=bucket(youth,cutoff,'world_or_more','below_world'))
        strata[k] = b
        profile.append(dict(code=k, **b, young_pct=dec(age_y,5), older_pct=dec(age_o,5),
                            services_pct=dec(serv,5), ict_pct=dec(ict,5), stock_raw=position,
                            access_pct=dec(acc,5), outage_year=oyr, outage_pct=dec(outage,5),
                            injury_year=ayr, injury_pct=dec(injury,3), insurance_year=syr,
                            insurance_pct=dec(si,5), youth_emp_pct=dec(youth,5)))
    unmatched = []
    for source, keys in [('U',c.nat['U']), ('injury',c.nat['injury']), ('informal',c.nat['informal']),
                         ('historic',historical), ('WDI',aux), ('stock',stock)]:
        for k in sorted(keys.keys() - c.codes):
            unmatched.append(dict(code=k, file=source, reason='outside frame'))
    return meta, strata, profile, unmatched


def group_row(c, keys, group, kind, label, mask):
    s = group & keys
    out = dict(axis=kind, level=label, mask=mask, n=len(group), selected=len(s),
               pct_n=percent(ratio(len(s),len(group))))
    for m in MASSES:
        v = set(c.mass[m])
        present = v & group
        amount = c.amount(group,m)
        covered = c.amount(s,m)
        out[m+'_n'] = len(present)
        out[m+'_s'] = len(s & present)
        out[m+'_total'] = dec(amount,2)
        out[m+'_keep'] = dec(covered,2)
        out[m+'_pct'] = percent(ratio(covered,amount))
    out['largest_in'] = c.rank(s)
    out['largest_out'] = c.rank(group-s)
    return out


def sets(c, strata):
    disjoint = {v: {k for k in c.codes if region(c,k) == v} for v in ORDER}
    require(set.union(*disjoint.values()) == c.codes and sum(map(len,disjoint.values())) == len(c.codes),
            'map not disjoint')
    require(len(EU) == 27 and len(EU&c.codes) == 27 and len(G7 & c.codes) == 7, 'EU or G7 frame')
    controls = dict(EU27=EU, G7=G7, ME_wide=disjoint['ME'] | set(c.groups['Northern Africa']) | {'TUR'})
    groups = [('region', k, s) for k,s in disjoint.items()] + [('overlap', k,s) for k,s in controls.items()]
    for b in CORE+AUX:
        choices = sorted({x[b] for x in strata.values()})
        for label in choices:
            groups.append((b, label, {k for k in c.codes if strata[k][b] == label}))
    return groups


def shapley(c):
    by = []
    for mass in ('count',)+MASSES:
        total = c.amount(c.codes,mass)
        loss = {g:[] for g in PRIMARY}
        for order in permutations(PRIMARY):
            members = set(c.codes)
            for g in order:
                loss[g].append(c.amount(members - c.gate[g],mass))
                members &= c.gate[g]
            require(members == c.main, 'gate order')
        require(sum(sum(v) for v in loss.values()) == 24*(total-c.amount(c.main,mass)), 'gate accounting')
        for g, seq in loss.items():
            avg = sum(seq,F(0))/24
            by.append(dict(mass=mass, gate=g, orders=len(seq), min_removed=dec(min(seq),4),
                           avg_removed=dec(avg,4), max_removed=dec(max(seq),4),
                           avg_pct_named=percent(avg/total),
                           avg_pct_world=percent(avg/(total if mass=='count' else c.world[mass]))))
    return by


def tabulate(c):
    meta, strata, profile, unmatched = attributes(c)
    cuts, examples = [], []
    for kind, label, group in sets(c, strata):
        for mask in ('A','X','T','U','H','AX','AXT','AXTU','AXTUH','strict'):
            chosen = c.alternatives[mask] if mask == 'strict' else c.samples[mask]
            r = group_row(c, chosen, group, kind, label, mask)
            cuts.append(r)
            if mask == PRIMARY:
                for side in ('in','out'):
                    k = r['largest_'+side]
                    members = group & chosen if side == 'in' else group - chosen
                    examples.append(dict(axis=kind, level=label, side=side, n=len(members),
                                         employment_n=len(members & c.mass['employment'].keys()),
                                         code=k, name=name(c,k) if k else '',
                                         employment=dec(c.mass['employment'].get(k),0),
                                         missing=''.join(g for g in PRIMARY if k and k not in c.gate[g])))
    screen = []
    contexts = {f: {k for k in c.codes if strata[k][f]!='?'} for f in CORE}
    f0 = {k for k,r in c.nat['informal'].items() if r[0]==2024}
    u0 = {k for k,r in c.nat['U'].items() if r[0]==2024}
    seven = set.intersection(*(contexts[k] for k in CORE[:-1]))
    eight = seven & contexts['benefits']
    masks = dict(AXT=c.samples['AXT'], AXTU=c.main, strict=c.alternatives['strict'])
    for case, selected in masks.items():
        for label, keys in {**contexts,'seven':seven,'eight':eight,'seven24':seven&f0,
                            'eight24':eight&f0&u0}.items():
            screen.append(group_row(c, keys, selected, 'context', label, case))
    max4 = [dict(mass=m, rank=j+1, code=k, amount=dec(c.mass[m][k],3),
                 world_pct=percent(c.mass[m][k]/c.world[m]), in_main=int(k in c.main))
            for m in MASSES for j,k in enumerate(c.leaders[m])]
    patterns = []
    for signature in sorted({r['gates'] for r in meta}):
        s = {r['code'] for r in meta if r['gates']==signature}
        patterns.append(dict(gates=signature or 'none', n=len(s), members=' '.join(sorted(s)),
                             **{m:dec(c.amount(s,m),3) for m in MASSES}))
    require(sum(v['n'] for v in patterns)==len(c.codes), 'pattern accounting')
    return dict(frame=make(meta), profile=make(profile), unmatched=make(unmatched),
                groups=make(cuts), cases=make(examples), complete=make(screen),
                leaders=make(max4), attribution=make(shapley(c)), signatures=make(patterns))
