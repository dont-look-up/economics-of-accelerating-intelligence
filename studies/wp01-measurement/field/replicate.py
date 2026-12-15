"""Run all suites and compare against the packaged evidence without writing to it."""
from argparse import ArgumentParser
import csv
import hashlib
import re
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

sys.dont_write_bytecode=True
import destinations as d
import extensions
import quality
import reading
import charts

ROOT=d.ROOT
RESULT=ROOT/'results'


def verify_file(path):
    for line in path.read_text().splitlines():
        h,name=line.split('  ',1)
        if hashlib.sha256((path.parent/name).read_bytes()).hexdigest()!=h:
            raise ValueError('hash mismatch in '+name)


def equal(a,b):
    if isinstance(a,dict):
        return (isinstance(b,dict) and set(a)==set(b)
                and all(equal(a[k],b[k]) for k in a))
    if isinstance(a,list):
        return (isinstance(b,list) and len(a)==len(b)
                and all(equal(x,y) for x,y in zip(a,b)))
    if type(a) in (int,float):
        return type(b) in (int,float) and math.isclose(a,b,rel_tol=0,abs_tol=1e-10)
    return a==b


def audit_links():
    def records(path):
        with (ROOT/path).open(encoding="utf-8",newline="") as handle:
            return list(csv.DictReader(handle))
    for file,n,b in [('survey/searches.csv',21,195),('acceptance/searches.csv',32,284),
                     ('searches.csv',33,319)]:
        rows=records(file)
        if len(rows)!=n or sum(int(r["returned_blocks"]) for r in rows)!=b:
            raise ValueError('search tally '+file)
    if sum(int(r['repeated_paths']) for r in rows)!=116:
        raise ValueError('repeat tally')
    ids={r['id'] for p in ('acceptance/evidence.csv','survey/evidence.csv')
         for r in records(p)}|{'H02a','H14','H15','H16'}
    for row in records('manifest.csv'):
        h=' '.join(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()
                   for f in row['input'].split())
        if h!=row['input_sha256_in_order'] or not set(row['source_ids'].split())<=ids:
            raise ValueError('input manifest '+row['dataset'])
    claims=records('claims.csv')
    text=(ROOT/'paper.tex').read_text(encoding='utf-8')
    if re.findall(r'\\tagged\{([^}]+)\}',text)!=[r['claim'] for r in claims]:
        raise ValueError('claim order')
    for row in claims:
        if row['source_ids']!='series design' and not set(row['source_ids'].split())<=ids:
            raise ValueError('claim source '+row['claim'])
        if not all((ROOT/f).is_file() for f in row['checks'].split()):
            raise ValueError('claim evidence '+row['claim'])
    # Tie inherited totals and the disaggregated article extraction together.
    old=json.loads((ROOT/'survey/inputs.json').read_text())['F01']
    selected=d.load()['all']
    for key,name in zip(('saves','same','different','breaks','leisure'),
                        ('any','same','other','breaks','leisure')):
        if selected[key]/1000!=old[name]:
            raise ValueError('source column '+key)


def run(fast):
    audit_links()
    for name in ('DESIGN.sha256','AMENDMENT.sha256','READING.sha256','ROW.sha256','DETECTION.sha256','RECALL.sha256',
                 'acceptance/DESIGN.sha256'):
        verify_file(ROOT/name)
    for name,script in [('survey','check.py'),('acceptance','bridge.py')]:
        folder=ROOT/name
        subprocess.run([sys.executable,'-B','-m','unittest','-q'],cwd=folder,check=True)
        fresh=json.loads(subprocess.check_output([sys.executable,'-B',script],cwd=folder))
        if not equal(fresh,json.loads((folder/'checks.json').read_text())):
            raise ValueError(name+' legacy output changed')
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        out=Path(tmp)
        d.run(out,RESULT/'certificates.csv' if fast else None)
        extensions.run(out,RESULT/'extra-proofs.csv' if fast else None)
        quality.run(out)
        reading.run(out)
        charts.run(out)
        names=lambda p:set(f.name for f in p.iterdir() if f.suffix in ('.csv','.tex','.json'))
        if names(out)!=names(RESULT):
            raise ValueError('missing or additional outputs')
        for name in names(out):
            if (out/name).read_bytes()!=(RESULT/name).read_bytes():
                raise ValueError(name+' output bytes differ')
        print('Verified',len(names(out)),'generated files and both inherited result sets.',
              'Checked archived certificates.' if fast else 'Fresh exact solves.')
    subprocess.run([sys.executable,'-B','-m','unittest','-q','test_field'],cwd=ROOT,check=True)


if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--verify',action='store_true',help='Verify existing certificates rather than re-optimize joint LPs')
    run(p.parse_args().verify)
