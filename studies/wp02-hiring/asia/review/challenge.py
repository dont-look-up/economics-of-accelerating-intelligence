"""WP02-A, supplemental checks. Run via verify.py.

Exact rational arithmetic on counts and shares. Further assumptions in review.md.
"""
from math import ceil
from independent import HALF, F, need, read, tab, jp_data

AGES = ("15", "20", "25")


def group(row, field):
    return tuple(row[field+"_"+i] for i in AGES)


def extremum(base, final, available, maximize):
    """Transport a given mass under fixed stratum rates in [0,1]."""
    need(0 <= available <= sum(base) and min(*base,*final)>0, "packing domain")
    items = sorted(((f/b,b) for b,f in zip(base,final)),reverse=maximize)
    total = F(0)
    for ratio,cap in items:
        taken = min(cap,available)
        total += taken*ratio
        available -= taken
    need(available==0,"packing infeasible")
    return total


def age(rows, inputs, tables):
    cells = {int(q["may"]):q for q in read(inputs/"kr_five_year.csv")}
    check, robust = [], []
    for base in (2022,2025):
        for a,b in ((base,2026),(2026,base)):
            p,q = group(cells[a],"G"),group(cells[b],"G")
            g,h,n,m = rows[a]["G"],rows[b]["G"],rows[a]["N"],rows[b]["N"]
            need(abs(sum(p)-g)<=2 and abs(sum(q)-h)<=2,"age G totals")
            for label,d,e in (("printed",g,h),("cells",sum(p),sum(q))):
                shares0, shares1 = ([x/sum(r) for x in r] for r in (p,q))
                limits=[extremum(shares0,shares1,n/d,v) for v in (False,True)]
                check.append([a,b,label,100*n/d,100*m/e,*[100*z for z in limits]])
            # Upper bound for a forward projection, lower bound for reverse.
            forward = (b == 2026)
            inc = HALF if forward else -HALF
            outward = extremum([x-inc for x in p],[y+inc for y in q],
                               n+inc,forward)
            gap = m-inc-outward if forward else outward-(m-inc)
            need(gap>0,"data no longer reject an invariant broad-age schedule")
            robust.append([a,b,"upper" if forward else "lower",outward,m-inc,
                           100*gap/(h+HALF)])
    tab(tables,"age_profile_restriction",
        "base target denominator base_pct target_pct invariant_min invariant_max",check)
    tab(tables,"age_relaxation",
        "base target projected_limit projected_count target_limit_count within_lower_pp",robust)


def revision(inputs,tables):
    tests=[]
    for v in (2025,2026):
        s,loss,ann,m,totals = jp_data(inputs,v)
        a,b = 2022,2024
        i,j = s[a][0],s[b][0]
        e,f = (sum(s[y])-ann[y] for y in (a,b))
        def interval(y):
            # Hold the nearest later cumulative counts. All successive
            # increments are then fixed and nonnegative. If h=1 is final,
            # keep its known split.
            x,z=loss[y,min(2,m[y])]
            return max(F(0),ann[y]-z), min(x,ann[y])
        (l,r),(t,w) = interval(a),interval(b)
        def gap(x,y):
            return 100*((j-y)/(i-x)-(f-j+y)/(e-i+x))
        lo,hi = gap(l,w),gap(r,t)
        # Move to the most adverse corner with only nonnegative revisions.
        x,y = loss[a,1][0], ann[b]-loss[b,1][1]
        need(l<=x<=r and t<=y<=w and x<=ann[a]-loss[a,1][1]
             and y>=loss[b,1][0],"offset-free starting point")
        # Direction alone depends on (j-y)*e-(i-x)*f. Decreasing x by
        # one reduces this by f. Increasing y by one reduces it by e.
        # Here f is larger and there is enough room in 2022 alone.
        excess = (j-y)*e - (i-x)*f
        k = ceil(excess/f)
        need(f>=e>0 and x-k>=l and k>=1 and gap(x-k,y)<=0<gap(x-k+1,y),
             "minimum offset not certified")
        err, = [d for _,yy,h,_,_,d in totals if yy==a and h==2]
        need(err!=0, "expected disagreement at the second cutoff")
        tests.append([v,l,r,t,w,lo,hi,err,k,x-k,y,gap(x-k+1,y),gap(x-k,y)])
    tab(tables,"revision_stress",
        "version I22_lo I22_hi I24_lo I24_hi gap_min gap_max conflict_h2 min_offset I22 I24 gap_one_less gap_at_offset",tests)


def duration(rows,tables):
    """Construct two histories matching the same selected rounded margins.

    Sources, order, units and limitations in review.md. Candidates below are
    mathematical witnesses in tenths of thousands, not microdata or estimates.
    """
    # G E U H N | <6,6..12,<12,12..24,24..36,36+,12+
    candidates = [
        (41746,29624,12122,36066,5680,4566,1902,6468,2386,971,2297,5654),
        (40032,27600,12432,33966,6066,4970,1416,6386,2244,1388,2414,6046)]
    centers = [(457,190,647,239,97,230,565), (497,142,639,224,139,241,605)]
    counts_delta = (-171,-202,31,-210,39,40,-49,-8,-14,42,12,39)
    # Printed E/G, U/G, H/G, N/G and duration shares of U, in 0.1 pp.
    pct = [(710,290,864,136,377,157,534,197,80,189,466),
           (689,311,848,152,400,114,514,181,112,194,486)]
    pct_delta = (-21,21,-16,16,23,-43,-20,-16,32,5,20)
    need(all(abs(b-a-10*c)<5 for a,b,c in zip(*candidates,counts_delta)),
         "count changes")
    need(all(b-a==c for a,b,c in zip(*pct,pct_delta)),"printed rate differences")
    proof=[]
    for idx,cand in enumerate(candidates):
        y = 2025+idx
        center = [rows[y][z] for z in "GEUHN"]+list(centers[idx])
        need(all(abs(10*value-raw)<5 for value,raw in zip(center,cand)),
             "count rounding")
        g,e,u,h,n,lt6,mid,short,c,d,top,long = cand
        need(g==e+u==h+n and short==lt6+mid and long==c+d+top and
             u==short+long,"witness identities")
        denoms = [g]*4+[u]*7
        need(all(abs(1000*raw-q*den)*2<den
                 for raw,q,den in zip(cand[1:],pct[idx],denoms)),"rate rounding")
        # Complete the 2x2 tables. For N, elapsed nonemployment is time
        # since school exit according to the release footnote.
        for overlap in (max(0,n-short),min(n,long)):
            parts=(n-overlap,overlap,short-n+overlap,long-overlap)
            need(min(parts)>=0 and sum(parts)==u,"witness nonnegativity")
            proof.append([y,*[F(z,10) for z in (g,n,u,short,long,*parts)]])
    tab(tables,"duration_witness",
        "may G N U short long N_short N_long X_short X_long",proof)


def build(inputs):
    rows={int(d["may"]):d for d in read(inputs/"kr_15_29.csv")}
    out={}
    age(rows,inputs,out)
    revision(inputs,out)
    duration(rows,out)
    return out
