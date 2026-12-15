"""Offline clean-room replay, independent checks, and digest comparison."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
ORIGINAL=('analyze.py','test_entry.py','design.md','canada.csv','searches.json',
          'contrasts.csv','summary.csv','composition.csv')


def verify(path,only=None):
    tests=0
    for line in (ROOT/path).read_text(encoding='utf-8').splitlines():
        digest,key=line.split('  ')
        if only and key not in only:
            continue
        if sha256((ROOT/key).read_bytes()).hexdigest()!=digest:
            raise ValueError('Digest mismatch: '+key)
        tests+=1
    if tests<1 or (only and tests!=len(only)):
        raise ValueError(path)
    print('verified',tests,path,flush=True)


def replay():
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError('Run Python 3.10 or newer with assertions enabled')
    verify('review/earlier-checksums.txt',ORIGINAL)
    for manifest in ['DESIGN.sha256','POSTCHECK.sha256','BRIDGE.sha256',
                     'COMPARISONS.sha256','SCALE.sha256','SHA256SUMS']:
        verify(manifest)
    with TemporaryDirectory() as tmp:
        target=Path(tmp)
        (target/'review').mkdir()
        for file in [*ROOT.glob('*.py'),ROOT/'review/check.py',
                     ROOT/'canada.csv',ROOT/'comparisons.csv', ROOT/'COMPARISONS.sha256']:
            shutil.copyfile(file,target/file.relative_to(ROOT))
        for argv in (['analyze.py'],['review/check.py','.'],['extend.py'],['history.py'],
                     ['bridge.py'],['comparisons.py'],['annual_scale.py'],['-m','unittest','-v']):
            subprocess.run([sys.executable,'-B',*argv],cwd=target,check=True)
        expected=[ROOT/s for s in ('contrasts.csv','composition.csv','summary.csv')]
        expect={f.name for f in (ROOT/'results').glob('*.csv')}
        written={f.name for f in (target/'results').glob('*.csv')}
        if expect!=written:
            raise ValueError('Output file set differs')
        for f in expected+list((ROOT/'results').glob('*.csv')):
            if f.read_bytes()!=(target/f.relative_to(ROOT)).read_bytes():
                raise ValueError('Replay mismatch: '+f.name)
        print('Byte comparison passed for',len(expected)+len(expect),'outputs.')


if __name__=='__main__':
    replay()
