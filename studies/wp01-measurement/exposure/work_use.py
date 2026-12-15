"""Additional work-use survey ordering. No comparison between displayed blocks."""
from itertools import combinations
from inputs import ROOT, check, read, indexed
from ranking import boxes, certify, corr, pair_counts


def work_results(d, save):
    obs = indexed(read(ROOT/"data/work.csv"))
    check(len(obs)==62, "wrong survey roster")
    table, audit = [], []
    for g, n in (("OECD",36), ("G20_nonOECD",7), ("Other",19)):
        rows = {c:r for c,r in obs.items() if r["group"]==g}
        z = {k:int(r["b15"]) for k,r in rows.items()}
        check(sorted(z.values())==list(range(1,n+1)), f"position coverage {g}")
        alt = {k:int(r["b14"]) for k,r in rows.items() if r["b14"]}
        check(len(set(alt.values()))==len(alt),"duplicate comparison label")
        conflict = set(rows)-alt.keys()
        for i,j in combinations(alt,2):
            if (alt[i]-alt[j])*(z[i]-z[j])<0:
                conflict.update((i,j))
        actual = {k for k in rows if d.get(k,{}).get("core")}
        joint = {k for k in actual if d[k]["q2_26"] is not None}
        quality = {k for k in actual if rows[k]["c1_flag"]=="0"}
        for c in rows:
            audit.append(dict(code=c,group=g,position=z[c],unstable=c in conflict,
                              flag=rows[c]["c1_flag"],eligible=c in actual,joint=c in joint,
                              x=d[c]["x"] if c in actual else None))
        samples = (("survey",actual),("no_flag",quality),("stable",actual-conflict),
                   ("stable_unflagged",quality-conflict),("common",joint),
                   ("common_ms",joint))
        for name, ids in samples:
            x = {k:d[k]["x"] for k in ids}
            y = {k:(d[k]["q2_26"] if name=="common_ms" else z[k]) for k in ids}
            p = pair_counts(x,y)
            forced=deletions=None
            if name!="common_ms":
                # y positions are one-based in the original block. Shifting down by
                # one lets boxes truncate to [0,n-1] without renumbering a subset.
                b=boxes({k:round(1000000*v) for k,v in x.items()},
                        {k:v-1 for k,v in y.items()},10000,2,(),1000000,n-1)
                chain,_,forced=certify(b)
                deletions=len(chain)
            table.append(dict(sample=name,group=g,n=len(ids),strict=p["strict"],
                              reversed=p["discordant"],fraction=p["reversal"],rho=corr(x,y),
                              forced=forced,removed=deletions,codes=" ".join(sorted(ids))))
    for name,_ in samples:
        parts=[row for row in table if row["sample"]==name]
        def total(field):
            if any(row[field] is None for row in parts):
                return None
            return sum(row[field] for row in parts)
        m=total("strict")
        table.append(dict(sample=name,group="within_only",n=total("n"),strict=m,
                          reversed=total("reversed"),fraction=total("reversed")/m if m else None,
                          rho=None,forced=total("forced"),removed=total("removed"),codes=None))
    save("work_members",audit)
    save("work",table)
