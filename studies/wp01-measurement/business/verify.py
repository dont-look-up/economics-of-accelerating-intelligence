"""Verify WP01-B, regenerate calculations in temporary storage and replay both reviews."""
import argparse
from collections import Counter
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

if not __debug__ or sys.version_info < (3,11):
    raise RuntimeError('Use Python 3.11+ with assertions enabled')

import dictionary
import graphics
import issue
import replay
import tests

ROOT = Path(__file__).resolve().parent
PREAMBLE = '5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3'
FRAME = 'e60cccc0eb94eb3474beb565523802fea29b8558dd0bba16b99bda82918d4ad3'
ISSUE = 'fffef805eec1e9ffad1ca4c9387ed057b8ef7c90da3ddfc58edf838c1de24fc7'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_file(path):
    seen=set()
    for line in path.read_text(encoding='utf8').splitlines():
        expected,name=line.split('  ',1)
        entry=(path.parent/name).resolve()
        assert entry.is_relative_to(ROOT) and entry not in seen and entry!=path,name
        assert digest(entry)==expected,name
        seen.add(entry)
    assert seen
    return seen


def inventory():
    all_files=verify_file(ROOT/'SHA256SUMS')
    assert all(p.stat().st_size<500_000 for p in all_files)
    required=['README.md','DE.md','evidence.md','dictionary.md','claims.tsv','response.md',
              'paper.pdf','paper.tex','forward/README.md','forward/ISSUED.sha256',
              'review/SHA256SUMS','review-transfer/SHA256SUMS']
    assert all(ROOT/r in all_files for r in required)
    records=sorted(ROOT.glob('*.sha256'))
    assert len(records)==17
    for record in records+[ROOT/k for k in required[-3:]]:
        assert record in all_files
        assert verify_file(record)<=all_files
    assert digest(ROOT/'forward/ISSUED.sha256')==ISSUE
    assert dictionary.generate(ROOT)==(ROOT/'dictionary.tsv').read_text(encoding='utf8')
    assert all(ROOT/r['file'] in all_files for r in tests.read('dictionary.tsv'))
    print(f'Checked {len(all_files)} study files, {len(records)} stage manifests, the issue and both review manifests.',flush=True)
    return all_files


def evidence(files):
    def log(name):
        return tests.read('sources/'+name+'.tsv')
    q,s,a,b=map(log,('search','screen','access','references'))
    assert [len(table) for table in (q,s,a,b)]==[102,1005,302,44]
    assert sum(int(r['strings']) for r in q)==202
    expected=set()
    for r in q:
        assert len(json.loads(r['queries_json']))==int(r['strings'])
        expected.update(r['batch']+'.'+str(k+1) for k in range(int(r['hits'])))
    assert {r['hit'] for r in s}==expected and len(expected)==len(s)
    lookups={r['id'] for r in a}
    refs={r['id'] for r in b}
    seen={}
    for r in s:
        key=re.sub('^https?://www[.]','https://',r['url'])
        assert r['prior_url']==seen.get(key,''),r['hit']
        seen.setdefault(key,r['hit'])
        assert set(r['opens'].split())<=lookups
        assert r['reference'] in refs|{''}
    assert len(seen)==525
    assert all(r['origin']=='direct' or r['origin'] in expected for r in a)
    assert Counter(r['status'] for r in a)=={'retrieved':265,'failed':31,'limited':6}
    assert all(r['reference'] in refs|{''} for r in a)
    for filename in ['sources/references.tsv','data/locators.tsv','monthly/locators.tsv','india/locators.tsv']:
        assert all(r['read_id'] in lookups|expected for r in tests.read(filename))
    claims=tests.read('claims.tsv')
    assert len(claims)==len({r['claim'] for r in claims})
    for r in claims:
        assert set(r['sources'].split())<=refs|{'WP01-G'}
        assert all(ROOT/f in files for f in r['records'].split())
    tex=(ROOT/'paper.tex').read_text(encoding='utf8')
    assert Counter(re.findall(r'\\source\{([A-Z]\d+)\}',tex))==Counter(refs)
    assert tex.count(r'\captionof{figure}')==6
    print(f'Checked {len(claims)} claim records and all search, locator and bibliography keys.',flush=True)


def check_frame(path):
    assert digest(path)==FRAME, 'WP01-G reference frame differs from the pinned vintage'
    with path.open(encoding='utf8',newline='') as f:
        source={r['code']:r for r in csv.DictReader(f)}
    for r in tests.read('coverage.csv'):
        assert all(r[k]==source[r['code']][k] for k in r),r
    print('Confirmed six geographic rows against the pinned WP01-G frame.',flush=True)


def compare(source,new):
    if source.read_bytes()==new.read_bytes():
        return True
    if source.suffix=='.tex':
        assert source.read_text()==new.read_text(),source
        return False
    assert source.suffix=='.csv',source
    # Different libm implementations can affect the last decimal of an estimated coefficient.
    with source.open(encoding='utf8',newline='') as a,new.open(encoding='utf8',newline='') as b:
        for i,(left,right) in enumerate(zip(csv.reader(a),csv.reader(b),strict=True),1):
            for j,(x,y) in enumerate(zip(left,right,strict=True),1):
                if x==y:
                    continue
                assert ('.' in x or '.' in y) and math.isclose(
                    float(x),float(y),abs_tol=1e-8,rel_tol=1e-10),(source,i,j,x,y)
    return False


def replay_data(home):
    calculations=replay.reconstruct()
    calculations.write(home/'tables')
    graphics.write(calculations,home/'tables')
    forecasts=issue.reconstruct()
    forecasts.write(home/'forward')
    nrows=sum(map(len,calculations.values.values()))
    assert len(calculations.fields)==46 and nrows==7190
    assert len(forecasts.fields)==5 and sum(map(len,forecasts.values.values()))==2027
    for directory in ('tables','forward'):
        archive=ROOT/directory
        names={f.name for f in archive.iterdir() if f.suffix in ('.csv','.tex')}
        dest=home/directory
        assert {f.name for f in dest.iterdir()}==names
        identical=sum(compare(archive/file,dest/file) for file in sorted(names))
        print(f'Reconstructed {len(names)} files in {directory}, {identical} byte for byte.',flush=True)


def typeset(home):
    folder=(ROOT/'../../../publications/v02').resolve()
    if not (folder/'preamble.tex').is_file():
        folder=Path(os.environ.get('BUSINESS_PREAMBLE_DIR',str(ROOT))).resolve()
    assert digest(folder/'preamble.tex')==PREAMBLE,'Series preamble differs from the pinned file'
    env=dict(os.environ,TEXINPUTS='.'+os.pathsep+str(folder)+os.pathsep)
    args=['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',
          f'-output-directory={home}','./paper.tex']
    for _ in range(2):
        run=subprocess.run(args,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if run.returncode:
            raise RuntimeError(run.stdout.decode(errors='replace')[-1800:])
    log=(home/'paper.log').read_text(errors='replace')
    alerts=[s for s in log.splitlines() if re.search(r'Overfull|Underfull|Warning:|^!',s)]
    assert not alerts,alerts
    assert re.search(r'\(42 pages, \d+ bytes\)',log), 'unexpected page count'
    print(f"Recompiled manuscript, 42 pages, {(home/'paper.pdf').stat().st_size:,} bytes, no layout alerts.")


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--paper',action='store_true',help='Compile the manuscript twice using the series preamble')
    cli.add_argument('--frame',type=Path,help='Verify geographic inputs against the pinned WP01-G frame.csv')
    args=cli.parse_args()
    evidence(inventory())
    if args.frame:
        check_frame(args.frame)
    with TemporaryDirectory(prefix='business-replay-') as directory:
        home=Path(directory)
        replay_data(home)
        tests.run()
        for sub in ('review','review-transfer'):
            subprocess.run([sys.executable,'-B',sub+'/verify.py'],cwd=ROOT,check=True)
        if args.paper:
            typeset(home)
    print('WP01-B verification complete.')
