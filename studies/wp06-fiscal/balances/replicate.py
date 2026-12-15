"""Self-contained offline reconstruction of WP06-F in a fresh temporary directory."""
import hashlib
import lzma
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent
BASE=('synthetic_pace.csv','pair_bounds.csv','pair_certificate.csv','summary.csv',
      'source_checks.csv','trajectory.csv','window.csv')
PROGRAMS=('fiscal_pace.py','pair_bounds.py','diagnostics.py','arrears.py','financing.py','levy.py')


def verify(name,exclude=(),take=None):
    count=0
    manifest=ROOT/name
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest,rel=line.split('  ',1)
        if rel in exclude or (take is not None and rel not in take): continue
        if hashlib.sha256((ROOT/rel).read_bytes()).hexdigest()!=digest:
            raise ValueError('Checksum mismatch '+rel+' in '+name)
        count+=1
    if count==0 or (take is not None and len(take)!=count):
        raise ValueError('Empty or incomplete checksum register '+name)
    print('Checked',count,'files against',name,flush=True)


def contents(file):
    data=file.read_bytes()
    return lzma.decompress(data) if file.suffix=='.xz' else data


def generate():
    env=dict(os.environ,PYTHONUTF8='1')
    with TemporaryDirectory(prefix='fiscal-check-') as directory:
        work=Path(directory)
        for name in [*PROGRAMS,'referee_audit.py','review/audit.py','evidence.csv','inputs.csv','financing/inputs.csv',
                     *(p.name for p in ROOT.glob('test_*.py'))]:
            (work/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/name,work/name)
        for program in PROGRAMS:
            subprocess.run([sys.executable,'-B',program],check=True,cwd=work,env=env)
        report=subprocess.check_output([sys.executable,'-B','referee_audit.py','synthetic_pace.csv'],
                                       cwd=work,env=env)
        if report.replace(b'\r\n',b'\n')!=(ROOT/'referee_checks.txt').read_bytes():
            raise ArithmeticError('Historical review output changed')
        if (ROOT/'review/checks.txt').read_bytes()!=(ROOT/'referee_checks.txt').read_bytes():
            raise ArithmeticError('Two historical check logs disagree')
        old=subprocess.check_output([sys.executable,'-B','review/audit.py','synthetic_pace.csv'],
                                    cwd=work,env=env)
        if old!=report: raise ArithmeticError('Audit adapter disagrees with the original')
        derived=list(BASE)
        for name in ('arrears','levy','financing'):
            files={p.name for p in (work/name).iterdir() if p.is_file()}
            expected={p.name for p in (ROOT/name).iterdir() if p.is_file()}
            if files!=expected: raise ValueError('File inventory changed '+str(files^expected))
            derived.extend(name+'/'+k for k in sorted(files) if k!='inputs.csv')
        for item in derived:
            if contents(ROOT/item)!=contents(work/item):
                raise ArithmeticError('Rebuilt file differs '+item)
        print('Matched',len(derived),'tables (CSV bytes after decompression) and historical check log',flush=True)
        subprocess.run([sys.executable,'-B','-m','unittest','-v'],cwd=work,check=True,env=env)


def main():
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError('Use Python 3.10 or later, with assertions enabled')
    verify('SHA256SUMS')
    for checksum in ('ARREARS','FINANCING','ROUNDING','LEVY'):
        verify(checksum+'.sha256')
    verify('review/handoff.sha256',exclude=('paper.tex','summary_de.md','README.md'))
    verify('review/pilot.sha256',take=('design.md','test_pace.py','fiscal_pace.py','synthetic_pace.csv'))
    generate()


if __name__=='__main__': main()
