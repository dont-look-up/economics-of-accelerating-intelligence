"""Verify and optionally re-create the 109-file draft 0.1 without Git or a network."""
import argparse
from hashlib import sha256, sha1
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TREE = '958bc0f6494c13956e1b1c0477c4683016fc8be8'
MANIFEST = 'series/SHA256SUMS'
TRACE = 'series/verification.txt'
NAV = 'archive/0.1/navigation.json'


def git_object(kind, content):
    return sha1(kind+b' '+str(len(content)).encode('ascii')+b'\0'+content).digest()


def tree(folder):
    data = []
    for key, obj in folder.items():
        raw = key.encode()
        if isinstance(obj, dict):
            data.append((raw+b'/', b'40000 '+raw+b'\0'+tree(obj)))
        else:
            data.append((raw, b'100644 '+raw+b'\0'+git_object(b'blob',obj)))
    return git_object(b'tree', b''.join(x for _,x in sorted(data)))


def image():
    nav = (ROOT/NAV).read_bytes()
    if sha256(nav).hexdigest() != '06b3d85677f486d44f9f0b543b87c5698300e8c26e0165fde6c67feff3be9b95':
        raise ValueError('archived navigation bytes changed')
    original = json.loads(nav)
    files = {n:(ROOT/n).read_bytes() for n in (MANIFEST,TRACE)}
    if sha256(files[MANIFEST]).hexdigest() != '08011fd1de0c7a275073b0c2b8e4575052e460539a395a078e2bd9bcc031422e':
        raise ValueError('original manifest changed')
    for s in files[MANIFEST].decode().splitlines():
        h,n = s.split('  ',1)
        if n in files or Path(n).is_absolute() or '..' in Path(n).parts:
            raise ValueError(n)
        b = original[n].encode('utf-8') if n in original else (ROOT/n).read_bytes()
        if sha256(b).hexdigest() != h:
            raise ValueError('unexpected change in draft 0.1 '+n)
        files[n] = b
    if not set(original).issubset(files) or len(files) != 109:
        raise ValueError('wrong extent of historical snapshot')
    nested = {}
    for p,b in files.items():
        current = nested
        for d in Path(p).parts[:-1]:
            current = current.setdefault(d,{})
        current[Path(p).name] = b
    if tree(nested).hex() != TREE:
        raise ValueError('reconstructed historical tree mismatch')
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export',type=Path,help='new directory to receive original 109 files')
    args = parser.parse_args()
    files = image()
    print('Draft 0.1 verified',len(files),'files, tree',TREE)
    if args.export:
        args.export.mkdir(parents=True,exist_ok=False)
        for n,b in files.items():
            d = args.export/n
            d.parent.mkdir(parents=True,exist_ok=True)
            d.write_bytes(b)
        print('Restored',args.export)


if __name__ == '__main__':
    main()
