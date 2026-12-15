"""Export rank bands and the numeric inputs for graphics directly from results."""
from fractions import Fraction as F
from pathlib import Path
from welfare import ORDERS,levels,SCALE_20
from baskets import pct,name
from transport import write
from reach import rows,scenarios,bands,weighted,fmt

ROOT=Path(__file__).resolve().parent


def profile():
    raw=[]
    for i,order in enumerate(ORDERS):
        x,y=levels(order,0)
        individual=sorted(b/a for a,b in zip(x,y))
        ranks=[b/a for a,b in zip(sorted(x),sorted(y))]
        raw.append(dict(name=name(i),rank=ranks,individual=individual))
    for k in range(5):
        for obj in ('rank','individual'):
            pairs=[(SCALE_20*r[obj][k]**20,r['name']) for r in raw]
            low,high=min(pairs),max(pairs)
            yield dict(stat=obj,quintile=k+1,min_pct=pct(low[0]),min_order=low[1],
                       max_pct=pct(high[0]),max_order=high[1],
                       negative=sum(v<1 for v,_ in pairs))


def save(name,lines):
    (ROOT/'figures'/name).write_text('\n'.join(' '.join(map(str,row)) for row in lines)+'\n',
                                    encoding='ascii')


def main():
    write('profile',list(profile()))
    observed=list(rows('baseline/rankings.csv'))
    rank=next(r for r in observed if r['order']=='51234')
    x,y=levels((4,0,1,2,3),0)
    j=x.index(sorted(x)[2])
    dependent=pct(SCALE_20*(y[j]/x[j])**20)
    save('example.tex',[
        [r'\def\medianlevel{'+rank['ranked_pct']+'}'],
        [r'\def\medchange{'+rank['individual_pct']+'}'],
        [r'\def\initialmiddle{'+dependent+'}']])
    graph=[['r','v40','v41','v51','efh21','efh24']]
    active=[(w,h) for _,s,w,h in scenarios() if s==0]
    knots={F(0),F(10),F(16)}
    e=10
    for w,h in active:
        # The lower endpoint is the maximum of two piecewise-linear bounds.
        # Both have knots at the bin capacities and clipping points.
        def delta(t):
            return (weighted(w,[max(0,e-t-z) for z in h])+
                    weighted(w,[min(z,e+t) for z in h])-e)
        knots.update(abs(e-z) for z in h if abs(e-z)<16)
        edges=sorted(knots)
        for left,right in zip(edges,edges[1:]):
            u,v=delta(left),delta(right)
            if u*v<0:
                knots.add(left+(right-left)*u/(u-v))
    for radius in sorted(knots):
        values=[10*bands(w,h,e,radius)[0] for w,h in active]
        graph.append([fmt(radius),*[fmt(z) for z in values]])
    save('access.dat',graph)


if __name__=='__main__':
    main()
