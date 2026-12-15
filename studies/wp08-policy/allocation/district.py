"""Exploratory district mixtures with dual support certificates."""
from relief import *


def simplex(rows):
    # Minimize max_i rows[i] dot p over 3-component simplex.
    values=set(rows)
    def candidates():
        for i in range(3):
            yield tuple(int(j==i) for j in range(3))
        for a,b in combinations(values,2):
            d=[x-y for x,y in zip(a,b)]
            for j,k in combinations(range(3),2):
                if d[k]*d[j]<0:
                    t=d[k]/(d[k]-d[j])
                    yield tuple(t if i==j else 1-t if i==k else 0 for i in range(3))
        for a,b,c in combinations(values,3):
            x,y,z=[v-w for v,w in zip(a,b)]
            f,g,h=[v-w for v,w in zip(a,c)]
            cross=(y*h-z*g,z*f-x*h,x*g-y*f)
            tot=sum(cross)
            if abs(tot)>1e-13 and all(v*tot>=0 for v in cross):
                yield tuple(v/tot for v in cross)
    def cost(p):
        return max(a*p[0]+b*p[1]+c*p[2] for a,b,c in values)
    return min((cost(p),p) for p in candidates())


def bounds(weight,smooth):
    knots=(0,max(z.knot(False) for z in states()),1)
    rows=[]
    for z in states():
        assert z.knot(smooth) in knots
        best=z.oracle(weight,smooth)[0]
        rows.append(tuple(best-z.gain(u,weight,smooth) for u in knots))
    val,p=simplex(rows)
    active=[i for i,r in enumerate(rows) if abs(sum(x*y for x,y in zip(r,p))-val)<1e-8]
    active=list({rows[i]:i for i in active}.values())
    for i,j,k in combinations(active+[active[0]]*2,3):
        neg,q=simplex([(-rows[i][a],-rows[j][a],-rows[k][a]) for a in range(3)])
        if abs(neg+val)<1e-8:
            assert all(v>=0 for v in (*q,*p)) and abs(sum(q)-1)+abs(sum(p)-1)<1e-8
            return dict(weight=weight,smooth=int(smooth),worst=val,cash=p[0],knot=p[1],care=p[2],
                        mean=p[2]+knots[1]*p[1],state1=i,state2=j,state3=k,
                        prob1=q[0],prob2=q[1],prob3=q[2],lower=-neg)
    raise ArithmeticError('No matching lower bound')


if __name__=='__main__':
    rows=[bounds(w,s) for s,w in product((False,True),(0,.5,1,2))]
    with (BASE/'synthetic_district.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
