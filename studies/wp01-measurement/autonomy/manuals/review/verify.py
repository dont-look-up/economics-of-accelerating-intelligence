"""After disclosure. Run in a review/ folder, or pass the parent directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
from fractions import Fraction as F
from independent import main
import hashlib,csv,sys

HERE=Path(__file__).resolve().parent
src=Path(sys.argv[1]) if len(sys.argv)==2 else HERE.parent
assert __debug__
for manifest in (HERE/'FIRST.sha256',HERE/'SHA256SUMS'):
    if manifest.exists():
        for entry in manifest.read_text().splitlines():
            target,fn=entry.split("  ")
            assert hashlib.sha256((HERE/fn).read_bytes()).hexdigest()==target

def records(folder,f):
    with (folder/(f+'.csv')).open(newline='') as h:
        return list(csv.DictReader(h))

with TemporaryDirectory() as t:
    out=Path(t)
    main(src,out)
    for item in (HERE/'first').glob('*.csv'):
        assert item.read_bytes()==(out/item.name).read_bytes()
    bounds={}
    for d in records(out,"bounds"):
        key=(d["errors"],"rate" if d["gate"]=="strict" else "zero",d["passed"])
        assert key not in bounds
        bounds[key]=(int(d["min_sentences"]),int(d["max_sentences"]))
    allotments=records(src/'output','allocations')
    assert len(bounds)==len(allotments)==24
    for d in allotments:
        key=d["errors"],d["criterion"],d["pass_docs"]
        lo,hi=bounds.pop(key)
        for target,side in [(lo,'min'),(hi,'max')]:
            assert int(d['sentences_'+side])==target
            ss,ee=[list(map(int,v.split('/'))) for v in d[side+'_sizes_errors'].split(' | ')]
            assert len(ss)==len(ee)==3 and sum(ss)==100000 and sum(ee)==int(d["errors"])
            assert min(ss)>0 and min(ee)>=0 and all(n>=e for n,e in zip(ss,ee))
            passed=[n for n,e in zip(ss,ee) if (e==0 if key[1]=='zero' else e*10000<n)]
            assert len(passed)==int(key[2]) and sum(passed)==target
    assert not bounds
    weights={k["errors"]:k for k in records(out,'weight') if k['gate']=='strict'}
    for d in records(src/'output','critical'):
        e=int(d['errors'])
        w=weights.pop(d['errors'])
        assert d["passes"]==w['aggregate_ok'] and F(d['sentence_pct'])==F(e,1000)
        assert F(d['hour_ratio_at_tie'])==F(w['strict_r']) and int(d["omitted_errors"])==e-3
    assert not weights
    draws={r["case"]:r for r in records(out,"iid")}
    for d in records(src/'output','reference'):
        z=draws.pop(d['series'])
        assert z['errors']==d['observed'] and z['n']==d['n'] and z['zero_need']==d['n_zero']
        assert F(d['detected_pct'])==F(100*int(z["errors"]),int(z['n']))
        assert F(d["reference_pct"])==F(1,100)
        assert int(d['strictly_below'])==(F(z["p_upper"])<F(1,10000))
        for a,b in zip(('tail_at_cutoff','upper95_pct','sensitivity_at_tie'),
                      (F(z['prob_at_threshold']),100*F(z['p_upper']),F(z['critical_sensitivity']))):
            assert abs(F(d[a])-b)<F(1,10**12)
    assert not draws
print("24 joint ranges, 48 witnesses, four cost thresholds and both binomial exercises agree.")

