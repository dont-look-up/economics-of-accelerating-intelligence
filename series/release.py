"""Reissue collection metadata after review. Run at root before the clean archive test."""
import subprocess, json, hashlib, datetime, platform
from pathlib import Path
assert Path('SERIES_BRIEF.md').is_file()
catalog = {'version':'0.1.0','status':'exploratory','publication':'publications/Research-0.1.pdf','studies':[]}
for p in sorted(Path('studies').glob('wp*')):
    name=p.name[:4].upper()
    catalog['studies'].append(dict(id=name, title=(p/'README.md').read_text().splitlines()[0][2:], entry=str(p/'README.md'),depends_on=['WP05'] if name=='WP04' else [],results=sorted(str(f) for f in p.rglob('*.csv'))))
Path('series/catalog.yml').write_text(json.dumps(catalog,indent=2,ensure_ascii=False)+'\n')
info=dict(id='collection-0.1-verification',prepared_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
          environment=dict(python=platform.python_version(),node=subprocess.check_output(['node','-v'],text=True).strip(),os=platform.system()),
          inputs='series/SHA256SUMS',command='make series',seed=None,
          source_snapshot='0ee17dff64d66270bd5cd2ff8a1f37aeaaa27fdb',
          protocol_wp03='69f7229dcb7adf4e72acfb5ee7eb0a9d154b2796',
          diagnostics='Deterministic. See STATUS.md for validity boundaries. The verification log is separate.')
Path('series/run.json').write_text(json.dumps(info,indent=2)+'\n')
files=subprocess.check_output(['git','ls-files'],text=True).splitlines()
with open('series/SHA256SUMS','w') as f:
    for s in sorted(set(files+['series/catalog.yml','series/run.json'])):
        if s in ['series/SHA256SUMS','series/verification.txt']:
            continue
        f.write(hashlib.sha256(Path(s).read_bytes()).hexdigest()+'  '+s+'\n')
