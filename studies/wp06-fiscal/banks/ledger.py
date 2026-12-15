"""Stock-flow-consistent mortgage book in a demand-constrained economy.

The firm clears current nonhousing sales at the specified wage share and
price. Financial transactions settle jointly. All annual rates are simple
per year. Time averages of the exogenous ramp and adaptation state are exact.
"""
from dataclasses import dataclass, replace
from math import exp, expm1
from collections import deque
from core import check, clip, same, TOL


@dataclass(frozen=True)
class Setting:
    b:float=1.5
    G:float=1.5
    k:float=.10
    r0:float=.06
    i0:float=.025
    m:float=.006
    beta:float=1.
    rho:float=.50
    minimum:float=.88
    mu:float=4.
    alpha:float=.625
    transient:float=.035
    permanent:float=.006
    speed:float=.5
    P0:float=1.875
    bid:float=.90
    vx:float=.08
    vw:float=.90
    vq:float=.35
    price:float=.04
    elasticity:float=1.
    wealth:float=0.
    invest:float=.015
    foreign:float=.30
    home_share:float=.25
    transfer:float=.25
    cap:float=.16
    policy:str="fixed"
    rent_ratio:float=1.
    initial:float=0.             # K/L minus k
    gate:bool=False
    quadratic:bool=False
    recap:bool=False

    def verify(self):
        check(min(self.b,self.G,self.P0,self.speed,self.k,self.r0)>0)
        check(min(self.mu,self.beta,self.rho,self.cap,self.m,self.i0)>=0)
        check(0<self.k+self.initial<1 and 0<self.alpha<1 and self.price<1)
        check(0<=self.foreign<=1 and 0<=self.home_share<=1)
        check(self.policy in {"fixed","ease","tight"})
        check(self.minimum<=1-self.r0*self.b+TOL)
        check(self.r0-self.i0*(1-self.k)-self.m>=0)

BASE=Setting()
FRAGILE=replace(BASE,P0=1.50,vw=1.,vq=.4,transient=.04,permanent=.008,
                price=.025,invest=.010)
MAIN={"reference":BASE,"fragile":FRAGILE,
      "supply":replace(BASE,price=.10,invest=.055),
      "no_offset":replace(BASE,price=0.,invest=0.)}


def ramp(age, length, start, s, speed, z):
    """Exposure, mean adjustment gap and closing gap for this step."""
    d=1/(12*s)
    if age<start*s or length==0:
        return 0.,0.,0.
    if age>=(start+length)*s:
        x,v=1.,0.
    else:
        v=12/length
        x=(age-start*s+.5)/(s*length)
    rate=-expm1(-speed*d)/(speed*d)
    return x,z*rate+v*(1-rate)/speed,z*exp(-speed*d)+v*d*rate


TIME_ROWS=("x","adapt","p","alpha","P","F","i","r","W","T","X","C","real_C",
           "demand","investment","service","strain","rent","bank_income",
           "sales_rate","loss_rate","distributions","capital_calls")


def run_path(h, length, start, months, s, *, keep=False, dates=(), initial_n=1.,
             stop_gap=None,observer=None,control=None,deposit=1.,smooth=0.,accounts=None):
    """Calculate the chronological ledger. Stop, never fill, after a failed step."""
    h.verify()
    check(all(isinstance(x,int) and x>=0 for x in (length,start,months,s)))
    check(s>0 and months>=start+length and 0<initial_n<=1)
    d=1/(12*s)
    check(0<=deposit<=1 and smooth>=0)
    b,G,k=h.b,h.G,h.k
    step=-expm1(-d/smooth) if smooth>0 else 1.
    r_lag=h.r0
    f=h.foreign
    a=1-f
    r0,i0=h.r0,h.i0
    c=r0-i0*(1-k)-h.m
    u=r0*b*h.rent_ratio
    base_cons=1-r0*b
    O0=1/h.alpha-base_cons
    n=initial_n
    K=(k+h.initial)*b*n
    D=G+b*n-K
    DW,DH,DF=0.,a*D,f*D
    J=VH=VF=z=0.
    wage_lag=deque([(1.,0.)]*s,maxlen=s)
    n_lag=deque([n]*(12*s),maxlen=12*s)
    p_old,P_old=1.,h.P0
    flows=[]
    marks=[]
    keys=("area","overhang","loss","discount","nominal_loss","wage_loss",
          "owner_demand","real_owner","service","interest","rent","investment",
          "resale","settlements","cures","loss_sales","writeoff","distributions",
          "calls","bank_income","bill_total","transfers","interest_levy","paid",
          "base_loss","sales_extra","price_benefit","foreign_wedge")
    sums={key:0. for key in keys}
    peak_gap=max(0.,k*n-K/b)
    min_cap=K/(b*n)
    peak_r=r0
    peak_T=max_peak_loss=peak_principal=0.
    min_cash=DH
    cap_date=-1.
    error=0.
    failure="ok"
    total_steps=months*s
    call=0.
    for j in range(total_steps):
        t=(j+1)/s
        x,gap,z=ramp(j,length,start,s,h.speed,z)
        p=1-h.price*x
        alpha=h.alpha-h.transient*gap-h.permanent*x
        check(p>0 and 0<alpha<1)
        lag,Tlag=wage_lag[0]
        last_year=n_lag[0]-n
        bad=max(0.,1-lag)
        i=i0 if h.policy=="fixed" else (
            max(0.,i0-.20*bad) if h.policy=="ease" else i0+.02*x)
        jrate=i if deposit==1 else i0+deposit*(i-i0)
        L=b*n
        g=k-K/L
        r=clip(r0+h.beta*(i-i0)+h.rho*max(0.,g),0.,.14)
        if smooth>0:
            r=r_lag+step*(r-r_lag)
            r_lag=r
        T=min(h.transfer*bad,max(0.,h.cap-J)/d)
        issue=T*d
        J1=J+issue
        if h.cap>0 and J1>=h.cap-1e-12 and cap_date<0:
            cap_date=t
        tax=i*(G+J)
        P=h.P0*max(.25,1-h.vx*x-h.vw*bad-h.vq*last_year)
        F=h.bid*P
        strain=max(0.,p*h.minimum+b*r-lag-Tlag)
        rate=h.mu*(strain**2/.05 if h.quadratic else strain)
        if h.gate and F>=b:
            rate=0.
        q=-expm1(-d*rate)
        sold=n*q
        n1=n-sold
        L1=n1*b
        rent=u*(1-n1)
        service=r*L1
        O=O0*(p**(1-h.elasticity))*(1-h.wealth*max(0.,1-P/h.P0))
        IH=a*h.invest*x
        IF=f*h.home_share*h.invest*x
        I=IH+IF
        X=(O+I+T+jrate*DW-service-rent)/(1-alpha)
        W=alpha*X
        C=W+T+jrate*DW-service-rent
        real_C=C/p
        gain=max(F-b,0.)
        ell=max(0.,b-F)/b
        lost=ell*b*sold
        income=service+i*G-jrate*D-c*L
        pre=K+income*d-lost
        div=max(0.,pre-k*L1)
        call=max(0.,k*L1-pre) if h.recap else 0.
        K1=pre-div+call
        D1=G+L1-K1
        A=X-W+rent+c*L+i*J-tax-O
        net=d*A+div-call-F*sold-issue
        DH1=DH*(1+jrate*d)+a*net-d*IH
        DF1=DF*(1+jrate*d)+f*net-d*IF
        DW1=DW+sold*gain
        VH1=VH*(1-.10*d)+IH*d/p
        VF1=VF*(1-.10*d)+IF*d/p
        # Independent capital formula, settlement balance, private and public
        # stock accounting, foreign deposit rule, wealth valuation and cash.
        B=g*(1+jrate*d)+d*((jrate-i0)*(1-k)-(r-r0)-h.m+(jrate-i)*G/L)+(ell-k+d*r)*q
        V=VH1+VF1
        resident=DW1+n1*(P-b)
        home=DH1+a*(K1+J1+(1-n1)*P)+p*VH1
        abroad=DF1+f*(K1+J1+(1-n1)*P)+p*VF1
        worth=resident+home+abroad-G-J1
        old_worth=P_old+p_old*(VH+VF)
        cash=DF-f*(D-DW)
        cash1=DF1-f*(D1-DW1)
        dflow=d*f*a*(1-h.home_share)*h.invest*x
        foreign_fin=DF1-DF+f*(K1-K+issue)
        foreign_flow=d*(f*(X-W+rent+service-jrate*D-O)+jrate*DF-IF)-f*max(F,b)*sold
        error=max(error,abs(X-C-O-I),abs(F*sold-min(b,F)*sold-gain*sold),
            abs(K1-(k*L1-L*max(0.,B)+call)),abs(k*L1-pre-L*B),
            abs(DH1+DF1+DW1-D1),abs(D1-D-(div-call-d*income-sold*min(F,b))),
            abs(J1-J-d*(T+i*(G+J)-tax)),abs(worth-P-p*V),
            abs(worth-old_worth-(P-P_old)-(p-p_old)*(VH+VF)-d*(I-.10*p*(VH+VF))),
            abs(cash1-(1+d*jrate)*cash-dflow),abs(foreign_fin-foreign_flow))
        check(error<=TOL,f"ledger mismatch {error} at month {t}")
        check(0<=q<1 and 0<n1<=n and -TOL<=J1<=h.cap+TOL)
        if min(W,C,O,X,P)<0:
            failure="nonpositive_goods"
        elif K1<=0:
            failure="capital"
        elif min(DH1,DF1,DW1)<-TOL:
            failure="deposits"
        elif n1<1e-12:
            failure="book"
        elif stop_gap is not None and k-K1/L1>=stop_gap:
            failure="cutoff"
        reference=base_cons if control is None else control[j]
        lost_C=reference-real_C
        sums["area"]+=x*d
        sums["overhang"]+=gap*d
        sums["loss"]+=lost_C*d
        sums["discount"]+=lost_C*exp(-.03*(j+.5)*d)*d
        sums["nominal_loss"]+=(reference-C)*d
        sums["wage_loss"]+=(1-W)*d
        sums["owner_demand"]+=(O+I)*d
        sums["real_owner"]+=(O+I)*d/p
        sums["investment"]+=I*d
        sums["service"]+=(service+rent)*d
        sums["interest"]+=service*d
        sums["rent"]+=rent*d
        sums["resale"]+=F*sold
        sums["settlements"]+=sold
        sums["cures"]+=sold*int(F>=b)
        sums["loss_sales"]+=sold*int(F<b)
        sums["writeoff"]+=lost/b
        sums["distributions"]+=div
        sums["calls"]+=call
        sums["bank_income"]+=income*d
        sums["bill_total"]+=r*d
        sums["transfers"]+=T*d
        sums["interest_levy"]+=tax*d
        sums["paid"]+=jrate*D*d
        sums["base_loss"]+=(base_cons-real_C)*d
        sums["sales_extra"]+=(X-1/h.alpha)*d
        sums["price_benefit"]+=(C/p-C)*d
        sums["foreign_wedge"]+=dflow
        end_gap=k*n1-K1/b
        peak_gap=max(peak_gap,end_gap)
        peak_T=max(peak_T,T)
        peak_r=max(peak_r,r)
        min_cap=min(min_cap,K1/L1)
        min_cash=min(min_cash,DH1)
        max_peak_loss=max(max_peak_loss,lost_C)
        peak_principal=max(peak_principal,lost/(d*b))
        if accounts:
            accounts(j,DH1,DF1,DW1,K1,L1,J1,issue,div,call)
        if observer:
            observer(j,n1,K1,d,q,g,W,T,i,r,real_C,pre,call)
        if keep:
            if j%s==0:
                monthly=[0.]*len(TIME_ROWS)
            vals=(x,gap,p,alpha,P,F,i,r,W,T,X,C,real_C,O+I,I,service,
                  strain,rent,income,sold/d,lost/d,div/d,call/d)
            for pos,v in enumerate(vals):
                monthly[pos]+=v/s
            if (j+1)%s==0 or failure!="ok":
                count=1+(j%s)
                flows.append(dict(month=t,**dict(zip(TIME_ROWS,[v*s/count for v in monthly])),
                              n=n1,K=K1,J=J1,gap=end_gap,ratio=K1/L1,
                              DW=DW1,DH=DH1,DF=DF1,VH=VH1,VF=VF1,
                              worker=resident,home=home,abroad=abroad,wealth=worth,
                              cum_loss=sums["loss"],writeoff=sums["writeoff"],
                              status=failure))
        if t in dates:
            marks.append(dict(month=t,real_C=real_C,W=W,spread=r-r0,n=n1,J=J1,
                              ratio=K1/L1,gap=end_gap,cum_loss=sums["loss"],
                              writeoff=sums["writeoff"],peak_gap=peak_gap))
        wage_lag.append((W,T))
        n_lag.append(n)
        K,D,DH,DF,DW=K1,D1,DH1,DF1,DW1
        n,J,VH,VF=n1,J1,VH1,VF1
        p_old,P_old=p,P
        if failure!="ok":
            break
    same(initial_n-n,sums["settlements"])
    same(sums["transfers"],J)
    same(sums["cures"]+sums["loss_sales"],sums["settlements"])
    same(sums["nominal_loss"]-sums["price_benefit"],sums["loss"])
    if failure=="ok" and length>0:
        same(sums["area"],(months-start-.5*length)/12)
        same(sums["overhang"]*h.speed,1-z)
    return dict(status=failure,observed=t,end_n=n,end_gap=end_gap,peak_gap=peak_gap,
                min_ratio=min_cap,peak_r=peak_r,peak_T=peak_T,cap_date=cap_date,
                peak_worker=max_peak_loss,peak_charge=peak_principal,
                end_K=K,end_J=J,end_DH=DH,end_DF=DF,end_DW=DW,min_DH=min_cash,
                end_VH=VH,end_VF=VF,end_P=P,end_p=p,end_imbalance=cash1,
                end_worker=resident,end_home=home,end_foreign=abroad,
                error=error,**sums),flows,marks

