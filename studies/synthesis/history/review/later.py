"""Additional checks after the primary result was frozen."""
from decimal import Decimal as D, localcontext
from itertools import product
from pathlib import Path
import math

from blind import calendar,read,load
from compare import close


def beta_tail(F):
    """Upper F(1,93) tail from the small-x expansion of B_x(1/2,93/2)."""
    x=F/(F+D(93))
    assert 0<=x<D('.1')
    beta=D('3.14159265358979323846264338327950288419716939937510582')
    for j in range(1,47):
        beta*=(D(j)-D('.5'))/j
    term=D(1)
    accum=D(0)
    for j in range(150):
        accum+=term/(D(j)+D('.5'))
        term*=x*(D(j)-D('45.5'))/(j+1)
    assert abs(term)<D('1e-80')
    return 1-x.sqrt()*accum/beta


def wald(root):
    values=read(root/'data/employment_test.csv')
    calculated=read(root/'tables/implied.csv')
    assert len(values)==len(calculated)==6
    with localcontext() as ctx:
        ctx.prec=50
        left,right=D(0),D(8)
        for _ in range(128):
            m=(left+right)/2
            if beta_tail(m)>D('.05'): left=m
            else: right=m
        crit=(left.sqrt()+right.sqrt())/2
        for x,y in zip(values,calculated):
            assert x['column']==y['column'] and x['df']=='93'
            b,c,s,t,F,p=[D(x[k]) for k in ['b','c','tau_b','tau_c','F','p']]
            a=D('.0005')
            d=D('.005')
            def invert(b,c,s,t,F):
                se=abs(b+c)/F.sqrt()
                corr=(se*se-s*s-t*t)/(2*s*t)
                return se,corr
            se,rho=invert(b,c,s,t,F)
            box=list(product(*[(v-a,v+a) for v in (b,c,s,t)],(F-d,F+d)))
            vals=[invert(*q) for q in box]
            se_range,rho_range=zip(*vals)
            # On these specific boxes positive correlations imply componentwise
            # decreasing correlations in either marginal standard error.
            assert 0<min(rho_range)<=max(rho_range)<1
            computed=beta_tail(F)
            lo,hi=beta_tail(F+d),beta_tail(F-d)
            true_round=(hi>=p-d and lo<=p+d)
            assert int(y['fits_rounding'])==true_round
            for k,v in [('sum',b+c),('se',se),('se_lo',min(se_range)),('se_hi',max(se_range)),
                        ('rho',rho),('rho_lo',min(rho_range)),('rho_hi',max(rho_range)),
                        ('computed_p',computed),('printed_p',p),('p_lo',lo),('p_hi',hi),
                        ('t_low',b+c-crit*se),('t_high',b+c+crit*se)]:
                close(v,y[k],7e-10)
            print('A8',x['column'],'p',format(computed,'.9f'),'range',
                  format(lo,'.9f'),format(hi,'.9f'),'round-compatible',true_round)


def censored(root):
    _,data,_=load(root)
    names={c for c in data['pc'] if all(max(data[v][c].values(),default=0)>=4
                                      for v in ('pc','tractor'))}
    rows=read(root/'tables/censored.csv')
    assert len(rows)==7*len(names)
    for r in rows:
        c=r['code']
        assert c in names
        def possibilities(v):
            marks={y:int(x>=1)+int(x>=4) for y,x in data[v][c].items()}
            first=min(y for y,k in marks.items() if k)
            start=1750 if v=='tractor' else first if r['pc_floor']=='observed' else int(r['pc_floor'])
            # Missing years are free at/after the floor. Introduce a virtual
            # below-threshold state just before it, forcing no earlier onset.
            subset={y:k for y,k in marks.items() if y>=start}
            subset[start-1]=0
            return calendar(subset,r['model']=='local')
        a,b=possibilities('tractor'),possibilities('pc')
        for k,v in [('tractor_lo',min(a)),('tractor_hi',max(a)),('pc_lo',min(b)),('pc_hi',max(b)),
                    ('min_saved',min(a)-max(b)),('max_saved',max(a)-min(b))]:
            assert int(r[k])==v,(r,k,v)
    print('censored histories',len(names),'cases',len(rows))


def check(root):
    wald(root)
    censored(root)


if __name__=='__main__':
    import sys
    check(Path(sys.argv[1]))
