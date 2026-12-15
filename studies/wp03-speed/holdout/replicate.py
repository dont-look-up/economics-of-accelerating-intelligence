"""Read-only audit from fresh temporary files. Run with python3 -B replicate.py."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copyfile
import lzma
import subprocess
import sys

BASE=Path(__file__).resolve().parent
def main():
    ap=ArgumentParser()
    ap.add_argument('--data',type=Path,default=BASE.parent/'calendar'/'data'/'flows.csv')
    args=ap.parse_args()
    sources={args.data:'4c62726f9d2b7f00060176e8d7dae3206a16d196fbc2ac8c3da4d050b12830b2',
        args.data.with_name('manifest.csv'):'43cd524fb39f145fd74ba3eb791d9e3855d50c4e3d9e6819a039402df73c5eec'}
    for p,expected in sources.items():
        if sha256(p.read_bytes()).hexdigest()!=expected: raise ValueError('input mismatch '+p.name)
    with TemporaryDirectory() as tmp:
        stage=Path(tmp)/'holdout'
        raw=stage.parent/'calendar'/'data'
        stage.mkdir()
        raw.mkdir(parents=True)
        for p in sources: copyfile(p,raw/p.name)
        for f in ('holdout.py','render.py','verify.py','protocol.md'):
            copyfile(BASE/f,stage/f)
        for command in (('verify.py','--lock-only'),('holdout.py','score'),('verify.py',),('render.py',)):
            subprocess.run([sys.executable,'-B',*command],cwd=stage,check=True)
        files=sorted((stage/'results').glob('*.csv'))
        if len(files)!=8: raise ValueError('missing forecast file')
        for path in files+[stage/x for x in ['figure.csv','score_rows.tex','period_rows.tex']]:
            source=BASE/path.relative_to(stage)
            if path.name in ('durations.csv','monthly.csv'):
                stored=lzma.decompress(source.with_suffix('.csv.xz').read_bytes())
            else:
                stored=source.read_bytes()
            if path.read_bytes()!=stored:
                raise ValueError('archive mismatch '+path.name)
        print('All 8 numerical outputs and 3 manuscript inputs match byte for byte.')

if __name__=='__main__': main()
