"""Read-only local replay. No network. Optional --raw FOLDER with eleven pinned inputs."""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import core
import extract
import graphics
import measure
import policy
import train

ROOT=Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Use ordinary Python with assertions enabled.")

def integrity(manifest, overlay=False):
    for line in manifest.read_text(encoding='utf8').splitlines():
        expected,filename=line.split(None,1)
        p=manifest.parent/filename
        if overlay and not p.exists():
            p=ROOT/filename
        if sha256(p.read_bytes()).hexdigest()!=expected:
            raise ValueError(f"{manifest.name} mismatch: {filename}")

def compare(old,new):
    if old.read_bytes()==new.read_bytes():
        return True
    assert old.suffix=='.csv',old
    a,b=core.data(old),core.data(new)
    assert len(a)==len(b),old
    for i,(x,y) in enumerate(zip(a,b),start=2):
        assert list(x)==list(y),old
        for k,v in x.items():
            u=y[k]
            if u==v: continue
            assert u and v and ('.' in u or '.' in v),(old,i,k,v,u)
            assert math.isclose(float(u),float(v),abs_tol=1e-8,rel_tol=1e-10),(old,i,k,v,u)
    return False

def same_folder(old,new,suffix='.csv'):
    saved=sorted(p.name for p in old.glob('*'+suffix))
    assert saved and sorted(p.name for p in new.glob('*'+suffix))==saved
    identical=sum(compare(old/name,new/name) for name in saved)
    print(old.relative_to(ROOT),len(saved),'replayed files,',identical,'byte-identical')

def child(*args,cwd=ROOT):
    subprocess.run([sys.executable,'-B',*map(str,args)],cwd=cwd,check=True)

def endpoints():
    # Cases with equal trigram bags can have nonidentical sequences.
    assert core.canonical('  e\u0301\n  x')=='é x'
    assert core.agreement('aaabaa','aabaaa')==99
    assert core.agreement('x','y')==0
    assert core.agreement('é','é')==100
    assert extract.years('X ١٩٩٨ : 1998 + 21998 + 0982')==extract.years('1998 1998')
    assert policy.optimum([(5,1),(10,5)],F(1,20))[0]==0
    assert policy.optimum([(20,1)],F(1,20))[0]==20
    assert policy.optimum([(19,0),(5,5)],F(1,20))[0]==20
    assert policy.fixed_volume([(5,0),(95,95)])==F(1,2)
    assert F(95,100)**59 < F(1,20) < F(95,100)**58

def audit_main(base):
    def read(file): return core.data(base/(file+'.csv'))
    def pick(rows,**kw):
        r,=(r for r in rows if all(r[k]==v for k,v in kw.items()))
        return r
    timing=read('timing')
    assert sum(int(d['reproduced']) for d in timing if d['sample']=='B')==12
    assert sum(int(d['large']) for d in timing if d['sample']=='B')==6
    assert min(float(d['fixed_release']) for d in timing if d['engine']=='pe1')>5
    for engine in core.ENGINES:
        for d in read('acceptance'):
            if d['engine']!=engine: continue
            order=pick(read('baskets'),engine=engine,sample='B',group=d['group'])
            assert int(d['untouched'])==int(d['positive'])
            assert abs(float(d['release_same'])+float(d['release_changed'])-float(order['release']))<1e-8
        timer=pick(read('baskets'),engine=engine,sample='timer',group='all')
        assert round(float(timer['h']))==337813651 and int(timer['n'])==2478
        # Training decisions and every empirical point of the held-out curve.
        cutoff=pick(core.data(ROOT/'training.csv'),release=engine)
        for fold,t in [('train',179587894),('test',163455021)]:
            q=[d for d in read('curve_'+engine) if d['fold']==fold and d['loss']=='same']
            assert len(q)==102 and {int(d['h']) for d in q}=={t}
            assert sorted(int(d['cutoff']) for d in q)==list(range(102))
            assert not any(int(r['passes']) for r in q)
            if fold=='train':
                k=min((int(r['cutoff']) for r in q if int(r['bypass_h'])>=max(1,20*int(r['bad_h']))),default=101)
                assert int(cutoff['threshold'])==k==101
            total=defaultdict(int)
            for r in q:
                for a in ('n','h','e'):
                    assert 0<=int(r['bad_'+a])<=int(r['bypass_'+a])<=int(r[a])
                assert bool(r['mismatch'])==bool(int(r['bypass_h']))
                total[int(r['cutoff'])]=int(r['bypass_h'])
            assert all(total[k]>=total[k+1] for k in range(101))
            assert total[101]==0 and total[0]==t
        s=[r for r in read('oracle_'+engine) if r['fold']=='test' and r['group']=='all']
        for d in s:
            large=F(d['max_coverage'])>=10
            risk=F(d['min_loss_at_10'])<=F(d['tolerance'])
            assert large==risk and large==(d['impossible_10']=='0')
        for d in read('tariff'):
            assert int(d['guaranteed'])<=int(d['possible'])<=34
            if d['sample']=='B' and d['statistic']=='median' and d['percentile']=='p50':
                assert int(d['guaranteed'])==2 and int(d['possible'])==3
                assert int(d['possible_full'])==13
    assert sum(len(core.data(p)) for p in base.glob('*.csv'))==7195

def audit_supplements(tmp):
    for folder,script in [('validation','panels.py'),('manuals','cases.py'),('retry','audit.py')]:
        child(ROOT/folder/script,tmp/folder)
        same_folder(ROOT/folder/'output',tmp/folder)
    child(ROOT/'prices/check.py',tmp/'p.csv')
    compare(ROOT/'prices/results.csv',tmp/'p.csv')
    # Check unpaired service alternatives against the separately computed budgets.
    budgets=core.data(tmp/'tables/budget.csv')
    vols=core.data(tmp/'tables/baskets.csv')
    inputs=core.data(ROOT/'prices/chart.csv')
    for d in core.data(tmp/'p.csv'):
        def sel(o):return o['group']==d['direction'] and o['engine']=='pe1' and o['sample']==d['sample']
        b,=(b for b in budgets if sel(b) and b['percentile']==d['wage'])
        v,=(v for v in vols if sel(v))
        q,=(q for q in inputs if q['target']==d['direction'])
        g=F(q[d['service']])-F(q['PEMT'])
        assert abs(g-F(d['gap_mid']))<F(1,10**8)
        assert F(b['budget'])/int(v['words'])<g-F(1,100)
        assert abs(F(d['contribution_mid'])-(F(b['budget'])-int(v['words'])*g))<F(1,10**8)
    # Verify all joint rounding witnesses by direct rational substitution.
    source={d['system']:d for d in core.data(ROOT/'retry/table.csv')}
    fixed={}
    for d in core.data(tmp/'retry/joint.csv'):
        i,j=d['model'],d['unit']
        a=source[i]
        unit={'time':'minutes','cost':'dollars'}[j]
        H,R,w,s=(F(d[k+'_exact']) for k in ('H','R','win','naive'))
        for key,f in [(('H',j),H),(('R',j),R),(('win',i),w)]:
            assert f==fixed.setdefault(key,f)
        assert abs(100*w-F(a['win_percent']))<F(1,20)
        for u,p in [(H,'H_'+unit),(R,'R_'+unit),(s,'raw_'+j)]:
            assert abs(u-F(a[p]))<F(1,2)
        cost=R/H+1/s
        assert abs(1/(cost+1-w)-F(a['once_'+j]))<F(1,200)
        assert abs(w/cost-F(a['many_'+j]))<F(1,200)
    rows=core.data(tmp/'retry/ratios.csv')
    assert sum(int(d[k+'_point_match']) for d in rows for k in ('one','many'))==12
    assert all(F(d['two_concordant'])<=F(d['two_iid'])<=F(d['two_best']) for d in rows)
    print('All 210 price comparisons and the joint GDPval witnesses passed.')

def provenance():
    """Only check traceability here. Reading a URL does not verify the economics."""
    def read(file):
        return core.data(ROOT/file,delimiter='\t',quoting=csv.QUOTE_NONE)
    claims=read('claims.tsv')
    assert [r['claim'] for r in claims]==[f'WP01A{j:02d}' for j in range(1,16)]
    paper=(ROOT/'paper.tex').read_text(encoding='utf8')
    for r in claims:
        assert all(r.values())
        for f in r['records'].split():
            assert (ROOT/f).is_file(),f
        for s in r['sources'].split():
            assert r'\src{'+s+'}' in paper,s
    requests=read('sources/queries.tsv')
    results=read('sources/listed.tsv')
    access=read('sources/access.tsv')
    assert (len(requests),len(results),len(access))==(28,271,85)
    assert len({r['lookup'] for r in access})==len(access)
    keys={row['return_id'] for row in results}
    assert len(keys)==len(results)
    assert all(r['via'] in keys or r['via']=='direct' for r in access)
    for r in requests:
        assert int(r['terms'])==len(r['queries'].split(' || '))
        assert int(r['returns'])==sum(k.startswith('A'+r['request']+'.') for k in keys)
    assert all(r['address'].startswith('https://') and '?' not in r['address'] for r in access)
    first={}
    for r in results:
        a=r['return_id']
        first[a]=r['first_occurrence']
        assert first[a] in first and first[first[a]]==first[a]
    pinned=core.data(ROOT/'data/archives.csv')
    lines=(ROOT/'sources/archives.tsv').read_text(encoding='utf8').splitlines()
    assert len(pinned)==len(lines)==11
    for r,s in zip(pinned,lines):
        assert s==r['local']+'\thttps://raw.githubusercontent.com/'+'/'.join(
                   r[k] for k in ('repository','commit','file'))
    for file,n in [('reduced/clocks',78),('tables/baskets',20),('tables/budget',100),
                   ('tables/tariff',60),('tables/timing',12)]:
        name=Path(file+'.csv')
        old,new=(core.data(p/name) for p in (ROOT/'first',ROOT))
        differences=[(a,b) for a,b in zip(old,new) if a!=b]
        assert len(old)==len(new) and len(differences)==n
        for a,b in differences:
            if 'sample' in a:
                assert a['sample']==b['sample']=='timer'
            else:
                assert all(k.startswith('timer_') for k in a if a[k]!=b[k])
    print('All 15 claim routes, source lists and the scope of the clock correction passed.')

def first_clock(raw,tmp):
    """Rebuild the superseded run in isolation. Never alter the corrected inputs."""
    stage=tmp/'first_run'
    stage.mkdir()
    shutil.copy2(ROOT/'core.py',stage)
    shutil.copy2(ROOT/'first/extract.py',stage)
    shutil.copytree(ROOT/'data',stage/'data')
    child('extract.py',raw.resolve(),stage/'reduced',cwd=stage)
    measure.REDUCED=stage/'reduced'
    measure.run(stage/'tables')
    policy.run(stage/'tables')
    for folder in ['reduced','tables']:
        expected={x.name for x in (ROOT/folder).glob('*.csv')}
        assert expected=={x.name for x in (stage/folder).glob('*.csv')}
        for f in sorted(expected):
            older=ROOT/'first'/folder/f
            compare(older if older.is_file() else ROOT/folder/f,stage/folder/f)
    print('Reconstructed the archived first run with its original timer selection.')

def replay(raw=None):
    for p in (ROOT,ROOT/'first',ROOT/'manuals',ROOT/'validation',ROOT/'retry',ROOT/'prices'):
        for f in p.glob('*.sha256'):
            if f == ROOT/'paper.sha256':
                # The manuscript can be compiled separately after the numerical run.
                digest, dest = f.read_text().split()
                assert len(bytes.fromhex(digest))==32 and dest=='build/paper.pdf'
                continue
            integrity(f,p.name=='first')
    for p in ('review','manuals/review','validation/review'):
        integrity(ROOT/p/'SHA256SUMS')
    integrity(ROOT/'SHA256SUMS')
    provenance()
    endpoints()
    with tempfile.TemporaryDirectory(prefix='wp01a-') as d:
        tmp=Path(d)
        if raw:
            raw=core.checked_source(raw)
            first_clock(raw,tmp)
            train.train(raw,tmp/'training.csv')
            compare(ROOT/'training.csv',tmp/'training.csv')
            extract.reduce(raw,tmp/'reduced')
            same_folder(ROOT/'reduced',tmp/'reduced')
            measure.REDUCED=tmp/'reduced'
        measure.run(tmp/'tables')
        policy.run(tmp/'tables')
        same_folder(ROOT/'tables',tmp/'tables')
        audit_main(tmp/'tables')
        audit_supplements(tmp)
        graphics.run(tmp/'figures')
        same_folder(ROOT/'figures',tmp/'figures','.tex')
        child('review/verify.py',cwd=ROOT/'manuals')
        child('review/verify.py',cwd=ROOT/'validation')
        if raw:
            # The review script uses a chapter layout with a local build/ directory.
            copy=tmp/'review_root'
            copy.mkdir()
            for p in ('DESIGN.sha256','SELECTION.sha256','INPUTS.sha256','design.md',
                      'selection.md','validation.md','data','sources','tables'):
                if (ROOT/p).is_dir(): shutil.copytree(ROOT/p,copy/p)
                else: shutil.copy2(ROOT/p,copy/p)
            (copy/'build').symlink_to(raw.resolve(),target_is_directory=True)
            child(ROOT/'review/verify.py','--root',copy,'--raw')
        else:
            child(ROOT/'review/verify.py')
    print('WP01-A replay complete. Source mode:', 'eleven public archives' if raw else 'published aggregates')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path,help='optional folder with the 11 original files in data/archives.csv')
    replay(parser.parse_args().raw)
