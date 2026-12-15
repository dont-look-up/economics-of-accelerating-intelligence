"""Sharp finite-score moment bounds with exact primal and dual certificates."""
from fractions import Fraction as F
from itertools import product
from math import floor
from catalogue import rows,save,fmt

ZERO=F(0)
HALF=F(1,200)


def score_interval(mu,p):
    if not 0<p<=1 or not 0<=mu<=10: raise ValueError('Empty group or bad mean')
    return max(ZERO,mu-10*(1-p)),min(mu,10*p)


def minimum_square(mass,total):
    """Lowest feasible second moment for mass and total on integer support."""
    if not 0<=total<=10*mass:raise ValueError('Outside support')
    if mass==0:return ZERO
    i=min(9,floor(total/mass))
    return (2*i+1)*total-i*(i+1)*mass


def linear_bounds(mu,sd,p,rounding=ZERO):
    """Bound subgroup total. Each active cut is valid on the entire input box."""
    if sd<0 or rounding<0:raise ValueError('Scale')
    left,right=mu-rounding,mu+rounding
    xl=score_interval(left,p)[0]
    xh=score_interval(right,p)[1]
    cert_lo='support'
    cert_hi='support'
    for j in range(10):
        top=(sd+rounding)**2+max(z*z-(2*j+1)*z for z in (left,right))
        for i in range(10):
            rhs=top+i*(i+1)*p+j*(j+1)*(1-p)
            if i==j:
                if rhs<0:raise ValueError('Insufficient second moment')
                continue
            cut=rhs/(2*(i-j))
            if i>j and cut<xh:
                xh,cert_hi=cut,f'{i}:{j}'
            if i<j and cut>xl:
                xl,cert_lo=cut,f'{i}:{j}'
    if xl>xh: raise ValueError('Infeasible')
    return (xl,cert_lo),(xh,cert_hi)


def add(d,i,v):
    if v>0:d[i]=d.get(i,ZERO)+v


def split(mass,total,wide):
    """Weighted mixture of adjacent-score and extreme-score laws."""
    if mass==0:return {}
    i=min(9,floor(total/mass))
    d={}
    add(d,i,((i+1)*mass-total)*(1-wide))
    add(d,i+1,(total-i*mass)*(1-wide))
    add(d,0,(mass-total/10)*wide)
    add(d,10,total/10*wide)
    assert sum(d.values())==mass and sum(v*k for k,v in d.items())==total
    return d


def serialize(mass):
    return '|'.join(f'{i}={mass[i]}' for i in sorted(mass))


def witness(mu,sd,p,x):
    low=minimum_square(p,x)+minimum_square(1-p,mu-x)
    high=10*mu
    target=mu*mu+sd*sd
    if not low<=target<=high: raise ValueError('Impossible moments')
    weight=(target-low)/(high-low) if high>low else ZERO
    a=split(p,x,weight)
    o=split(1-p,mu-x,weight)
    assert target==sum(i*i*v for d in (a,o) for i,v in d.items())
    return serialize(a),serialize(o)


def endpoints(mu,sd,p,delta=ZERO):
    low,high=linear_bounds(mu,sd,p,delta)
    out={}
    for side,(x,cert),param in [('lower',low,mu-delta),('upper',high,mu+delta)]:
        # Corner witnesses certify tightness in this application. A general
        # input box need not attain its outer cuts at these corners.
        a,o=witness(param,sd+delta,p,x)
        out[side]=(x/p,dict(side=side,pi=p,subtotal=x,mean=param,sd=sd+delta,
                             cut=cert,always=a,other=o))
    return out


def shares(frame,completion,defiers):
    f={v['stage']:v for v in rows('evidence/frames')}
    r,s=[completion*F(f['interviews'][g])/F(f[frame][g]) for g in ['treatment','control']]
    a=s-defiers
    if min(r,s,completion)<=0 or max(r,s,completion)>1 or not 0<a<=min(r,s) or r+s-a>1:
        raise ValueError('Incompatible response restrictions')
    return r,s,a/r,a/s


def output():
    scores=[r for r in rows('original/inputs') if r['source']=='FI5']
    out=[]
    cert=[]
    for h,completion,z in product(['reached','intended'],[F(1),F(19,20)],[ZERO,F(1,50),F(1,20)]):
        r,s,p1,p0=shares(h,completion,z)
        for row in scores:
            cid=len(out)+1
            a,b,u,v=[F(row[k]) for k in ['estimate_a','estimate_b','sd_or_se_a','sd_or_se_b']]
            a1,a2=score_interval(a,p1)
            b1,b2=score_interval(b,p0)
            data=dict(case=cid,frame=h,completion=completion,control_only=z,
                      outcome=row['measure'],r=r,s=s,p1=p1,p0=p0,
                      support_low=fmt(a1/p1-b2/p0),support_high=fmt(a2/p1-b1/p0))
            for label,delta in [('exact',ZERO),('rounded',HALF)]:
                t,c=endpoints(a,u,p1,delta),endpoints(b,v,p0,delta)
                for arm,result in [('T',t),('C',c)]:
                    for val,w in result.values():
                        cert.append(dict(case=cid,model=label,arm=arm,**w))
                data[label+'_low']=fmt(t['lower'][0]-c['upper'][0])
                data[label+'_high']=fmt(t['upper'][0]-c['lower'][0])
            out.append(data)
    return out,cert


def selection_figure():
    rows1=[]
    for d in range(0,151):
        z=F(d,1000)
        r,s,p1,p0=shares('reached',F(1),z)
        a,b=F('4.28'),F('3.80')
        x1,x2=score_interval(a,p1)
        y1,y2=score_interval(b,p0)
        (z1,_),(z2,_)=linear_bounds(a,F('2.70'),p1)
        (w1,_),(w2,_)=linear_bounds(b,F('2.69'),p0)
        rows1.append(dict(points=fmt(z*100),slo=fmt(x1/p1-y2/p0),shi=fmt(x2/p1-y1/p0),
                          mlo=fmt(z1/p1-w2/p0),mhi=fmt(z2/p1-w1/p0)))
    return rows1


def switching(cases):
    inputs={q['measure']:q for q in rows('original/inputs') if q['source']=='FI5'}
    for row in cases:
        q=inputs[row['outcome']]
        p,h=map(F,[row['p1'],row['p0']])
        a,b,u,v=map(F,[q['estimate_a'],q['estimate_b'],q['sd_or_se_a'],q['sd_or_se_b']])
        for tag,e in [('central',0),('adverse',HALF)]:
            d=(a-b-2*e)/(2-p-h)
            t=a-e-d*(1-p)
            assert t==b+e+d*(1-h)
            y,z=witness(a-e,u,p,p*t)
            j,k=witness(b+e,v,h,h*t)
            yield dict(case=row['case'],outcome=row['outcome'],means=tag,threshold=d,
                       mean_always=t,t_only=(t+d if p<1 else ''),c_only=(t-d if h<1 else ''),
                       t_always_law=y,t_extra_law=z,c_always_law=j,c_extra_law=k)


if __name__=='__main__':
    out,certificate=output()
    save('results/selection_bounds',out)
    save('results/certificates',certificate)
    save('figures/response',selection_figure())
    print(len(out),'bounds and',len(certificate),'endpoint checks')
    save('results/sign',list(switching(out)))
