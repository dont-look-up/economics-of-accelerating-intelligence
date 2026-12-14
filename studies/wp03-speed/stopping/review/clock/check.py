"""WP03-R blind checks on published margins, no fitted solver."""
from math import sqrt,atanh,exp,expm1,log,log1p,fsum
a,b,alpha=0.1,0.04,0.60
sl,fa=.30,1.
shares=(.3777,.4138,.2085)
wages=(.7102,1.144,.9787)
years=(19.7497,14.6844,5.8586)
def avg(values):
    return sum(i*j for i,j in zip(shares,values))
H=avg([w*y for w,y in zip(wages,years)])
rho=avg((1.371473,1.266131,1.068394))
w=avg(wages)
m=.35*(1-a)
Z=.35*sl/4

def benefit(k,dt=.0002):
    # S(t)=10/(9+exp(k*t)), integration by parts
    T=100
    n=round(T/dt)
    assert abs(n*dt-T)<1e-10
    def integrand(t):return 10*exp(-b*t)/(9+exp(k*t))
    est=(1/b-dt*fsum(integrand((j+.5)*dt) for j in range(n)))/alpha
    err=(T*dt**2*(b+k)**2/24+10*exp(-(b+k)*T)/(b+k))/alpha+1e-10
    return est,err

def upper(dt):
    # Comparison with no exits, interval peak inflow. x=exp(rho*U/Z)
    x=1.
    area=0.
    T=100
    for i in range(round(T/dt)):
        t=i*dt
        z=min(max(t,log(9)/sl),t+dt)
        ad=1/(1+9*exp(-sl*z))
        lam=rho*(4*ad*(1-ad)-1)
        y=x*exp(lam*dt)+rho*(expm1(lam*dt)/lam if lam else dt)
        area+=Z/rho*log(max(x,y))*exp(-b*t)*(-expm1(-b*dt)/b)
        x=y
    # tail no greater than all remaining mass held in queue forever
    tail=exp(-b*T)*(log(x)*Z/rho+.35*9/(9+exp(sl*T)))/b
    return w*(area+tail)+1e-8

def analytic(S):
    # At slow peak flow = Z, U above the 80% saturation level
    # can grow by at most integrated flow in excess of .80 Z.
    x=sqrt(.2)
    u=Z*log(5)/1.26+4*Z/sl*(x-.8*atanh(x))
    lam=-Z*expm1(-1.26*u/Z)/u
    cost=.946*m*alpha*b*S/(b+lam)
    print("analytic upper U, lower r, upper CU",u,lam,cost)
    assert rho>1.26 and w<.946 and cost<.451
    return .451

def ui():
    hazard=lambda p:-12*log1p(-p)
    r=hazard(.171)+b
    dv=.52*(-expm1(-r*10/52))/r
    slope=lambda d:.25*(hazard(.093)-hazard(.093-d))*13.44/dv
    s=slope(.00514)
    print('UI slope, opportunity',s,.25*hazard(.093))
    print('UI effect-only 95% diagnostic',*[slope(.00514+j*1.96*.00224) for j in (-1,1)])
    print('UI slope with 13-week remaining eligibility',s*exp(r*.25))
    cap=59.11*.293/4
    print("fixed-parameter slope ceiling",cap,"lag at ceiling weeks",log(cap/s)*52/r)
    assert s<cap<s*exp(r*.25)
    competing=lambda u,n:hazard(u)*n/u
    print("alternative slope using competing hazards and both marginal effects",.25*13.44/dv*(competing(.171,.093)-competing(.171-.00514-.00326,.093-.00514)))
    assert round(s,2)==2.82
    print('H, rho, exit',H,rho,avg((.03948,.06408,.18336)))
    print('relative earnings reconstructed',[y*f/1420.07 for y,f in zip((1061.84,1770.68,1877.91),(.9498,.9175,.7401))])

if __name__=='__main__':
    ui()
    S,e=benefit(sl)
    F,f=benefit(fa)
    print('benefits with errors',S,e,F,f)
    for k,target,err in [(sl,S,e),(fa,F,f)]:
        other,tol=benefit(k,.001)
        assert abs(target-other)<err+tol
    cap=analytic(S+e)
    U=upper(.001)
    assert U<upper(.002)<cap
    D=(H+.001)*m*.079665
    print('upper waiting and exit',U,D)
    med=(1/sl-1/fa)*log(9)
    mean=(1/sl-1/fa)*log(10)/.9
    switch=log(F/S)/b
    assert med<switch<mean<2*med
    for label,d in [('same',0),('half',med),('switch',switch),('mean',mean),('nine',2*med)]:
        z=exp(-b*d)
        B=z*F-S
        print(label,'delay',d,'benefit',B,'error',e+z*f)
        for xi in (0,.30,.58,.72):
            # reconstruct Delta C directly from two Table 8 threshold intervals
            p=xi/.58
            g=(1-p)*.1195+p*.07237
            eps=abs(1-p)*.00005+p*.000005
            lower=z*(F-S-e-f)*(g-eps)-(1-z)*(U+(1-xi)*D)
            high=z*(F-S+e+f)*(g+eps)
            print('xi',xi,'cost range',round(lower,6),round(high,6),'max net at .1',round(.1*(B+e+z*f)-lower,6))
            basic=z*(F-S-e-f)*(g-eps)-(1-z)*(cap+(1-xi)*.342)
            assert D<.342 and lower>=basic>0
            if label=="half":assert basic>.1*(B+e+f)
            if xi==.58:print("analytic weaker lower",basic)
            if label in ("mean","nine"):assert B+e+f<0
    assert 5.54236<log((F-f)/(S+e))/b<log((F+f)/(S-e))/b<5.54237
