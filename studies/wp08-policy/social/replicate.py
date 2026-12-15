"""Check the full chapter and rerun all numerical outputs from a source-only copy."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run
from shutil import copyfile
import csv,re,sys

HERE=Path(__file__).resolve().parent
GENERATED=set('''original/selection.csv original/covariance.csv figures/response.csv
results/archive_splits.csv results/catalogue.csv results/certificates.csv
results/companion.csv results/comparisons.csv results/selection_bounds.csv results/sign.csv'''.split())


def checksum(base,name,digest=None):
    data=(base/name).read_bytes()
    if digest is not None and sha256(data).hexdigest()!=digest:
        raise ValueError('Historic manifest drift: '+name)
    entries={}
    for row in data.decode().splitlines():
        value,p=row.split('  ',1)
        if p in entries or Path(p).is_absolute() or '..' in Path(p).parts:
            raise ValueError('Invalid checksum path: '+p)
        if sha256((base/p).read_bytes()).hexdigest()!=value:
            raise ValueError('Checksum mismatch: '+p)
        entries[p]=value
    return entries


def seal():
    index=checksum(HERE,'SHA256SUMS')
    checksum(HERE,'EXTENSION.sha256','a3d11370f8b5877768a51dcd0d18fd3289dc67c321deb998da5432a01bf04df8')
    checksum(HERE,'CATALOGUE.sha256','ef73f53ae08ce668b284258f86278e8818f68df9b3156329766f423831667b8f')
    checksum(HERE,'COMPANION.sha256','1619a834cd98d6dfb59847073bfc5fa216b34cfc313cf8849ab0266a08aa02e3')
    checksum(HERE,'SIGN.sha256','a37f17f6f9ec834790f3a9a0fc3d409a45e9cc52377634e1e78920adac6cd422')
    old=HERE/'original'
    archived=checksum(old,'SHA256SUMS','63a9ce1620e6eb774afc0918767b3ebc0230d67274514e3de0a2b16e8bdc74e6')
    assert len(archived)==10 and all(index['original/'+k]==v for k,v in archived.items())
    assert GENERATED<=index.keys()
    for name in ('results','figures','original','review','evidence'):
        assert {x.name for x in (HERE/name).iterdir() if x.is_file() and not x.name.startswith('.')}=={
            Path(k).name for k in index if Path(k).parent==Path(name)}
    def records(f):
        with (HERE/f).open(encoding='utf-8') as h:
            return list(csv.DictReader(h))
    q=records('evidence/searches.csv')
    h=records('evidence/hits.csv')
    assert len(q)==44 and len(h)==397
    for i,row in enumerate(q,1):
        assert row['id']==str(i)
        ranks=[int(e['rank']) for e in h if int(e['id'])==i]
        assert ranks==list(range(1,1+int(row['count'])))
    first={}
    for row in h:
        url=row['url']
        assert '?' not in url and '#' not in url and url.startswith(('https://','http://'))
        assert row['same_url_as']==first.get(url,'')
        first.setdefault(url,row['id']+'.'+row['rank'])
    assert len(first)==278
    assert [r['claim_id'] for r in records('claims.csv')]==['C.%02d'%i for i in range(1,20)]
    manuscript=(HERE/'paper.tex').read_text(encoding='utf-8')
    cited=set(re.findall(r'\\src\{([A-Z]+)\}',manuscript))
    defined=re.findall(r'\\Source\{([A-Z]+)\}',manuscript)
    assert cited==set(defined) and len(defined)==len(cited)==17
    assert manuscript.count('\\page{')==19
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
        execute(old,'audit.py','--write')
        checksum(old,'SHA256SUMS')
        for name in ('catalogue','moments','work'):
            execute(d,name+'.py')
        execute(d,'-m','unittest','test_social')
        execute(d,'review/verify.py')
        for f in sorted(GENERATED):
            if (d/f).read_bytes()!=(HERE/f).read_bytes():
                raise ValueError('Recomputed file differs: '+f)
        for part in ['figures','results']:
            assert set(x.name for x in (d/part).iterdir())==set((Path(x).name) for x in GENERATED if x.startswith(part+'/'))
    print('Recreated and matched',len(GENERATED),'outputs in temporary storage. Originals unchanged.')


if __name__=='__main__':
    main()
