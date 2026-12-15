"""Quadratic small-shock comparisons and finite-shock diagnostics.

Analytic convolution inner products use poles of the causal transfer.
A separate stepping algorithm never computes these poles.
"""
from __future__ import annotations

import argparse
import cmath
from dataclasses import replace
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

from batch import BASE, batch, compile_model
from experiments import dump, direction

h, B = BASE.h, BASE.B
a = h/2
PARAMS = [*product([0., .25, .5, .75, 1.], [0, 1, 3, 6]), (.125, 4)]
INTERVALS = [(6,12), (12,60), (24,60), (60,240)]
KINDS = [('X','X'), ('Z','Z'), ('X','Z')]


def impulse(kind, beta, tau):
    """Each triple stands for (c+d*t)*exp(p*t)."""
    if kind == 'X':
        return [(-h, 1., 0.)]
    assert kind == 'Z'
    if tau == 0:
        return [(-a*(1+beta), 1-beta, 0.)]
    disc = (1+a*tau)**2-4*a*tau*(1+beta)
    p = -(1+a*tau)/(2*tau)
    if disc == 0:
        return [(p, 1., p+(1-beta)/tau)]
    j = cmath.sqrt(disc)/(2*tau)
    return [(p+k, (p+k+(1-beta)/tau)/(2*k), 0.) for k in (j, -j)]


def one_side(left, right, T):
    # Integral of (T-s) times int left(t+s) right(t) dt for 0<=s<=T.
    result = 0j
    for p, c, d in left:
        assert p.real < 0
        e = cmath.exp(p*T)-1
        f = (e-p*T)/p**2
        df = (T*e-2*p*f)/p**2
        for q, g, j in right:
            r = -1/(p+q)
            # Two exponential moments of right(t)*exp(p*t).
            k0 = g*r+j*r*r
            k1 = g*r*r+2*j*r**3
            result += (c*f+d*df)*k0 + d*f*k1
    assert abs(result.imag) < 1e-10
    return result.real/T**2


def exact(T, beta, tau):
    def entry(i, j):
        first = impulse(i, beta, tau)
        second = impulse(j, beta, tau)
        return one_side(first, second, T) + one_side(second, first, T)
    return tuple(entry(i, j) for i, j in KINDS)


def stepped(T, beta, tau, per=16):
    x = u = v = xx = zz = xz = 0.
    d = 1/per

    def rate(x, u, v):
        if not tau:
            v = beta*u
        return flow-h*x, flow-a*(u+v), (beta*u-v)/tau if tau else 0., x*x, (u-v)**2, x*(u-v)

    for flow, steps in [(1/T, T*per), (0, 320*per)]:
        for _ in range(steps):
            l = rate(x, u, v)
            m = rate(x+d*l[0]/2, u+d*l[1]/2, v+d*l[2]/2)
            n = rate(x+d*m[0]/2, u+d*m[1]/2, v+d*m[2]/2)
            f = rate(x+d*n[0], u+d*n[1], v+d*n[2])
            x, u, v, xx, zz, xz = (
                val + d*(i+2*j+2*k+ell)/6
                for val, i, j, k, ell in zip((x,u,v,xx,zz,xz), l, m, n, f))
    assert max(abs(x), abs(u), abs(v)) < 1e-13
    return xx, zz, xz


def compute(exe, stage, where):
    levels = []
    terms = []
    check = {}
    for beta, tau in PARAMS:
        for T in sorted(set(sum(INTERVALS, ()))):
            sol = exact(T, beta, tau)
            check[T, beta, tau] = sol
            initial = stepped(T, beta, tau)
            preliminary = max(abs(x-y) for x,y in zip(sol, initial))
            alt = stepped(T, beta, tau, 32)
            gap = max(abs(x-y) for x,y in zip(sol, alt))
            levels.append((beta, tau, T, *sol, *alt, preliminary, gap))
            assert gap < 1e-8, levels[-1]
        for F, S in INTERVALS:
            x, z, xz = (f-s for f,s in zip(check[F,beta,tau], check[S,beta,tau]))
            assert x > 0
            critical = z/(2*x)
            # Coefficient of D^2 for total = intercept + slope*rho.
            terms.append((F,S,beta,tau,x,z,xz,critical,z/(2*B*(1+beta)),
                          -x/(B*(1+beta)),xz/(2*B)))
    dump(where, 'linear.csv', 'beta lag T XX ZZ XZ step_XX step_ZZ step_XZ first_error error'.split(), levels)
    dump(where, 'criterion.csv',
         'fast slow beta lag dXX dZZ dXZ critical intercept slope exposed'.split(), terms)

    panel = {}
    wanted = []
    for F,S,beta,tau,_,_,_,critical,j,k,l in terms:
        if (F,S) != (12,60):
            continue
        for label,rho in zip(('none','half','at','double','unit'),
                             (0.,critical/2,critical,critical*2,1.)):
            assert 0 <= rho <= 4
            for D in (.1, .03, .01, .003, .001):
                key = 'v'+str(len(wanted))
                for T in (F,S):
                    panel[key+'_'+str(T)] = replace(BASE,beta=beta,tau=tau,D=D,rho=rho,T=T)
                wanted.append((key,beta,tau,D,label,rho,j+k*rho,l))
    # The main solver checks both tail and accumulated accounting identities.
    def evaluate(per):
        rows, _, failures = batch(exe, stage, panel, per)
        assert not failures, failures
        return rows
    primary = evaluate(16)
    audit = evaluate(8)
    results = []
    for key,beta,tau,D,label,rho,pred,px in wanted:
        def gap(rows, col):
            return rows[key+'_12'][col]-rows[key+'_60'][col]
        w, x = (gap(primary,k) for k in ('W','incumbent'))
        err = max(abs(gap(primary,k)-gap(audit,k)) for k in ('W','incumbent','ordinary'))
        assert err < 1e-8
        results.append((beta, tau, D, label, rho, pred, px, w, x, w-x, w/D**2, x/D**2,
                        direction(pred*D**2), direction(w), err))
    dump(where, 'finite.csv',
         ('beta lag D rule rho local_W local_X dW dX dOrdinary scaled_W scaled_X '
          'local_sign finite_sign step_error').split(), results)
    print('Local test:', len(levels), 'linear paths,', len(terms),
          'criteria,', len(results), 'finite pairs. Maximum quadrature difference',
          max(y[-1] for y in levels))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('where', type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as t:
        stage = Path(t)
        exe = stage/'solver'
        compile_model(exe)
        compute(exe, stage, args.where)
