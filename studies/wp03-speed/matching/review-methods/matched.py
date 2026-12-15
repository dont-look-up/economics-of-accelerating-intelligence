"""Matched spare flow. Exact interval tests and independent positive-reserve replay."""
from fractions import Fraction as Q
from decimal import Decimal, localcontext
from bounds import B,D,H,TF,TS,interval,flow,integral,log2


def uniform():
    # Simultaneous over real q>=32 at the two design durations.
    cutoff = 32
    a,b = log2()
    il,iu = integral()
    c = flow(cutoff)[1]
    minimum = D-c*TS
    assert minimum > B and cutoff*a>1
    z = Q(1,2**cutoff)  # q z(q) <= cutoff*z
    slow = minimum*B*(il-z)/((D/TS)*b) - D*TS*2*cutoff*z/(1-2*z)
    fast = D*B*(iu+Q(1,cutoff-1))/((D/TF-c)*a*(1-b/(2*cutoff)))
    hard = D*cutoff*c/(2*H*(D/TS-c))
    assert slow-fast>hard>0
    ls = B*(TS-TF)
    return [('quantity','lo','hi'),
            ('smooth_q_shortfall_lower',*interval(slow-fast,slow-fast)),
            ('hard_q_shortfall_upper',*interval(hard,hard)),
            ('hard_minus_smooth_gap_times_q_lower',*interval(slow-fast-hard,slow-fast-hard)),
            ('hard_q_shortfall_limit',*interval(ls*a/2,ls*b/2)),
            ('ratio_of_shortfall_limits',*interval(2*il/b**2,2*iu/a**2))]


def reserve(radius,T):
    """Areas under exponential rise, linear overload and drain, then exponential tail."""
    D = Decimal('.1')
    h = Decimal('.25')
    speed = D/T
    K = radius
    free = speed*(1-(-h*T).exp())/h
    if free <= K:
        return None,free,(D-free)/h+free/h
    margin = h*K
    hit = -(1-margin/speed).ln()/h
    peak = K + (speed-margin)*(T-hit)
    drain = (peak-K)/margin
    first = (speed*hit-K)/h
    overload = (peak+K)*(T-hit+drain)/2
    return hit,peak,first+overload+K/h


def paired():
    # Illustrative values. Decimal arithmetic is distinct from the exact uniform proof.
    with localcontext() as ctx:
        ctx.prec = 55
        rows = [('q','K','W_fast_hard','W_slow_hard','hard_gap','q_limit_minus_hard_gap')]
        for q in (1<<i for i in range(13)):
            K = Decimal('.06')*((Decimal(2).ln()/q).exp()-1)
            fast,slow = reserve(K,TF)[2],reserve(K,TS)[2]
            gap = fast-slow
            r = (K,fast,slow,gap,q*(Decimal('2.4')-gap))
            rows.append((q,*(format(x,'.18f') for x in r)))
        return rows


def run():
    return {'uniform':uniform(),'matched':paired()}


if __name__ == '__main__':
    for k,v in run().items():
        print(k)
        print(*v,sep='\n')
