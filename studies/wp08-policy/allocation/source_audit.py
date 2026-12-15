"""Arithmetic on a small selection of published aggregate cells.

No model parameter is loaded here. Reconstructed counts are conditional
on equal analytic populations and ordinary rounding. See evidence.md.
"""
import csv
from fractions import Fraction as R
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open(encoding='utf-8',newline='') as fp:
        return list(csv.DictReader(fp))


def contrasts():
    for row in read('published_cells.csv'):
        r={k:R(v) if v else None for k,v in row.items()
           if k not in ('study','outcome','unit')}
        output={k:row[k] for k in ('study','table','column','outcome','unit','n')}
        for key in ('care','cash','both'):
            coef=r[key]
            se=r[key+'_se']
            output[key]=coef
            output[key+'_lo']=coef-R('1.96')*se if coef is not None else None
            output[key+'_hi']=coef+R('1.96')*se if coef is not None else None
        full=r['cash'] is not None
        output.update(cash_minus_care=r['cash']-r['care'] if full else None,
                      p_equal=r['p_equal'],
                      both_minus_sum=r['both']-r['cash']-r['care'] if full else None,
                      p_additive=r['p_additive'])
        yield output


def possible(n,p):
    """Integers whose proportion rounds to p to the nearest 0.001."""
    return [i for i in range(int(n)+1) if p-R(1,2000)<=R(i,n)<p+R(1,2000)]


def reconstruct():
    x={r['field']:R(r['value']) for r in read('published_counts.csv')}
    v=x['assigned_V']+x['assigned_VQ']
    c=x['assigned_C']
    m=x['missing']
    n=x['returned']
    assert v+c==m+n
    implied=v*x['missing_rate_anyV']+c*x['missing_rate_C']
    width=(c+v)/2000
    out=dict(implied_missing=implied,implied_low=implied-width,implied_high=implied+width,
             missing=m)
    assert implied+width<m
    for arm in ('C','V','VQ'):
        [r]=possible(n,x['respondent_share_'+arm])
        [d]=possible(m,x['missing_share_'+arm])
        assert r+d==x['assigned_'+arm]
        out['returned_'+arm],out['missing_'+arm]=r,d
    nr=out['returned_V']+out['returned_VQ']
    nc=out['returned_C']
    assert nr+nc==n
    [ec]=possible(nc,x['employed_rate_C'])
    [ev]=possible(nr,x['employed_rate_anyV'])
    pc,pv=R(ec,nc),R(ev,nr)
    b=pv-pc
    var=(pv*(1-pv)/nr+pc*(1-pc)/nc)*n/(n-2)
    f=b*b/var
    assert abs(b-x['b'])<R(1,2000)
    assert (x['se']-R(1,2000))**2<=var<(x['se']+R(1,2000))**2
    assert abs(f-x['F'])<R(1,20)
    low_marginal=ev/v-ec/c
    dv,dc=(v-nr)/v,(c-nc)/c
    out.update(resp_employed_C=ec,resp_employed_anyV=ev,
               share_missing_C=dc,share_missing_anyV=dv,
               diff_respondents=b,se_HC1=sqrt(var),f_rebuilt=f,
               diff_if_all_missing_no=low_marginal,
               diff_if_all_missing_yes=low_marginal+dv-dc,
               diff_lower=low_marginal-dc,diff_upper=low_marginal+dv,
               missing_anyV_rate_tipping=(dc-low_marginal)/dv,
               uganda_cash_cost_premium=x['cost_cash']/x['cost_care']-1)
    return out
