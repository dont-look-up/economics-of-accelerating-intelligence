"""F2-P. Exact onset assignment certificates and independent quarterly cash flows."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import csv
import math

ROOT = Path(__file__).resolve().parent
RHO = Q(17, 20)
Y, H, K, I = Q(45, 100), Q(4, 5), Q(4, 100), Q(5, 1000)
N, GROUP, HORIZON = 20, 5, 4000
SCALE = 20**(N-1)


def require(condition, problem):
    if not condition:
        raise ArithmeticError(problem)


def assignment(value):
    """Maximum weight permutation. Return row/column upper potentials as integers.

    Solve for negative costs by successive shortest augmenting paths. Index 0
    is a sentinel in the one-indexed primal/dual arrays.
    """
    n = len(value)
    if not n or any(len(row) != n for row in value):
        raise ValueError("nonempty square matrix required")
    if not all(isinstance(x, int) for row in value for x in row):
        raise ValueError("integer matrix required")
    u, v, match, parent = ([0] * (n+1) for _ in range(4))
    for row in range(1, n+1):
        match[0] = row
        used = [False] * (n+1)
        dist = [math.inf] * (n+1)
        current = 0
        while match[current]:
            used[current] = True
            i = match[current]
            shift = math.inf
            for j in range(1, n+1):
                if used[j]:
                    continue
                reduced = -value[i-1][j-1] - u[i] - v[j]
                if reduced < dist[j]:
                    dist[j], parent[j] = reduced, current
                if dist[j] < shift:
                    shift, choice = dist[j], j
            for j in range(n+1):
                if used[j]:
                    u[match[j]] += shift
                    v[j] -= shift
                else:
                    dist[j] -= shift
            current = choice
        while current:
            previous = parent[current]
            match[current] = match[previous]
            current = previous
    perm = [0]*n
    for j in range(1, n+1):
        perm[match[j]-1] = j-1
    result = (perm, [-z for z in u[1:]], [-z for z in v[1:]])
    verify_assignment(value, *result)
    return result


def verify_assignment(cost, perm, a, b):
    r = range(len(cost))
    require(sorted(perm) == list(r), "not a permutation")
    require(all(a[i]+b[j] >= cost[i][j] for i in r for j in r), "dual infeasible")
    require(sum(a)+sum(b) == sum(cost[i][perm[i]] for i in r), "duality gap")


def rank_cost():
    def kernel(i, j):
        return RHO**abs(i//GROUP-j//GROUP) - RHO**abs(i-j)
    scaled = [[SCALE*kernel(i, j) for j in range(N)] for i in range(N)]
    require(all(x >= 0 and x.denominator == 1 for row in scaled for x in row), "rank cost")
    return [[int(x) for x in row] for row in scaled]


def certificate():
    cost = rank_cost()
    perm, a, b = assignment(cost)
    return [dict(i=i, paired_j=perm[i], selected=cost[i][perm[i]],
                 row_dual=a[i], col_dual=b[i], scale=SCALE) for i in range(N)]


def laws():
    """Each entry carries equal probability. Quotient coarsening may repeat entries."""
    same = [(i, i) for i in range(N)]
    turn = [(i, (i+N//2) % N) for i in range(N)]
    independent = list(product(range(N), repeat=2))
    optimum = [(r['i'], r['paired_j']) for r in certificate()]

    def fast(pairs):
        return [(i//GROUP, j//GROUP) for i, j in pairs]

    yield 'free_low', fast(same), turn
    yield 'free_high', fast(turn), same
    yield 'rank_low', fast(optimum), optimum
    yield 'rank_high_sync', fast(same), same
    yield 'rank_independent', fast(independent), independent
    yield 'rank_halfturn', fast(turn), turn


def mean_kernel(pairs):
    return sum(RHO**abs(i-j) for i, j in pairs)/len(pairs)


def calendar(n, mass, p, ratio, pairs, individual=False):
    """Direct state probabilities and gross budgets. No sum-of-overlap formula."""
    if not 0 <= mass <= .30 or not max(0, 2*mass-1) <= p <= mass:
        raise ValueError("unsupported incidence")
    if n not in (4, 20) or ratio not in (.054, .157) or not pairs:
        raise ValueError("outside design")
    for column in zip(*pairs):
        if any(column.count(i)*n != len(column) for i in range(n)):
            raise ValueError("marginals must be uniform")
    claim = .45*ratio
    exempt = .45-claim-.015*.45
    x = u = overlap = 0.
    area, calls, joint, worker = [], [], [], []
    error = 0.
    for t in range(HORIZON):
        u = .85*u + (mass/n if t < n else 0.)
        if t < n:
            alive = [.85**(t-i) if i <= t else 0. for i in range(n)]
            overlap = p*math.fsum(alive[i]*alive[j] for i, j in pairs)/len(pairs)
        else:
            overlap *= .85**2
        prob = (1-2*u+overlap, 2*(u-overlap), overlap)
        require(min(prob) >= -1e-14, "negative household probability")
        # Household states have zero, one or two absent earners.
        wages = .6*(1-u)
        if individual:
            paid = claim*(1-u)
        else:
            paid = math.fsum(m*min(claim, max(0., .45*(1-k/2)-exempt))
                             for k, m in enumerate(prob))
        missed = claim*u if individual else claim*(2*u-overlap)
        payment = .8*missed
        private_loss = .2*missed
        levy = .04*x
        receipts = .25*wages + .15*(1-wages) + levy
        service = .005*(2+x)
        gross_issue = .20 + payment + service - receipts
        # A deviation calculation avoids accumulated gross cancellation at rest.
        issue = .005*x + .06*u + payment - levy
        cw = .75*wages-paid
        co = .85*(1-wages)-levy+paid+payment+service-issue
        error = max(error, abs(cw+co+.20-1), abs(issue-gross_issue),
                    abs(claim-paid-payment-private_loss), abs(sum(prob)-1))
        require(min(cw, co, x, paid) >= -1e-14 and error < 1e-12, "infeasible budget")
        area.append(x)
        joint.append(overlap)
        calls.append(payment)
        worker.append(cw)
        x += issue
    tail = (x+(.06+1.6*claim)*u*.85/.15)/.035
    require(tail < 1e-10, "truncation")
    return dict(area=math.fsum(area), calls=math.fsum(calls), overlap=math.fsum(joint),
                worker_min=min(worker), budget_error=error, tail=tail)


def records():
    scenarios = list(laws())
    for mass, ratio in product(map(Q, ('.03', '.10', '.30')), map(Q, ('.054', '.157'))):
        for sorting, p in [('disjoint', Q(0)), ('independent', mass**2), ('matched', mass)]:
            scale = H*ratio*Y*p/((K-I)*(1-RHO**2))
            for name, f, s in scenarios:
                kf, ks = mean_kernel(f), mean_kernel(s)
                exact = -scale*(kf-ks)
                direct = []
                for n, law, kernel in [(4, f, kf), (20, s, ks)]:
                    r = calendar(n, float(mass), float(p), float(ratio), law)
                    ov = p*kernel/(1-RHO**2)
                    call = H*ratio*Y*(2*mass/(1-RHO)-ov)
                    require(abs(float(call)-r['calls']) < 1e-12, "guarantee mismatch")
                    require(abs(float(ov)-r['overlap']) < 1e-12, "overlap mismatch")
                    direct.append(r)
                a, b = direct
                gap = a['area']-b['area']
                require(abs(gap-float(exact)) < 1e-10, "stock-time mismatch")
                yield dict(D=float(mass), claim_ratio=float(ratio), sorting=sorting,
                           p=float(p), timing=name, fast_kernel=float(kf), slow_kernel=float(ks),
                           fast_overlap=a['overlap'], slow_overlap=b['overlap'],
                           fast_calls=a['calls'], slow_calls=b['calls'],
                           fast_area=a['area'], slow_area=b['area'], gap=float(exact),
                           check_error=abs(gap-float(exact)),
                           budget_error=max(a['budget_error'], b['budget_error']),
                           tail_bound=max(a['tail'], b['tail']))


def save(name, rows):
    with (ROOT/name).open('w', newline='', encoding='utf-8') as fp:
        writer = csv.DictWriter(fp, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    rows = list(records())
    save("pair_bounds.csv", rows)
    save("pair_certificate.csv", certificate())
    print(len(rows), "two-earner comparisons verified")
