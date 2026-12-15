"""Reproduce the first independent advice calculations and source checks."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import arithmetic as a
import waves

HERE=a.HERE


def original(chapter):
    for line in (HERE/"INPUTS.sha256").read_text().splitlines():
        digest,filename=line.split(maxsplit=1)
        assert sha256((chapter/filename).read_bytes()).hexdigest()==digest
    dk=a.read(chapter,"inputs")
    assert [r["arm"] for r in dk]==["control",*a.NAMES]*3
    columns=("low","medium","high","continuous","slope")
    lines=["|".join(r[k+q] for k in columns for q in ("","_se")) for r in dk]
    assert sha256(("\n".join(lines)+"\n").encode()).hexdigest()=="8ceee4b602909010efb7d4b3cef7c637d61a791dcfdecede09e23946a0e4bddb"
    observed={r["id"]:(r["estimate"],r["se"],int(r["reported_n"]))
              for r in a.read(chapter,"other")}
    assert observed=={
        "FR9a":("0.011","0.230",212277),"FR9b":("0.022","0.213",212277),
        "FR9c":("-0.382","0.833",212277),"MZ3":("-0.01","0.02",5325),
        "SE4a":("0.00389","0.00197",245209),"SE4b":("0.00378","0.00178",245209),
        "SE4c":("0.00313","0.00177",245209),"US4a":("0.060","0.028",1723),
        "US4b":("0.023","0.042",1723),"US4c":("0.070","0.039",1723),
        "US4d":("-9.655","6.984",491)}
    assert [(r["n"],r["no_followup_pct"]) for r in a.read(chapter,"response")]==[
            ("274","28.5"),("282","26.2"),("271","28.4"),("290","25.2")]


def calculate(chapter,path):
    original(chapter)
    a.run(chapter,path)
    waves.run(chapter,path)


def replay(chapter):
    for f in ("PLAN.sha256","BEFORE.sha256","FIRST.sha256","SHA256SUMS"):
        if (HERE/f).is_file():
            a.verify(HERE,f)
    with TemporaryDirectory() as d:
        folder=Path(d)
        calculate(chapter,folder)
        targets=sorted((HERE/"first").glob("*.csv"))
        assert [f.name for f in targets]==sorted(f.name for f in folder.glob("*.csv"))
        for f in targets:
            assert (folder/f.name).read_bytes()==f.read_bytes(),f.name
        print(len(targets),"files,",sum(len(a.read(folder,f.stem)) for f in targets),"rows, tests and checksums passed")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Use ordinary Python with assertions")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--save",type=Path)
    args=p.parse_args()
    if args.save:
        args.save.mkdir(exist_ok=False)
        calculate(args.chapter,args.save)
    else:
        replay(args.chapter)
