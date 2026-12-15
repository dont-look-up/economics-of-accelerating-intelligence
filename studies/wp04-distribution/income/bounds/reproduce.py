"""Run the standalone referee checks in a temporary directory."""
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory

ROOT=Path(__file__).resolve().parent

def compare(cmd,filename):
    result=run(cmd,check=True,capture_output=True,cwd=ROOT)
    if (ROOT/filename).read_bytes()!=result.stdout:
        raise ValueError('Mismatch in '+filename)
    print(filename,'matched',flush=True)

if __name__=='__main__':
    compare([sys.executable,'-B','check.py'],'arithmetic.txt')
    compare([sys.executable,'-B','search_cases.py'],'search.txt')
    with TemporaryDirectory() as tmp:
        executable=str(Path(tmp)/'rank_hulls')
        run(['c++','-O3','-std=c++17',str(ROOT/'rank_hulls.cpp'),'-o',executable],check=True)
        compare([executable],'hulls.csv')
