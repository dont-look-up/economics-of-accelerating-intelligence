"""Run draft 0.2 checks in an isolated copy. Python standard library, no downloads."""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
CAT = json.loads((ROOT/'series/catalog.yml').read_text(encoding='utf-8'))
INDEX = {r['id']:r for r in CAT['records']}
REBUILD_ROOT = {'WP01-F','WP01-R','WP05-T2'}
# The lists are executable arguments. Paths after @ select an inner directory.
STEPS = {
    'WP01-G': ['-m unittest -v','review/dual/independent.py','review/dual/compare.py',
               'review/dual/witnesses.py','review/reconcile.py','@review/hidden check.py',
               '@employment -m unittest -v','@employment #','@review/hidden #'],
    'WP03-C': ['-m unittest -v','historical/test_history.py',
               '@validation validate.py ../data/flows.csv',
               '@validation certificate.py ../data/flows.csv','@validation -m unittest -v',
               '@validation #','@interruption verify.py','@interruption -m unittest -v',
               '@earlier -m unittest -v','@persistence replay.py',
               '@persistence/review verify.py ../..','@persistence/review #',
               '@persistence/review # FIRST.sha256','# persistence/review/inputs.sha256',
               '@adverse replicate.py','@adverse/review verify.py','@adverse/review #'],
    'WP03-R': ['compare.py','@review/clock #','gains.py','figures.py','-m unittest -v',
               '@review/shape #'],
    'WP05-T2': ['replicate.py','compare_t3.py ../network'],
    'WP05-T3': ['verify.py'],
    'WP05-T4': ['compute.py','certificate.py','certificate.py --verify-only','review_checks.py',
                '-m unittest -v'],
    'WP06-C': ['independent.py','calculate.py','test_model.py'],
    'WP07-D': ['verify.py'],
    'WP07-H': ['verify.py'],
}


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def hashfile(p):
    return sha256(p.read_bytes()).hexdigest()


def verify_manifest(directory, name='SHA256SUMS'):
    seen=set()
    for r in (directory/name).read_text(encoding='utf-8').splitlines():
        if not r.strip():
            continue
        h,n = r.split(maxsplit=1)
        n=n.lstrip('*')
        if n in seen or hashfile(directory/n)!=h:
            raise ValueError('digest mismatch '+n)
        seen.add(n)
    if not seen:
        raise ValueError('empty manifest')
    return len(seen)


def resources():
    q=resource.getrusage(resource.RUSAGE_CHILDREN)
    return q.ru_utime+q.ru_stime, q.ru_maxrss


def run_chapter(stage, spec, args, logs):
    name=spec['id']
    folder=stage/spec['folder']
    t0=time.monotonic()
    c0=resources()[0]
    entry={'id':name,'start_utc':stamp(),'phase':args.phase,'public_record':spec['file_commit'],
           'design_sha256':spec['design_sha256'],'commands':[],'status':'running'}
    def launch(argv, base=folder):
        print('   ',base.relative_to(stage),*argv,flush=True)
        entry['commands'].append([str(base.relative_to(stage)),*argv])
        cmd=[sys.executable if x=='python3' else x for x in argv]
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
        p=subprocess.run(cmd,cwd=base,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        txt=p.stdout.decode(errors='replace')
        if logs:
            with (logs/(name+'.log')).open('a',encoding='utf8') as log:
                log.write(txt)
        if args.verbose:
            print(txt,flush=True)
        if p.returncode:
            print(txt[-3500:],file=sys.stderr)
            raise RuntimeError('failed command '+' '.join(argv))
        for line in txt.splitlines():
            if 'skipped=' in line or line.startswith(('Warning:', 'SKIP ', 'Skipped ', 'SKIPPED ')):
                entry.setdefault('notices',[]).append(line[:250])

    try:
        if hashfile(folder/spec['design'])!=spec['design_sha256']:
            raise ValueError('design digest')
        if spec['publication'] and hashfile(folder/spec['publication'])!=spec['pdf_sha256']:
            raise ValueError('archived PDF digest')
        if args.phase in ('analysis','all'):
            for step in STEPS.get(name,['replicate.py']):
                words=step.split()
                base=folder
                if words[0].startswith('@'):
                    base=folder/words.pop(0)[1:]
                if words[0]=='#':
                    verify_manifest(base,*words[1:])
                else:
                    launch(['python3','-B',*words],base)
            if (folder/'SHA256SUMS').exists():
                entry['manifest_entries']=verify_manifest(folder)
        if args.phase in ('paper','all') and spec['publication']:
            path=folder/'build/paper.pdf'
            if (folder/'build-paper.sh').exists():
                if name in REBUILD_ROOT:
                    path=folder/'paper.pdf'
                    path.unlink()
                launch(['sh','build-paper.sh'])
            else:
                path.parent.mkdir(exist_ok=True)
                for _ in range(2):
                    launch(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',
                            '-output-directory=build','paper.tex'])
                txt=path.with_suffix('.log').read_text(errors='replace')
                for issue in ('Overfull','undefined references','multiply defined','Rerun to get'):
                    if issue in txt:
                        raise ValueError('typesetting '+issue)
            if path.read_bytes()[:5]!=b'%PDF-':
                raise ValueError('no PDF')
            entry['rebuilt_pdf_sha256']=hashfile(path)
            if entry['rebuilt_pdf_sha256']!=spec['pdf_sha256']:
                if args.allow_pdf_drift:
                    entry.setdefault('notices',[]).append('Nonidentical PDF bytes, inspect layout manually')
                else:
                    raise ValueError('PDF differs from the archive')
        entry['status']='pass'
    except Exception as exc:
        entry['status']='fail'
        entry['reason']=str(exc).replace(str(stage),'<stage>')[:240]
        print(name,'FAILED',entry['reason'],file=sys.stderr,flush=True)
    c1,rss=resources()
    entry.update(end_utc=stamp(),wall_seconds=round(time.monotonic()-t0,3),
                 child_cpu_seconds=round(c1-c0,3),child_high_water=round(rss))
    print(name,entry['status'],entry['wall_seconds'],flush=True)
    return entry


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('ids',nargs='*',help='record or family ids, no arguments selects all')
    parser.add_argument('--list',action='store_true')
    parser.add_argument('--phase',choices=('analysis','paper','all'),default='all')
    parser.add_argument('--allow-pdf-drift',action='store_true',help='record changed PDF bytes as a warning')
    parser.add_argument('--verbose',action='store_true')
    parser.add_argument('--logs',type=Path,help='new directory outside sources or under build/')
    args=parser.parse_args()
    if args.list:
        for n,row in INDEX.items():
            print(n,row['question'])
        return
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    if len(INDEX)!=len(CAT['records']):
        raise ValueError('duplicate record id')
    names=[]
    for kw in args.ids or ['']:
        matched=[n for n in INDEX if n==kw or (kw not in INDEX and (not kw or n.startswith(kw+'-')))]
        if not matched:
            parser.error('unrecognized id '+kw)
        names.extend(n for n in matched if n not in names)
    if args.logs:
        args.logs=args.logs.resolve()
        if args.logs.is_relative_to(ROOT) and not args.logs.is_relative_to(ROOT/'build'):
            parser.error('use build/ for logs inside the repository')
        args.logs.mkdir(parents=True,exist_ok=False)
    info={'start_utc':stamp(),'system':platform.system(),'machine':platform.machine(),
          'python':platform.python_version(),'universal_random_seed':None,
          'rss_unit':'bytes' if sys.platform=='darwin' else 'OS units',
          'catalog_sha256':hashfile(ROOT/'series/catalog.yml'),'records':[]}
    with TemporaryDirectory() as tmp:
        stage=Path(tmp)/'check'
        shutil.copytree(ROOT,stage,ignore=shutil.ignore_patterns('.git','build','__pycache__','*.pyc','.DS_Store'))
        for name in names:
            r=run_chapter(stage,INDEX[name],args,args.logs)
            info['records'].append(r)
            if args.logs:
                (args.logs/'run.json').write_text(json.dumps(info,indent=2)+'\n')
    info['end_utc']=stamp()
    if args.logs:
        (args.logs/'run.json').write_text(json.dumps(info,indent=2)+'\n')
    failures=[r['id'] for r in info['records'] if r['status']!='pass']
    if failures:
        raise SystemExit('Unresolved '+', '.join(failures))
    print('Completed',len(names),'records')


if __name__=='__main__':
    main()
