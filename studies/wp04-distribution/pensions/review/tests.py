"""Synthetic checks with no article outcome assumptions."""
from itertools import product
from fractions import Fraction as F
from common import units
from network import TYPES, VISIBLE, ISSUER, PRICED, allocate, cutoff, fractional
from withdrawal import (maximum,cash,responses,bounds,restrictions,BOUNDS,
                        CHANGES)


def cash_tests():
    assert [maximum(F(x)) for x in (0,19,35,36,350,351,900,1500,1700)]==[
        0,19,35,35,35,F("35.1"),90,150,150]
    assert cash(F(350),0)==cash(F(350),-1)==35
    assert cash(F(350),1)==F("17.5")
    up=responses(F(350),F("1.01"),0)
    assert up==dict(maximum=F(".35"),early=F("-17.325"),fixed=0,fixed_early=0)
    down=responses(F(350),F(".99"),1)
    assert down==dict(maximum=0,early=F("17.5"),fixed=0,fixed_early=F("17.5"))
    cross=responses(F(350)/F("1.01"),F("1.01"),1)
    assert cross==dict(maximum=0,early=F("-17.5"),fixed=0,fixed_early=0)
    v=bounds(BOUNDS["350to1500"],F("1.01"))
    z=bounds(BOUNDS["350to1500"],F("1.01"),True)
    assert v["early"][0]==0 and z["early"][0]==F("-17.325")
    for d in CHANGES:
        q=1+d
        for band,interval in BOUNDS.items():
            lo,hi=interval
            if hi is None:
                hi=lo+2600
            broad=bounds(interval,q)
            closed=bounds(interval,q,True)
            for k in broad:
                assert closed[k][0]<=broad[k][0]<=broad[k][1]<=closed[k][1]
            for i in range(1,100):
                b=lo+(hi-lo)*i/100
                delta=responses(b,q,0)
                assert delta["fixed"]==min(0,delta["maximum"])
                assert delta["fixed_early"]==(delta["early"] if d<0 else 0)
                for k,z in delta.items():
                    assert broad[k][0]<=z<=broad[k][1]
                    a,c=broad["relative_"+k]
                    assert a<=z/maximum(b)<=c
    row={"n":"5","median_pct":"25"}
    limits=restrictions("35to350",row,F("1.01"))
    assert limits["early"]==(-7,0) and limits["maximum"]==(0,F(".14"))
    for d in CHANGES:
        raw=bounds(BOUNDS["35to350"],1+d)
        med=restrictions("35to350",row,1+d)
        assert all(raw[k][0]<=med[k][0]<=med[k][1]<=raw[k][1] for k in med)


def network_tests():
    x={j:F(1) for j in VISIBLE}
    x["VUG"]=F(2)
    mass=[j for j,n in x.items() for _ in range(int(n))]
    wt={"VUG":F(2,13),"VOO":F(1,12),"IVV":F(1,9)}
    room=dict(zip(TYPES,[F(1),F(1),F(2),F(1),F(1)]))
    base={t:F(2) for t in TYPES}
    for by in ("single","group"):
        for rate in (None,F(1,2),F(1)):
            values=[]
            families=[j if by=="single" else ISSUER[j] for j in mass]
            for roles in product(TYPES,repeat=len(mass)):
                if any(roles.count(t)>room[t] for t in TYPES):
                    continue
                loads=list(zip(families,roles))
                if rate and any(loads.count((g,t))>rate*base[t] for g,t in loads):
                    continue
                values.append(sum(wt.get(j,0) for j,t in zip(mass,roles) if t in "CDE"))
            assert values
            for upper,expected in [(False,min(values)),(True,max(values))]:
                result,assignment,gap=allocate(x,wt,room,base,by,rate,upper=upper)
                assert result==expected and assignment and not gap
                if rate is None:
                    assert result==fractional(x,wt,room,upper=upper)
    for by in ("single","group"):
        for mode in ("free","all","none"):
            k,(items,closed,amount,factor)=cutoff(x,room,base,by,mode)
            if mode=="none":
                assert k is None and factor==0 and amount>0
                assert allocate(x,wt,room,base,by,None,force=mode)[2]==2
            else:
                assert k is not None and k==amount/factor and k>0
                assert allocate(x,wt,room,base,by,k,force=mode)[2]==0
                assert allocate(x,wt,room,base,by,k-F(1,100),force=mode)[2]>0
    c={t:F(0) for t in TYPES}
    c["A"]=5
    assert cutoff(x,c,base,"group","all")[0] is None
    assert cutoff(x,c,base,"group","free")[0]==2
    assert cutoff(x,c,base,"single","free")[0]==1


def tests():
    assert units(F(-1,7))=="-0.142857142857" and units(F(15,1000),2)=="0.02"
    assert units(F(125,1000),2)=="0.12" and units(None)==""
    cash_tests()
    network_tests()


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    tests()
    print("Synthetic tests passed.")
