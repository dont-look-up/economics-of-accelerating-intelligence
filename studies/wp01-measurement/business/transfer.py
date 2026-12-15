"""Historical transfer. Construct all forecasts from the earlier releases before scoring."""
import csv
from itertools import product
from math import log
from common import ROOT, mean, weighted
from cycle import lm, predict
from timing import metrics
from countercase import examine

CUTOFF = '20251127'
MASTER = '21 23 31-33 41 44-45 48-49 51 53 54 56 71 72'.split()
EXTRA = '52 62 81'.split()
MODELS = ('zero', 'own', 'constant', 'history', 'plan', 'history_plan')


def read(file, sep=','):
    with (ROOT/file).open(newline='', encoding='utf8') as handle:
        return list(csv.DictReader(handle, delimiter=sep))


def releases(training):
    """Filter the vintage before using any numerical labour data."""
    months = {r['month'] for r in read('monthly/locators.tsv', '\t')
              if r['month'][-2:] in ('07', '08', '09') and (r['release'] <= CUTOFF) == training}
    assert len(months) == (9 if training else 3)
    rows = {(r['naics'], r['month']): r for r in read('monthly/sector.csv')
            if r['month'] in months}
    assert len(rows) == len(months)*15
    return rows


def observations(rows, s, t):
    data = [rows[s, f'{t}-{m:02}'] for m in (7, 8, 9)]
    assert all(r['vacancy_pct'] for r in data), 'report any new coverage losses before replay'
    r = mean([float(d['vacancy_pct']) for d in data])
    g = mean([100*log(float(d['seph_k'])/float(d['prior_seph_k'])) for d in data])
    return r, g


class Information:
    """Only data released on or before 27 November 2025."""
    def __init__(self):
        self.plans = {(r['id'], int(r['year'])): float(r['value_pct'])/10
                      for r in read('sources/checks.csv')
                      if r['series']=='P' and r['source']=='A5 Table 2'}
        assert len(self.plans)==34
        prior = releases(True)
        self.r, self.g, self.w = {}, {}, {}
        self.flags = {s for (s, _), r in prior.items() if any(r[i] for i in
                      ('vacancies_flag','jvws_flag','rate_flag'))}
        for s in MASTER + EXTRA:
            self.w[s] = float(prior[s, '2025-07']['prior_seph_k'])
            for t in (2023, 2024, 2025):
                self.r[s,t], self.g[s,t] = observations(prior,s,t)

    def base(self, s, t, series):
        return self.r[s,t]-self.r[s,t-1] if series=='vacancy' else self.g[s,t]

    def design(self, s, t, series, model):
        v = self.r if series=='vacancy' else self.g
        row = [1.]
        if model.startswith('history'):
            row.extend((v[s,t], v[s,t-1]))
        if model.endswith('plan'):
            row.append(self.plans[s,t])
        return row

    def fit(self, ids, w, series, model):
        if model=='zero':
            return [], [0.]*len(ids)
        targets = [self.base(s, 2025, series) for s in ids]
        if model=='own':
            return [], targets
        x = [self.design(s, 2024, series, model) for s in ids]
        beta = lm(x, targets, w)
        return beta, [predict(self.design(s, 2025, series, model), beta) for s in ids]


def frozen_models(train):
    """Both full fits and every paired deletion. Test inputs are not in scope here."""
    result = []
    for group, screen, weight, series in product(('strict','broad'), ('all','clean'),
                                                 ('equal','payroll'), ('vacancy','payroll')):
        sample = MASTER + (EXTRA if group=='broad' else [])
        sample = [s for s in sample if screen=='all' or s not in train.flags]
        for omit in [None] + sample:
            ids = [s for s in sample if s != omit]
            w = [1.0 if weight=='equal' else train.w[s] for s in ids]
            models = {m: train.fit(ids,w,series,m) for m in MODELS}
            result.append(((group,screen,weight,series), omit, ids, w, models))
    return result


def blend(y, baseline, augmented, w):
    """Ex-post sensitivity over all convex forecast combinations. Target-year dependent."""
    d = [a-b for a,b in zip(augmented, baseline)]
    e = [v-b for v,b in zip(y, baseline)]
    ed = weighted([v*f for v,f in zip(e,d)],w)
    dd = weighted([v*v for v in d],w)
    assert dd > 1e-13
    rmix = max(0,min(1,ed/dd))
    def loss(c):
        return metrics([v-c*f for v,f in zip(e,d)],w)
    knots = {0.,1.}
    deriv = weighted([abs(f) if abs(v)<1e-12 else (-f if v>0 else f)
                      for v,f in zip(e,d)],w)
    for v,f in zip(e,d):
        if f and 0<v/f<1:
            knots.add(v/f)
    candidates = [(loss(c)[0],c) for c in sorted(knots)]
    best = min(candidates)[0]
    amix = min(c for val,c in candidates if val-best < 1e-12)
    full = loss(0)
    abs_gain = full[0]-best
    rms_gain = full[2]-loss(rmix)[2]
    assert rms_gain>=-1e-10 and (deriv<0 or abs_gain < 1e-10)
    return (ed,dd,ed/dd,rmix,0 if rms_gain<1e-10 else rms_gain,
            deriv,amix,0 if abs_gain<1e-10 else abs_gain)


def reconstruct(out):
    train = Information()
    models = frozen_models(train)
    final = releases(False)  # scoring data first used after every fit
    targets = {s: observations(final,s,2026) for s in MASTER+EXTRA}
    key = 'group screen weight series'
    summary = out.sheet('ca_transfer', key+' model n constant current_lag past_lag plan '
                        'mae bias rmse centred_rmse invalid_rates')
    cells = out.sheet('ca_transfer_cases', key+' model naics observed predicted residual rate_forecast')
    gains = out.sheet('ca_transfer_pairs', key+' baseline omit n advantage_mae advantage_rmse')
    mixes = out.sheet('ca_blends', key+' baseline omit ed dd optimal_free rms_share rms_gain '
                      'absolute_right absolute_share absolute_gain')
    extra = out.sheet('ca_countercase', key+' omit centred_ed rms_share rms_gain median_share '
                      'median_gain rate_max_ed rate_min_right joint_max_ed joint_min_right')
    for group, omitted, ids, weights, fits in models:
        vacancy = group[-1]=='vacancy'
        y = [targets[s][0]-train.r[s,2025] if vacancy else targets[s][1] for s in ids]
        if vacancy:
            extra(*group,omitted or 'all',*examine(ids,weights,y,fits,final))
        scores = {}
        for model, (beta, prediction) in fits.items():
            errors = [a-b for a,b in zip(y,prediction,strict=True)]
            scores[model] = metrics(errors,weights)
            if omitted is not None:
                continue
            rate = [train.r[s,2025]+a if vacancy else None for s,a in zip(ids,prediction)]
            invalid = sum(x < 0 or x > 100 for x in rate) if vacancy else None
            history = model.startswith('history')
            summary(*group,model,len(ids),beta[0] if beta else None,
                    beta[1] if history else None,beta[2] if history else None,
                    beta[-1] if model.endswith('plan') else None,*scores[model],invalid)
            for detail in zip(ids,y,prediction,errors,rate,strict=True):
                cells(*group,model,*detail)
        for base, alt in [('constant','plan'), ('history','history_plan')]:
            mixes(*group,base,omitted or 'all',*blend(y,fits[base][1],fits[alt][1],weights))
            gains(*group,base,omitted or 'all',len(ids),
                  *(scores[base][j]-scores[alt][j] for j in (0,2)))
