"""Ministry records by cohort and industry. Keep separate extraction vintages."""
from math import log
from tables import rows, write, index, require, same, midpoint

INDUSTRIES = ('all', 'information', 'rest')
YEARS = ('first', 'second', 'third')


def read(vintage):
    require(vintage in (2025, 2026), vintage)
    table, duration = {}, {}
    for suffix in ([''] if vintage == 2025 else ['', '_update']):
        for r in rows('jp_industry'+suffix):
            y, s = r['march'], r['series']
            table[y, s] = r
        duration.update(index('jp_duration'+suffix, 'march'))
    require(tuple(sorted(duration)) == tuple(range(2015, vintage)), vintage)
    require(len(table) == 2*len(duration), len(table))
    for y, r in duration.items():
        a, i = (table[y, name] for name in INDUSTRIES[:2])
        require(a['extract_june'] == i['extract_june'] == min(y+3, vintage), y)
        same(a['starts'], r['starts'])
        table[y, 'rest'] = dict(march=y, series='rest', extract_june=a['extract_june'])
        for field in ['starts', 'cum_1', 'cum_2', 'cum_3']:
            require((a[field] is None) == (i[field] is None), (y, field))
            table[y, 'rest'][field] = None if a[field] is None else a[field]-i[field]
    return table, duration


def validate_industries(table):
    sectors = rows('jp_residual')
    require(len(set(s['sector'] for s in sectors)) == len(sectors) == 17, 'rows')
    for y in range(2023, 2026):
        r = table[y, 'rest']
        for h in range(2026-y+1):
            field = f'L{h}_{y}' if h else f'S_{y}'
            official = r['cum_'+str(h)] if h else r['starts']
            other = sum(row[field] for row in sectors)
            same(official, other)
            yield dict(march=y, field=field, by_subtraction=official,
                       by_adding_other_rows=other, gap=official-other)


def audit(vintage, table, duration):
    for y, r in duration.items():
        max_h = min(3, vintage-y)
        starts = r['starts']
        for key in ['total_to_date', *YEARS[:max_h]]:
            require(abs(100*r[key]/starts-r[key+'_pct']) <= .050000001,
                    (vintage, y, key, 'rate'))
        require(all(r[key] is None for key in YEARS[max_h:]), (y, 'future bins'))
        total = sum(r[k] for k in YEARS[:max_h])
        same(r['total_to_date'], total)
        for h in range(1, max_h+1):
            industry = table[y, 'all'][f'cum_{h}']
            by_duration = sum(r[k] for k in YEARS[:h])
            # No industry allocation of the discrepancy is assumed.
            if h == max_h:
                same(industry, total)
            yield dict(vintage=vintage, march=y, h=h, last_in_file=int(h==max_h),
                       starts=starts, industry_L=industry, duration_L=by_duration,
                       duration_less_industry=by_duration-industry, industry_K=starts-industry,
                       duration_K=starts-by_duration,
                       K_rate_gap_pp=100*(by_duration-industry)/starts)


def profiles(vintage, table):
    for (y, s), r in sorted(table.items()):
        S = r['starts']
        require(S > 0, r)
        previous = 0
        for h in range(1, 4):
            L = r['cum_'+str(h)]
            if y+h > vintage:
                require(L is None, (h, r))
                continue
            require(previous <= L <= S, (h, r))
            yield dict(vintage=vintage, march=y, extract_june=r['extract_june'],
                       group=s, h=h, S=S, L=L, K=S-L, K_pct=100*(S-L)/S)
            previous = L


def contrast(d, vintage, s, t, g, h):
    i, j = d[s, g, h], d[t, g, h]
    vol, retention = midpoint(i['S'], i['K']/i['S'], j['S'], j['K']/j['S'])
    same(vol+retention, j['K']-i['K'])
    return dict(vintage=vintage, start=s, end=t, group=g, h=h,
                S_change=j['S']-i['S'], L_change=j['L']-i['L'], K_change=j['K']-i['K'],
                S_pct=100*(j['S']/i['S']-1), K_pct=100*(j['K']/i['K']-1),
                rate_change_pp=j['K_pct']-i['K_pct'],
                start_effect=vol, continuation_effect=retention)


def trend(vintage, d):
    for outcome in ['S', 'K']:
        def lr(y):
            return log(d[y, 'information', 1][outcome]/d[y, 'rest', 1][outcome])
        change = lr(2024)-lr(2022)
        for begin, end in [(None, None), (2015, 2019), (2019, 2022)]:
            slope = 0 if begin is None else (lr(end)-lr(begin))/(end-begin)
            yield dict(vintage=vintage, outcome=outcome, benchmark_start=begin,
                       benchmark_end=end, change_log_points=100*change,
                       benchmark_log_points=200*slope, excess_log_points=100*(change-2*slope))


def run(out):
    levels, deltas, gaps, reconciliations, slopes = [], [], [], [], []
    for release in (2025, 2026):
        table, duration = read(release)
        if release == 2026:
            write(out, 'jp_reconciliation', validate_industries(table))
        reconciliations.extend(audit(release, table, duration))
        panel = list(profiles(release, table))
        levels.extend(panel)
        d = {(r['march'], r['group'], r['h']): r for r in panel}
        slopes.extend(trend(release, d))
        for h in [1, 2, 3]:
            for t in range(2017, release-h+1):
                starts = [t-2]
                if release == 2026 and t == 2025:
                    starts.append(2024)
                for s in starts:
                    m = {g: contrast(d, release, s, t, g, h) for g in INDUSTRIES}
                    deltas.extend(m.values())
                    for key in ['K_change', 'S_change', 'L_change']:
                        same(m['information'][key]+m['rest'][key], m['all'][key])
                    i, o = m['information'], m['rest']
                    gaps.append(dict(vintage=release, start=s, end=t, h=h,
                                     S_gap_pp=i['S_pct']-o['S_pct'],
                                     K_gap_pp=i['K_pct']-o['K_pct'],
                                     continuation_gap_pp=i['rate_change_pp']-o['rate_change_pp']))
    write(out, 'jp_cohorts', levels)
    write(out, 'jp_changes', deltas)
    write(out, 'jp_gaps', gaps)
    write(out, 'jp_table_checks', reconciliations)
    write(out, 'jp_trend', slopes)
