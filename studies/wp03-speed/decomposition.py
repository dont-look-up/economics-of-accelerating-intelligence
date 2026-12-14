"""Calendar vs curvature in a synthetic experiment. Independent bound check via flow identity."""
from speed import simulate, SCALE, write
from math import fsum


def decompose(b, month, q, d=.1, p=.1):
    def total(n,delay):
        x = simulate(n,d,p,b,delay,(month,q))
        # Special period replaces the entire state-dependent matching probability.
        adjustment = fsum(v*v/(SCALE+v) for t,v in enumerate(x[:-1]) if t+1 != month)
        reconstructed = d/p - b*adjustment + (p-q)/p*x[month-1]
        if abs(fsum(x)-reconstructed) > 2e-11:
            raise ArithmeticError('lifetime identity')
        return fsum(x)
    fast = [total(12,s) for s in range(0,60,12)]
    slow = total(60,0)
    avg = fsum(fast)/5
    return fast[2]-slow, fast[2]-avg, avg-slow


if __name__ == '__main__':
    rows = []
    for b in (-.8,-.4,0,.4,.8):
        for q in (.05,.1,.15):
            for t in range(1,121):
                gap, timing, curvature = decompose(b,t,q)
                if abs(gap-timing-curvature)>1e-10 or curvature*b>1e-10:
                    raise ArithmeticError('decomposition failed')
                rows.append((b,t,q,gap,timing,curvature))
    write('synthetic_decomposition.csv','b month q gap timing curvature',rows)
