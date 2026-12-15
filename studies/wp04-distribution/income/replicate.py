"""Read-only archive replay. Full sweep uses C++17. No network or packages."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
import sys

ROOT=Path(__file__).resolve().parent
BASE='''synthetic_income.csv derived.txt review/unbundled.csv rankings.csv
sensitivity.csv exact_bounds.csv source_checks.txt theorem_checks.txt prices.csv
decomposition.csv'''.split()


def hashes(directory,filename='SHA256SUMS'):
    data={}
    for line in (directory/filename).read_text(encoding='utf-8').splitlines():
        digest,name=line.split('  ',1)
        filename_path=Path(name)
        if filename_path.is_absolute() or '..' in filename_path.parts or name in data:
            raise ValueError('Invalid checksum path '+name)
        if sha256((directory/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Checksum mismatch '+name)
        data[name]=digest
    return data


def execute(cwd,*args,quiet=False,expected=None):
    cmd=[sys.executable,'-B',*args]
    p=run(cmd,cwd=cwd,check=True,capture_output=expected is not None or quiet)
    if expected and p.stdout!=(cwd/expected).read_bytes():
        raise ValueError('Generated output differs from '+expected)


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--python-only',action='store_true',
                    help='Verify the saved sweep digest and skip recompiling the independent C++ sweep.')
    args=ap.parse_args()
    if not __debug__:
        raise RuntimeError('Enable assertions for replay.')
    index=hashes(ROOT)
    hashes(ROOT,'EXTENSION.sha256')
    hashes(ROOT/'baseline')
    hashes(ROOT/'bounds')
    print('Verified all',len(index),'archived paths and the three earlier seals.',flush=True)
    with TemporaryDirectory(prefix='income-replay-') as folder:
        target=Path(folder)
        generated={'baseline/'+n for n in BASE}
        generated.update(n for n in index if n.startswith(('figures/','results/')))
        for name in index:
            path=target/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name not in generated:
                copyfile(ROOT/name,path)
        b=target/'baseline'
        for cmd in [('income.py',),('validation.py',),('review/pairing.py',),
                    ('supplement.py','--write')]:
            execute(b,*cmd)
        execute(b,'-m','unittest','test_income','test_supplement')
        execute(b,'review/check.py')
        c=target/'bounds'
        if args.python_only:
            execute(c,'check.py',expected='arithmetic.txt')
            execute(c,'search_cases.py',expected='search.txt')
            print('Saved all-rank sweep verified by digest only (--python-only).')
        else:
            execute(c,'reproduce.py')
        for script in ('transport','baskets','welfare','transfers','reach','profiles'):
            execute(target,script+'.py',quiet=True)
        execute(target,'verify.py')
        different=[f for f in sorted(generated) if (target/f).read_bytes()!=(ROOT/f).read_bytes()]
        if different:
            raise ValueError('Byte differences after numerical checks: '+', '.join(different))
        for part in ['figures','results']:
            if {f.name for f in (target/part).iterdir()}!={f.name for f in (ROOT/part).iterdir()}:
                raise ValueError('Unexpected output set in '+part)
    print('Matched',len(generated),'regenerated files byte for byte. Originals were read only.')


if __name__=='__main__':
    main()
