"""Post-freeze response to a national employment-source conflict.

Given only an upper bound for each reported Moroccan employment input, show
the envelope over all independent retentions and report zero-crossing ranges.
US payroll coefficients, technology, purchases and all other quantities stay fixed.
"""
from itertools import product
import independent as core


def check(year):
    names,x,z,_,_,_,c,n,f=core.data(year)
    k=names.index('USA_E')
    maroc=[names.index('MAR_'+m) for m in 'EMR']
    ix=[i for i in range(len(names)) if f[i]>0]
    M=[[x[i]*(i==j)-z[j][i] for j in range(len(x))] for i in range(len(x))]
    vectors=[[c[k] if i==k else 0 for i in range(len(x))],
             [n[k] if i==k else 0 for i in range(len(x))],
             [0 if i in maroc or n[i] is None else n[i] for i in range(len(x))]]
    for u in maroc:
        vectors.append([n[u] if i==u else 0 for i in range(len(x))])
    R,widths=core.certified(M,vectors)
    assert max(widths)<10**5
    co,job,base,*v=R
    p=[core.minus(core.ONE,core.over(co[i],5)) for i in ix]
    totals=sum(f)
    print(year,'EMR = retention flags E, M, R for the three Morocco rows')
    print('EMR lower upper sigma0 sigma1 sigma2 sigma4 sigma8 sigma12')
    cuts=[]
    for mask in product([0,1],repeat=3):
        t=[core.ssum([base[i]]+[a[i] for a,g in zip(v,mask) if g]) for i in ix]
        old=core.over(core.ssum(core.times(a,f[i]) for a,i in zip(t,ix)),totals)
        new=[core.minus(a,core.over(job[i],5)) for a,i in zip(t,ix)]
        coefs=[core.times(core.minus(val,core.prod(old,y)),f[i]) for i,val,y in zip(ix,new,p)]
        status,cells,_=core.locate(coefs,p)
        assert status=='1 to -1' and len(cells)==1
        a,b=cells[0][:2]
        cuts.append((a,b))
        nums=[]
        def power(y,l):
            w=core.ONE
            for _ in range(l):
                w=core.prod(w,core.inv(y))
            return w
        for l in core.POINTS:
            q=[power(y,l) for y in p]
            num=core.ssum(core.prod(u,r) for u,r in zip(coefs,q))
            den=core.ssum(core.times(core.prod(y,r),f[i]) for i,y,r in zip(ix,p,q))
            delta=core.prod(core.over(num,totals),core.inv(core.over(den,totals)))
            assert delta[1]-delta[0]<10**10
            nums.append(core.vmean(delta))
        print(''.join(map(str,mask)),*(format(v,'.10f') for v in [a,b,*nums]))
    print('outward crossing span',format(min(x[0] for x in cuts)-1e-9,'.9f'),
          format(max(x[1] for x in cuts)+1e-9,'.9f'))


if not __debug__:
    raise SystemExit('Enable assertions')
for y in (2022,2019):
    check(y)
