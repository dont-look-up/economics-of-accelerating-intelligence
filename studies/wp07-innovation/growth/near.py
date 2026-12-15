"""WP07-D. Local identification examples. Decimal arithmetic, no model imports."""
from decimal import Decimal, localcontext

D = Decimal
K = D('0.4')
ONE = D('1')
KINDS = ('capacity', 'contact', 'proposal')


def s(z):
    """Filtered unit ramp after z years, with replacement rate one."""
    return z - ONE + (-z).exp()


def integral(z):
    return z*z/2 - z + ONE - (-z).exp()


def terms(kind):
    if kind == 'capacity':
        h = D('.2')
    elif kind == 'proposal':
        h = D('2')
    elif kind == 'contact':
        h = K * (1 + K)**2 / (1 + K * (-ONE).exp())
    else:
        raise ValueError('case')
    return h, min(h, K)


def exact(kind, gap, quadrature=False, precision=68):
    """T=3, L=tau=2, p=2, q=1, mu=1. Positive deficit below H.
    Return terminal differences (uncapped minus capped), leading terms and timing.
    All roots use bisection in the physical interval. No floating-point inputs.
    """
    with localcontext() as ctx:
        ctx.prec = precision
        delta = D(gap)
        h, v = terms(kind)
        if delta <= 0 or delta > v:
            raise ValueError('ceiling deficit out of range')
        u0 = 1 - delta / v
        expected_k = delta**2 / (2*v)
        dk = v * s(1 - u0)
        a = 2*K*K*(1+K) - h*v*(1-(-ONE).exp())

        def delta_flow(u):
            proposal = K*(1+v*u)**2
            cap = h*(1+v*s(u))
            new = cap - h*v*s(max(D(0),u-u0))
            return min(cap,proposal)-min(new,proposal)

        if kind == 'capacity':
            ustar = u0
            dx = h*v*integral(1-u0)
            expected_x = h*delta**3/(6*v*v)
        elif kind == 'contact':
            if a <= 0:
                raise ArithmeticError('not a transverse contact')
            lo, hi = u0, ONE
            for _ in range(140):
                u = (lo+hi)/2
                if K*(1+v*u)**2 > h*(1+v*(s(u)-s(u-u0))):
                    hi = u
                else:
                    lo = u
            ustar = (lo+hi)/2

            def primitive(u):
                return ((1+v*u)**3 / 3
                        - h*(u+v*integral(u)-v*integral(u-u0)))

            dx = primitive(ONE)-primitive(ustar)
            expected_x = (h/(2*v))**2 * delta**4 / (2*a)
        else:
            ustar = ONE
            dx = expected_x = D(0)
        if quadrature:
            # Independent evaluations of min at grid nodes on both smooth pieces.
            # Include the inactive segment to detect a spurious loss there.
            def area(left,right):
                step = (right-left)/64
                return step * sum((1 if j in (0,64) else 2+2*(j%2)) *
                                  delta_flow(left+j*step) for j in range(65))/3
            other = area(u0,ustar)+area(ustar,ONE)
            relative = abs(other-dx)/max(dx,D('1e-30'))
            if relative >= D('1e-8'):
                raise ArithmeticError(('quadrature differs',kind,gap,other,dx,relative))
        if not (0 <= u0 <= ustar <= ONE and dk > 0 and dx >= 0):
            raise ArithmeticError('invalid crossing or loss')
        return {'h':h,'threshold':1+v,'deficit':delta,
                'window_K':1-u0,'window_x':1-ustar,
                'loss_K':dk,'loss_x':dx,'leading_K':expected_k,
                'leading_x':expected_x}


def examples():
    with localcontext() as ctx:
        ctx.prec = 68
        for kind in KINDS:
            previous = None
            for j in range(13):
                row = exact(kind,D('0.1')/2**j,quadrature=True)
                for var in ('K','x'):
                    loss = row['loss_'+var]
                    lead = row['leading_'+var]
                    row['ratio_'+var] = loss/lead if lead else None
                    row['order_'+var] = ((previous['loss_'+var]/loss).ln()/D(2).ln()
                                         if previous and loss else None)
                yield dict(case=kind, j=j, **row)
                previous=row


def detection():
    """Exploratory same-observation design at illustrative measurement tolerances."""
    with localcontext() as ctx:
        ctx.prec = 68
        for kind in KINDS:
            _, v = terms(kind)
            for var in ('K','x'):
                for error in ('0.001','0.00001','0.0000001'):
                    e = D(error)
                    def discrepancy(d):
                        return exact(kind,d)['loss_'+var]
                    if discrepancy(v) <= 2*e:
                        needed = None
                    else:
                        lo,hi = D(0),v
                        for j in range(74):
                            midpoint=(lo+hi)/2
                            if discrepancy(midpoint) > 2*e:
                                hi = midpoint
                            else:
                                lo = midpoint
                        needed = (lo+hi)/2
                    yield dict(case=kind,measurement=var,bound=e,
                               deficit_at_overlap=needed,
                               feasible_max_deficit=v,
                               can_distinguish_some=int(needed is not None))
