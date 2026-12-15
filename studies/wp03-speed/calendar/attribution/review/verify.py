"""Verify the internal attribution review, rebuilding under a temporary directory."""
import argparse
import csv
from contextlib import redirect_stdout
from io import StringIO
import compare
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from blind import HERE,TOL,analyse,digest

def verify_digests(name):
    seen=set()
    for line in (HERE/name).read_text().splitlines():
        sha,path=line.split('  ',1)
        file=HERE/path
        assert file.resolve().is_relative_to(HERE) and path not in seen,path
        assert digest(file)==sha,path
        seen.add(path)
    print(f'Verified {len(seen)} entries in {name}')

def check_reference(source,target):
    if source.read_bytes()==target.read_bytes():
        return 0.
    value=0.
    with source.open(newline='') as a, target.open(newline='') as b:
        for i,(left,right) in enumerate(zip(csv.reader(a),csv.reader(b),strict=True),1):
            for j,(x,y) in enumerate(zip(left,right,strict=True),1):
                if x==y:
                    continue
                assert '.' in x and '.' in y,(target,i,j,x,y)
                delta=abs(float(x)-float(y))
                assert delta<TOL,(target,i,j,x,y)
                value=max(value,delta)
    return value

def run(base):
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError('Use Python 3.10+ with assertions')
    for name in ('SCOPE.sha256','BLIND.sha256','SHA256SUMS'):
        verify_digests(name)
    with TemporaryDirectory(prefix='attribution-review-') as temp:
        generated=Path(temp)/'first'
        analyse(base,generated)
        originals=sorted((HERE/'first').glob('*.csv'))
        assert len(originals)==13
        assert {p.name for p in originals}=={p.name for p in generated.iterdir()}
        discrepancy=max(check_reference(f,generated/f.name) for f in originals)
        print('Largest difference from first-pass files',discrepancy)
    out=StringIO()
    with redirect_stdout(out):
        compare.report(base/'attribution')
    assert out.getvalue()==(HERE/'comparison.csv').read_text()
    print(out.getvalue(),end='')
    print('Independent attribution review passed')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--calendar',type=Path,default=HERE.parent.parent,help='WP03-C calendar directory')
    args=parser.parse_args()
    run(args.calendar.resolve())
