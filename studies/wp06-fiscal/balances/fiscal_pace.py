"""F2. Synthetic cash-flow experiments. Run from this directory."""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import math
import csv

W, TAU, PI, B, I, K, RHO, Y = .60, .25, .15, 2., .005, .04, .85, .45
G = TAU*W + PI*(1-W) - I*B
F = W*(TAU-PI)
HORIZON = 4000
CAP = 1.6
REGIMES = dict(private=(0,0,0), guarantee=(.8,0,0), insurance=(0,.55,0),
               both=(.8,.55,0), late=(.8,.55,1))
BASE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Case:
    D: float
    claim_ratio: float
    regime: str
    worker_incidence: float
    levy_lag: int
    eta: float


def step(case, state, inflow):
    x, previous, prior_u = state
    h, beta, transfer_lag = REGIMES[case.regime]
    u = RHO*prior_u + inflow
    transfer = beta*Y*(prior_u if transfer_lag else u)
    levy = K*(previous if case.levy_lag else x)
    a = case.worker_incidence
    wage = W*(1-u)
    d = Y*case.claim_ratio
    exempt = Y-d-.015*Y
    # Compute shortfall in deviations to avoid cancellation in the tail.
    short = max(0., Y*u-transfer+a*levy-.015*Y)
    missed = min(d, short)
    paid = d-missed
    payout = h*missed
    loss = missed-payout
    interest = (I+case.eta*x)*(B+x)
    premium = case.eta*x*x
    issue = (I+case.eta*B)*x + premium + F*u + transfer + payout - levy
    nxt = x+issue
    resources = wage*(1-TAU)+transfer-a*levy
    workers = resources-paid
    owners = (1-PI)*(1-wage)-(1-a)*levy+paid+payout+interest-issue
    surplus = TAU*wage+PI*(1-wage)+levy-G-transfer-payout
    errors = (paid-min(d,max(0.,resources-exempt)), workers+owners+G-1,
              interest-surplus-issue, paid+loss+payout-d, (B+x)+issue-(B+nxt))
    if max(map(abs, errors))>1.e-13 or min(paid,loss,payout,workers,owners,nxt)<-1.e-14 or nxt>CAP:
        raise ArithmeticError((case, state, errors, nxt))
    return (nxt,x,u), (x, u, transfer, payout, loss, short, short-missed,
                       premium, workers, owners, max(map(abs, errors)))


def run(case, n):
    state = (0.,0.,0.)
    records = []
    for t in range(HORIZON):
        state, record = step(case,state,case.D/n if t<n else 0.)
        records.append(record)
    x,u,tr,pay,loss,short,clip,quad,cw,co,err = zip(*records)
    end,lag,left = state
    h,beta,delayed = REGIMES[case.regime]
    future = (F+h*Y)*left*RHO/(1-RHO)+beta*Y*left*(1 if delayed else RHO)/(1-RHO)
    margin = K*(1-h*case.worker_incidence)-I-case.eta*(B+CAP)
    if margin <= 0:
        raise ArithmeticError("No tail certificate")
    tail = (end+future)/margin
    sx, su, st, sp, sq = map(math.fsum,(x,u,tr,pay,quad))
    identity = abs((K-I-case.eta*B)*sx-F*su-st-sp-sq)
    if tail > 1e-10 or identity>1e-11 or not math.isclose(su,case.D/(1-RHO)):
        raise ArithmeticError((case,n,tail,identity))
    return dict(area=sx,peak=max(x),area20=math.fsum(x[:20]),nonemployment=su,
                transfer=st,calls=sp,credit_loss=math.fsum(loss),raw=math.fsum(short),
                clipped=math.fsum(clip),convex_cost=sq,worker_floor=min(cw),
                owner_floor=min(co),accounting_error=max(err),tail_bound=tail,
                sum_error=identity)


def cases():
    yield from (Case(*args) for args in product((.03,.10,.30),(.054,.157),
                REGIMES,(0.,.5),(0,1),(0.,.004)))


def records():
    for case in cases():
        for n in (4,20):
            yield {**vars(case),'quarters':n,**run(case,n)}


if __name__ == '__main__':
    rows=list(records())
    with (BASE/'synthetic_pace.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows),'verified paths')
