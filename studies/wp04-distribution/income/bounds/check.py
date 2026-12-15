"""Independent exact WP04 assignment audit. No study imports or external dependencies."""
from fractions import Fraction as F
from itertools import permutations,product
from functools import lru_cache
from collections import Counter

def require(test,detail):
    if not test:
        raise AssertionError(detail)

def quantile(values,p=F(1,2)):
    n=len(values)
    return sorted(values)[(p.numerator*n-1)//p.denominator]

def mid(values):
    v=sorted(values)
    return F(v[(len(v)-1)//2]+v[len(v)//2],2)

def assigned(m,p):
    return tuple(row[j] for row,j in zip(m,p,strict=True))

def names(p):
    return ''.join(str(j+1) for j in p)

@lru_cache(None)
def dual_possible(support,n,t):
    """Dual of max high-hit count subject to low hits >= t = n times p."""
    T,D=t.numerator,t.denominator
    if max(a for a,b in support)*D<T:return False
    # The convex piecewise-linear dual on lambda>=0 reaches its minimum
    # at 0 or a crossing of two affine pieces. Slopes use integer counts.
    for num in range(n+1):
        for den in range(1,n+1):
            if max(den*D*b+num*(D*a-T) for a,b in support) <= den*(D*n-T):
                return False
    return True

def dual_bound(x,y,p):
    n=len(x)
    orders=list(permutations(range(n)))
    u={v:[sum(w<=v for w in assigned(x,o)) for o in orders] for v in set(sum(x,()))}
    v={z:[sum(w>=z for w in assigned(y,o)) for o in orders] for z in set(sum(y,()))}
    best=F(0)
    for old,after in product(u,v):
        support=frozenset(zip(u[old],v[after]))
        target=n*p
        feasible=dual_possible(support,n,target)
        direct=any(a>=target and b>n-target for a,b in support)
        require(feasible==direct,('interior threshold',old,after,p))
        if feasible: best=max(best,after/old)
    return best,len(u)*len(v)

def tables(markup,payout):
    labor=[F(x,100) for x in (8,13,19,25,35)]
    direct=[F(x,100) for x in (0,0,3,7,90)]
    pension=[F(x,100) for x in (0,5,15,30,50)]
    cash=[F(2,5)*(d+payout*s) for d,s in zip(direct,pension)]
    wage=F(4,5); wage1=F(21,50); imports=F(13,100)
    p=(wage1+imports)*markup
    x=tuple(tuple(l*wage+z*(1-wage) for z in cash) for l in labor)
    y=tuple(tuple(l*wage1+z*(p-wage1-imports) for z in cash) for l in labor)
    # Separate direct and deferred claims. Precompute all 125 possible cells.
    pair={}
    for i,d,s in product(range(5),set(direct),pension):
        z=F(2,5)*(d+payout*s)
        pair[i,d,s]=(labor[i]*wage+z*(1-wage),labor[i]*wage1+z*(p-wage1-imports))
    sep=[]
    for a,b in product(set(permutations(direct)),permutations(pension)):
        tx,ty=zip(*(pair[i,d,s] for i,(d,s) in enumerate(zip(a,b))))
        sep.append(quantile(ty)/quantile(tx))
    require(len(sep)==7200,'separate list count')
    return x,y,p,min(sep),max(sep)

def ratio_audit():
    printed=[
        (F(1041,1760),'15234',F(1041,1760)),
        (F(941,1520),'52134',F(941,1520)),
        (F(553,880),'51234',F(553,880)),
        (F(1127,1520),'51243',F(1127,1520)),
        (F(1259,1520),'52143',F(1347,1520)),
        (F(1457,1760),'51243',F(207,200))]
    cases=[]
    signs=Counter()
    for (m,l),(hi,witness,separate) in zip(product((F(5,4),F(3,2)),(0,F(2,5),1)),printed,strict=True):
        x,y,price,sep_lo,sep_hi=tables(m,l)
        pure={names(o):quantile(assigned(y,o))/quantile(assigned(x,o))
              for o in permutations(range(5))}
        require(min(pure.values())==pure['23145']==sep_lo==F(21,40),'lower')
        require(max(pure.values())==pure[witness]==hi and sep_hi==separate,'upper')
        checked=0
        for tau in (F(1,2),F(3,5)):
            upper,num=dual_bound(x,y,tau)
            lower_inv,num2=dual_bound(y,x,tau)
            require(upper==hi and 1/lower_inv==F(21,40),'fractional endpoint mismatch')
            checked+=num+num2
        cases.append(dict(markup=str(m),payout=str(l),lower='21/40',upper=str(hi),
                          witness=witness,separate_upper=str(separate),threshold_checks=checked))
        for b,e in product((F(1,20),F(3,20),F(7,20)),(1,F(3,2),2)):
            cash0=F(4,5)+F(2,5)*(1+l)*F(1,5)
            cash1=F(21,50)+F(2,5)*(1+l)*(price-F(11,20))
            for market,factor in [('total',1),('foreign',(1-b*cash0)/(1-b*cash1/price))]:
                for kind,cap in [('paired',hi),('separate',separate)]:
                    target=price**int((e+b)*20)
                    low=(factor*F(21,40))**20-target
                    high=(factor*cap)**20-target
                    require(low and high,'zero endpoint')
                    code='negative' if high<0 else 'positive' if low>0 else 'both'
                    signs[market,kind,code]+=1
    print('markup,payout,lower,upper,witness,separate_upper,threshold_checks')
    for row in cases:print(','.join(str(x) for x in row.values()))
    print('market,portfolio,all_negative,both_signs,all_positive')
    for (market,kind),expected in zip(product(('total','foreign'),('paired','separate')),
                                 [(11,31,12),(11,31,12),(18,27,9),(15,30,9)],strict=True):
        counts=tuple(signs[market,kind,code] for code in ('negative','both','positive'))
        require(counts==expected,'class counts')
        print(market,kind,*counts,sep=',')

def boundary_tests():
    def case(label,x,y,mix,expected,old=quantile,new=quantile,allowed=None):
        n=len(x)
        mapping={names(p):p for p in permutations(range(n))}
        orders=[mapping[i] for i in allowed] if allowed else list(mapping.values())
        def score(px,py):
            a,b=old(px),new(py)
            return (F(b,a),b-a)
        pure=[score(assigned(x,p),assigned(y,p)) for p in orders]
        mixed=[sum((assigned(matrix,mapping[i])*count for i,count in mix),()) for matrix in (x,y)]
        ratio,difference=score(*mixed)
        result=(max(a for a,b in pure),ratio)
        require(result==expected,(label,result,expected))
        print(label,*result,max(b for a,b in pure),difference,sep=',')
    def binary(aa,hh):
        x=tuple(tuple(2-int(c) for c in r) for r in aa)
        y=tuple(tuple(1+int(c) for c in r) for r in hh)
        return x,y
    print('case,pure_ratio,mixed_ratio,pure_difference,mixed_difference')
    case('paper_appendix',*binary(['001','010','100'],['000','001','100']),
         [('231',3),('321',1)],(1,2))
    case('row_specific_orders',*binary(['000','100','001'],['100','010','111']),
         [('123',1),('213',2)],(1,2))
    x=tuple(tuple(2*(i+j) for j in (1,2,3)) for i in (1,2,3))
    y=tuple(tuple(3+i+j for j in (3,2,1)) for i in (1,3,2))
    case('both_ranks_change',x,y,[('132',1),('213',2)],(1,F(7,6)))
    case('excluded_cells',*binary(['111','110','100'],['000','001','111']),
         [('132',3),('321',1)],(1,2),allowed=('132','321'))
    x=y=((2,3),(3,4))
    case('different_levels',x,y,[('12',1),('21',1)],(1,F(3,2)),
         old=lambda z:quantile(z,F(1,4)))
    x,y=(tuple(tuple(1+i+k*j for j in (0,0,1,3)) for i in (0,0,0,2)) for k in (1,2))
    case('midpoint_convention',x,y,[('1234',1),('1342',1)],(F(4,3),F(3,2)),old=mid,new=mid)
    mask=['11111','11111','10000','00000','00000']
    x=tuple(tuple(2-int(c) for c in row) for row in mask)
    mix=assigned(x,(0,1,2,3,4))+assigned(x,(1,2,0,3,4))
    require(quantile(mix)==1 and quantile(mix,F(3,5))==2,'wrong five-group tie')
    # x=y gives ratio 1 even though an erroneous weak high-tail check would accept 2.
    require(mix.count(1)==mix.count(2)==5,'mass tie')
    # Equal but nonuniform margins on two types. Identity is the sole pure type permutation.
    x=((1,2),(4,5)); y=((1,3),(4,6))
    matrices=(((3,0),(0,2)),((1,2),(2,0)))
    ratios=[]
    for m in matrices:
        a,b=[quantile(tuple(z[i][j] for i,j in product(range(2),repeat=2)
                            for _ in range(m[i][j]))) for z in (x,y)]
        ratios.append(F(b,a))
    require(ratios==[1,F(3,2)],'unequal-mass example')
    print('unequal_type_masses,1,3/2,0,1')
    print('five-group tie: q(1/2)=1 and q(3/5)=2 under a single split assignment')
    # Under a split, the minimum, the 20th percentile and the bottom-fifth mean can all differ.
    values=[]
    for a in (1,2):
        table=tuple(tuple(a*i+j for j in range(1,6)) for i in range(1,6))
        view=sorted(assigned(table,(0,1,2,3,4))+assigned(table,(1,0,2,3,4)))
        values.append((view[0],quantile(view,F(1,5)),F(sum(view[:2]),2)))
    require(values==[(2,3,F(5,2)),(3,4,F(7,2))],'fractional bottom band')
    print('minimum 2 to 3, q20 3 to 4, bottom fifth mean 5/2 to 7/2')

if __name__=='__main__':
    ratio_audit()
    boundary_tests()
