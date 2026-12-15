"""C3, normalized point at lag zero. Directional support, common-row primal recovery."""
from pathlib import Path
import sys
from history import (D,ZERO,ONE,EPS,BASIS,U,advance,check,date_index,date_name,dot,flows,hull,
                     location,normalize,read,tv)


def emit(*values):
    print(' | '.join(f'{x:.20f}' if isinstance(x,D) else str(x) for x in values))


def act(p,v):
    return tuple(dot(x,v) for x in p)


def optimum(matrix,values,radius):
    # Move as much as useful to the best outcome. Draw from the worst first.
    low,between,best=sorted(range(3),key=values.__getitem__)
    answer=[]
    for original in matrix:
        row=list(original)
        moved=min(radius,1-row[best])
        donor=min(moved,row[low])
        row[best]+=moved
        row[low]-=donor
        row[between]-=moved-donor
        assert min(row)>=-EPS and abs(sum(row)-1)<EPS and tv(row,original)<=radius+EPS
        answer.append(tuple(row))
    return tuple(answer)


class Missing:
    def __init__(self,base):
        raw,=read(base,'interruption/target.csv')
        self.y=normalize(tuple(D(raw[c]) for c in 'EUN'))
        counts,p=flows(base)
        begin,end=map(date_index,raw['loss_dates'].split('/'))
        self.oct=date_index('2025-10')
        self.fixed=p[end],p[date_index(raw['survey'])]
        assert end==self.oct+2 and date_index(raw['survey'])==end+1
        self.bench=tuple(normalize(tuple(a+b for a,b in zip(before,after)))
                         for before,after in zip(counts[self.oct-1],counts[end]))
        self.sept={}
        for d in range(begin,self.oct):
            z=U
            for k in range(d+1,self.oct):
                z=advance(z,p[k])
            self.sept[d]=z

    def state(self,d,a,b):
        z=self.sept[d] if d<self.oct else U
        for j,m in enumerate((a,b,*self.fixed)):
            if d<self.oct+j:
                z=advance(z,m)
        return z

    def support(self,f,radius):
        dc,jn=self.fixed
        in_dec=act(jn,f)
        in_nov=act(dc,in_dec)
        b=optimum(self.bench,in_nov,radius)
        in_oct=act(b,in_nov)
        a=optimum(self.bench,in_oct,radius)
        before=act(a,in_oct)
        choices=[(dot(z,before),d) for d,z in self.sept.items()]
        choices.extend((v[1],self.oct+j) for j,v in enumerate((in_oct,in_nov,in_dec)))
        bound,date=max(choices)
        point=self.state(date,a,b)
        assert abs(dot(point,f)-bound)<EPS
        return point,(date,a,b)

    def combine(self,records,radius):
        # Mix conditional rows by mass entering that row, not by original dates alone.
        result=[]
        for j in range(2):
            contributions=[]
            for w,(d,a,b) in records:
                if d>=self.oct+j:
                    continue
                before=self.sept[d] if d<self.oct else U
                if j and d<self.oct:
                    before=advance(before,a)
                contributions.append((w,before,(a,b)[j]))
            common=[]
            for i,reference in enumerate(self.bench):
                den=sum((w*z[i] for w,z,m in contributions),ZERO)
                if den<=EPS:
                    row=reference
                else:
                    row=tuple(sum(w*z[i]*m[i][k] for w,z,m in contributions)/den for k in range(3))
                assert min(row)>=-EPS and abs(sum(row)-1)<EPS and tv(row,reference)<=radius+EPS
                common.append(row)
            result.append(tuple(common))
        weights={}
        for w,(d,a,b) in records:
            assert w>=-EPS
            weights[d]=weights.get(d,ZERO)+w
        actual=tuple(sum(w*self.state(d,*result)[k] for d,w in weights.items()) for k in range(3))
        assert abs(sum(weights.values())-1)<EPS and tv(actual,self.y)<EPS
        return weights,result,actual

    def decide(self,r):
        # Inner approximation by exposed points. Each failure has an exact
        # support direction for all admissible dates and common kernels.
        vertices={}
        axes=BASIS+tuple(tuple(1-v for v in x) for x in BASIS)
        for f in axes:
            z,policy=self.support(f,r)
            vertices[z]=policy
        for _ in range(200):
            gap,f,witness=location(hull(vertices),self.y)
            if gap==0:
                return True,self.combine([(w,vertices[z]) for z,w in witness],r)
            z,policy=self.support(f,r)
            yv,zv=dot(self.y,f),dot(z,f)
            if yv>zv+EPS:
                return False,(f,yv,zv)
            assert z not in vertices
            vertices[z]=policy
        raise ArithmeticError('support oracle did not terminate')

    def solve(self):
        lower,upper=ZERO,ONE
        ok,negative=self.decide(lower)
        if ok:
            return ZERO,ZERO,None,negative
        ok,positive=self.decide(upper)
        if not ok:
            raise ArithmeticError('infeasible even at radius one')
        for _ in range(42):
            half=(lower+upper)/2
            ok,witness=self.decide(half)
            if ok:
                upper,positive=half,witness
            else:
                lower,negative=half,witness
        return lower,upper,negative,positive


def run(root):
    check(root)
    m=Missing(root)
    low,high,negative,positive=m.solve()
    emit('probability radius',low,high)
    if negative is not None:
        f,y,z=negative
        emit('separating payoff',*f)
        emit('at lower bound, target and possible maximum',y,z)
    dates,rows,endpoint=positive
    for d,w in sorted(dates.items()):
        emit('upper loss weight',date_name(d),w)
    for tag,mat in zip(('benchmark','October','November'),[m.bench]+rows):
        for name,row in zip('EUN',mat):
            emit(tag,name,*row)
    emit('upper witness, normalized endpoint',*endpoint)


if __name__=='__main__':
    if not __debug__:
        raise ValueError('Enable assertions')
    run(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent)
