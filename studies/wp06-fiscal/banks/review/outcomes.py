"""Independent US charge-off panel audit. Exact lattice and quarterly calendars."""
from __future__ import annotations
from collections import defaultdict

from tools_us import Q, average, clip, fit, report, scale, write

PRODUCTS = ("res", "card", "other")
RATE = 200  # annualized percentage rate in half-hundredths
OMIT = {1999*4+2, 2008*4}
TRAIN_END = 2020*4
TOL = Q(1,10)


def quarter(s):
    y, q = s.split("Q")
    assert 1 <= int(q) <= 4
    return 4*int(y)+int(q)-1


def label(t):
    return f"{t//4}Q{1+t%4}"


def prep(source, kind):
    table = {}
    for row in source:
        if row["adjustment"] != kind:
            continue
        t = quarter(row["quarter"])
        assert t not in table
        table[t] = {}
        for g in PRODUCTS:
            table[t][g] = tuple(scale(row[g+k], RATE) if row[g+k] else None
                                for k in ("_chg","_del"))
    assert sorted(table) == list(range(quarter("1990Q4"), quarter("2026Q3")+1))
    assert all(tab[-1] is None for tab in table[min(table)].values())
    assert all(a is not None and d > 1 for t in sorted(table)[1:] for a,d in table[t].values())
    return table


def severity(values, w=1):
    """Find exact minimal common annualized absolute discrepancy.

    Lower demands (c-w-e)/(4(d+w)) cannot exceed upper capacities
    (C+w+e)/(4(D-w)). It suffices to enforce every pair and the unit bounds.
    """
    lo = max(Q(c-w,4*(d+w)) for c,d in values)
    hi = min(Q(c+w,4*(d-w)) for c,d in values)
    lower, upper = max(Q(0),lo), min(Q(1),hi)
    n, h = max(0, max(c-w-4*(d+w) for c,d in values),
               max(-c-w for c,_ in values)), 1
    for c, d in values:
        for k, l in values:
            v = (c-w)*(l-w)-(k+w)*(d+w)
            den = d+l
            if v*h > n*den:
                n, h = v, den
    assert (n == 0) == (lower <= upper)
    # An exact certificate using the minimum feasible slope at this radius.
    e = Q(n,h)
    a = max(Q(0), max((c-w-e)/(4*(d+w)) for c,d in values))
    assert a <= 1 and all(a*4*(d-w) <= c+w+e for c,d in values)
    return dict(n=len(values), negative=sum(c<0 for c,_ in values),
                zero=sum(c==0 for c,_ in values),
                incompatible_rows=sum(c+w<0 or c-w>4*(d+w) for c,d in values),
                slope_lower=lower, slope_upper=upper, compatible=int(lower<=upper),
                smallest_error=Q(n,h*RATE), least_feasible_slope=a)


def solve(matrix, rhs):
    """Exact elimination with row swaps, followed by residual verification."""
    n = len(rhs)
    aug = [[Q(z) for z in row]+[Q(v)] for row,v in zip(matrix, rhs, strict=True)]
    for j in range(n):
        row = next((i for i in range(j,n) if aug[i][j]), None)
        if row is None:
            raise ArithmeticError("singular training design")
        aug[j], aug[row] = aug[row], aug[j]
        scale0 = aug[j][j]
        aug[j] = [x/scale0 for x in aug[j]]
        for k in range(n):
            if k != j:
                f = aug[k][j]
                aug[k] = [a-f*b for a,b in zip(aug[k],aug[j],strict=True)]
    coef = [z[-1] for z in aug]
    assert all(sum(a*b for a,b in zip(x,coef,strict=True)) == y
               for x,y in zip(matrix,rhs,strict=True))
    return coef


def dynamic(xy):
    rows = list(zip(*(features for features,_ in xy)))
    obs = [y for _,y in xy]
    dot = lambda a,b: sum(v*w for v,w in zip(a,b,strict=True))
    return solve([[dot(x,u) for u in rows] for x in rows], [dot(x,obs) for x in rows])


def support(table, omit, lag):
    keys = set(table)
    for t in sorted(table):
        if t < quarter("1991Q1")+lag:
            continue
        dates = set(range(t-lag,t+1))
        if not dates <= keys or (omit and OMIT & dates):
            continue
        yield t


def features(table,t,g):
    c,d = table[t-1][g]
    return (RATE,c,d,int(t%4 == 1)*RATE,int(t%4 == 2)*RATE,int(t%4 == 3)*RATE)


def predict(table, train, test):
    coeff = {}
    dyn = {}
    for g in (*PRODUCTS,"all"):
        classes = PRODUCTS if g == "all" else (g,)
        x = [4*table[t-1][k][1] for k in classes for t in train]
        y = [table[t][k][0] for k in classes for t in train]
        coeff[g] = fit(x,y)
        if g != "all":
            dyn[g] = dynamic([(features(table,t,g),table[t][g][0]) for t in train])
    errors = defaultdict(list)
    for t in test:
        subperiod = "2020_21" if t < 2022*4 else "2022_on"
        for g in PRODUCTS:
            c = table[t][g][0]
            lag = [table[t-j][g][0] for j in range(1,5)]
            x = 4*table[t-1][g][1]
            fx = features(table,t,g)
            preds = dict(previous=lag[0],year_ago=lag[-1],mean_four=average(lag),
                         pooled=coeff["all"]*x,separate=coeff[g]*x,
                         dynamic=sum(a*b for a,b in zip(dyn[g], fx, strict=True)))
            for model, pred in preds.items():
                for period in ("holdout",subperiod):
                    for group in ("all",g):
                        errors[period,group,model].append(Q(pred-c,RATE))
    return coeff,dyn,errors


def run(path,src):
    tests, quarters, signs, train_outputs, scores, windows = [], [], [], [], [], []
    for adj in ("NSA","SA"):
        table = prep(src["ffiec"], adj)
        for start in ("2007Q4","2019Q4"):
            dates = list(range(quarter(start),quarter(start)+9))
            for g in PRODUCTS:
                values = [table[t][g][0] for t in dates]
                windows.append(dict(adjustment=adj,start=start,end=label(dates[-1]),product=g,
                                    n=len(values),quarter_equivalent_pct=Q(sum(values),4*RATE),
                                    flagged_dates=len(OMIT&set(dates))))
        for omit in (False, True):
            paired = list(support(table, omit, 1))
            points = {(t,g):(table[t][g][0],table[t-1][g][1]) for t in paired for g in PRODUCTS}
            base = dict(adjustment=adj,omit=int(omit))
            for width in (0,1):
                for group in ("all",*PRODUCTS):
                    v = [x for (t,g),x in points.items() if g == group or group == "all"]
                    tests.append(dict(**base,tick=width,product=group,**severity(v,width)))
            for t in paired:
                v = [points[t,g] for g in PRODUCTS]
                quarters.append(dict(**base,quarter=label(t),**severity(v)))
            if not omit:
                for (t,g),(c,d) in points.items():
                    if c <= 0:
                        signs.append(dict(adjustment=adj,quarter=label(t),product=g,
                                          sign="negative" if c<0 else "zero",
                                          convert=Q(c,4*d),
                                          compatible=int(c+1 >= 0)))
            test = [t for t in support(table, omit, 4) if t >= TRAIN_END]
            for lag in (1,4):
                train = [t for t in support(table, omit, lag) if t < TRAIN_END]
                seq = dict(**base,lag_support=lag)
                coef,dyn,errors = predict(table,train,test)
                for g in (*PRODUCTS,"all"):
                    weights = dyn[g] if g in dyn else ("",)*6
                    train_outputs.append(dict(**seq,product=g,first=label(train[0]),
                        last=label(train[-1]),quarters=len(train),slope=coef[g],intercept=weights[0],
                        prior_c=weights[1],prior_d=weights[2],q2=weights[3],q3=weights[4],q4=weights[5]))
                for (period,g,method),err in sorted(errors.items()):
                    scores.append(dict(**seq,product=g,period=period,model=method,
                                       **report(err,[1]*len(err),TOL)))
    write(path,"rate_limits",tests)
    write(path,"rate_quarters",quarters)
    write(path,"rate_signs",signs)
    write(path,"rate_fit",train_outputs)
    write(path,"rate_scores",scores)
    write(path,"rate_windows",windows)
