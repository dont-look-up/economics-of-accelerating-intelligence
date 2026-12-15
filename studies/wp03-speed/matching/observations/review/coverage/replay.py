"""Exact aggregate deletion counts and simultaneous phase retention."""
from __future__ import annotations

import csv
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
import argparse

from bands import Q,interval,partition,cap_sweep,scalar,simultaneous,summary
import tests

HERE=Path(__file__).resolve().parent
SIZES=(84,144,45,11)


def check_manifest(path):
    for line in (HERE/path).read_text(encoding="utf-8").splitlines():
        digest,key=line.split(maxsplit=1)
        assert sha256((HERE/key).read_bytes()).hexdigest()==digest,key


def phase(dt):
    if dt<="2007-12":
        return 0
    if dt<="2019-12":
        return 1
    if dt<="2021-12":
        return -1
    if dt<="2025-09":
        return 2
    return 3


def load(tolerance):
    check_manifest("PLAN.sha256")
    with (HERE.parent/"first/calendar.csv").open(encoding="utf-8",newline="") as f:
        obs=[interval(t,phase(t),Q(v["tightness"]),Q(v["p"]),Q(tolerance,100))
             for v in csv.DictReader(f) if not v["excluded"] for t in [v["month"]]]
    assert partition(obs)==SIZES and len(obs)==308
    return sorted(obs,key=lambda v:(v.x,v.date))


def write(root,name,data):
    with (root/(name+".csv")).open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def compute(folder):
    results=[]
    chains=[]
    witness={k:[] for k in ("order","ratio","cap")}
    for pp in (1,2):
        all_data=load(pp)
        keep=[v for v in all_data if v.phase>=0]
        for label,obs in (("all",all_data),("ordinary",keep)):
            for objective in (["count"] if label=="all" else ["count","quota"]):
                for law in witness:
                    key=dict(pp=pp,sample=label,objective=objective,law=law)
                    diagnostic=dict(chain_count="",cap="",slope="",pairs="",largest_frontier="")
                    if law=="cap":
                        levels,extra=cap_sweep(obs,objective=="quota")
                        diagnostic.update(extra)
                    elif objective=="count":
                        levels,cover=scalar(obs,law)
                        diagnostic["chain_count"]=len(cover)
                        for j,sequence in enumerate(cover,1):
                            chains.append(dict(pp=pp,sample=label,law=law,chain=j,
                                length=len(sequence),dates=" ".join(obs[i].date for i in sequence)))
                    else:
                        levels,extra=simultaneous(obs,law)
                        diagnostic.update(extra)
                    n,counts,rate=summary(obs,levels)
                    sizes=partition(obs)
                    by_phase={"phase"+str(i+1):q for i,q in enumerate(counts)}
                    by_phase["pandemic"]=n-sum(counts)
                    results.append(dict(**key,n=len(obs),covered=n,remove=len(obs)-n,
                        **by_phase,floor=rate,floor_decimal=f"{float(rate):.10f}",**diagnostic))
                    for v,z in zip(obs,levels,strict=True):
                        witness[law].append(dict(pp=pp,sample=label,objective=objective,date=v.date,
                             fitted=z,retained=int(v.l<=z<=v.u)))
    for k,rows in witness.items():
        write(folder,"path_"+k,rows)
    write(folder,"results",results)
    write(folder,"chains",chains)


def replay():
    check_manifest("FIRST.sha256")
    with TemporaryDirectory() as tmp:
        root=Path(tmp)
        compute(root)
        frozen={v.name:v.read_bytes() for v in (HERE/"first").glob("*.csv")}
        repeated={v.name:v.read_bytes() for v in root.glob("*.csv")}
        assert frozen==repeated
        print("Independent exact coverage replay",len(frozen),"tables")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser=argparse.ArgumentParser()
    parser.add_argument("--save",type=Path)
    opts=parser.parse_args()
    tests.run()
    if opts.save:
        opts.save.mkdir(exist_ok=False)
        compute(opts.save)
    else:
        replay()
