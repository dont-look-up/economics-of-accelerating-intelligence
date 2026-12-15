"""How far must the published aggregate informal rates move to erase an advantage?"""
import argparse
import json
from common import F, RESULTS, require, make, compare, dec
from cohorts import Frame
from margins import policy
from polytope import coefficients, objective, verify_linear, share
from overlap import base
from certify import PROOFS, document, indexes, pack, unpack, number


def constraints(c, relaxed, mask, points):
    rules, floor, codes = coefficients(c, 'qualified')
    n = len(codes)
    p = 2*n
    keep = base(c,'partition') if relaxed=='supplement' else {}
    candidates = base(c,'qualified')
    at = len(rules)-4*len(candidates)
    allowed = {}
    for z, (name, members) in enumerate(sorted(candidates.items())):
        if name in keep:
            continue
        target = 2*int(c.model[name]['I'])
        denom = 2*int(c.model[name]['E'])
        for offset, direction in [(2,1),(3,-1)]:
            k = at + 4*z + offset
            a,b = rules[k]
            require(b==1+direction*target and
                    a=={j+n:direction for j,x in enumerate(codes) if x in members},
                    'wrong loading for rate allowance')
            a[p] = -denom
            allowed[k] = name + ('+' if direction==1 else '-')
    ids = indexes(c,codes,mask)
    side = 1 if mask=='AXTU' else -1
    x = (F(1,3) + side*F(points,100))*F(5,4)
    a,off = objective(x,ids,floor,side)
    rules.append((a,-off))
    return rules, floor, ids, allowed, p


def build(c, doc=None):
    solving = doc is None
    if solving:
        from margin_solver import minimize, initial
        basis = None
        doc = {}
    rows = []
    for relaxed in ('supplement','all'):
        for mask in ('AXTU','strict'):
            for points in (0,1):
                key = f'{relaxed}_{mask}_{points}'
                rules, floor, ids, allowed, p = constraints(c,relaxed,mask,points)
                if solving:
                    if basis is None:
                        basis = initial(p,rules)
                    tab,conflict = minimize(basis,p,rules)
                    if conflict:
                        doc[key] = dict(Farkas=pack(conflict))
                    else:
                        doc[key] = dict(v=list(map(number,tab.primal())), y=pack(tab.dual()))
                    print(key, tab.iterations, flush=True)
                row = dict(movable=relaxed,areas=len(allowed)//2,sample=mask,target_pp=points)
                if 'Farkas' in doc[key]:
                    verify_linear(rules,p+1,None,unpack(doc[key]['Farkas']))
                    rows.append(dict(**row,status='infeasible',minimum_pp='',exact_pp='',binding='',used=''))
                    continue
                v = list(map(F,doc[key]['v']))
                y = unpack(doc[key]['y'])
                verify_linear(rules,p+1,v,y,({p:-1},v[p]))
                x = share(v,floor,ids)
                require((1 if mask=='AXTU' else -1)*policy(x,1-x)[2]*100<=points,
                        'adverse witness fails')
                binding = []
                for r,label in allowed.items():
                    a,b = rules[r]
                    if sum(z*v[j] for j,z in a.items()) == b:
                        binding.append(label)
                subset = {label for r,label in allowed.items() if y.get(r)}
                require(subset and subset<=set(binding) and v[p]>0,'invalid rate optimum')
                rows.append(dict(**row,status='sharp',minimum_pp=dec(100*v[p]),exact_pp=str(100*v[p]),
                                 binding=' '.join(binding),used=' '.join(sorted(subset))))
    return doc, make(rows)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--solve',action='store_true')
    p.add_argument('--write',action='store_true')
    a = p.parse_args()
    values, table = build(Frame(),None if a.solve else document('slack'))
    if a.solve:
        b = (json.dumps(values,sort_keys=True,separators=(',', ':')) + '\n').encode('ascii')
        compare(PROOFS/'slack.json',b,a.write)
    compare(RESULTS/'slack.csv',table,a.write)
