"""Run the complete WP03-C calendar record, including internal checks."""
from pathlib import Path
import csv
import hashlib
import sys
import subprocess
import time

ROOT = Path(__file__).resolve().parent


def verify(folder, filename='SHA256SUMS'):
    p = ROOT/folder
    seen = set()
    for line in (p/filename).read_text(encoding='utf8').splitlines():
        if not line.strip():
            continue
        h, name = line.split(maxsplit=1)
        name = name.lstrip('*')
        if name in seen or hashlib.sha256((p/name).read_bytes()).hexdigest()!=h:
            raise ValueError(name)
        seen.add(name)
    if not seen:
        raise ValueError(filename)
    print('Verified',folder,filename,len(seen),flush=True)


def runs(folder, *commands):
    for command in commands:
        print(folder,command,flush=True)
        t=time.monotonic()
        subprocess.run([sys.executable,'-B',*command.split()],cwd=ROOT/folder,check=True)
        print('completed',command,round(time.monotonic()-t,2),'s',flush=True)


def main():
    if not __debug__:
        raise SystemExit('Assertions required')
    for part in ('validation','persistence/review','adverse/review','attribution/review'):
        verify(part)
    verify('persistence/review','FIRST.sha256')
    verify('.','persistence/review/inputs.sha256')
    verify('attribution','DESIGN.sha256')
    runs('.','-m unittest -v','historical/test_history.py')
    runs('validation','validate.py ../data/flows.csv','certificate.py ../data/flows.csv','-m unittest -v')
    verify('validation')
    runs('interruption','verify.py','-m unittest -v')
    runs('earlier','-m unittest -v')
    runs('persistence','replay.py')
    runs('persistence/review','verify.py ../..')
    runs('adverse','replicate.py')
    runs('adverse/review','verify.py')
    runs('attribution','-m unittest -v')
    runs('attribution/review','verify.py')
    runs('.','exhibits.py')
    with (ROOT/'claims.csv').open(encoding='utf8',newline='') as f:
        ids=set()
        for r in csv.DictReader(f):
            assert None not in r and all(r.values()) and r['id'] not in ids
            ids.add(r['id'])
            for name in r['evidence'].split('|'):
                assert (ROOT/name).is_file(), name
        assert len(ids)>=15
    if (ROOT/'SHA256SUMS').is_file():
        verify('.')
    print('WP03-C complete')


if __name__=='__main__':
    main()
