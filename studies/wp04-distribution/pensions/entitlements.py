"""A dated cash restriction on placements. Entitlement and close can diverge."""
from collections import defaultdict
from datetime import date
from fractions import Fraction as F
from itertools import combinations,product
from math import ceil, floor, lcm

from common import CORE, HALF, PCT, TYPES, panel, read, require
from joint import BASE
from fragility import min_cost
from placement import Network, subsets

MN=10**6


def unit_prices(out):
    # Recover a common cent price from independent investors' dollar reports.
    prices = {}
    rates = panel('../extra/rates','ticker')
    for j,r in rates.items():
        require(r['record']==r['ex'] and
                (date.fromisoformat(BASE)-date.fromisoformat(r['ex'])).days==1 and
                (date.fromisoformat(r['pay'])-date.fromisoformat(BASE)).days==1,'Cash dates')
        marks = [v for v in read('../extra/class_marks') if v['ticker']==j]
        intervals = [tuple((F(v['usd'])+err)/int(v['quantity']) for err in (-HALF,HALF))
                     for v in marks]
        lo, hi = max(a for a,b in intervals),min(b for a,b in intervals)
        cents = ceil(100*lo)
        require(cents==floor(100*hi) and len(marks)>=2,'No unique common cent quote')
        prices[j] = F(cents,100)
        out.add('etf_marks','ticker count min_common max_common unique_cents_rate '
                'distribution payout_over_price_pct',
                j,len(marks),lo,hi,prices[j],F(r['usd']),F(r['usd'])*100/prices[j])
    return prices,rates


def cash(out):
    prices,rates=unit_prices(out)
    items=panel('../extra/entitlements','manager','fund','etf')
    managers = ('Cuprum','Habitat','Modelo','PlanVital')
    require(set(items)==set(product(managers,TYPES,rates)),'Manager coverage')
    fx, = {F(row['fx']) for row in items.values() if row['fx']}
    positions={}
    for width in (0,1):
        floors={}
        for (m,t,j),r in items.items():
            # With width 1 use an entire displayed unit in adverse directions.
            # The cent price is separately sensitised in the placement scenarios.
            usd = (max(F(),F(r['usd'])-width*PCT) if r['usd'] else
                   max(F(),F(r['clp_k'])-width)*1000/(fx+width*PCT))
            q = usd / (F(rates[j]['usd'])+F(width,MN))
            floors[(m,t),j] = q*prices[j]/MN
            out.add('entitlement_floor','width manager type ticker rate_implied_units '
                    'mark_mn',width,m,t,j,q,floors[(m,t),j])
        for j in rates:
            for tag in ('Habitat','AllFour'):
                for group in ('AB','CDE','ABCDE'):
                    focus=[(i,k) for i,k in floors if k==j and i[1] in group and
                           (tag=='AllFour' or i[0]==tag)]
                    out.add('entitlement_amount','width source ticker group sum_mn',
                            width,tag,j,group,sum(floors[z] for z in focus))
        positions[width]=floors
    # For Habitat, reported dollar cents are specific enough to check unit grids.
    for j in rates:
        rate=F(rates[j]['usd'])
        for t in TYPES:
            r=items['Habitat',t,j]
            require(r['date_listed']==rates[j]['pay'],'Dates conflict')
            u=F(r['usd'])
            v=F(r['clp_k'])
            for f in (F(1),F('.90'),F('.85'),F('.70')):
                count = round(u/(rate*f))
                residual = u-count*rate*f
                plausible_lo = ceil((u-PCT/2)/(f*(rate+F(1,2*MN))))
                plausible_hi = floor((u+PCT/2)/(f*(rate-F(1,2*MN))))
                out.add('whole_shares','ticker fund fraction units usd_residual '
                        'cent_fit rounded_rate_fit fx_display_gap_k',
                        j,t,f,count,residual,abs(residual)<=PCT/2,plausible_hi>=plausible_lo,
                        v-u*fx/1000)
    # A common rate must meet all 15 intervals, even allowing US cent rounding.
    for width in (HALF,F(1)):
        possibilities=[]
        for r in items.values():
            if not r['usd']:
                continue
            u,v=F(r['usd']),F(r['clp_k'])
            possibilities.append(((v-width)*1000/(u+PCT/2),(v+width)*1000/(u-PCT/2)))
        lo=max(q[0] for q in possibilities)
        hi=min(q[1] for q in possibilities)
        out.add('cash_fx','width max_lower min_upper common_rate published_rate_works',
                width,lo,hi,lo<=hi,lo<=fx<=hi)
    return positions


class Book:
    def __init__(self,p,cap,gross):
        self.x=p['x']
        self.a=p['a']
        self.c=p['c']
        self.h=gross
        self.u={(i,j):min(g*cap if cap else g,w)
                for i,g in self.h.items() for j,w in self.x.items()}

    def residual(self,lower):
        """Subtract compulsory amounts from all four layers of capacity."""
        x,c,h,u = self.x.copy(),self.c.copy(),self.h.copy(),self.u.copy()
        for (i,j),q in lower.items():
            x[j]-=q
            c[i[1]]-=q
            h[i]-=q
            u[i,j]-=q
        if min(*x.values(),*c.values(),*h.values(),*u.values())<0:
            return None
        return x,c,h,u

    def bound(self, floors):
        """Necessary restrictions from individual arcs. A full assignment
        at the tightest constraint makes the bound sharp. If a network cut
        binds earlier, intersect each violated linear inequality exactly.
        """
        lower=defaultdict(F,floors)
        choices=[(self.u[i,j]/w, 'cell:'+i[0]+'-'+i[1]+'-'+j)
                 for (i,j),w in floors.items() if w]
        for kind,nodes in [('etf',self.x),('manager',self.h),('type',self.c)]:
            for k,capacity in nodes.items():
                used=sum(w for (i,j),w in floors.items()
                         if {'etf':j,'manager':i,'type':i[1]}[kind]==k)
                if used:
                    name='-'.join(k) if isinstance(k,tuple) else k
                    choices.append((capacity/used,kind+':'+name))
        factor,label=min(choices)
        while self.solve({k:w*factor for k,w in floors.items()}, {}, 'min') is None:
            improvements=[]
            for chosen in subsets(tuple(self.x)):
                # At trial factor select the minimum cut inside each type,
                # then hold the cut fixed to recover its exact linear root.
                def active(lines):
                    return min(lines,key=lambda line:line[0]-factor*line[1])
                room=used=F()
                for t in self.c:
                    local=quantity=total=F()
                    for i,g in self.h.items():
                        if i[1]!=t:
                            continue
                        sum_here=sum(lower[i,j] for j in self.x)
                        total+=sum_here
                        a,b=active([(g,sum_here),
                                    (sum(self.u[i,j] for j in chosen),
                                     sum(lower[i,j] for j in chosen))])
                        local+=a
                        quantity+=b
                    a,b=active([(self.c[t],total),(local,quantity)])
                    room+=a
                    used+=b
                margin=room-sum(self.x[j] for j in chosen)
                slope=used-sum(w for (i,j),w in floors.items() if j in chosen)
                if margin<factor*slope:
                    require(margin>=0 and slope>0,'Bad cut')
                    improvements.append((margin/slope,'cut:'+'+'.join(chosen)))
            nxt,label=min(improvements)
            require(nxt<factor,'Cut loop')
            factor=nxt
        require(self.solve({k:w*(factor+F(1,10**10)) for k,w in floors.items()},
                           {},'min') is None,'Limit is slack')
        return factor,label

    def solve(self,lower,coefs,sense):
        residual=self.residual(lower)
        if residual is None:
            return None
        x,c,h,u=residual
        sign=1 if sense=='min' else -1
        prices={(i,j):coefs.get(i,F())*self.a.get(j,F()) for i in h for j in x}
        scale=lcm(*(w.denominator for w in [*x.values(),*c.values(),*h.values(),*u.values()]))
        money=lcm(*(w.denominator for w in prices.values()))
        flow=Network()
        for j,w in x.items():
            flow.arc('origin',j,int(scale*w))
        edges={k:flow.arc(k[1],k[0],int(w*scale),sign*int(money*prices[k]))
               for k,w in u.items()}
        for i,w in h.items():
            flow.arc(i,i[1],int(scale*w))
        for t,w in c.items():
            flow.arc(t,'target',int(scale*w))
        obj=flow.solve('origin','target',int(scale*sum(x.values())))
        if obj is None:
            return None
        z={k:lower.get(k,F())+F(flow.flow(e),scale) for k,e in edges.items()}
        for j,w in self.x.items():
            require(sum(z[i,j] for i in h)==w,'Wrapper')
        rest=self.c.copy()
        spare=defaultdict(F)
        for i in h:
            used=sum(z[i,j] for j in x)
            require(used<=self.h[i],'Cell')
            rest[i[1]]-=used
            spare[i[1]]+=self.h[i]-used
        for t,w in rest.items():
            require(0<=w<=spare[t],'Other ETF completion')
        require(all(0<=lower.get(k,F())<=w<=self.u[k] for k,w in z.items()),'Bounds')
        value=sum(prices[k]*w for k,w in z.items())
        require(value==F(sign*obj,scale*money)+sum(prices[k]*w for k,w in lower.items()),
                'Price objective')
        return value,z


def support(book,lower,weights):
    mandatory={i for (i,j),v in lower.items() if j in book.a and v}
    candidates=set(weights)-mandatory
    def excluded(keep):
        return {i:F(1) for i in candidates-set(keep)}
    pool=[]
    # With all four located managers only ten cells remain optional.
    # For Habitat alone first test the compulsory set before a larger search.
    first=book.solve(lower,excluded(()),'min')
    required=sum(weights[i] for i in mandatory)
    if first[0]==0:
        least=required
    else:
        x,c,h,u=book.residual(lower)
        for subset in subsets(tuple(book.a)):
            # Keeping only this subset, mandatory and nonreporting portfolios
            # can absorb their cell ceilings up to remaining type capacity.
            # Upper-bound extra room by adding each optional cell separately.
            needed=sum(x[j] for j in subset)
            individual={i:min(h[i],sum(u[i,j] for j in subset)) for i in h}
            slack=c.copy()
            for t in c:
                kept=min(c[t],sum(v for i,v in individual.items()
                                  if i[1]==t and i not in candidates))
                needed-=kept
                slack[t]-=kept
            if needed<=0:
                continue
            cash={i:min(slack[i[1]],individual[i]) for i in sorted(candidates)
                  if min(slack[i[1]],individual[i])>0}
            scale=lcm(needed.denominator,*(v.denominator for v in cash.values()))
            mult=lcm(*(w.denominator for w in weights.values()))
            items={i:(int(v*scale),int(weights[i]*mult)) for i,v in cash.items()}
            value,extra=min_cost(items,int(needed*scale))
            pool.append((F(value,mult),extra))
        minimal_support=max(v for v,_ in pool)
        pool=[(v,e) for v,e in pool if v==minimal_support]
        for mass,extra in sorted(pool):
            result=book.solve(lower,excluded(extra),'min')
            if result[0]==0:
                least=required+mass
                break
        else:
            raise AssertionError('Additional search needed for touch set')
    pervasive=lower.copy()
    for i in candidates:
        pervasive[i,'IVV']=F(1,MN)
    full=book.solve(pervasive,{},'min') is not None
    return required,least,full


def run(snapshots,out):
    positions=cash(out)
    p=snapshots[BASE]
    gross,net={},{}
    def ledger(name):
        return {(r['manager'],r['fund']):r for r in panel('../extra/'+name,
                'period_end','manager','fund').values() if r['period_end']==BASE}
    marks=ledger('fundassets')
    statements=ledger('fundflows')
    monthly=panel('../extra/months','month','manager')
    scale=F(monthly[BASE,'All']['total'])*1000/p['total']
    for i,r in marks.items():
        gross[i]=F(r['total_assets'])/scale
        net[i]=F(statements[i]['patrimony'])/scale
    for t in TYPES:
        gross['Uno',t]=F(monthly[BASE,'Uno'][t])*1000/scale
    weights={i:F(r['programmed']) for i,r in statements.items()}
    total=sum(weights.values())
    weights={i:w/total for i,w in weights.items()}
    specs={'gross_bp':{i:10000*w/gross[i] for i,w in weights.items()},
           'net_bp':{i:10000*w/net[i] for i,w in weights.items()},
           'CDE_pct':{i:100/p['gross'] for i in gross if i[1] in 'CDE'}}
    for tag,cap in product(('Habitat','AllFour'),(F(),PCT*5)):
        book=Book(p,cap,gross)
        for width in (0,1):
            floor0={k:v for k,v in positions[width].items()
                    if tag=='AllFour' or k[0][0]==tag}
            factor,reason=book.bound(floor0)
            out.add('entitlement_limit','source cap width maximum_factor binding '
                    'min_common_receipt_if_unchanged',tag,cap,width,factor,reason,1/factor)
            settings = ([(F(),F(1)), (PCT,F(1)),(HALF,F(1)),
                         (F(1),F('.95')),(F(1),F(1)),(F(1),F('1.05'))]
                        if not width else [(F(1),F('.95'))])
            # The floor based on the rounded cash figures and an exact rate is
            # a scenario. The width-one case lets each display move adversely.
            for retain, mark in settings:
                lower={k:v*retain*mark for k,v in floor0.items()}
                feasible=retain*mark<=factor
                if feasible and retain:
                    mass,minimal,full=support(book,lower,weights)
                    out.add('entitlement_touch','source cap width retained price_scale '
                            'named_pct minimum_pct all_possible',
                            tag,cap,width,retain,mark,100*mass,
                            None if minimal is None else 100*minimal,full)
                for measure,cost in specs.items():
                    ends=[]
                    for sense in ('min','max'):
                        result=book.solve(lower,cost,sense)
                        require((result is not None)==feasible,'Factor consistency')
                        if result is None:
                            ends.append(None)
                        else:
                            value,z=result
                            ends.append(value)
                            if retain==1 and mark==1 and tag=='AllFour' and measure=='gross_bp':
                                for i in gross:
                                    out.add('entitlement_witness','cap bound manager type '
                                            + ' '.join(p['x']),cap,sense,*i,
                                            *(str(z[i,j]) for j in p['x']))
                    lo,hi=ends
                    # Translate gross and net levels to adverse NAV premiums.
                    # A common multiplier cancels in the CDE share.
                    if measure!='CDE_pct' and feasible:
                        worst=(lo/F('1.05'),hi/F('.95'))
                    else:
                        worst=(None,None)
                    out.add('entitlement_overlap','source cap width retained price_scale '
                            'measure feasible low high low_with_premium high_with_discount',
                            tag,cap,width,retain,mark,measure,feasible,lo,hi,*worst)


def self_test():
    # Two positions share scarce type room. Test lower/upper flow certificates.
    p=dict(x={'X':F(4),'Y':F(3)},a={'X':F(1),'Y':HALF},c={'A':F(5),'B':F(2)})
    gross={('m','A'):F(6),('n','B'):F(4)}
    b=Book(p,F(),gross)
    f={(('m','A'),'Y'):F(3),(('m','A'),'X'):F(3)}
    lim,reason=b.bound(f)
    require(lim==F(5,6),'Full type')
    # Group cuts can bind before any isolated column or local ceiling.
    p=dict(x={'X':F(5),'Y':F(2)},a={'X':F(1)},c={'A':F(4),'B':F(3)})
    b=Book(p,HALF,{('m','A'):F(8),('n','B'):F(2),('o','B'):F(2)})
    lim,reason=b.bound({(('m','A'),'Y'):F(2)})
    require(lim==HALF and reason.startswith('cut:'),'Joint cut')
