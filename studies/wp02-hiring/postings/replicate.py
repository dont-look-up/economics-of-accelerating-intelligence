"""Verify published inputs before offline reconstruction, including review."""
from pathlib import Path
import hashlib,sys,subprocess

HERE = Path(__file__).resolve().parent


def verify(folder,index):
    for line in (HERE/index).read_text().splitlines():
        digest,name = line.split(maxsplit=1)
        assert hashlib.sha256((HERE/folder/name).read_bytes()).hexdigest()==digest,name


def run(folder,*args):
    subprocess.run([sys.executable,'-B',*args],cwd=HERE/folder,check=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    verify('.','SHA256SUMS')
    verify('.','review/delays/target-fingerprints.txt')
    run('.','-m','unittest','-v','test_postings','test_assignment','test_bridge','test_retention','exhibits')
    run('labels','check.py')
    run('scope','check.py')
    run('review/delays','verify.py')
    print('P1-P6: offline reproduction complete')
