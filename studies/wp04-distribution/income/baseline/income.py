"""WP04 F2. Standard library only. Source and model calculations do not share parameters."""
import csv
from itertools import product, permutations
from statistics import median
from pathlib import Path
import math

BASE = Path(__file__).resolve().parent
LAB = (.08,.13,.19,.25,.35)
DIRECT = (0,0,.03,.07,.90)
PENSION = (0,.05,.15,.30,.50)
ALL = list(permutations(range(5)))
RES = .8
SETTINGS = list(product((1.25,1.50),(1,1.5,2),(0,.4,1),(.05,.15,.35)))


def market(setting, after=True):
    markup, epsilon, lam, budget = setting
    if not (0 <= lam <= 1 and 0 <= budget <= 1 and epsilon>0 and markup>=1):
        raise ValueError(setting)
    hours, imported, m = (.42,.13,markup) if after else (.8,0,1.25)
    p = m*(hours+imported)
    q = p**(-epsilon)
    wages = hours*q
    rent = (p-hours-imported)*q
    gdp = (p-imported)*q
    real = (1-imported)*q
    gni = wages+RES*rent
    cash = wages + .5*(1+lam)*RES*rent
    saving = .5*(1-lam)*RES*rent
    exports = p*q-budget*cash
    imports = imported*q + (1-budget)*cash
    foreign = (1-RES)*rent
    index = p**budget
    if min(exports,cash,imports,rent)<-1e-12:
        raise ArithmeticError("infeasible")
    for residual in (gni-cash-saving, gdp-foreign-gni, exports-imports-foreign-saving):
        if abs(residual)>1e-12:
            raise ArithmeticError(residual)
    return dict(p=p,q=q,wages=wages,rent=rent,gdp=gdp,real=real,gni=gni,cash=cash,
                saving=saving,exports=exports,imports=imports,foreign=foreign,index=index)


def claims(lam, equal=False):
    if equal:
        return [RES*(1+lam)/10]*5
    return [.5*RES*(a+lam*b) for a,b in zip(DIRECT,PENSION)]


def household(market, order, weights):
    v=[(l*market['wages'] + weights[j]*market['rent'])/market['index']
       for l,j in zip(LAB,order)]
    if not math.isclose(sum(v),market['cash']/market['index']):
        raise ArithmeticError("cash incidence")
    return v


def change(a,b):
    return 100*(b/a-1)


def outcome(x,y):
    low = x.index(min(x))
    return dict(median=change(median(x),median(y)), bottom=change(min(x),min(y)),
                initial_low=change(x[low],y[low]), losses=sum(b<a-1e-12 for a,b in zip(x,y)))


def evaluate(s):
    pre, post = market(s,False), market(s)
    w=claims(s[2])
    stats=[outcome(household(pre,o,w),household(post,o,w)) for o in ALL]
    equal=claims(s[2],True)
    eq=outcome(household(pre,ALL[0],equal),household(post,ALL[0],equal))
    row=dict(zip(['markup','elasticity','payout','budget'],s))
    row.update(real_gdp_pct=change(pre['real'],post['real']),
               nominal_gni_pct=change(pre['gni'],post['gni']),
               real_cash_pct=change(pre['cash'],post['cash']/post['index']),
               wage_real_pct=change(pre['wages'],post['wages']/post['index']))
    for k in stats[0]:
        vals=[r[k] for r in stats]
        row.update({k+'_min':min(vals), k+'_max':max(vals),
                    k+'_sorted':vals[0], k+'_reverse':vals[-1], k+'_equal':eq[k]})
        if k=='median':
            for key,fn in [('low',min),('high',max)]:
                row['witness_'+key]=''.join(str(1+j) for j in ALL[vals.index(fn(vals))])
    return row


def reach(exposed,holding):
    if not (0 <= exposed <= 1 and 0 <= holding <= 1):
        raise ValueError
    return max(0,exposed-holding),min(exposed,1-holding)


def observed():
    with (BASE/'observed.csv').open() as fp:
        rows=list(csv.DictReader(fp))
    components=[float(r['weight'])*float(r['participation_pct'])/100*
                float(r['conditional_mean_thousand']) for r in rows[:3]]
    aggregate=float(rows[3]['participation_pct'])/100*float(rows[3]['conditional_mean_thousand'])
    return components,aggregate,[(r['source'],r['group'],*reach(.1,float(r['participation_pct'])/100))
                                 for r in rows]


if __name__=='__main__':
    rows=list(map(evaluate,SETTINGS))
    with (BASE/'synthetic_income.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(observed())
