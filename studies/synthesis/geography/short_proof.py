"""Two signed sums prove the core reversal, independently of the LP implementation."""
from fractions import Fraction as Q

from common import make, require, dec
from cohorts import Frame
from overlap import base


def proofs(c):
    m = c.model
    sets = base(c, 'qualified')
    s, t = c.main, c.alternatives['strict']
    # The first two terms isolate India under the published income exclusions.
    plus = ['X03','X32','X33','X34','X54','X67','X68','X69','X70','X79','X44']
    minus = ['X99','X28']
    residual = {'EGY','TUN','PAK','HTI'}
    for k in c.detail:
        a = sum(k in sets[d] for d in plus)-sum(k in sets[d] for d in minus)
        require(a+int(k in residual) >= int(k in s), 'upper bound incidence '+k)
    n = lambda k,v: int(m[k][v])
    E = lambda group: sum(n(k,'E') for k in group)
    upper_I = sum(n(q,'I') for q in plus)-sum(n(q,'I') for q in minus)+E(residual)
    tol_I = Q(len(plus)+len(minus)+len(residual),2)
    lo = 1-(upper_I+tol_I)/(E(s)-Q(len(s),2))
    details = []
    for sign, labels in [(1, plus), (-1, minus)]:
        for k in labels:
            details.append(dict(mask='AXTU', label=k, coefficient=sign, term='I',
                                value=n(k,'I'), radius='0.5', selected=''))
    for k in sorted(residual):
        details.append(dict(mask='AXTU', label=k, coefficient=1, term='E',
                            value=n(k,'E'), radius='0.5', selected=''))
    lower_I, radius = 0, Q()
    disjoint = set()
    for d in ('X10','X32','X52','X56','X79'):
        r = sets[d]
        keep = r & t
        require(not disjoint & r, 'overlapping lower bound')
        disjoint |= r
        x = n(d,'I') - n(d,'E') + E(keep)
        rad = Q(2+len(keep),2)
        require(x>rad, 'vacuous positive part')
        details.append(dict(mask='strict', label=d, coefficient=1, term='I-E+E_selected',
                            value=x, radius=dec(rad,1), selected=' '.join(sorted(keep))))
        lower_I += x
        radius += rad
    hi = 1-(lower_I-radius)/(E(t)+Q(len(t),2))
    require(hi < Q(5,12) < lo, 'short sign proof')
    summary = []
    for name,level,tol,group,x in [('AXTU',upper_I,tol_I,s,lo),('strict',lower_I,radius,t,hi)]:
        summary.append(dict(sample=name, workers=E(group), radius_E=dec(Q(len(group),2),1),
                            informal_bound=level, radius_I=dec(tol,1),
                            formal_side='lower' if name=='AXTU' else 'upper',
                            formal_pct=dec(100*x), relief_pp=dec(100*(Q(4,5)*x-Q(1,3)))))
    return dict(signed_terms=make(details), signed=make(summary))


if __name__ == '__main__':
    for arr in proofs(Frame()).values():
        print(arr.decode(),end='')
