"""Exploratory small witnesses. The diagnostic is minimization over an exact hypothesis set.

The first pairs X44/X88, X44/X52, X88/X52 and the corresponding triple were
tried after seeing the complete one-row screen. Broaden to a fixed six-code menu
for contrasting regions, not an exhaustive pair ranking. A single successful
pair and the exhaustive one-row screen prove a two-row minimum for that sign.
"""
from itertools import combinations
from cohorts import Frame
from common import compare, make, dec, require, F, RESULTS
from certify import (document, PROOFS, indexes, objective, share, coefficients, number,
                     pack, unpack, verify_linear)
from overlap import base
from margins import policy
import json

MENU = ('X44','X88','X52','X41','X28','X63')
CHOICES = list(combinations(MENU,2)) + [('X44','X88','X52'), ('X44','X28','X52')]


def setup(c, extra):
    rules, floor, codes = coefficients(c, 'partition')
    # Appended four-row blocks cover E and I at both signs.
    start = len(rules)-4*len(base(c, 'partition'))
    for d in extra:
        augmented, _, _ = coefficients(c,'partition',single=d)
        ix = sorted(set(base(c,'partition')) | {d}).index(d)
        rules.extend(augmented[start+4*ix:start+4*ix+4])
    return rules, floor, codes


def build(c, doc=None):
    solving = doc is None
    if solving:
        from simplex import Tableau
        from optimize import solve
        doc = {}
    results = []
    for extra in CHOICES:
        key = ' '.join(extra)
        rules, floor, codes = setup(c,extra)
        if solving:
            tab = Tableau(2*len(codes),rules)
            require(tab.feasible() is None, 'no small witness')
        for label, direction in [('AXTU', -1), ('strict', 1)]:
            ids = indexes(c,codes,label)
            tag = key + '_' + label
            if solving:
                x,vec,y,_ = solve(tab,rules,floor,ids,direction)
                doc[tag] = [str(x),list(map(number,vec)),pack(y)]
            a,v,w = doc[tag]
            x, vec = F(a),list(map(F,v))
            verify_linear(rules,len(codes)*2,vec,unpack(w),objective(x,ids,floor,direction))
            require(share(vec,floor,ids)==x, 'wrong small bound')
            d = policy(x, 1-x)[2]
            results.append(dict(rows=key, sample=label, side='lo' if direction < 0 else 'hi',
                                formal_share=dec(100*x), relief_pp=dec(100*d),
                                core_gain_or_strict_loss=int(direction*d < 0)))
    return doc, make(results)


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    p.add_argument('--solve',action='store_true')
    a = p.parse_args()
    values, table = build(Frame(),None if a.solve else document('small'))
    if a.solve:
        val = (json.dumps(values,sort_keys=True,separators=(',', ':')) + '\n').encode('ascii')
        compare(PROOFS/'small.json', val, a.write)
    compare(RESULTS/'small.csv', table, a.write)
