"""Verify the bundle and reproduce it in a temporary directory. Python >= 3.10, no packages."""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

if not __debug__ or sys.version_info < (3,10):
    raise RuntimeError('Use Python 3.10+ with assertions enabled')

import dictionary
import extract
import replay
import tests

ROOT=Path(__file__).resolve().parent
PREAMBLE='5ff499d2e227245a240f3bdf8cf625b71f6f8377a371f36d1ce57414e50350b3'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check_manifest(name,base):
    seen=set()
    for line in name.read_text(encoding='utf8').splitlines():
        sha,relative=line.split('  ',1)
        path=base/relative
        assert path.resolve().is_relative_to(base) and relative not in seen,relative
        assert digest(path)==sha,relative
        seen.add(relative)
    assert seen
    return seen

def inventory():
    seen=check_manifest(ROOT/'SHA256SUMS',ROOT)
    assert {'paper.pdf','paper.tex','dictionary.tsv','claims.tsv','review/SHA256SUMS'}<=seen
    assert all((ROOT/name).stat().st_size<500000 for name in seen)
    stages=sorted(ROOT.glob('*.sha256'))
    for path in stages:
        check_manifest(path,ROOT/'archive' if path.name=='archive.sha256' else ROOT)
    assert dictionary.generate(ROOT)==(ROOT/'dictionary.tsv').read_text(encoding='utf8')
    def tsv(name):
        with (ROOT/(name+'.tsv')).open(encoding='utf8',newline='') as f:
            return list(csv.DictReader(f,delimiter='\t'))
    queries=tsv('search')
    blocks=tsv('screen')
    reads=tsv('access')
    assert [len(queries),len(blocks),len(reads)]==[66,575,95]
    assert sum(int(x['strings']) for x in queries)==93
    assert sum(int(x['blocks']) for x in queries)==len(blocks)
    keys={(r['batch'],r['rank']) for r in blocks}
    assert len(keys)==len(blocks)
    for entry in queries:
        assert all((entry['batch'],str(i+1)) in keys for i in range(int(entry['blocks'])))
    assert all((r['batch'],r['rank']) in keys for r in reads)
    omitted=tsv('exclusions')
    assert len(omitted)==20 and {(r['batch'],r['rank']) for r in omitted}=={
        (r['batch'],r['rank']) for r in blocks if r['disposition']=='checked, not used'}
    ids={r['family'] for r in blocks if r['family']!='NA'}
    assert ids=={a+str(b+1) for a,n in zip('DKAB',[6,4,11,9]) for b in range(n)}
    assert {x['id'] for x in tsv('claims')}==ids
    for row in tsv('claims'):
        assert all((ROOT/file).is_file() for file in row['files'].split() if file!='NA')
    print(f'Validated {len(seen)} files, {len(stages)} stage records, search and calculation inventory.',flush=True)

def compare(reference,generated):
    if reference.read_bytes()==generated.read_bytes(): return True
    assert generated.suffix=='.csv',reference
    # A final decimal can change when platforms evaluate logarithms or trigonometric tails.
    with reference.open(encoding='utf8',newline='') as a, generated.open(encoding='utf8',newline='') as b:
        for i,(left,right) in enumerate(zip(csv.reader(a),csv.reader(b),strict=True),1):
            for j,(x,y) in enumerate(zip(left,right,strict=True),1):
                if x==y: continue
                assert ('.' in x or '.' in y) and math.isclose(float(x),float(y),abs_tol=5e-8,rel_tol=5e-10), (reference,i,j,x,y)
    return False

def build_paper(temp):
    series=ROOT/'../../../publications/v02'
    preamble=series if (series/'preamble.tex').is_file() else Path(os.environ.get('HISTORY_PREAMBLE_DIR',ROOT)).resolve()
    assert digest(preamble/'preamble.tex')==PREAMBLE,'series preamble changed'
    env=dict(os.environ)
    env['TEXINPUTS']='.'+os.pathsep+str(preamble)+os.pathsep
    args=['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',f'-output-directory={temp}','./paper.tex']
    for _ in range(2):
        p=subprocess.run(args,cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if p.returncode:
            raise RuntimeError(p.stdout.decode(errors='replace')[-1600:])
    log=(temp/'paper.log').read_text(errors='replace')
    alerts=[line for line in log.splitlines() if re.search(r'Overfull|Underfull|Warning:|^!',line)]
    assert not alerts,alerts
    assert re.search(r'\(29 pages, \d+ bytes\)',log),'unexpected page count'
    print('Recompiled manuscript with 29 pages and no alerts. Original PDF digest checked separately.',flush=True)

def run(args):
    inventory()
    archive=subprocess.check_output([sys.executable,'-B','archive/verify.py'],cwd=ROOT)
    assert json.loads(archive)==json.loads((ROOT/'archive/checks.json').read_text())
    with tempfile.TemporaryDirectory(prefix='historical-comparison-') as tmp:
        home=Path(tmp)
        source=args.source.resolve() if args.source else None
        if args.fetch:
            source=home/'source'
            extract.fetch(source)
        audit=[sys.executable,'-B','review/verify.py']
        if source is not None:
            audit+=['--source',str(source)]
            target=home/'archive-inputs'
            extract.process(source,target)
            outputs=list(target.iterdir())
            assert len(outputs)==11,len(outputs)
            for path in outputs:
                assert path.read_bytes()==(ROOT/'data'/path.name).read_bytes(),path.name
            print('Verified five original files and reproduced eleven input tables byte for byte.',flush=True)
        target=home/'tables'
        replay.replay(ROOT/'data',target)
        public={f.name for f in (ROOT/'tables').iterdir() if f.suffix in ('.csv','.tex')}
        assert {f.name for f in target.iterdir()}==public
        same=sum(compare(ROOT/'tables'/file,target/file) for file in sorted(public))
        print(f'Reproduced {len(public)} calculation outputs, {same} byte for byte.',flush=True)
        tests.run(ROOT/'data',target)
        sys.stdout.flush()
        subprocess.run(audit,cwd=ROOT,check=True)
        if args.paper:
            build_paper(home)
    print('Historical comparison verification passed.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--source',type=Path,help='Also compare the five original files in this directory')
    group.add_argument('--fetch',action='store_true',help='Also retrieve four pinned public inputs and read the project WP01-G frame')
    cli.add_argument('--paper',action='store_true',help='Also compile paper.tex twice using the common series preamble')
    run(cli.parse_args())
