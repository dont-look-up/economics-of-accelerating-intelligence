"""Minimum mass of retirement postings in portfolios with any traced ETF."""
from bisect import bisect_left
from fractions import Fraction as F
from math import ceil
from common import CORE, TYPES, PCT, panel, require
from joint import BASE, place


def subset_sums(items):
    result = [(0,0,())]
    for key, (capacity, cost) in items:
        result += [(n+capacity, value+cost, (*group,key)) for n,value,group in result]
    return result


def min_cost(items, lower):
    """Exact meet in the middle for the one-resource relaxation."""
    roster = list(items.items())
    right = sorted(subset_sums(roster[len(roster)//2:]))
    caps = [q[0] for q in right]
    best = [None]*len(caps)
    for i in range(len(caps)-1,-1,-1):
        q = right[i][1:]
        best[i] = min(q, best[i+1]) if i+1<len(caps) else q
    winners = []
    for c, loss, mask in subset_sums(roster[:len(roster)//2]):
        i = bisect_left(caps, lower-c)
        if i<len(caps):
            cost, chosen = best[i]
            winners.append((loss+cost, (*mask,*chosen)))
    return min(winners)


def branch(items, lower):
    """Independent exact branch and bound with a fractional knapsack bound."""
    entries = sorted(items.values(),key=lambda q:F(q[1],q[0]))
    avail = [0]
    for quantity, cost in reversed(entries):
        avail.append(avail[-1]+quantity)
    best = sum(w for _,w in entries)+1

    def search(i, needed, spent):
        nonlocal best
        if needed <= 0:
            best = min(best, spent)
            return
        if spent >= best or avail[len(entries)-i] < needed:
            return
        floor, rest = spent, needed
        for q,v in entries[i:]:
            if rest<=q:
                floor += (v*rest+q-1)//q
                break
            floor, rest = floor+v, rest-q
        if floor >= best:
            return
        q,v = entries[i]
        search(i+1,needed-q,spent+v)
        search(i+1,needed,spent)

    search(0, lower, 0)
    return best


def stress_gap(p, all_clp, uno, ledger, out):
    """Keep negative slacks by type. A single common conversion must
    satisfy all type capacity inequalities at once.
    """
    def room(r):
        return sum(int(r[k]) for k in ('foreign_equity','foreign_excess',
                                       'loan','loan_excess'))
    for width,extra in [(0,F()),(1,F()),(1,5*PCT)]:
        scale = F(all_clp-1000*width, p['total']+width)*(1-extra)
        deficits = {}
        fx = []
        for t in TYPES:
            cap = uno[t]+1000*width+sum(room(r)+4*width
                       for (_,z),r in ledger.items() if z==t)
            demand = p['c'][t]-width
            deficits[t] = max(F(),demand-cap/scale)
            fx.append(F(cap,demand)/1000)
            out.add('scope_fit','width lower_fx_pct type min_etf_mn max_room_mn '
                    'shortfall_mn min_rate max_rate_for_fit',
                    width,100*extra,t,demand,cap/scale,deficits[t],scale/1000,fx[-1])
        out.add('scope_gap','width lower_fx_pct gap_mn tightest_rate '
                'extra_pct_cut_in_applied_scale_for_no_gap',width,100*extra,
                sum(deficits.values()),min(fx),100*(1-1000*min(fx)/scale))


def run(snapshots, out):
    p = snapshots[BASE]
    m = panel('../extra/months', 'month', 'manager')
    all_clp = 1000*int(m[BASE,'All']['total'])
    factor = F(all_clp,p['total'])
    uno = {t:1000*int(m[BASE,'Uno'][t]) for t in TYPES}
    def ledger(name):
        return {(r['manager'],r['fund']):r for r in panel('../extra/'+name,
                'period_end','manager','fund').values() if r['period_end']==BASE}
    book, debits = ledger('fundassets'), ledger('fundflows')
    target = {i:int(r['programmed']) for i,r in debits.items()}
    total = sum(target.values())
    assets = {i:int(r['total_assets']) for i,r in book.items()}
    gross = {i:n/factor for i,n in assets.items()}
    gross.update({('Uno',t):n/factor for t,n in uno.items()})
    c, x, a = p['c'], p['x'], p['a']
    stress_gap(p, all_clp, uno, book, out)
    for cap in (F(),5*PCT):
        # Place ETFs proportional to type ETFA and manager gross within type.
        # A strictly positive entry everywhere reaches the full support mass.
        for t in TYPES:
            h = sum(v for i,v in gross.items() if i[1]==t)
            require(0<c[t]<=h, 'Uniform witness')
            for j in x:
                ratio = x[j]*c[t]/(sum(c.values())*h)
                require(ratio>0 and (not cap or ratio<=cap), 'Positive witness')
        for width in (0,1):
            # Favour the contrary hypothesis at every display edge. The outer
            # cover bound at width 1 need not be simultaneously attainable.
            scale = F(all_clp-width*1000,p['total']+width)
            required = max(sum(x[j]-width for j in a),
                           (max(x[j] for j in a)-width)/cap if cap else F())
            lower = ceil(scale*required)-sum(uno.values())-len(uno)*1000*width
            items = {i:(assets[i]+width, target[i]-width) for i in assets}
            value, chosen = min_cost(items,lower)
            require(branch(items,lower)==value,'Independent subset search')
            mass = F(value,total+len(target)*width)
            cert = None
            if width == 0:
                # All cost coefficients outside the chosen support positive.
                # A zero solution is a witness that the lower bound is sharp.
                excluded = {i:F(1) for i in assets if i not in chosen}
                obj, z, remaining = place(x,a,c,gross,gross,cap,excluded,'min')
                cert = obj == 0
                if cert:
                    active = {i for i in assets if any(z[i,j] for j in a)}
                    require(active==set(chosen),'Inactive members of minimum')
                    for i in gross:
                        out.add('touch_witness','cap manager type debits_if_reported_k '
                                + ' '.join(x) + ' other',cap,*i,target.get(i),
                                *(str(z[i,j]) for j in x),str(remaining[i]))
                cde = {i:F(1) for i in assets if i[1] in 'CDE'}
                val = place(x,a,c,gross,gross,cap,cde,'min')[0]
                out.add('touch_cde','cap identified_cde_min_mn zero_possible',
                        cap,val,val==0)
            out.add('touch','cap width min_h_mn min_reporter_k cost_k denominator_k '
                    'necessary_share_pct count restricted_feasible max_share_pct cells',
                    cap,width,required,lower,value,total+len(target)*width,100*mass,
                    len(chosen),cert,100 if not width else None,
                    ' '.join(m+'_'+t for m,t in chosen))


def self_test():
    # Tied costs, a dominated item and a case where greedy choice is suboptimal.
    items = {i:v for i,v in enumerate([(4,3),(3,3),(3,3),(1,2),(5,4)])}
    for n in range(17):
        exact = min(w for h,w,g in subset_sums(list(items.items())) if h>=n)
        require(exact == min_cost(items,n)[0] == branch(items,n),'Cover test')
