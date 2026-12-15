"""Optional public retrieval of the fixed source objects. No credentials or code execution."""
import argparse
import hashlib
from pathlib import Path
import urllib.request
from urllib.parse import quote

from common import RAW, BASE, require, verify
from vintage import EXTRA


def fetch(destination, check_only):
    verify('DESIGN.sha256')
    verify('VINTAGE.sha256')
    refs = {**RAW, **EXTRA}
    for key, item in sorted(refs.items()):
        root = item['repo']
        require(root in ('open-numbers/ddf--ilo--ilostat',
                         'open-numbers/ddf--open_numbers--world_development_indicators'), 'bad origin')
        url = 'https://raw.githubusercontent.com/'+root+'/'+item['ref']+'/'+quote(item['path'])
        path = destination/(key+'.csv')
        present = path.exists()
        if present:
            data = path.read_bytes()
        elif check_only:
            raise FileNotFoundError(path)
        else:
            with urllib.request.urlopen(url, timeout=75) as response:
                data = response.read(item['size']+1)
        git = hashlib.sha1(('blob '+str(len(data))+'\0').encode('ascii')+data).hexdigest()
        require(len(data)==item['size'] and git==item['sha'] and
                hashlib.sha256(data).hexdigest()==item['sha256'], 'source mismatch '+key)
        if not present:
            destination.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as fp:
                fp.write(data)
        print(key, len(data), item['sha256'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder', type=Path, default=BASE/'build/source')
    p.add_argument('--check-only', action='store_true', help='Verify existing files without network I/O.')
    args=p.parse_args()
    fetch(args.folder,args.check_only)
