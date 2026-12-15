"""Offline verification of the distributed T3 calculations, manuscript tables and review."""
import argparse
from hashlib import sha256
from pathlib import Path
from subprocess import run
import sys

HERE = Path(__file__).resolve().parent


def verify(manifest, prior=False):
    """The historical index shares unchanged files with the active version."""
    checked = set()
    for line in (HERE/manifest).read_text(encoding='utf-8').splitlines():
        expected, name = line.split(maxsplit=1)
        if name in checked or '..' in Path(name).parts or Path(name).is_absolute():
            raise ValueError(name)
        checked.add(name)
        archived = HERE/'reviewed'/(name+'.txt')
        file = archived if prior and archived.is_file() else HERE/name
        if sha256(file.read_bytes()).hexdigest() != expected:
            raise ValueError(f'Hash mismatch for {name} in {manifest}')
    print(f'{len(checked)} hashes verified in {manifest}',flush=True)
    return checked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--paper',action='store_true',help='also run the series two-pass TeX build')
    args = parser.parse_args()
    if not __debug__:
        raise ValueError('Run without Python optimization')
    files = verify('SHA256SUMS')
    for path in ('verify.py','design.md','extension-design.md','review/SHA256SUMS',
                 'reviewed/SHA256SUMS.txt','paper.tex','test_paper.py','test_integration.py'):
        if path not in files:
            raise ValueError(f'Missing from manifest: {path}')
    verify('reviewed/SHA256SUMS.txt',prior=True)
    verify('review/target-fingerprints.txt',prior=True)
    run([sys.executable,'-B','review/verify.py',str(HERE)], cwd=HERE, check=True)
    run([sys.executable,'-B','-m','unittest','-v','tests','test_audit','test_integration','test_paper'],
        cwd=HERE, check=True)
    if args.paper:
        run(['sh','build-paper.sh'],cwd=HERE,check=True)
        file = HERE/'build/paper.pdf'
        print(f'{sha256(file.read_bytes()).hexdigest()}  build/paper.pdf')


if __name__ == '__main__':
    main()
