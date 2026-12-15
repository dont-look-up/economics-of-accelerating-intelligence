"""Cross-check WP07-H's publication record, archival arithmetic and optional TeX build."""
from collections import Counter, defaultdict
import csv
from datetime import date
import hashlib
import math
import os
from pathlib import Path
import re
import subprocess
from statistics import mean
from tempfile import TemporaryDirectory

from extract import HERE, require
from replay import read


def tsv(name):
    with (HERE/name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def manifest():
    path=HERE/"SHA256SUMS"
    if not path.exists():
        print("No distribution manifest in this staging directory.")
        return
    seen=set()
    for line in path.read_text(encoding="utf8").splitlines():
        digest, name=line.split("  ",1)
        safe=HERE/name
        require(name not in seen and safe.resolve().is_relative_to(HERE) and safe.is_file(),
                "manifest path "+name)
        require(hashlib.sha256(safe.read_bytes()).hexdigest()==digest,"file mismatch "+name)
        seen.add(name)
    require({"paper.tex","paper.pdf","verify.py","evidence.md","claims.tsv",
             "dictionary.tsv","record.py","response.md","inputs.csv"}.issubset(seen),
            "release incomplete")
    require(not any(n.endswith(".jsonl") or n.startswith("build/") for n in seen),
            "unexpected upstream data")
    print(f"Verified {len(seen)} distributed file hashes.")


def documentation():
    columns=defaultdict(list)
    for spec in tsv("dictionary.tsv"):
        columns[spec["file"]].append(spec)
    required={"inputs.csv","claims.tsv","search.tsv","screen.tsv"} | {
        p.relative_to(HERE).as_posix() for d in ("data","tables") for p in (HERE/d).glob("*.csv")}
    require(required==set(columns),"dictionary file coverage")
    for name,specs in columns.items():
        with (HERE/name).open(encoding="utf8",newline="") as f:
            rows=csv.DictReader(f,delimiter="\t" if name.endswith(".tsv") else ",")
            require(rows.fieldnames==[s["field"] for s in specs], "dictionary header "+name)
            for r in rows:
                require(None not in r and all(v is not None for v in r.values()), "cell count "+name)
                for s in specs:
                    v=r[s["field"]]
                    require(s["definition"] and s["unit"] and s["nullable"] in {"0","1"},
                            "dictionary completeness")
                    require(v or s["nullable"]=="1", name+" missing "+s["field"])
                    k=s["type"]
                    if not v or k=="text":
                        continue
                    if k=="float":
                        require(math.isfinite(float(v)), "nonfinite "+name)
                    elif k=="date":
                        require(date.fromisoformat(v).isoformat()==v,"date encoding")
                    elif k=="binary":
                        require(v in {"0","1"},"binary flag")
                    else:
                        require(k=="integer" and str(int(v))==v, "integer or type error")
    searches=tsv("search.tsv")
    screens=tsv("screen.tsv")
    counter=Counter()
    for r in screens:
        batches=r["batches_repeated_if_duplicated"].split()
        require(int(r["returns"])==len(batches),"search occurrence")
        counter.update(batches)
    require(len(searches)==40 and sum(int(x["queries"]) for x in searches)==90,"search size")
    require(len(screens)==len({r["normalized_key"] for r in screens})==244 and
            sum(counter.values())==381, "screen size")
    require(counter=={x["batch"]:int(x["returned"]) for x in searches},"search coverage")
    require(all(int(x["queries"])==sum(bool(x[f"query_{i}"]) for i in range(1,4))
                for x in searches),"query count")
    require(Counter(x["status"] for x in screens)==dict(kept=31,locator=4,scope=75,
            family=51,pointer=56,adjacent=27),"screen status")
    src=(HERE/"paper.tex").read_text(encoding="utf8")
    log=(HERE/"evidence.md").read_text(encoding="utf8")
    links=re.findall(r"\\docref\{(\w+)\}\{([^}]+)\}",src)
    require(len(links)==30 and all("["+k+"]("+url+")" in log for k,url in links),
            "source register")
    ids={k for k,w in links}
    cited={k for group in re.findall(r"\\hs\{([\w,]+)\}",src) for k in group.split(",")}
    require(cited==ids,"source cross-reference")
    claims=tsv("claims.tsv")
    require(len(claims)==len(set(x["id"] for x in claims))==19, "claim coverage")
    for r in claims:
        for f in re.findall(r"(?:data|tables)/\w+\.csv",r["replay_or_locator"]):
            require(f in required,"claim references missing output")
    rows=read(HERE,"inputs.csv")
    require(len(rows)==11 and sum(int(x["bytes"]) for x in rows)==72319953 and
            len({x["commit"] for x in rows})==3,"input summary")
    print("Evidence links, claim keys, source counts and field dictionary verified.")


def extra(data,out,almost):
    """Pairwise slopes and direct inverse-curve evaluations from stored coefficients."""
    meta=read(data,"profiles.csv")
    profiles={(r["vintage"],r["key"]):r for r in meta if
              r["scope"]=="all" and r["spec"]=="archive"}
    eleven={k for (v,k),r in profiles.items() if v=="M" and r["listed_exclusion"]=="0"}
    jan=read(data,"january.csv")
    require(sum(int(r["runs"]) for r in jan)==40836 and
            sum(int(r["same_id"]) for r in jan)==40440 and
            sum(int(r["flagged"]) for r in jan)==396 and
            sum(int(r["changed_scores"]) for r in jan)==sum(int(r["from_zero"]) for r in jan)==5,
            "January totals")
    changed,=[r for r in jan if r["changed_scores"]!="0"]
    require(changed["key"]=="Claude Opus 4.5" and float(changed["max_minutes"])<1 and
            int(changed["runs"])==798 and float(changed["new_success"])>float(changed["old_success"]),
            "reversal inputs")
    pair=[changed,profiles["L0",changed["key"]]]
    shared=read(data,"offset.csv")+[r for r in read(data,"shared.csv") if r["key"]==changed["key"]]
    def duration(r,p):
        # Multiplicative odds form, separate from replay.horizon.
        return 2**(math.log((100-p)/p*math.exp(float(r["intercept"])))/-float(r["slope"]))
    grid=read(out,"crossing.csv")
    require(len(grid)==57 and sum(int(r["pivot"]) for r in grid)==1,"crossing size")
    for r in grid:
        p=float(r["p"])
        x,y=[duration(g,p) for g in pair]
        u,v=[duration(g,p) for g in shared]
        for name, val in (("january",x),("march",y),("shared_january",u),
                          ("shared_march",v),("percent",100*(y-x)/x),
                          ("shared_percent",100*(v-u)/u)):
            almost(r[name],val)
        if r["pivot"]=="1":
            almost(x,y)
        if p in (50,80):
            require((y>x)==(p==80) and v>u,"crossing signs")
    for r in read(out,"revision.csv"):
        p,s=int(r["p"]),r["spec"]
        for n,col in ((11,"fixed_days"),(12,"figure_days")):
            names=eleven if n==11 else eleven|{"o3"}
            xy=[(date.fromisoformat(g["released"]).toordinal(),math.log2(duration(g,p)))
                for g in meta if g["vintage"]=="L0" and g["key"] in names and
                g["scope"]=="all" and g["spec"]==s]
            require(len(xy)==n,"revision membership")
            xx=sum((a-b)**2 for a,c in xy for b,d in xy)
            cross=math.fsum((a-b)*(c-d) for a,c in xy for b,d in xy)
            almost(r[col],xx/cross)
        require(int(r["pass_1d"])==int(p==50 and s=="early"), "revision result")
    overlap=[r for r in read(data,"overlap.csv") if r["a"]=="M" and r["key"] in eleven]
    require([sum(int(r[k]) for r in overlap) for k in ("same_id","different_scores",
             "different_cell","rows_a")]==[8081,23,355,14049], "overlap claim")
    for r in read(out,"bridge.csv"):
        q=[g for g in read(out,"transfer.csv") if g["p"]==r["p"] and g["scope"]==r["scope"]]
        shifts=[math.log2(float(g["l1"])/float(g["l0"])) for g in q]
        require(len(q)==16 and sum(abs(x)>=.5 for x in shifts)==int(r["material"]),
                "protocol shifts")
        almost(mean(map(abs,shifts)),r["abs_change"])
    # Validate the reviewer result from published residual columns only.
    # The reviewer instead starts from the fitted profiles. The errors at
    # intermediate standards are affine in u = logit(p)/log(4).
    for group,answer in (("primary",.724153930),("broad",.710345044)):
        errors={(r["key"],r["method"],r["p"]):float(r["error"])
                for r in read(out,"errors.csv") if r["group"]=="broad" and
                r["method"] in ("ols","flat") and (group=="broad" or r["primary"]=="1")}
        count=len({k for k,m,z in errors})
        slopes=[(x,errors[k,m,"80"]-x,(-1 if m=="ols" else 1))
                for (k,m,z),x in errors.items() if z=="50"]
        corners=sorted({0.,1.}|{-x/d for x,d,sign in slopes if d and 0 < -x/d < 1})
        def payoff(u):
            return math.fsum(sign*abs(x+d*u) for x,d,sign in slopes)/count
        require(max(payoff(u) for u in corners)<.5 and
                all(payoff(a)>payoff(b) for a,b in zip(corners,corners[1:])),
                "piecewise reliability range")
        lo,hi=0.,1.
        for _ in range(45):
            mid=(lo+hi)/2
            if payoff(mid)>0:
                lo=mid
            else:
                hi=mid
        almost(1/(1+4**(-mid)),answer)
    # Analytic examples used for interpretation, independent of the archives.
    almost((1-1/1.23)*(.01/(1-1/1.23)),.01)
    d=1/(1+.46-.23)
    almost(d*.46,d*.23+1-d)
    require(0 < .8**10 < .8 and .813 < d < .814, "probability examples")
    require(.1+.1+.2*.1 < .8 and .1+.9+.2*.1 > .8, "cost reversal")


def build_paper():
    with TemporaryDirectory() as tmp:
        env=dict(os.environ)
        supplied=env.get("WP07H_PREAMBLE_DIR")
        if supplied:
            env["TEXINPUTS"]=str(Path(supplied).resolve())+os.pathsep+env.get("TEXINPUTS","")
        cmd=["pdflatex","-halt-on-error","-interaction=nonstopmode","-no-shell-escape",
             "-output-directory="+tmp,"paper.tex"]
        for i in range(2):
            proc=subprocess.run(cmd,cwd=HERE,env=env,stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT,text=True,errors="replace")
            require(proc.returncode==0,proc.stdout[-1400:])
        log=(Path(tmp)/"paper.log").read_text(encoding="utf8",errors="replace")
        require(re.search(r"20 pages,", log) and not any(s in log for s in
                ("Overfull", "undefined references", "multiply defined", "Rerun to get")),
                "TeX layout or references changed")
        raw=(Path(tmp)/"paper.pdf").read_bytes()
        print("Two TeX passes and 20-page layout check succeeded. SHA-256",
              hashlib.sha256(raw).hexdigest())
