"""Read-only offline reproduction entry point. Run with python3 -B replicate.py."""
import csv
from hashlib import sha256
from pathlib import Path
from shutil import copy2
from subprocess import run
import sys
from tempfile import TemporaryDirectory

BASE=Path(__file__).resolve().parent


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_manifest(name):
    rows=(BASE/name).read_text(encoding='utf-8').splitlines()
    paths=[]
    for row in rows:
        expect,path=row.split('  ',1)
        if digest(BASE/path)!=expect:
            raise RuntimeError('SHA-256 mismatch on '+path)
        paths.append(path)
    print('Checked',name,len(paths),flush=True)
    return paths


def reproduce():
    if not __debug__:
        raise RuntimeError('Run without optimization so checks remain active')
    originals=check_manifest('ORIGINAL.sha256')
    check_manifest('EXTENSION.sha256')
    paths=check_manifest('SHA256SUMS')
    with TemporaryDirectory(prefix='allocation-') as tmp:
        folder=Path(tmp)
        for path in paths:
            if path.startswith(('results/','figures/')) or path.endswith('.pdf'):
                continue
            dest=folder/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            copy2(BASE/path,dest)
        def execute(*args):
            print('Executing',*args,flush=True)
            run([sys.executable,'-B',*args],check=True,cwd=folder)
        execute('relief.py')
        for path in originals:
            if path in ('synthetic_states.csv','synthetic_frontier.csv'):
                if digest(folder/path)!=digest(BASE/path):
                    raise RuntimeError('Recreated archive differs on '+path)
        # The floating point district solver can use different but equally
        # valid dual supports. Compare objectives and check both witnesses.
        execute('review/check.py','.')
        execute('district.py')
        execute('review/check.py','.')
        def districts(base):
            with (base/'synthetic_district.csv').open(newline='') as fp:
                return {(r['weight'],r['smooth']):float(r['worst']) for r in csv.DictReader(fp)}
        old,new=districts(BASE),districts(folder)
        assert len(old)==len(new)==8 and all(abs(old[k]-new[k])<1e-9 for k in old)
        copy2(BASE/'synthetic_district.csv',folder/'synthetic_district.csv')
        execute('publish.py')
        generated={p.relative_to(folder).as_posix() for d in ('results','figures')
                   for p in (folder/d).iterdir() if p.is_file()}
        assert generated=={p for p in paths if p.startswith(('results/','figures/'))}
        for path in generated:
            if digest(BASE/path)!=digest(folder/path):
                raise RuntimeError('Regenerated result differs on '+path)
        execute('-m','unittest','-v')
        execute('review/audit_extension.py')
        print('Verified',len(generated),'generated files byte for byte.',flush=True)


if __name__=='__main__':
    reproduce()
