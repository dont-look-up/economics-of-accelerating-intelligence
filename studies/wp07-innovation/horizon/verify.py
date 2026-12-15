"""Verify the offline WP07-H record or rebuild it from checksum-pinned raw inputs."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal as D, localcontext
import hashlib
import math
import subprocess
import sys
from pathlib import Path
from statistics import mean
from tempfile import TemporaryDirectory

import explore
import extract
import graphics
import replay
import record
import shared
from extract import HERE, require


def almost(got, expected):
    require(math.isclose(float(got),float(expected),abs_tol=5e-9,rel_tol=5e-10),
            f"numeric discrepancy {got} versus {expected}")


def expect_failure(f):
    try:
        f()
    except (ValueError, KeyError):
        return
    raise AssertionError("failed to reject invalid input")


def integrity():
    for name in ("DESIGN", "AMENDMENT", "EXPLORATION", "SENSITIVITY", "REVISION", "VINTAGE", "CROSSING"):
        digest, path = (HERE/(name+".sha256")).read_text().strip().split()
        require(hashlib.sha256((HERE/path).read_bytes()).hexdigest() == digest,
                "specification checksum")
    with (HERE/"inputs.csv").open(encoding="utf8") as stream:
        first = next(csv.DictReader(stream))
    expect_failure(lambda: extract.check_bytes(first, b"bad"))
    fixture = b"abc\n"
    record = dict(bytes=4, lines=1, sha256=hashlib.sha256(fixture).hexdigest(),
                  git_blob=hashlib.sha1(b"blob 4\0"+fixture).hexdigest())
    extract.check_bytes(record,fixture)
    expect_failure(lambda: extract.check_bytes(record,b"acb\n"))
    expect_failure(lambda: extract.check_bytes({**record,"git_blob":"0"*40},fixture))


def fixtures():
    # Symmetry forces intercept zero. Repeating the rows and halving each
    # weight, or multiplying the loss and penalty by a constant, is neutral.
    cells = [(-1.,.5,.4),(1.,.5,.1)]
    a,b = extract.newton(cells,.1)
    almost(a,0)
    almost(extract.sigmoid(b) - .2 + .1*b,0)
    extract.profile_check(cells,a,b,.1)
    almost(extract.newton([(x,w*2,y*2) for x,w,y in cells],.2)[1],b)
    almost(extract.newton([(x,w/2,y/2) for x,w,y in cells]*2,.1)[1],b)
    expect_failure(lambda:extract.newton([(0,1,0),(1,1,0)],.1))
    expect_failure(lambda:extract.newton([(0,1,1),(1,1,1)],.1))
    expect_failure(lambda:extract.newton([(0,1,0),(1,1,1)],.1))
    expect_failure(lambda:extract.newton(cells,-1))
    expect_failure(lambda:replay.day({"released":"2025-02-29"}))
    expect_failure(lambda:replay.horizon({"intercept":"inf","slope":"-1"},80))
    def unit(t,f):
        return extract.Trial("r",t,f,1,0,1,1,0,None)
    g = [unit("a","A"),unit("a","A"),unit("b","A"),unit("c","B")]
    w = extract.count_weights(g)
    almost(w[0]+w[1],w[2])
    almost(w[3]/w[2],math.sqrt(2))
    almost(extract.count_weights(g,True)[0],1/6)
    expect_failure(lambda:extract.common_groups([g]))


def compare(reference, regenerated):
    require({p.name for p in reference.glob("*.csv")} ==
            {p.name for p in regenerated.glob("*.csv")}, "changed CSV list")
    for path in sorted(reference.glob("*.csv")):
        a,b = [replay.read(folder,path.name) for folder in (reference,regenerated)]
        require(len(a)==len(b) and a, "length discrepancy "+path.name)
        for row, new in zip(a,b):
            require(list(row)==list(new),"header mismatch "+path.name)
            for col, x in row.items():
                if x!=new[col]:
                    almost(x,new[col])
    if (reference/"drawing.tex").exists():
        require((reference/"drawing.tex").read_bytes()==(regenerated/"drawing.tex").read_bytes(),
                "generated figure or table changed")


def reference(data, out):
    # Separate implementation of every primary date and forecast calculation.
    # Raw decimal levels, normal equations with uncentred calendar ordinals,
    # and the elementary probability identity logit(.8) = log(4).
    panel = [r for r in replay.read(data,"profiles.csv") if r["scope"]=="all"
             and r["spec"]=="archive"]
    with localcontext() as ctx:
        ctx.prec=45
        def when(r):
            return D(datetime.strptime(r["released"],"%Y-%m-%d").toordinal())
        def value(r,p):
            # Use math.log for Python 3.10 where Decimal.ln is not essential.
            shift = D(0) if p==50 else D(str(math.log(4.0)))
            return (shift-D(r["intercept"]))/D(r["slope"])
        def eligible(r):
            return r["vintage"]=="M" and r["listed_exclusion"]=="0"
        train = sorted(filter(eligible,panel),key=when)
        require(len(train)==11 and train[-1]["released"]=="2025-02-24", "training period")
        tests = [r for r in panel if r["vintage"]=="L0" and r["released"]>"2025-03-19"]
        require(len(tests)==15 and sum(r["listed_exclusion"]=="0" for r in tests)==6,
                "test period")
        levels = replay.read(out,"levels.csv")
        require(len(levels)==67 and all(r["key"]=="GPT-2" and r["below80"]=="1"
                for r in levels if any(r[c]=="1" for c in ("below50","above50","below80","above80"))),
                "support classification")
        require(sum(r["below80"]=="1" for r in levels)==2,"lower support count")
        scores = replay.read(out,"scores.csv")
        errors = replay.read(out,"errors.csv")
        results = replay.read(out,"trends.csv")
        for p, published in [(50,212),(80,213)]:
            n=D(len(train))
            sx=sum(when(r) for r in train)
            sy=sum(value(r,p) for r in train)
            cross=sum(when(r)*value(r,p) for r in train)
            slope=(n*cross-sx*sy)/(n*sum(when(r)**2 for r in train)-sx**2)
            intercept=(sy-slope*sx)/n
            target, = [r for r in results if r["p"]==str(p) and r["vintage"]=="M"
                       and r["spec"]=="archive" and r["period"]=="all"]
            almost(target["days"],1/slope)
            last=train[-1]
            for m in ("ols","flat","published"):
                for group in ("primary","broad"):
                    vals = []
                    for r in tests:
                        if group=="primary" and r["listed_exclusion"]=="1":
                            continue
                        predicted=intercept+slope*when(r)
                        if m=="published":
                            predicted=value(last,p)+(when(r)-when(last))/published
                        if m=="flat":
                            predicted=value(last,p)
                        diff = value(r,p)-predicted
                        e, = [z for z in errors if z["p"]==str(p) and z["method"]==m
                              and z["group"]=="broad" and z["key"]==r["key"]]
                        almost(e["error"],diff)
                        almost(e["prediction"],D(2)**predicted)
                        almost(e["actual"],D(2)**value(r,p))
                        almost(e["day"],when(r)-datetime(2025,3,19).toordinal())
                        vals.append(diff)
                    score, = [z for z in scores if z["group"]==group and z["p"]==str(p)
                              and z["method"]==m]
                    almost(score["mae"],mean(map(abs,vals)))
                    almost(score["signed_mean"],mean(vals))
        for r in panel:
            v50, v80 = value(r,50), value(r,80)
            almost(v50-v80,D(str(math.log(4)))/-D(r["slope"]))
        for q in replay.read(out,"translation.csv"):
            almost(q["doublings"],math.log2(float(q["high"])/float(q["low"])))
            almost(float(q["points"])*float(q["doublings"]),20)
    flags={(r["vintage"],r["p"]):r["pass_1d"] for r in results if r["target"]}
    require(flags=={("M","50"):"1",("M","80"):"1",("L0","50"):"0",("L0","80"):"0"},
            "reported success or failed transport differs")
    # Preserve the negative result, including the more favorable alternative.
    gains=[r for r in replay.read(out,"omissions.csv") if r["group"]=="broad"
           and r["p"]=="80" and r["method"]=="published" and r["omit"]=="provider"]
    require(any(float(r["gain"]) < 0 for r in gains), "provider reversal lost")


def main():
    if not __debug__:
        raise ValueError("Run the checks with assertions enabled")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, help="directory of pinned inputs")
    parser.add_argument("--fetch", action="store_true", help="fetch missing inputs explicitly")
    parser.add_argument("--write", action="store_true", help="replace derived files in this checkout")
    parser.add_argument("--paper",action="store_true",help="also compile the manuscript twice")
    args=parser.parse_args()
    if args.fetch and not args.inputs:
        parser.error("use --inputs DIR with --fetch")
    if not args.write:
        record.manifest()
    integrity()
    fixtures()
    with TemporaryDirectory() as temp:
        base, out = HERE/"data", HERE/"tables" if args.write else Path(temp)/"tables"
        if args.inputs:
            base = HERE/"data" if args.write else Path(temp)/"data"
            extract.run(args.inputs,base,args.fetch)
            explore.proper_inputs(args.inputs,base,base)
            shared.generate(args.inputs,base)
            if not args.write:
                compare(HERE/"data",base)
            print("Input bytes and Git blobs, analytic fits, profile roots and losses verified.")
        replay.report(base,out)
        explore.diagnostics(base,out)
        shared.analyze(base,out)
        graphics.render(out)
        if not args.write:
            compare(HERE/"tables",out)
        reference(base,out)
        record.extra(base,out,almost)
    record.documentation()
    review=[sys.executable,"-B",str(HERE/"review"/"verify.py")]
    if args.inputs:
        review.extend(["--inputs",str(args.inputs.resolve())])
    subprocess.run(review,check=True)
    if args.paper:
        record.build_paper()
    print("WP07-H tables, chart inputs, release dates and independent arithmetic verified.")
    print("v1 within one day. The fixed-panel v4 comparison fails at both standards.")
    print("With o3 and the earlier penalty only the 50% comparison passes.")
    print("A higher recorded success share coincides with a shorter fitted 50% horizon.")


if __name__=="__main__":
    main()
