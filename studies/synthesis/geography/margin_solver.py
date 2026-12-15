"""Exact dual simplex from the unchanged employment and informal-margin basis."""
from simplex import Tableau, div, reduce_row
from common import require
from polytope import verify_linear


def initial(p,rules):
    # Last variable d is inactive at the nominal solution. Use the same slack numbering.
    tab = Tableau(p+1,[({j:v for j,v in a.items() if j!=p},b) for a,b in rules[:-1]])
    require(tab.feasible() is None and p not in tab.rows, 'base feasibility')
    return tab


def minimize(basis,p,rules):
    tab = basis.clone()
    n = tab.n
    column = {n+i:a[p] for i,(a,b) in enumerate(rules[:-1]) if p in a}
    # The column on a nonbasic slack stores the transformed original inequality.
    # A basic slack has a unit column at its own row. Thus this adds B^{-1} A_d.
    for k,(b,row) in tab.rows.items():
        val = column.get(k,0)+sum(v*column[j] for j,v in row.items() if j in column)
        if val:
            row[p] = val
    a, b = rules[-1]
    row = dict(a)
    for j,v in a.items():
        if j in tab.rows:
            row.pop(j)
            q, coef = tab.rows[j]
            b -= v*q
            reduce_row(row,coef,v)
    tab.rows[n+len(rules)-1] = (b,row)
    tab.cost = {p:-1}
    # Start dual feasible with d charged one-for-one. Maintain it throughout.
    while True:
        leave = min(((b,k) for k,(b,row) in tab.rows.items() if b < 0), default=None)
        if leave is None:
            verify_linear(rules,n,tab.primal(),tab.dual(),({p:-1},-tab.value))
            return tab,None
        _,key = leave
        rhs,row = tab.rows[key]
        key2 = min(((div(tab.cost.get(j,0),v),j) for j,v in row.items() if v<0),default=None)
        if key2 is None:
            fail = {k-n:v for k,v in row.items() if k>=n and v}
            if key>=n:
                fail[key-n] = 1
            verify_linear(rules,n,None,fail)
            return tab,fail
        tab.pivot(key,key2[1])
