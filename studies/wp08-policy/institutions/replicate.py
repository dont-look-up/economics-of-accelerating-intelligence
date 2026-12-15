"""Check the full chapter and rerun all numerical outputs from a source-only copy."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
from shutil import copyfile
import csv,sys

HERE=Path(__file__).resolve().parent
GENERATED=set('''original/checks.json original/appendix.tex original/frontier.tex results/agreements.csv results/paths.csv results/comparisons.csv figures/timing.csv'''.split())


def checksum(base,name,digest=None,omitted=()):
    data=(base/name).read_bytes()
    if digest is not None and sha256(data).hexdigest()!=digest:
        raise ValueError('Historic manifest drift: '+name)
    entries={}
    for row in data.decode().splitlines():
        value,p=row.split('  ',1)
        if p in entries or Path(p).is_absolute() or '..' in Path(p).parts:
            raise ValueError('Invalid checksum path: '+p)
        if p not in omitted and sha256((base/p).read_bytes()).hexdigest()!=value:
            raise ValueError('Checksum mismatch: '+p)
        entries[p]=value
    return entries


def seal():
    index=checksum(HERE,'SHA256SUMS')
    checksum(HERE,'EXTENSION.sha256')
    old=HERE/'original'
    archived=checksum(old,'SHA256SUMS')
    prior=checksum(old,'MANIFEST.original','87ff3b4cd1b6755bcf7c1ad38741a53e7da0f25464a6ff1f6d75b2e189923999',('paper.pdf',))
    assert prior.pop('paper.pdf')=='55793ea1969364cca9e446622660d7568fdcc979fae85f1031d09900bef511d5'
    assert prior==archived
    checksum(old,'DESIGN.sha256')
    checksum(old,'AMENDMENT.sha256')
    checksum(HERE,'FUNDING.sha256')
    assert GENERATED<=index.keys()
    for name in ('results','figures','original'):
        assert {x.name for x in (HERE/name).iterdir() if x.is_file() and not x.name.startswith('.')}=={
            Path(k).name for k in index if Path(k).parent==Path(name)}
    def records(f):
        with (HERE/f).open(encoding='utf-8') as h:
            return list(csv.DictReader(h))
    q=records('evidence/searches.csv')
    h=records('evidence/hits.csv')
    assert len(q)==23 and len(h)==196
    for i,row in enumerate(q,1):
        assert row['id']==str(i)
        ranks=[int(e['rank']) for e in h if int(e['id'])==i]
        assert ranks==list(range(1,1+int(row['count'])))
    assert len(records('claims.csv'))==24
    print('Verified all',len(index),'distributed files plus historic seals.',flush=True)
    return index


def execute(path,*args):
    run([sys.executable,'-B',*args],check=True,cwd=path)


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    index=seal()
    with TemporaryDirectory() as tmp:
        d=Path(tmp)
        for f in index:
            target=d/f
            target.parent.mkdir(parents=True,exist_ok=True)
            if f not in GENERATED:
                copyfile(HERE/f,target)
        old=d/'original'
        for name in ('audit','appendix','frontier'):
            execute(old,name+'.py','--write')
        execute(old,'audit.py','--hashes')
        execute(old,'-m','unittest','test_audit')
        execute(d,'settlement.py')
        execute(d,'-m','unittest','test_settlement')
        execute(d,'review/verify.py')
        for f in sorted(GENERATED):
            if (d/f).read_bytes()!=(HERE/f).read_bytes():
                raise ValueError('Recomputed file differs: '+f)
        for part in ['figures','results']:
            assert set(x.name for x in (d/part).iterdir())==set((Path(x).name) for x in GENERATED if x.startswith(part+'/'))
    print('Recreated and matched',len(GENERATED),'outputs in temporary storage. Originals unchanged.')


if __name__=='__main__':
    main()
