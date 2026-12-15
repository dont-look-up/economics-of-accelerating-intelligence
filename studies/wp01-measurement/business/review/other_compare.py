"""Geographic comparisons outside Canada, including the India supplement."""
from math import comb
from helpers import F,HERE,mean,verify
from compare_tables import lookup,pick
from india_review import contingency

FIRST=HERE/"first"


def india(audit):
    source=lookup(audit.root/"india","counts","variable")
    def count(i,k):
        return int(source[str(i),][k] or 0)
    def base(i,code):
        verify(source[i,]["code"]==code,"India item identifier")
        n=count(i,"valid")
        yes,no,dk,na=[count(i,k) for k in ("code1","code2","dont_know","not_applicable")]
        return n+count(i,"invalid"),n,yes+no,yes,no,dk,na
    audit.test("in_cases",19,"variable code","file_n routed_n known_binary_n yes no dk na",base)
    pairs={"chat_agent":(12,13,19,"chatbot_agent"),"layoff_slow":(76,77,79,"layoff_slowdown")}
    def union(pair,total):
        a,b,dest,_=pairs[pair]
        n=count(a,"valid")
        t=int(total)
        matches=[cells for cells in contingency(n,count(a,"code1"),count(b,"code1")) if n-cells[-1]==t]
        (cells,)=matches
        return *cells,t-count(dest,"valid"),F(100*cells[2],t)
    audit.test("in_union",82,"pair union_n",
               "common left_only right_only outside conditional_route_gap missed_by_left_pct",union)
    routes=lookup(HERE/"india","route","pair discrepancy")
    ties=lookup(HERE/"india","ties","discrepancy")
    def key(label):
        return "free" if label=="none" else label
    audit.test("in_route",8,"pair deviations",
               "min_union max_union min_overlap max_overlap min_missed_pct max_missed_pct",
               lambda p,e:pick(routes[pairs[p][-1],key(e)],
                               "union_min union_max both_min both_max missed_pct_min missed_pct_max"))
    def weight(contrast,e):
        k=key(e)
        route=routes["layoff_slowdown",k]
        if contrast=="slow_over_layoff":
            return ties[k,]["slow_tie_inf"],count(76,"code1"),count(77,"code1"),route["both_min"]
        verify(contrast=="hire_over_union",contrast)
        return ties[k,]["hire_tie_inf"],route["union_max"],count(75,"code1"),0
    audit.test("in_weights",8,"contrast assumption","weight_ratio lower_event upper_event overlap",weight)


def us(audit):
    inc=lookup(FIRST,"us_direction","wave weight horizon")
    audit.test("us_incidence",6,"wave weight period","change_pp balance_pp break_even_ratio",
               lambda *k:pick(inc[k],"change net break_even"))
    bands=lookup(FIRST,"us_precision","weight restriction")
    src=lookup(HERE/"primary","us_direction","paper weight period")
    def precision(w):
        x=bands[w,"additive"]
        s=src["26-25",{"firm":"firm","employment":"jobs"}[w],"past"]
        rho=F(x["covariance"])/(F(s["se_up"])*F(s["se_down"]))
        return (*pick(x,"net covariance"),rho,*pick(x,"se lo hi"),bands[w,"independent"]["se"],
                bands[w,"arbitrary"]["se"],*pick(x,"net_min net_max se_min se_max lower_min upper_max"))
    audit.test("us_precision",2,"weight",
               "balance_pp covariance_pp2 correlation se_pp normal_low normal_high se_independent "
               "se_unrestricted_upper balance_min balance_max se_min se_max envelope_min envelope_max",precision)
    mix=lookup(FIRST,"us_mixture","outcome")
    controls=lookup(audit.root/"data","us_controls","outcome")
    def profiles(k):
        m=mix[k,]
        return (*pick(m,"all normalized min max"),int(abs(F(m["common_adjustment"]))<F(1,20)),
                *pick(m,"raw_gap positive_index se"),controls[k,]["mean_pct"])
    audit.test("us_profiles",5,"outcome",
               "printed recomputed min_mean max_mean rounding_possible raw_user_gap_pp indicator_pp "
               "indicator_se_pp profile_mean_pp",profiles)


def brazil(audit):
    reach=lookup(FIRST,"br_reach","year size feature")
    shifts=lookup(FIRST,"br_change","size feature")
    transitions=lookup(FIRST,"br_eligibility","size from to convention")
    gates=lookup(FIRST,"br_gate","year size convention")
    def feature(k):
        return "machines" if k=="movement" else k
    def reported(t,s,k):
        d=reach[t,s,feature(k)]
        use=F(reach[t,s,"adopt"]["frame"])
        return use,100*F(d["frame"])/use,*pick(d,"frame low high")
    audit.test("br_reach",60,"year size kind",
               "use_pct conditional_pct frame_pct rounding_min rounding_max",reported)
    audit.test("br_change",15,"size kind","change_pp rounding_min rounding_max use_pp conditional_pp",
               lambda s,k:pick(shifts[s,feature(k)],"delta low high adoption conditional"))
    def route(t,s):
        d=gates[t,s,"no"]
        return (*pick(d,"all_min eligible"),gates[t,s,"non_yes"]["eligible"],
                *pick(d,"low high admitted_rate rate_low rate_high"))
    audit.test("br_route",16,"year size",
               "whole_pct gate_pct complement_gate_pct gate_min gate_max use_inside_pct "
               "use_inside_min use_inside_max",route)
    def change(s):
        old=gates["2024",s,"no"]
        outside=100-F(old["eligible"])
        d=transitions[s,"2024","2025","no"]
        delta=F(d["d_adoption"])
        return (*pick(d,"d_adoption gate_effect rate_effect"),outside,100*delta/outside,
                100*(delta-1)/(100-F(old["low"])),100*(delta+1)/(100-F(old["high"])))
    audit.test("br_route_change",4,"size",
               "use_change_pp gate_pp inside_pp outside_2024_pct reversal_pct reversal_min reversal_max",change)



def china(audit):
    inv=lookup(FIRST,"cn_invert","population year")
    def counts(sample,t):
        d=inv[sample,t]
        return *pick(d,"n printed count count"),1,d["reconstructed"]
    audit.test("cn_counts",5,"sample wave",
               "n printed_pct first_numerator last_numerator compatible_count implied_pct",counts)
    def endpoints(sample):
        a,b=(inv[sample,t] for t in ("2024","2026"))
        return [int(a["n"]),int(b["n"]),int(a["count"]),int(b["count"])]
    full,pair=endpoints("full"),endpoints("paired")
    categories=lookup(audit.root/"data","china","scope field")
    def triple(k):
        return int(categories["balanced",k]["value"])
    balanced=[triple("n")]*2+[triple("active_2024"),triple("active_2026")]
    def difference(x,y):
        return [u-v for u,v in zip(x,y)]
    groups={"full":full,"paired":pair,"balanced":balanced,
            "endpoints_only":difference(pair,balanced),"unmatched":difference(full,pair)}
    def group(k):
        n,m,a,b=groups[k]
        r,t=F(100*a,n),F(100*b,m)
        w,u=F(n,full[0]),F(m,full[1])
        return n,m,a,b,r,t,t-r,100*w,100*u,(w+u)*(t-r)/2
    audit.test("cn_groups",5,"sample",
               "n0 n1 active0 active1 rate0 rate1 change_pp weight0_pct weight1_pct midpoint_pp",group)
    def paths(temporary,ret):
        t,r=map(int,(temporary,ret))
        x=triple("exits")-t-r
        y=triple("entries")-t-r
        verify(x>=0 and y>=0,"Infeasible dropout")
        always=balanced[2]-x-r
        never=balanced[0]-always-x-y-t-r
        return (never,always,y,x,x+y+t+r,always+t,always+t+x+y,(x+1)*(y+1))
    audit.test("cn_paths",666,"temporary returners",
               "never always endpoint_entry endpoint_exit ever_switched middle_min middle_max path_vectors",
               paths)
    def transitions(k,entry,exit):
        n,_,a,b=groups[k]
        p,q=map(int,(entry,exit))
        verify(p-q==b-a and 0<=q<=min(a,n-b) and 0<=p<=min(b,n-a),"Transition table")
        if k=="balanced":
            verify(q<=triple("exits") and p<=triple("entries"),"Excess switches")
        d=p+q
        return d,F(sum(comb(d,j) for j in range(min(p,q)+1)),2**(d-1))
    audit.test("cn_switches",181,"sample entry exit","discordant sign_probability",transitions)
    first=lookup(FIRST,"cn_growth","rule")
    def decompose(basis,allocation):
        if basis=="integer":
            r=first[("middle" if allocation=="symmetric" else allocation),]
            return pick(r,"overlap_pct overall paired complement reweight pct_explained pct_overlap_half")
        verify(basis=="rates","Decomposition basis")
        full_rate,pair_rate=([F(inv[k,t]["printed"]) for t in ("2024","2026")]
                             for k in ("full","paired"))
        common=[F(pair[j],full[j]) for j in range(2)]
        rest=[(f-c*p)/(1-c) for f,c,p in zip(full_rate,common,pair_rate)]
        w={"early":common[0],"late":common[1],"symmetric":mean(common)}[allocation]
        total=full_rate[1]-full_rate[0]
        gain=pair_rate[1]-pair_rate[0]
        e,u=w*gain,(1-w)*(rest[1]-rest[0])
        return 100*w,total,e,u,total-e-u,100*e/total,50*total/gain
    audit.test("cn_decomposition",6,"basis allocation",
               "weight_pct full_change_pp paired_pp unmatched_pp reweight_pp paired_share_pct half_weight_pct",
               decompose)
    def stress(*key):
        a,b,c,d=map(int,key)
        verify(all(abs(x-y)<=1 for x,y in zip((a,b,c,d),full[2:]+pair[2:])),"Count stress")
        total=F(b,full[1])-F(a,full[0])
        f=100*(d-c)/total
        return f/full[0],(f/full[0]+f/full[1])/2,f/full[1]
    audit.test("cn_count_stress",81,"n_active0 n_active1 paired_active0 paired_active1",
               "paired_pct_early paired_pct_symmetric paired_pct_late",stress)

