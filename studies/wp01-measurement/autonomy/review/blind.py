"""Separate computation of WP01-A.  Python 3.10+, standard library, named raw files only.

Run from the study root with --root . --out build/review.  Assumes the original
unmodified archives are available locally in build/. Never writes strings,
translations, worker records or any run of source text.
"""
import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from fractions import Fraction as F
import hashlib
import math
from pathlib import Path
import re
from statistics import median
import unicodedata

if not __debug__:
    raise SystemExit('checks require ordinary python')
MILLIHOUR = 3_600_000
LANG = ['ara', 'ita', 'nld', 'tur', 'ukr', 'vie']
TASK = ['ht', 'pe1', 'pe2']
PE = TASK[1:]
LOSSES = ['exact', 'plain', 'ten', 'twenty', 'external', 'paired', 'dual']
WEIGHTS = ['h', 'e', 'w', 'n']
LOCK = '363b3a6cdb5664a372e4862a1b23a45ef1d98f2d679b4f1ec41bbb2c791ba68a'
VALIDATION = '431f65d94d579cb0e112ec734c27ce786aa632f734758d673d206a5c9cb2bbfe'


def grouped(rows, key):
    d = defaultdict(list)
    for row in rows:
        d[key(row)].append(row)
    return d


def prop(a, b):
    return F(a, b) if b else None


def fmt(a):
    if a is None:
        return ''
    if isinstance(a, (F, float)):
        return format(float(a), '.14g')
    if isinstance(a, bool):
        return int(a)
    return a


def write(path, name, rows):
    assert rows and len({tuple(r) for r in rows}) == 1
    with (path / (name + '.csv')).open('w', encoding='utf-8', newline='') as h:
        w = csv.writer(h, lineterminator='\n')
        w.writerow(rows[0].keys())
        w.writerows([fmt(v) for v in row.values()] for row in rows)


def read(path, delimiter=','):
    with path.open(encoding='utf-8', newline='') as h:
        return list(csv.DictReader(h, delimiter=delimiter))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def archive(root):
    assert sha(root / 'DESIGN.sha256') == LOCK and sha(root / 'validation.md') == VALIDATION
    for f in ['DESIGN', 'SELECTION', 'INPUTS']:
        for line in (root / (f + '.sha256')).read_text().splitlines():
            s, name = line.split(None, 1)
            assert sha(root / name) == s
    tab = {s: read(root / 'data' / (s + '.csv')) for s in
           ['archives', 'discounts', 'filters', 'prices', 'services', 'report']}
    b = root / 'build'
    for row in tab['archives']:
        p = b / row['local']
        assert sha(p) == row['sha256']
        obj = p.read_bytes()
        assert len(obj) == int(row['bytes'])
        assert hashlib.sha1(b'blob %d\0' % len(obj) + obj).hexdigest() == row['git_blob']
    assert len(tab['archives']) == 11
    refs = {k: (b / (k + '.101')).read_text(encoding='utf-8').splitlines()
            for k in LANG + ['eng']}
    assert refs['eng'] == (b / 'eng.200').read_text(encoding='utf-8').splitlines()
    meta = read(b / 'meta.200', '\t')
    assert all(len(x) == len(meta) for x in refs.values())
    for f in ('main', 'warmup'):
        obs = read(b / (f + '14.tsv'), '\t')
        docurls = {}
        for r in obs:
            assert r['item_id'].startswith('flores101-' + f + '-')
            r['item_id'] = r['item_id'].rsplit('-', 1)[1]
            for key in ('item_id', 'flores_id', 'doc_id', 'src_len_wrd', 'src_len_chr',
                        'event_time', 'num_annotations', 'k_total'):
                r[key] = int(r[key])
            k = r['flores_id'] - 1
            source = r['src_text']
            assert refs['eng'][k] == source and k >= 0
            assert len(source) == r['src_len_chr'] and len(source.split()) == r['src_len_wrd']
            assert r['event_time'] > 0 and r['src_len_wrd'] > 0
            assert abs(r['event_time'] - float(r['time_s']) * 1000) < 1e-5
            edited = float(r['edit_time']) * 1000
            assert abs(edited - round(edited)) < 1e-5 and edited >= 0
            r['edit_ms'] = round(edited)
            r['reference'] = refs[r['lang_id']][k]
            assert r['reference'] and r['tgt_text']
            if r['task_type'] in PE:
                assert r['mt_text'] and r['tot_edits']
            r['domain'] = meta[k]['domain']
            url = meta[k]['URL']
            assert docurls.setdefault(r['doc_id'], url) == url
        assert len(docurls) == (107 if f == 'main' else 5)
        assert len(set(docurls.values())) == len(docurls)
        tab[f] = obs
    return tab


def c(s):
    return ' '.join(unicodedata.normalize('NFC', s).split())


def z(s):
    return ''.join(ch for ch in c(s).casefold() if ch.isalnum())


def dice(a, b):
    def counts(u):
        return Counter(zip(u, u[1:], u[2:]))
    if a == b:
        return F(1)
    x, y = counts(a), counts(b)
    return F(2 * sum((x & y).values()), max(1, sum(x.values()) + sum(y.values())))


def cell(a, b):
    # Largest threshold (out of 100) for which this draft pair qualifies.
    return 100 if a == b else min(99, math.floor(100 * dice(a, b)))


def split(doc):
    s = ('WP01A/%d' % doc).encode('ascii')
    return 'train' if hashlib.sha256(s).digest()[0] < 128 else 'test'


def years(s):
    return Counter(int(d) for d in re.findall(r'\d+', s)
                   if len(d) == 4 and 1000 <= int(d) <= 2099)


def linked(tab):
    omit = {int(d['item_id']) for d in tab['filters'] if int(d['notebook'])}
    paper = {int(d['item_id']) for d in tab['filters'] if int(d['appendix_d'])}
    assert len(omit) == 17 and omit - paper == {132}
    groups = grouped(tab['main'], lambda r: r['item_id'])
    assert len(groups) == 430 and omit <= groups.keys()
    bad_doc = {groups[o][0]['doc_id'] for o in omit}
    items = []
    for i, obs in sorted(groups.items()):
        assert len(obs) == 18
        a = obs[0]
        for key in 'src_text flores_id doc_id src_len_chr src_len_wrd domain'.split():
            assert len({r[key] for r in obs}) == 1
        most = max(r['event_time'] for r in obs)
        for lang, trio in sorted(grouped(obs, lambda o: o['lang_id']).items()):
            modes = {r['task_type']: r for r in trio}
            assert len(trio) == 3 and set(modes) == set(TASK)
            assert len({r['subject_id'] for r in trio}) == 3
            item = dict(i=i, lang=lang, doc=a['doc_id'], domain=a['domain'],
                        w=a['src_len_wrd'], chars=a['src_len_chr'],
                        part=split(a['doc_id']), n=1, h=modes['ht']['event_time'])
            item['clocks'] = [k for k, keep in [
                ('B', i not in omit), ('D', a['doc_id'] not in bad_doc),
                ('appendix', i not in paper), ('long', most < 2700000),
                ('all', True), ('capped', True), ('edited', i not in omit)] if keep]
            item['obs'] = modes
            item['score'] = cell(*(c(modes[p]['mt_text']) for p in PE))
            item['strings'] = {'ref': a['reference'], 'ht': modes['ht']['tgt_text']}
            for p in PE:
                item['strings'][p] = modes[p]['mt_text']
                item['strings'][p + 'final'] = modes[p]['tgt_text']
            item['years'] = {key: years(s) for key, s in item['strings'].items()}
            item['years']['source'] = years(a['src_text'])
            items.append(item)
    return items


def classify(item, task):
    obs = item['obs'][task]
    s = item['strings']
    raw, edited = s[task], s[task + 'final']
    overlap = {}
    for name, norm in [('ordinary', c), ('plain', z)]:
        for ref in ['ref', 'ht']:
            for mode in [task, task + 'final', 'ht']:
                if mode == ref:
                    continue
                overlap[name, ref, mode] = dice(norm(s[mode]), norm(s[ref]))
    errs = [overlap['ordinary', ref, task + 'final'] - overlap['ordinary', ref, task] > F(1, 20)
            for ref in ['ref', 'ht']]
    d = dice(z(raw), z(edited))
    return dict(item, task=task, overlap=overlap, e=obs['event_time'],
                literal=(raw == edited), zero=(float(obs['tot_edits']) == 0),
                again=(obs['num_annotations'] > 1), keys=(obs['k_total'] > 0),
                exact=(c(raw) != c(edited)), plain=(z(raw) != z(edited)),
                ten=(d < F(9, 10)), twenty=(d < F(4, 5)),
                external=errs[0], paired=any(errs), dual=all(errs))


def scopes(rows, extended=True):
    yield 'all', 'all', rows
    for l, subset in sorted(grouped(rows, lambda o: o['lang']).items()):
        yield 'language', l, subset
    if extended:
        for col in ['domain', 'lang', 'doc']:
            for name, subset in sorted(grouped(rows, lambda o: o[col]).items()):
                if col == 'domain':
                    yield col, name, subset
                else:
                    yield 'without_' + col, name, [r for r in rows if r[col] != name]


def tick(item, mode, clock):
    r = item['obs'][mode]
    if clock == 'edited':
        return r['edit_ms']
    if clock == 'capped':
        return min(2700000, r['event_time'])
    return r['event_time']


def summary(tab, items, out):
    benchmark = {row['target']: row for row in tab['report']}
    comparisons, productivity, people, fits = [], [], [], []
    total = {}
    for clock in ['B', 'D', 'appendix', 'long', 'all', 'capped', 'edited']:
        keep = [x for x in items if clock in x['clocks']]
        for group, key, subset in scopes(keep, clock == 'B'):
            n = len(subset)
            words = sum(x['w'] for x in subset)
            chars = sum(x['chars'] for x in subset)
            time = {m: sum(tick(x, m, clock) for x in subset) for m in TASK}
            assert min(time.values()) > 0
            h = time['ht']
            for m in PE:
                e = time[m]
                productivity.append(dict(clock=clock, group=group, key=key, mode=m,
                    count=n, words=words, chars=chars, ht_ms=h, pe_ms=e,
                    saved=F(h - e, h), growth=F(h - e, e)))
                if group in ('all', 'language'):
                    total[clock, key, m] = (words, chars, h, e)
            if group != 'language':
                continue
            docs = list(grouped(subset, lambda x: x['doc']).values())
            rates = {m: [F(sum(x['w'] for x in d) * 60000, sum(tick(x, m, clock) for x in d))
                         for d in docs] for m in TASK}
            for m in TASK:
                speed = median(rates[m])
                paired_gain = 100 * median(u / v - 1 for u, v in zip(rates[m], rates['ht']))
                unpaired_gain = 100 * (speed / median(rates['ht']) - 1)
                b = benchmark[key]
                published = F(b[m + '_wpm'])
                published_gain = F(b[m + '_gain_pct']) if m != 'ht' else F(0)
                pub_implied = published_gain / (100 + published_gain)
                gap = F(h - time[m], h) - pub_implied
                comparisons.append(dict(clock=clock, language=key, mode=m, documents=len(docs),
                    wpm=speed, displayed=published, wpm_match=abs(speed - published) <= .05000001,
                    paired_pct=paired_gain, raw_pct=unpaired_gain, displayed_pct=published_gain,
                    gain_match=abs(paired_gain - published_gain) <= .50000001,
                    raw_match=abs(unpaired_gain - published_gain) <= .50000001,
                    implied_save=pub_implied, order_gap=gap, material=abs(gap) >= F(1, 20)))
            if clock != 'B':
                continue
            units = {}
            for m in TASK:
                aligned = grouped(subset, lambda x: x['obs'][m]['subject_id'])
                units[m] = {a: F(sum(tick(x, m, clock) for x in v), sum(x['w'] for x in v))
                            for a, v in aligned.items()}
            assert set(units['ht']) == set(units['pe1']) == set(units['pe2'])
            for m in PE:
                deleted = []
                ids = sorted(units[m])
                for skip in [None] + ids:
                    hh, ee = [sum(val for sub, val in units[k].items() if sub != skip)
                              for k in ('ht', m)]
                    if skip is None:
                        central = 1 - ee / hh
                    else:
                        deleted.append(1 - ee / hh)
                people.append(dict(language=key, mode=m, workers=len(ids),
                    equal_worker_saving=central, delete_low=min(deleted), delete_high=max(deleted)))
        for m in PE:
            d = [r for r in productivity if r['clock'] == clock and r['mode'] == m
                 and r['group'] == 'language']
            assert len(d) == 6
            c = [r for r in comparisons if r['clock'] == clock and r['mode'] in (m, 'ht')]
            fits.append(dict(clock=clock, mode=m, correct_speed=sum(r['wpm_match'] for r in c),
                of_wpm=len(c), correct_gain=sum(r['gain_match'] for r in c if r['mode'] == m),
                gains=sum(r['saved'] > 0 for r in d), material=sum(r['saved'] > F(1, 20) for r in d),
                equal_lang=sum(r['saved'] for r in d) / len(d), minimum=min(r['saved'] for r in d)))
    write(out, 'durations', productivity)
    write(out, 'benchmark', comparisons)
    write(out, 'worker_weights', people)
    write(out, 'fit', fits)
    return total


def pay(tab, total, out):
    wages = {p['parameter']: F(p['value']) for p in tab['prices'] if p['source'] == 'OEWS'}
    tariff = {p['parameter']: F(p['value']) for p in tab['prices'] if p['source'] == 'Cloud'}
    histogram = [(F(r['bottom_percent'])/100, F(r['top_percent'] or '100')/100,
                  int(r['companies'])) for r in tab['discounts']]
    assert sum(n for lo, hi, n in histogram) == 34
    def counts(x):
        l = sum(n for lo, hi, n in histogram if hi <= x)
        u = sum(n for lo, hi, n in histogram if lo <= x)
        assert 0 <= l <= u <= 34
        return dict(certain34=l, possible34=u, certain44=l + 10*(x >= 1),
                    possible44=u + 10*(x >= 0))
    balances, tests = [], []
    central = {}
    for (clock, lang, mode), (words, chars, h, e) in sorted(total.items()):
        for quantile, wage in sorted(wages.items()):
            for policy in (['meter', 'credit'] if mode == 'pe1' else ['unknown']):
                used = chars if policy == 'meter' else (
                    max(0, chars - tariff['credit']) if policy == 'credit' else 0)
                fee = F(used * tariff['nmt'], 1_000_000)
                saved_hours = F(h - e, MILLIHOUR)
                slack = wage * saved_hours - fee
                base = dict(clock=clock, language=lang, mode=mode, wage=quantile, tariff=policy)
                balances.append(dict(base, fee=fee, released_hours=saved_hours, slack=slack,
                    per_kw=1000*slack/words, gross_pay_cut=F(h-e, h)))
                for row in tab['services']:
                    if row['target'] != lang:
                        continue
                    for column in ['median', 'mean', 'min', 'max']:
                        list_price = words * F(row[column + '_usd'])
                        zmax = slack/list_price
                        tests.append(dict(base, service=row['service'], price=column,
                            order=list_price, ceiling=zmax, **counts(zmax),
                            need20=(F(1, 5)*list_price + fee)/saved_hours if saved_hours > 0 else None,
                            need35=(F(7, 20)*list_price + fee)/saved_hours if saved_hours > 0 else None,
                            works20=zmax >= F(1, 5), works35=zmax >= F(7, 20)))
                        if (row['service'], clock, quantile, column) == ('TP','B','p50','median'):
                            central[lang, policy] = zmax
    mixtures = []
    for policy in ['meter', 'credit', 'unknown']:
        a = central['ara', policy]
        b = central['vie', policy]
        cut = {F(0), F(1)}
        if a != b:
            for lo, hi, mass in histogram + [(0, 1, 10)]:
                for end in (lo, hi):
                    x = (end - b)/(a - b)
                    if 0 <= x <= 1 and mass:
                        cut.add(x)
        pts = sorted(cut)
        for x in sorted(cut | {(u+v)/2 for u, v in zip(pts, pts[1:])}):
            disc = a*x + b*(1-x)
            mixtures.append(dict(policy=policy, share_ara=x, endpoint=x in cut,
                                 ceiling=disc, **counts(disc)))
    write(out, 'headroom', balances)
    write(out, 'pricing', tests)
    write(out, 'mixtures', mixtures)


def changes(tab, panels, out):
    results, workers, overlap, digits, intact, practice = [], [], [], [], [], []
    for mode in PE:
        for group, key, items in scopes(panels[mode, 'B']):
            ok = [x for x in items if not x['exact']]
            n, w, h, e = [sum(x[s] for x in items) for s in ('n','w','h','e')]
            nw, ww, hw, ew = [sum(x[s] for x in ok) for s in ('n','w','h','e')]
            results.append(dict(group=group, key=key, mode=mode, count=n, unchanged=nw,
                literal=sum(x['literal'] for x in items), zero=sum(x['zero'] for x in items),
                share=F(nw,n), words=F(ww,w), human=F(hw,h), edited=F(ew,e),
                review_over_ht=F(ew,h), saved_ok=F(hw-ew, h), saved_changed=F(h-hw-e+ew,h),
                unchanged_h=F(hw,MILLIHOUR), unchanged_e=F(ew,MILLIHOUR),
                positive=sum(x['e']>0 for x in ok), revisit=sum(x['again'] for x in ok),
                recorded_keys=sum(x['keys'] for x in ok),
                zero_and_changed=sum(x['zero'] and x['exact'] for x in items)))
            if group == 'language':
                persons = grouped(items, lambda x: x['obs'][mode]['subject_id'])
                def equal(key):
                    return sum(F(sum(q[key] for q in own), len(own))
                               for own in persons.values()) / len(persons)
                workers.append(dict(language=key, mode=mode, equal_zero=equal('zero'),
                    equal_same=1-equal('exact'), equal_literal=equal('literal')))
            if group in ['all', 'language', 'domain']:
                for (variant, ref, txt) in sorted(items[0]['overlap']):
                    if txt == 'ht' and mode == 'pe2':
                        continue
                    numerator = math.fsum(float(x['overlap'][variant, ref, txt])*x['h']
                                          for x in items)
                    overlap.append(dict(group=group, key=key, rule=variant,
                        reference=ref, text=txt, dice_points=numerator*100/h))
                has = [x['years'] for x in items if x['years']['source']]
                for restriction in ['any','both']:
                    v = [y for y in has if restriction == 'any'
                         or y['source'] == y['ht'] == y['ref']]
                    def err(k):
                        return sum(u[k] != u['source'] for u in v)
                    digits.append(dict(group=group, key=key, mode=mode, support=restriction,
                        n=len(v), mismatched_ref=err('ref'), mismatched_ht=err('ht'),
                        mismatched_raw=err(mode), mismatched_edited=err(mode+'final'),
                        corrected=sum(u['source'] != u[mode] and u[mode+'final'] == u['source'] for u in v),
                        introduced=sum(u['source'] == u[mode] and u[mode+'final'] != u['source'] for u in v),
                        shared_mismatch=sum(u['pe1'] == u['pe2'] != u['source'] for u in v)))
        for group, key, items in scopes(panels[mode, 'D'], False):
            docs = grouped(items, lambda x: (x['lang'], x['doc']))
            kept = [v for v in docs.values() if not any(x['exact'] for x in v)]
            intact.append(dict(group=group, key=key, mode=mode, docs=len(docs),
                unchanged=len(kept), mass_h=F(sum(x['h'] for d in kept for x in d),
                                              sum(x['h'] for x in items))))
        work = [r for r in tab['warmup'] if r['task_type'] == mode]
        for omit in (False, True):
            g = grouped([r for r in work if r['lang_id'] != 'ita' or not omit],
                        lambda r: (r['lang_id'], r['item_id']))
            k = Counter()
            for rows in g.values():
                assert len(rows) == len(set(r['subject_id'] for r in rows)) == 3
                assert len(set(c(r['mt_text']) for r in rows)) == 1
                k[sum(c(r['mt_text']) == c(r['tgt_text']) for r in rows)] += 1
            disagree = sum(i*(3-i)*k[i] for i in range(4))
            eligible = 2*sum(i*k[i] for i in range(4))
            practice.append(dict(mode=mode, omit_ita=omit, n=sum(k.values()), zero=k[0],
                one=k[1], two=k[2], three=k[3], ordered_pairs=eligible, modified=disagree,
                rate=prop(disagree, eligible)))
    names = ['wording', 'editor_weights', 'references', 'quantities', 'articles', 'warmup']
    for name, rows in zip(names, [results, workers, overlap, digits, intact, practice]):
        write(out, name, rows)


def weights(items, loss='exact', key='h'):
    return (sum(x[key] for x in items), sum(x[key] for x in items if x[loss]))


def level(items, loss='exact', volume=False):
    # Cumulative score cells. The skipped 'nothing' action is a separate fallback.
    den = sum(x['h'] for x in items)
    admitted = failed = 0
    choice = 101
    cells = grouped(items, lambda x: x['score'])
    for s in range(100, -1, -1):
        h, r = weights(cells[s], loss)
        admitted += h
        failed += r
        if volume and admitted*10 >= den:
            return s
        if not volume and admitted > 0 and failed*20 <= admitted:
            choice = s
    return choice


def assess(items, cutoff, loss='exact'):
    skip = [x for x in items if x['score'] >= cutoff]
    h, r = weights(skip, loss)
    e, repair = weights(skip, loss, 'e')
    cap = sum(x['h'] for x in items)
    editors = sum(x['e'] for x in items)
    return dict(k=cutoff, items=len(items), skipped=len(skip),
        H_ms=cap, h_ms=h, failure_ms=r, E_ms=editors, e_ms=e, restore_ms=repair,
        coverage=F(h,cap), discrepancy=prop(r,h), passes=(h*10 >= cap and r*20 <= h),
        skip_correct_ms=h-r, release_peak=F(e,editors), release_restored=F(e-repair, editors),
        verified_skip=F(h-r,cap))


def documents(rows):
    groups = grouped(rows, lambda x:(x['lang'], x['doc']))
    return [dict(doc=d, lang=l, domain=v[0]['domain'], part=v[0]['part'],
                 score=min(x['score'] for x in v), exact=any(x['exact'] for x in v),
                 h=sum(x['h'] for x in v), e=sum(x['e'] for x in v),
                 n=1, w=sum(x['w'] for x in v))
            for (l, d), v in groups.items()]


def finite_envelope(rows, loss, kind):
    # Exact LP dual for maximal h with failure <= 5%. Divide by total h at the end.
    # The dual multipliers below cover both optima, including ties.
    if kind == 'item':
        select = lambda x:int(x[loss])
    elif kind == 'language':
        select = lambda x:(x['lang'], x['score'])
    else:
        select = lambda x:x['score']
    masses = [weights(v, loss) for v in grouped(rows, select).values()]
    total = sum(h for h, f in masses)
    # Dual min Σ max{0, h - λ(20f-h)} over λ>=0.
    budgets = sorted({F(h, 20*f-h) for h, f in masses if 20*f > h} | {F()})
    def support(pair):
        a, b = pair
        return sum(max(0, h*b-a*(20*f-h)) for h, f in masses)
    def objective(a):
        return F(support((a.numerator, a.denominator)), a.denominator)
    lam = min(budgets, key=objective)
    vmax = objective(lam)
    # Minimum failure h under the exact 10% mandate via the equality dual.
    def adverse(b):
        r, s = b.numerator, b.denominator
        return F(r*total - 10*sum(max(0, r*h-s*f) for h, f in masses), 10*s)
    slopes = sorted({F(f,h) for h,f in masses})
    mu = max(slopes, key=adverse)
    minim = adverse(mu)
    # Attaining primal allocation independently of the supporting formulas.
    remain = F(total, 10)
    affordable = used = fail = F(0)
    for h, f in sorted(masses, key=lambda z:F(z[1], z[0])):
        if remain:
            frac = min(1, remain/h)
            fail += frac*f
            remain -= frac*h
        if (v := 20*f-h) <= 0:
            affordable -= v
            used += h
        elif affordable > 0:
            frac = min(1, affordable/v)
            affordable -= v*frac
            used += frac*h
    assert used == vmax and minim == fail and remain == 0
    return dict(cells=len(masses), max_coverage=vmax/total, min_discrepancy=10*minim/total,
                feasible=vmax*10 >= total, lambda_star=lam, mu_star=mu)


def evaluate(panels, out):
    grid, gate, sensitivity, material, envelope, deletion, floors = [], [], [], [], [], [], []
    for mode in PE:
        items = panels[mode, 'B']
        train = [x for x in items if x['part'] == 'train']
        test = [x for x in items if x['part'] == 'test']
        dt = [x for x in documents(panels[mode,'D']) if x['part'] == 'test']
        for target in LOSSES:
            learned = level(train, target)
            volume = level(train, target, True)
            for part, cohort in [('train', train), ('test', test)]:
                for rule, k in [('selected', learned), ('forced', volume)]:
                    gate.append(dict(task=mode, part=part, loss=target, rule=rule,
                                     **assess(cohort, k, target)))
                for k in range(102):
                    grid.append(dict(task=mode, part=part, loss=target, **assess(cohort, k, target)))
            for data, held in [('B',test), ('D',dt)]:
                if target != 'exact' and data == 'D':
                    continue
                for kind in ['item','language','score']:
                    envelope.append(dict(task=mode, basket=data, loss=target, type=kind,
                        **finite_envelope(held, target, kind)))
        k0 = level(train)
        for basket, cohort in [('B',test), ('D',dt)]:
            for group, key, subset in scopes(cohort):
                sensitivity.append(dict(task=mode, basket=basket, group=group, key=key,
                                        **assess(subset, k0)))
        for lang in LANG:
            a, b = [[x for x in rows if x['lang'] == lang] for rows in [train,test]]
            cut = level(a, volume=True)
            sensitivity.append(dict(task=mode, basket='B', group='language_force', key=lang,
                                    **assess(b, cut)))
        for doc in sorted(set(x['doc'] for x in train)):
            reduced = [x for x in train if x['doc'] != doc]
            for f in [False, True]:
                cutoff = level(reduced, volume=f)
                deletion.append(dict(task=mode, removed=doc, forced=f, **assess(test, cutoff)))
        for k in range(102):
            admitted = [x for x in test if x['score'] >= k]
            contrasts = {}
            qualified = True
            for u in WEIGHTS:
                t, bad = weights(admitted, key=u)
                den, _ = weights(test, key=u)
                contrasts[u + '_coverage'] = F(t,den)
                contrasts[u + '_risk'] = prop(bad,t)
                qualified &= (10*t >= den and bad*20 <= t)
            h, r = weights(admitted)
            material.append(dict(task=mode, k=k, robust=qualified,
                needed_relief=None if r == 0 else max(0, 1-F(h,20*r)), **contrasts))
        accepted = [x for x in material if x['task']==mode and x['h_coverage'] >= F(1,10)]
        best = min(accepted, key=lambda x:(x['h_risk'], -x['h_coverage'],x['k']))
        floors.append(dict(best, any_robust=any(x['robust'] for x in accepted)))
    for key, rows in [('thresholds',grid), ('actions',gate), ('heldout',sensitivity),
                      ('deletions',deletion), ('risk',material), ('optimistic',floors),
                      ('dual',envelope)]:
        write(out, key, rows)


def tests():
    assert dice('abc','abc') == 1 and dice('a','b') == 0
    assert dice('aaaaa','aaa') == F(1,2) and cell('aaaaa','aaa') == 50
    assert cell('aaa','aaa') == 100
    assert cell('abcababc','ababcabc') == 99
    assert c('  e\u0301\tz ') == 'é z'
    assert z('Ü—S Straße 21.') == 'üsstrasse21'
    assert years('١٩٨٤ 2023 1200 12345') == {1984:1,2023:1,1200:1}
    cases = [dict(score=99, h=1, exact=True), dict(score=98, h=19, exact=False)]
    assert level(cases) == 0 and level(cases, volume=True) == 98
    assert level(cases[:1]) == 101 and level(cases[1:]) == 0
    assert finite_envelope(cases, 'exact', 'score')['max_coverage'] == 1
    assert finite_envelope(cases[:1], 'exact', 'score')['max_coverage'] == 0
    alternate = cases + [dict(score=99,h=1000,exact=True)]
    result = finite_envelope(alternate,'exact','score')
    assert result['max_coverage'] == F(20,1020)
    assert result['min_discrepancy'] == F(83,102)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path('.'))
    parser.add_argument('--out', type=Path, default=Path('build/review'))
    args = parser.parse_args()
    tests()
    tab = archive(args.root)
    items = linked(tab)
    panels = {}
    for mode in PE:
        panels[mode, 'B'] = [classify(x, mode) for x in items if 'B' in x['clocks']]
        panels[mode, 'D'] = [x for x in panels[mode, 'B'] if 'D' in x['clocks']]
    args.out.mkdir(parents=True, exist_ok=True)
    totals = summary(tab, items, args.out)
    pay(tab, totals, args.out)
    changes(tab, panels, args.out)
    evaluate(panels, args.out)
    print('All identities, archive checks and optimization tests passed.')


if __name__ == '__main__':
    main()
