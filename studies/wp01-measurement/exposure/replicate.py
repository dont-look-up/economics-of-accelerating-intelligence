"""Offline isolated replay from studies/wp01-measurement/exposure/."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from inputs import ROOT, world_folder, GFILES


def verify(manifest):
    n=0
    folder=manifest.parent if manifest.parent.name=='results' else ROOT
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest,path=line.split('  ',1)
        if hashlib.sha256((folder/path).read_bytes()).hexdigest()!=digest:
            raise ValueError('Digest mismatch '+path)
        n+=1
    if not n:
        raise ValueError(manifest)
    print('Verified',n,manifest.relative_to(ROOT),flush=True)


def replay(global_dir):
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError('Use Python 3.10 or newer with assertions enabled')
    for manifest in ['DESIGN.sha256','WORK-DESIGN.sha256','audit/BLIND.sha256',
                     'REVISION.sha256','COVERAGE.sha256','POOLING.sha256','BENCHMARKS.sha256',
                     'results/SHA256SUMS','SHA256SUMS']:
        verify(ROOT/manifest)
    if global_dir is None and not (ROOT.parent/'global').is_dir():
        local_checkout=ROOT.parents[1]/'economics-of-accelerating-intelligence/studies/wp01-measurement/global'
        if local_checkout.is_dir():
            global_dir=local_checkout
    g=world_folder(global_dir)
    with TemporaryDirectory() as tmp:
        work=Path(tmp)/'exposure'
        local=Path(tmp)/'global'
        for prefix,source,files in [(local,g,list(GFILES)),
                                    (work,ROOT,[p.name for p in ROOT.glob('*.py')]+
                                     ['design.md','work-design.md','audit/reconstruct.py']+
                                     ['data/'+f.name for f in (ROOT/'data').glob('*.csv')])]:
            for filename in files:
                (prefix/filename).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(source/filename,prefix/filename)
        env=dict(os.environ,WP01_GLOBAL=str(local),PYTHONUTF8='1')
        exe=[sys.executable,'-B']
        output=subprocess.check_output(exe+['audit/reconstruct.py'],cwd=work,env=env)
        if output!=(ROOT/'audit/before.txt').read_bytes():
            raise ValueError('Independent reconstruction changed')
        print('Blind log byte comparison passed',flush=True)
        (work/'audit/before.txt').write_bytes(output)
        for program in ['analyze.py','followup.py','pooling.py','benchmarks.py']:
            subprocess.run(exe+[program],cwd=work,check=True,env=env)
        count=0
        for directory in ['results','extension']:
            expected={p.name for p in (ROOT/directory).iterdir() if p.is_file()}
            actual={p.name for p in (work/directory).iterdir() if p.is_file()}
            if expected!=actual: raise ValueError('Output set differs '+str(expected^actual))
            for file in sorted(expected):
                if (ROOT/directory/file).read_bytes()!=(work/directory/file).read_bytes():
                    raise ValueError('Output mismatch '+file)
                count+=int(file.endswith('.csv'))
        print('Byte comparison passed for',count,'CSV files',flush=True)
        subprocess.run(exe+['-m','unittest','-v'],cwd=work,check=True,env=env)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--global-dir',type=Path,default=os.environ.get('WP01_GLOBAL'))
    args=cli.parse_args()
    replay(args.global_dir)
