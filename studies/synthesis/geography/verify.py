"""SYN-G. Verify local integrity, re-create the results, exercise independent checks."""
import argparse
import subprocess
import sys
from pathlib import Path
from common import BASE, verify, require, read
from cohorts import Frame
import compare_review
import replay


def run(script,*args):
    subprocess.run([sys.executable,'-B',str(BASE/script),*args],cwd=BASE,check=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--studies', type=Path, help='Directory with other studies at recorded revisions')
    p.add_argument('--raw', type=Path, help='The 27 pinned upstream CSVs')
    p.add_argument('--node', action='store_true', help='Check the embedded reader calculations in Node')
    p.add_argument('--paper', action='store_true', help='Compile with the series preamble')
    p.add_argument('--solve', action='store_true', help='Also recompute every exact optimizer path')
    a = p.parse_args()
    require(sys.flags.optimize == 0,'Please run Python without optimization')
    verify('SHA256SUMS')
    claims=read(BASE/'claims.csv')
    require(len({row['claim_id'] for row in claims})==len(claims)==24,'claim inventory')
    for row in claims:
        require(None not in row and all(row.values()), 'missing claim field')
        for field in ('implementation','reproduction'):
            for label in row[field].split():
                require((BASE/label).is_file(),'evidence missing '+label)
    if a.studies:
        for script in ('extract.py','attributes.py'):
            run(script, '--studies', a.studies.resolve())
    if a.raw:
        run('fetch.py','--check-only','--folder', a.raw.resolve())
        for script in ('extract.py','attributes.py','vintage.py'):
            run(script,'--raw',a.raw.resolve())
    if a.solve:
        for script in ('certify.py','pivotal.py','small_sets.py','vintage.py','slack.py'):
            run(script,'--solve')
    replay.regenerate()
    run('test_geography.py')
    run('catalog.py')
    print('Independent first pass',compare_review.audit(Frame()))
    r = BASE/'review'
    verify('review/DUAL.sha256', r)
    other = subprocess.check_output([sys.executable,'-B','dual.py','..'],cwd=r)
    require(other==(r/'dual.txt').read_bytes(),'second implementation of four LP checks')
    if a.node:
        subprocess.run(['node','--test','test-reader.cjs'],cwd=BASE,check=True)
    if a.paper:
        subprocess.run(['sh','build-paper.sh'],cwd=BASE,check=True)
    print('SYN-G passed')


if __name__=='__main__':
    main()
