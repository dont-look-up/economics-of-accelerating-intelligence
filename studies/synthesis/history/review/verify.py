"""Run the internal audit in a temporary workspace. Requires Python 3.10+."""
import argparse
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from blind import analyse
from membership import main as memberships
from compare import compare
from blocks import check as check_chains
from later import check as check_later
from raw import source_check
from screens import run as generate_screen

HERE=Path(__file__).resolve().parent


def manifest(file):
    rows=(HERE/file).read_text(encoding='utf-8').splitlines()
    for row in rows:
        code,local=row.split('  ',1)
        if sha256((HERE/local).read_bytes()).hexdigest()!=code:
            raise ValueError('Internal audit file mismatch '+local)
    assert rows
    return len(rows)


def check_report(log,fn,*args):
    output=io.StringIO()
    with redirect_stdout(output):
        fn(*args)
    if output.getvalue()!=(HERE/log).read_text(encoding='utf-8'):
        raise AssertionError('Recomputed report differs '+log)


def compare_file(from_path,to_path):
    if from_path.read_bytes()==to_path.read_bytes():
        return
    # Transcendental functions can vary slightly by platform. The exact
    # rational columns and all category decisions must still match.
    if from_path.name=='growth.csv':
        with from_path.open() as a,to_path.open() as b:
            for left,right in zip(csv.reader(a),csv.reader(b),strict=True):
                if left==right: continue
                if left[:-1]!=right[:-1] or abs(float(left[-1])-float(right[-1]))>5e-13:
                    raise ValueError('Numerical or key mismatch in growth audit')
        return
    raise ValueError('Recomputed file differs '+str(from_path.name))


def run(root,source=None):
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError('Use Python 3.10 or newer with assertions enabled')
    for f in ('SCOPE.sha256','BLIND.sha256','SCREENS.sha256','SHA256SUMS'):
        print('Verified',f,manifest(f),'entries')
    with TemporaryDirectory(prefix='history-review-') as temp:
        out=Path(temp)/'first'
        check_report('before.txt',analyse,root,out)
        check_report('membership.txt',memberships,out,root)
        assert {f.name for f in out.iterdir()}=={f.name for f in (HERE/'first').iterdir() if f.suffix=='.csv'}
        for table in out.iterdir():
            compare_file(table,HERE/'first'/table.name)
        print('Reproduced frozen calculations')
        compare(root,out)
        check_later(root)
        check_chains(root)
        generated=Path(temp)/'screens.csv'
        generate_screen(root,generated)
        compare_file(generated,HERE/'screens.csv')
        if source is None:
            print('Source-byte check skipped. Supply --source with the original files to repeat.')
        else:
            check_report('raw.txt',source_check,root,source)
            print('Independent source-byte check matched the saved log.')
    print('Internal historical audit passed')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--chapter',type=Path,default=HERE.parent)
    cli.add_argument('--source',type=Path)
    opts=cli.parse_args()
    run(opts.chapter.resolve(),opts.source.resolve() if opts.source else None)
