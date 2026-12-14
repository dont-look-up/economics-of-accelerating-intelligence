"""Primal certificates for the focal age problem. Standard library, no solver."""
from fractions import Fraction as Q
from functools import lru_cache
from math import prod
from itertools import product
import argparse
from pathlib import Path
import referee as ref

R = ref.R


def simplex(c, inequalities):
    """Maximize c.z subject to Az<=b, z>=0, b>=0. Integer Bareiss pivots, Bland's rule."""
    n,m = len(c),len(inequalities)
    T = []
    for i,(a,b) in enumerate(inequalities):
        assert b >= 0
        T.append(a + [int(i==k) for k in range(m)] + [b])
    T.append([-v for v in c] + [0]*(m+1))
    basis = list(range(n,n+m))
    den = 1
    for _ in range(5000):
        entering = next((j for j,t in enumerate(T[-1][:-1]) if t<0),None)
        if entering is None:
            break
        # Ratio test, tied by basic-variable index.
        leaving = None
        for i in range(m):
            if T[i][entering] <= 0:
                continue
            if leaving is None:
                leaving = i
            else:
                a,b = T[i], T[leaving]
                delta = a[-1]*b[entering] - b[-1]*a[entering]
                if delta < 0 or (not delta and basis[i] < basis[leaving]):
                    leaving = i
        assert leaving is not None
        pivotrow = T[leaving]
        pivot = pivotrow[entering]
        for h,row in enumerate(T):
            if h == leaving:
                continue
            u = row[entering]
            if u:
                T[h] = [(pivot*x-u*y)//den for x,y in zip(row,pivotrow)]
            elif den != pivot:
                T[h] = [pivot*x//den for x in row]
        basis[leaving] = entering
        den = pivot
    else:
        raise AssertionError('pivot limit')
    z = [Q()]*n
    for i,j in enumerate(basis):
        if j<n:
            z[j] = Q(T[i][-1],den)
    assert min(z) >= 0
    assert all(sum(x*y for x,y in zip(a,z) if x) <= b for a,b in inequalities)
    assert sum(i*j for i,j in zip(c,z)) == Q(T[-1][-1],den)
    # The objective-row entries on the initial slack columns are dual multipliers.
    price = T[-1][n:n+m]
    assert min(price)>=0 and sum(p*b for p,(_,b) in zip(price,inequalities)) == T[-1][-1]
    assert all(sum(p*a[j] for p,(a,_) in zip(price,inequalities))>=cost*den
               for j,cost in enumerate(c))
    return z


def cross(q,a,obs,e):
    """Simultaneously choose a first age-conserved and second equal-conserved history."""
    # Signed variables x=x+ - x-.  Query values agree exactly at e=0,
    # allowing the same variable in both histories for that member.
    n = len(q)
    X = list(range(n))
    Y, dim = [], n
    for i in X:
        if i in obs and e==0:
            Y.append(i)
        else:
            Y.append(dim)
            dim += 1

    def row(pairs):
        out = [0]*(2*dim)
        for i,h in pairs:
            out[2*i] += h
            out[2*i+1] -= h
        return out

    constraints = []
    for j in range(dim):
        v = [0]*(2*dim)
        v[2*j] = v[2*j+1] = 1
        constraints.append((v,R))
    for sign in (1,-1):
        constraints.append((row([(i,sign*h) for i,h in zip(X,a)]),0))
        constraints.append((row([(j,sign) for j in Y]),0))
        if e:
            for i in sorted(obs):
                constraints.append((row([(X[i],sign),(Y[i],-sign)]),2*e))
    c = row(list(zip(X,q)) + [(j,-v) for j,v in zip(Y,q)])
    z = simplex(c,constraints)
    value = [z[i]-z[i+1] for i in range(0,len(z),2)]
    return [value[j] for j in X], [value[j] for j in Y]


def same(q,u,obs,e):
    """Fill from -s to +s in descending coefficient/mass order until weighted sum is zero."""
    cap = [e if i in obs else R for i in range(len(q))]
    x = [-Q(k) for k in cap]
    if u is None:
        x = [Q(k) if c else Q() for c,k in zip(q,cap)]
    else:
        remaining = sum(a*k for a,k in zip(u,cap))
        order = sorted(range(len(q)),key=lambda i: Q(q[i],u[i]),reverse=True)
        for i in order:
            move = min(2*u[i]*cap[i],remaining)
            x[i] += Q(move,u[i])
            remaining -= move
        assert not remaining
    return x,[-v for v in x]


@lru_cache(maxsize=None)
def solve(block,selected,e,rule):
    pool,q,age,denom,sign = block
    obs = {i for i,x in enumerate(pool) if x in selected}
    if None in age:
        u = v = None
        x,y = same(q,None,obs,e)
    elif rule == 'ae':
        u,v = age,(1,)*len(q)
        x,y = cross(q,age,obs,e)
    else:
        u = v = age if rule == 'aa' else (1,)*len(q)
        x,y = same(q,u,obs,e)
    for z,weights in [(x,u),(y,v)]:
        assert all(abs(w)<=R for w in z)
        assert weights is None or sum(k*w for k,w in zip(weights,z)) == 0
    assert all(abs(x[i]-y[i])<=2*e for i in obs)
    contrib = sum(c*(s-t) for c,s,t in zip(q,x,y))/denom
    return contrib,tuple(sign*s/ref.STEP for s in x),tuple(sign*t/ref.STEP for t in y)


def benchmark(block, labels, e, case):
    if None in block[2]:
        rules = ['free']
    else:
        rules = {'A':['aa'],'B':['aa','ee'],'C':['aa','ee','ae']}[case]
    return max((solve(block,labels,e,rule),rule) for rule in rules)


def optimum_check(blocks,tables,front):
    """Independent cost-7 proof. Prune a mask only if its exact within-rule
    lower bound already exceeds an attainable incumbent for the same cost."""
    cells = []
    counts = [0,0]
    for group,(names,tab) in zip(blocks,tables):
        local = {rule:{} for rule in ref.RULES}
        for k in range(min(7,len(group[0]))+1):
            fits = []
            for i,S in enumerate(names):
                if len(S)!=k:
                    continue
                counts[0] += 1
                A = benchmark(group,S,0,'A')[0][0]
                B = benchmark(group,S,0,'B')[0][0]
                assert (A,B)==(tab['A',0][i],tab['B',0][i])
                fits.append((B,S,i,A))
            for key,p in [('A',3),('B',0)]:
                best = min(row[p] for row in fits)
                chosen = [row[1] for row in fits if row[p]==best]
                local[key][k] = best,min(chosen),len(chosen)
            candidates = []
            limit = None
            for B,S,i,A in sorted(fits):
                if limit is not None and B>limit:
                    break
                counts[1] += 1
                C = benchmark(group,S,0,'C')[0][0]
                assert C == tab['C',0][i]
                if limit is None or C < limit:
                    limit,candidates = C,[S]
                elif C == limit:
                    candidates.append(S)
            local['C'][k] = limit,min(candidates),len(candidates)
        cells.append(local)

    def compositions(total,available):
        if not available:
            if not total:
                yield ()
            return
        for i in range(min(total,available[0])+1):
            for rest in compositions(total-i,available[1:]):
                yield (i,)+rest
    for key in ref.RULES:
        options = []
        for allocation in compositions(7,[len(b[0]) for b in blocks]):
            rows = [cell[key][k] for cell,k in zip(cells,allocation)]
            options.append((sum(x[0] for x in rows),tuple(sorted(i for row in rows for i in row[1])),
                            prod(x[2] for x in rows)))
        val,selected,_ = min(options)
        count = sum(n for v,_,n in options if v == val)
        assert (val,selected,count) == front[key,0][7]
    print('Primal age b=7:',counts[0],'local masks,',counts[1],'survived pruning,',
          len(options),'cost compositions for each information case.')


def witness(blocks,tables,front):
    rows = []
    old = front['A',0][7][1]
    for e,key,design in product(ref.TOLS,ref.RULES,['best','transfer']):
        labels = old if design=='transfer' else front[key,e][7][1]
        total = Q()
        for j,group in enumerate(blocks,1):
            pool,q,_,denom,sign = group
            S = tuple(k for k in pool if k in labels)
            ((value,x,y),rule) = benchmark(group,S,e,key)
            total += value
            assert value == ref.evaluate([tables[j-1]],key,e,labels)
            for i,k in enumerate(pool):
                answer = (x[i]+y[i])/2 if k in S else ''
                if answer!='':
                    assert max(abs(answer-x[i]),abs(answer-y[i])) <= Q(e,ref.STEP)
                z = sign*q[i]*ref.STEP*(x[i]-y[i])/denom
                rows.append([key,design,str(Q(e,ref.STEP)),f'C{j}',rule,k,int(k in S),
                             str(x[i]),str(y[i]),str(answer),str(z)])
        assert total == ref.evaluate(tables,key,e,labels)
    return rows


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--frame',type=Path)
    p.add_argument('--out',type=Path,default=ref.HERE)
    arg = p.parse_args()
    arg.out.mkdir(exist_ok=True,parents=True)
    blocks,tables,front,_ = ref.calculate('age',ref.panel(arg.frame))
    optimum_check(blocks,tables,front)
    data = witness(blocks,tables,front)
    ref.save(arg.out/'attainment.csv',
             'case design error_pp pool pair code queried x_pp y_pp answer_pp contribution_pp'.split(),data)
    print(len(data),'member rows certified.')
