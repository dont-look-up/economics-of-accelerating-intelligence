"""Additional unbalanced reporting cases specified in screens.md."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from blind import load,read,dump
from blocks import components,jumps


def rows(root):
    _,data,_=load(root)
    flags=read(root/'tables/unusual.csv')
    one_off={(r['code'],int(r['year'])) for r in flags if r['flag']=='isolated'}
    jump={(r['code'],int(r['year'])) for r in flags if r['flag']=='jump'}
    both=jump|{(c,y-1) for c,y in jump}
    models={'open':set(),'open_clean':one_off,'jump_year':one_off|jump,'jump_both':one_off|both}
    ratios={c:{y:x/data['tractor'][c][y] for y,x in data['pc'][c].items() if 1980<=y<=2002
                and x>0 and data['tractor'][c].get(y,0)>0} for c in sorted(data['pc'])}
    for name,drop in models.items():
        valid_drop=[(c,y) for c,y in drop if y in ratios[c]]
        for lag in (1,2,5):
            credit=[]
            raw=[]
            members=[]
            strands=0
            for c,reported in ratios.items():
                profile={y:x for y,x in reported.items() if (c,y) not in drop}
                chains=list(components(profile,lag))
                if not chains: continue
                members.append(c)
                strands+=len(chains)
                for seq in chains:
                    credit.extend(jumps(seq))
                    raw.extend(b/a for a,b in zip(seq,seq[1:]))
            assert len(credit)==len(raw)
            for pct in (0,5,10,20,30,50):
                z=Q(100+pct,100-pct)**2
                observed=sum(v>1 for v in raw)
                separate=sum(v>z for v in raw)
                joint=sum(v>z for v in credit)
                assert 0<=separate<=joint<=observed
                yield (name,lag,pct,len(drop),len(valid_drop),len(members),strands,len(raw),
                       observed,separate,joint,joint-separate,format(joint/len(raw),'.9f'))


def run(root,out):
    fields='sample lag rate flags active_dates economies chains edges observed separate joint gain joint_share'
    records=list(rows(root))
    published={(r['sample'],int(r['lag']),int(r['rate'])):r for r in read(root/'tables/joint.csv')
               if r['sample'] in ('open','open_clean')}
    for r in records:
        key=r[:3]
        if key[0] in ('open','open_clean'):
            ref=published.pop(key)
            for k,v in zip(fields.split()[5:-1],r[5:-1]):
                assert int(ref[k])==v,(k,r,ref)
    assert not published
    dump(out,fields,records)
    print('extra date screen',len(records),'rows, including 36 references')


if __name__=='__main__':
    import sys
    run(Path(sys.argv[1]),Path(sys.argv[2]))
