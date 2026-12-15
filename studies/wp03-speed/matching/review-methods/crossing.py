"""Rigorous finite-q matched-reserve contrasts, no ODE solver or tail quadrature.

Time step is 1/N, state mesh 1/S. Every integer floor or ceiling is directed.
The smooth laws and literal reserves share their asymptotic spare flow.
"""
from fractions import Fraction as Q
from math import isqrt
from bounds import interval

N = 64
S = 1<<112


def root(q,num,den):
    """Floor of S times the q-th root of num/den, verified by powering."""
    target = num*S**q
    n = target//den
    assert q >= 1 and q & (q-1) == 0
    for _ in range(q.bit_length()-1):
        n = isqrt(n)
    assert n**q*den <= target < (n+1)**q*den
    return n


def scalar(q,hard,T):
    """Bounds for W from direct Riemann sums in arrival time."""
    spare = 3*(root(q,2,1)-S)
    base = (3*S)**q
    def absorb(u):
        # Return integer bounds for 200*S*g(u/S).
        if u == 0:
            return 0,0
        if hard:
            return min(50*u,spare),min(50*u,spare+3)
        a = (3*S+50*u)**q
        r = 3*(root(q,2*a,a+base)-S)
        assert r > 0
        return r,r+3
    left = right = lo = hi = 0
    rlo = rhi = 0
    for _ in range(T*N):
        # For the lower endpoint we use g's upper bound, and vice versa.
        # Terms scaled by S inside the sums, including F'(0).
        lo += (200*left*S)//rhi if left else S*(4 if hard else 8)
        left += ((20*S-T*rhi)*(8*N-1))//(200*T*N*8*N)
        right += -((-(20*S-T*rlo))//(200*T*N))
        assert 0 < left <= right
        rlo = absorb(right)[0]
        rhi = absorb(left)[1]
        hi += -((-200*right*S)//rlo)
    den = 10*T*N*S
    assert lo <= hi
    return Q(lo,den), Q(hi,den)


def run():
    rows = [('q','law','subdivisions','W12_lo','W12_hi','W60_lo','W60_hi','gap_lo','gap_hi')]
    for q in (1,2,4,8,16):
        pairs = []
        for hard in (False,True):
            a,b = scalar(q,hard,12)
            c,d = scalar(q,hard,60)
            rows.append((q,'hard' if hard else 'smooth',N,*interval(a,b),*interval(c,d),*interval(a-d,b-c)))
            pairs.append((a,b,c,d,a-d,b-c))
        smooth,hard = pairs
        assert smooth[0] > hard[1] and smooth[2] > hard[3],(q,'levels')
        assert smooth[4] > hard[5] if q<=2 else smooth[5] < hard[4], (q,'gaps')
    return {'crossing':rows}


if __name__ == '__main__':
    print(*run()['crossing'],sep='\n')
