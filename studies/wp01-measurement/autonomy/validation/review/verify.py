"""Post-disclosure comparison. Given the WP01-A validation/ directory."""
from pathlib import Path
from collections import Counter
from tempfile import TemporaryDirectory
from fractions import Fraction as F
import hashlib, csv, sys
from check import ARMS, main, extrema, answers

if not __debug__:
    raise SystemExit("Assertions required")
here=Path(__file__).resolve().parent

def digest(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

for f in ('FIRST.sha256','attempt/ATTEMPT.sha256','SHA256SUMS'):
    manifest=here/f
    if not manifest.exists() and f=='SHA256SUMS':
        continue
    for line in manifest.read_text().splitlines():
        want,fn=line.split('  ')
        assert digest(manifest.parent/fn)==want,fn

root=Path(sys.argv[1]) if len(sys.argv)>1 else here.parent
with TemporaryDirectory() as temp:
    assert main(root/'input',Path(temp))==(34,49,47,47)
    for f in (here/'first').glob('*.csv'):
        assert f.read_bytes()==(Path(temp)/f.name).read_bytes()

def rows(where):
    with where.open(newline='',encoding='utf-8') as handle:
        return list(csv.DictReader(handle))

def first(x):
    return rows(here/'first'/(x+'.csv'))

def source(x):
    return rows(root/'input'/(x+'.csv'))

count=Counter()
fields=Counter()
def check(r,**vals):
    for k,v in vals.items():
        if isinstance(v,bool):
            assert int(r[k])==int(v),(r,k,v)
        else:
            assert abs(F(r[k])-v)<F(1,10**8),(r,k,v)
    fields[name]+=len(vals)
    count[name]+=1

marks=source("seed")
published=marks.pop()
j={(r["target"],r["domain"]):r for r in source("judgment")}
ds={r["doc"]+"."+r["segment"]:r for r in first("decode")}
def tag(v):
    return {'none':0,'nld':1,'ita':1,'both':2}[v]
def flags(a,marks):
    return 0 if a=='N' else sum(tag(x["flag_"+a]) for x in marks)
def basket(s):
    return {'pooled':'none','single':'20-7'}.get(s,s.replace('drop_',''))
ost={(r['exclude'],r['arm']):r for r in first("omissions")}
for name in ('totals','reconstruction','comparisons','panels','severity'):
    for r in rows(root/"output"/(name+".csv")):
        if name=='totals':
            a=r["mode"]
            e=int(ost["none",a]["n"])
            kw={}
            if a!='N':
                kw=dict(mark_pct=F(100*flags(a,marks),26),
                        mark_agreement=answers(int(published["flag_"+a]),26)==[flags(a,marks)])
            check(r,marks=flags(a,marks),edits=e,edit_pct=F(e*100,78),edit_agreement=True,**kw)
        elif name=='reconstruction':
            a=r["mode"]
            m=[x for x in marks if x["doc"]+"."+x["segment"]==r["segment"]]
            d=ds[r["segment"]]
            n=int(d[a])
            check(r,problems=len(m),printed=int(m[0][a]),assumed_den=6*len(m),edits=n,
                  recovered_pct=F(100*n,6*len(m)),marked_directions=flags(a,m))
        elif name=='comparisons':
            ex=basket(r['basket'])
            u=ost[ex,r["mode"]]
            check(r,slots=int(u["m"]),N=int(ost[ex,"N"]["n"]),other=int(u["n"]),
                  edit_pct=100*(1-F(u["miss_fraction"])),gain_pp=F(u["delta_pp"]),
                  gain_rel_pct=100*F(u["relative_gain"]),avoided_miss_pct=100*F(u["avoided"]))
        elif name=='panels':
            ex=basket(r["basket"])
            v=tuple(map(int,r["code"]))
            assert len(v)==4 and v==tuple(int(r[t]) for t in ARMS)
            joint=r["criterion"]=="intact"
            sample=[d for d in ds.values() if ex!=d["doc"] and ex!=d["doc"]+"-"+d["segment"]]
            vals=[extrema(tuple(int(d[t]) for t in ARMS),int(d['positions'])==4,v,joint) for d in sample]
            cells=2*len(vals) if joint else sum(int(d["positions"]) for d in sample)
            a,b=(sum(q)/cells for q in zip(*vals))
            kw={}
            if not joint:
                fail=F(1)
                for t,k in zip(ARMS,v):
                    fail*=F(ost[ex,t]["miss_fraction"])**k
                iid=1-fail
                kw=dict(iid_pct=100*iid,iid_minus_low_pp=100*(iid-a),iid_minus_high_pp=100*(iid-b),
                        outside_iid=not (a<=iid<=b))
            m=3**sum(n in (1,2) for n in v)
            check(r,prior_human_signal=v[1]>0,panel=sum(v),cases=cells,draws=m,hit_min=a*cells*m,
                   hit_max=b*cells*m,low_pct=100*a,high_pct=100*b,low95=a>=F(19,20),high95=b>=F(19,20),**kw)
        else:
            raw=j[r["target"],r["domain"]]
            d={'thirds':3,'half':2,'printed':1}[r["precision"]]
            points=[0] if d==1 else [-1,0,1]
            def possible(suffix):
                def arm(z):
                    mu=int(raw[z+suffix])
                    return {F(mu)+F(k,d) for k in (points if z!="MT" else [0]) if mu*d+k>=0}
                return {x-y for x in arm(r["base"]) for y in arm(r["mode"])}
            x=possible("min")
            y=possible("maj")
            sx,sy=(int(raw[r["base"]+k])-int(raw[r["mode"]+k]) for k in ["min","maj"])
            kw={}
            if sy and F(-sx,sy)>=1:
                kw=dict(printed_tie=F(-sx,sy))
            else:
                assert not r["printed_tie"]
            check(r,minor_fall=sx,major_fall=sy,fall_at_one=sx+sy,
                  low_minor=min(x),high_minor=max(x),low_major=min(y),high_major=max(y),
                  always_no_worse=all(n+m>=0 and m>=0 for n in x for m in y),
                  always_better=all(n+m>0 and m>=0 for n in x for m in y),
                  always_no_better=all(n+m<=0 and m<=0 for n in x for m in y),
                  always_worse=all(n+m<0 and m<=0 for n in x for m in y),**kw)
assert dict(count)==dict(totals=4,reconstruction=48,comparisons=39,panels=1306,severity=168)
print(dict(count),dict(fields),sum(count.values()),sum(fields.values()))

