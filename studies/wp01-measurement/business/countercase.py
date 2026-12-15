"""Post-hoc vacancy countercases, conditional on training and fixed forward forecasts."""
from itertools import combinations
from math import fsum, sqrt
from common import mean, weighted, close


def median_loss(v, w):
    acc = 0.0
    for z, weight in sorted(zip(v,w)):
        acc += weight
        if 2*acc >= fsum(w):
            return weighted([abs(t-z) for t in v],w)
    raise ArithmeticError("No median")


def adjusted(e, d, w):
    """Optimal common intercept at every mixture. Absolute loss kinks at residual ties."""
    knots = {0.,1.}
    for i,j in combinations(range(len(e)),2):
        if d[i] != d[j]:
            c = (e[i]-e[j])/(d[i]-d[j])
            if 0<c<1:
                knots.add(c)
    base = median_loss(e,w)
    loss = [(median_loss([v-c*t for v,t in zip(e,d)],w),c) for c in sorted(knots)]
    best = min(loss)[0]
    share = min(c for val,c in loss if val < best+1e-12)
    a,b = weighted(e,w),weighted(d,w)
    cov = weighted([(v-a)*(t-b) for v,t in zip(e,d)],w)
    var = weighted([(t-b)**2 for t in d],w)
    mix = max(0,min(1,cov/var))
    top = weighted([(v-a)**2 for v in e],w)
    gain = sqrt(top)-sqrt(top+mix*mix*var-2*mix*cov)
    return cov,mix,max(gain,0) if gain>1e-10 else 0.,share,base-best if base-best>1e-10 else 0.


def interval(rows, s):
    """Feasible shifts from the printed 2026Q3 mean under joint rounding."""
    extrema = []
    for key in ('2026-07','2026-08','2026-09'):
        r = rows[s,key]
        v,e,y = (float(r[name]) for name in ('vacancies_k','jvws_payroll_k','vacancy_pct'))
        a = max(-0.05,100*(v-0.05)/(v+e)-y)
        b = min(0.05,100*(v+0.05)/(v+e)-y)
        assert a<=b
        extrema.append((a,b))
    return [mean(k) for k in zip(*extrema)]


def worst(e, d, w, bounds):
    def contribution(x,a):
        return -a if x>1e-12 else a if x< -1e-12 else abs(a)
    cov = []
    right = []
    for v,t,(lo,hi) in zip(e,d,bounds):
        cov.append(max((v+lo)*t,(v+hi)*t))
        right.append(min(contribution(v+lo,t),contribution(v+hi,t)))
    return weighted(cov,w), weighted(right,w)


def examine(ids, w, y, fits, final):
    baseline = fits['history'][1]
    d = [a-b for a,b in zip(fits['history_plan'][1],baseline)]
    e = [v-b for v,b in zip(y,baseline)]
    shift = adjusted(e,d,w)
    free = worst(e,d,w,[(-0.05,0.05)]*len(ids))
    joint = worst(e,d,w,[interval(final,s) for s in ids])
    close(free[0],weighted([v*t+0.05*abs(t) for v,t in zip(e,d)],w))
    assert joint[0]<=free[0]+1e-12 and joint[1]>=free[1]-1e-12
    return (*shift,*free,*joint)
