"""Exploratory rivalry check on the second vacancy-rate change."""
from itertools import product
from math import fsum, sqrt
from common import mean, weighted, close
from timing import slope, break_radius
from months import History


def lm(x, y, w):
    """Weighted modified Gram-Schmidt and triangular solve. Includes all given columns."""
    n, p = len(x), len(x[0])
    assert all(len(r)==p for r in x) and n >= p
    scales = [sqrt(t) for t in w]
    orthogonal = []
    triangular = [[0.0]*p for _ in range(p)]
    target = []
    for j in range(p):
        v = [r[j]*scale for r, scale in zip(x, scales)]
        for k, q in enumerate(orthogonal):
            a = fsum(u*t for u, t in zip(v, q))
            triangular[k][j] = a
            v = [u-a*t for u, t in zip(v, q)]
        size = sqrt(fsum(z*z for z in v))
        if size < 1e-9:
            raise ArithmeticError('rank loss')
        triangular[j][j] = size
        q = [z/size for z in v]
        orthogonal.append(q)
        target.append(fsum(z*b*c for z, b, c in zip(q, y, scales)))
    beta = [0]*p
    for j in reversed(range(p)):
        fitted = fsum(a*b for a, b in zip(beta, triangular[j]))
        beta[j] = (target[j]-fitted)/triangular[j][j]
    return beta


def predict(x, beta):
    return fsum(a*b for a, b in zip(x, beta))


def remove(values, k):
    return values[:k]+values[k+1:]


def reconstruct(out):
    h = History()
    projection = out.sheet('ca_projection', 'group screen weight exposure n exposure_r2 '
                           'raw fitted_component residual_component partial radius_pp clipped')
    estimates = out.sheet('ca_cycle', 'group screen weight exposure controls n '
                           'slope delete_min delete_max omitted_mae omitted_rmse')
    cases = out.sheet('ca_cycle_folds', 'group screen weight exposure controls omitted '
                      'observed predicted slope_outside')
    dates = [f'{y}-{m:02}' for y in range(2023, 2027) for m in (7, 8, 9)]
    for group, screen, weights in product(('strict','broad'), ('all', 'clean'), ('equal','payroll')):
        members = h.base.groups[group]
        included = h.included(members, dates, 'available' if screen=='all' else 'clean')
        w = h.base.weight(included, weights)
        levels = {(s, y): mean([h.data[s, t]['vacancy_pct'] for t in dates
                                if int(t[:4])==y]) for y in range(2023, 2027) for s in included}
        outcome = [levels[s, 2026]-levels[s, 2025] for s in included]
        for name in ('none', 'p25', 'p24', 'p26', 'u25'):
            for controls in ('no', 'yes'):
                features = []
                for s in included:
                    z = [1.0]
                    if controls == 'yes':
                        z.extend([levels[s, 2024], levels[s, 2024]-levels[s, 2023]])
                    if name != 'none':
                        year = int(name[1:])+2000
                        z.append((h.exposure if name[0]=='p' else h.base.use)[s, year]/10)
                    features.append(z)
                beta = lm(features, outcome, w)
                # Post-fit identity to show how much independent plan variation is left.
                if name != 'none' and controls == 'yes':
                    ai = [row[-1]*10 for row in features]
                    controls_x = [row[:-1] for row in features]
                    fit_ai = lm(controls_x, ai, w)
                    fit_y = lm(controls_x, outcome, w)
                    ai_res = [v-predict(c, fit_ai) for v, c in zip(ai, controls_x)]
                    fitted_y = [predict(c, fit_y) for c in controls_x]
                    y_res = [y-yh for y, yh in zip(outcome, fitted_y)]
                    variation = weighted([(v-weighted(ai,w))**2 for v in ai], w)
                    r2 = 1-weighted([e**2 for e in ai_res], w)/variation
                    raw, fitted, rest = [slope(ai, x, w) for x in (outcome, fitted_y, y_res)]
                    adjusted = slope(ai_res, y_res, w)
                    close(adjusted, beta[-1])
                    close(adjusted*(1-r2), rest)
                    close(fitted+rest, raw)
                    root, clipped = break_radius(ai, y_res, w)
                    projection(group, screen, weights, name, len(included), r2,
                               raw, fitted, rest, adjusted, root, clipped)
                errors, deleted = [], []
                for k, s in enumerate(included):
                    tilted = lm(remove(features,k), remove(outcome,k), remove(w,k))
                    pred = predict(features[k], tilted)
                    errors.append(outcome[k]-pred)
                    if name != 'none':
                        deleted.append(tilted[-1])
                    cases(group, screen, weights, name, controls, s, outcome[k], pred,
                          tilted[-1] if name != 'none' else None)
                estimates(group, screen, weights, name, controls, len(included),
                          beta[-1] if name!='none' else None, min(deleted, default=None),
                          max(deleted, default=None), weighted([abs(x) for x in errors], w),
                          sqrt(weighted([x*x for x in errors], w)))
