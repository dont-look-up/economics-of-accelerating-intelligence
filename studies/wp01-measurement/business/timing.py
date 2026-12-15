"""The Canadian timing check at published sector and size group resolution."""
from math import fsum, log, sqrt
from common import close, rows, weighted


class Data:
    def __init__(self):
        self.plans = {}
        self.use = {}
        self.grades = {}
        self.groups = {}
        self.labour = {}
        self.baseline = {}
        for r in rows('ca_plans'):
            k, year = r['id'], int(r['year'])
            self.plans[k, year] = float(r['yes_pct'])
            if year == 2024:
                self.groups.setdefault(r['level'], []).append(k)
        for r in rows('ca_use'):
            k, year = r['id'], int(r['year'])
            self.use[k, year] = float(r['yes_pct'])
            self.grades[k, year] = r['grade']
        assert set(self.use) == set(self.plans)
        for r in rows('ca_labour'):
            k, year = r['naics'], int(r['july'])
            self.labour[k, year] = {name: float(r[name]) for name in
                                   ('prior_seph_k', 'seph_k', 'seph_yoy_pct', 'vacancy_pct')}
            if year == 2025:
                self.baseline[k] = float(r['prior_seph_k'])
        self.groups['broad'] = [s for s in self.groups['sector'] if s != '11']
        self.groups['strict'] = [s for s in self.groups['broad'] if s not in ('52', '62', '81')]
        assert set(self.groups['broad']) == set(self.baseline)
        assert len(self.groups['strict']) == 12

    def actual(self, k, year, order):
        if order == 'reversed' and year == 2025:
            k = {'52': '54', '54': '52'}.get(k, k)
        return self.use[k, year]

    def weight(self, sectors, target):
        return [self.baseline[s] if target == 'payroll' else 1.0 for s in sectors]

    def predicted(self, k, t, order):
        a = self.actual(k, t, order)
        p = self.plans[k, t]
        options = {'plan': p, 'flat': a}
        if t == 2025:
            options['national_gain'] = a + self.use['all', t] - self.use['all', t-1]
            options['linear'] = 2*a - self.actual(k, t-1, order)
            options['corrected_plan'] = p + self.use['all', t] - self.plans['all', t-1]
        return {name: max(0, min(100, value)) for name, value in options.items()}

    def exposure(self, k, t, x, order):
        if x == 'plan':
            return self.plans[k, t]
        if x in ('use', 'later_use'):
            return self.actual(k, t+(x == 'later_use'), order)
        raise ValueError(x)

    def growth(self, k, t, series):
        prior = self.labour[k, t]
        current = self.labour[k, t+1]
        if series == 'vacancy':
            return current['vacancy_pct'] - prior['vacancy_pct']
        if series == 'payroll':
            return 100*log(current['seph_k']/current['prior_seph_k'])
        if series == 'initial':
            return 100*log(current['seph_k']/prior['seph_k'])
        raise ValueError(series)


def metrics(residual, w):
    bias = weighted(residual, w)
    mae = weighted([abs(x) for x in residual], w)
    mse = weighted([x*x for x in residual], w)
    spread = weighted([(x-bias)**2 for x in residual], w)
    close(mse, spread+bias**2)
    return mae, bias, sqrt(mse), sqrt(spread)


def plans(data, out):
    detail = out.sheet('ca_forecast_cells', 'order level id origin prior plan target letter forecast '
                       'predicted residual_pp')
    score = out.sheet('ca_forecasts', 'order group weight origin forecast n above tied below '
                      'mae_pp bias_pp rmse_pp centred_rmse_pp')
    paired = out.sheet('ca_forecast_pairs', 'order group weight origin comparison advantage_pp '
                       'delete_min delete_max')
    for order in ('direct', 'reversed'):
        for t in (2024, 2025):
            for group, sectors in data.groups.items():
                if order == 'reversed' and group in ('frame', 'size'):
                    continue
                errors = {}
                for s in sectors:
                    actual = data.actual(s, t+1, order)
                    pred = data.predicted(s, t, order)
                    for name, val in pred.items():
                        delta = round(actual-val, 9)
                        errors.setdefault(name, []).append(delta)
                        if group in ('frame', 'sector', 'size'):
                            detail(order, group, s, t, pred['flat'], pred['plan'], actual,
                                   data.grades[s, t+1], name, val, delta)
                for weight in (('equal', 'payroll') if group in ('strict', 'broad') else ('equal',)):
                    w = data.weight(sectors, weight)
                    for name, e in errors.items():
                        score(order, group, weight, t, name, len(e), sum(x > 0 for x in e),
                              e.count(0), sum(x < 0 for x in e), *metrics(e, w))
                        if name == 'plan' or len(w) == 1:
                            continue
                        gain = [abs(x)-abs(y) for x, y in zip(e, errors['plan'])]
                        remove = [weighted(gain[:i]+gain[i+1:], w[:i]+w[i+1:])
                                  for i in range(len(w))]
                        paired(order, group, weight, t, name, weighted(gain, w), min(remove), max(remove))


def slope(x, y, w):
    """Slope per ten points of x, with intercept."""
    mean_x, mean_y = weighted(x, w), weighted(y, w)
    numerator = fsum(c*(a-mean_x)*(b-mean_y) for a, b, c in zip(x, y, w))
    denominator = fsum(c*(a-mean_x)**2 for a, c in zip(x, w))
    return 10*numerator/denominator


def break_radius(x, y, w):
    """Minimax predictor perturbation to a zero weighted covariance.

    For a fixed radius, minimize the signed covariance by moving each x
    towards its own adverse endpoint. This is exact because the outcome
    residuals sum to zero. Find the first root on the resulting piecewise
    linear curve, clipping each perturbed business percentage to [0,100].
    """
    assert all(0 <= a <= 100 for a in x)
    residuals = [(b-weighted(y, w))*c for b, c in zip(y, w)]
    initial = fsum(a*d for a, d in zip(x, residuals))
    if abs(initial) < 1e-10:
        return 0.0, 0
    sign = 1 if initial > 0 else -1
    caps = [a if d*sign > 0 else 100-a for d, a in zip(residuals, x)]
    remaining, left = abs(initial), 0
    for right in sorted(set(caps)):
        rate = fsum(abs(d) for d, cap in zip(residuals, caps) if cap >= right)
        if rate and remaining <= (right-left)*rate + 1e-9:
            radius = left + remaining/rate
            adjusted = [a-min(radius, cap)*(1 if d*sign > 0 else -1)
                        for d, cap, a in zip(residuals, caps, x)]
            assert min(adjusted) >= -1e-8 and max(adjusted) <= 100+1e-8
            close(fsum(a*d for a, d in zip(adjusted, residuals)), 0, 1e-6)
            return radius, sum(cap < radius-1e-10 for cap in caps)
        remaining -= (right-left)*rate
        left = right
    raise ArithmeticError('No zero covariance point despite a feasible constant exposure')


def labour(data, out):
    growth = out.sheet('ca_growth', 'naics origin weight_k prior_revision_k arithmetic_pct '
                       'printed_pct payroll_log_initial payroll_log_revised vacancy_pp')
    model = out.sheet('ca_slopes', 'order group weight series origin predictor window n slope '
                      'delete_min delete_max min_drop max_drop root_pp clipped')
    for k in data.groups['broad']:
        for t in (2023, 2024, 2025):
            a, b = data.labour[k, t], data.labour[k, t+1]
            arithmetic = 100*(b['seph_k']/b['prior_seph_k']-1)
            low = 100*((b['seph_k']-0.05)/(b['prior_seph_k']+0.05)-1)
            high = 100*((b['seph_k']+0.05)/(b['prior_seph_k']-0.05)-1)
            assert low <= b['seph_yoy_pct']+0.05 and high >= b['seph_yoy_pct']-0.05
            growth(k, t, data.baseline[k], b['prior_seph_k']-a['seph_k'], arithmetic,
                   b['seph_yoy_pct'], *(data.growth(k, t, j) for j in ('initial', 'payroll', 'vacancy')))
    for group in ('strict', 'broad'):
        sectors = data.groups[group]
        for weight in ('equal', 'payroll'):
            w = data.weight(sectors, weight)
            for series in ('payroll', 'initial', 'vacancy'):
                g = {t: [data.growth(k, t, series) for k in sectors] for t in range(2023, 2026)}
                for pred in ('plan', 'use', 'later_use'):
                    for order in (('direct',) if pred == 'plan' else ('direct', 'reversed')):
                        by_year = {t: [data.exposure(k, t, pred, order) for k in sectors]
                                   for t in (2024, 2025)}
                        def fit(origin, window, x, y, is_difference=False):
                            deletion = [(slope(x[:i]+x[i+1:], y[:i]+y[i+1:], w[:i]+w[i+1:]), s)
                                        for i, s in enumerate(sectors)]
                            low, high = min(deletion), max(deletion)
                            root = (None, None) if is_difference else break_radius(x, y, w)
                            model(order, group, weight, series, origin, pred, window, len(sectors),
                                  slope(x, y, w), low[0], high[0], low[1], high[1], *root)
                        for t, predictor in by_year.items():
                            fit(t, 'forward', predictor, g[t])
                            fit(t, 'previous', predictor, g[t-1])
                            fit(t, 'acceleration', predictor, [a-b for a, b in zip(g[t], g[t-1])])
                        fit('difference', 'between', [a-b for a, b in zip(by_year[2025], by_year[2024])],
                            [a-b for a, b in zip(g[2025], g[2024])], True)
                        if pred == 'plan':
                            fit(2026, 'previous', [data.plans[k, 2026] for k in sectors], g[2025])


def reconstruct(out):
    data = Data()
    plans(data, out)
    labour(data, out)
