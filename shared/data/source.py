"""Acquire public data as inert bytes. Never execute upstream files.

Offline default. A changing provider URL must match the pinned digest or fail.
Python 3.10+ standard library. Run with --help for options.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / 'sources.json').read_text(encoding='utf-8'))


def validate(path, spec):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != spec["sha256"] or len(raw) != spec["bytes"]:
        raise ValueError(f"{path.name}: revision or corruption. Use the specified vintage.")
    if "git_blob" in spec:
        tag = b'blob ' + str(len(raw)).encode() + b'\0' + raw
        if hashlib.sha1(tag).hexdigest() != spec["git_blob"]:
            raise ValueError(f"{path.name}: unexpected Git blob")
    return path


def checked(folder, key):
    return validate(Path(folder) / key, PINS[key])


def download(folder, name, spec):
    dest = folder / name
    if not dest.exists():
        url = spec["url"]
        if not url.startswith(('https://raw.githubusercontent.com/', 'https://api.worldbank.org/',
                               'https://ec.europa.eu/eurostat/statistics-explained/images/')):
            raise ValueError(f"unrecognized input host for {name}")
        folder.mkdir(exist_ok=True, parents=True)
        request = Request(url, headers={'User-Agent': 'EAIntelligence-replication/0.2'})
        with urlopen(request, timeout=180) as response:
            data = response.read(spec['bytes'] + 1)
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            candidate = Path(tmp) / name
            candidate.write_bytes(data)
            validate(candidate, spec)
            candidate.replace(dest)
    return validate(dest, spec)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--fetch", action="store_true", help="Download missing files")
    parser.add_argument("--panel", choices=("G", "P", "all"), default='all')
    parser.add_argument("--eurostat", action="store_true", help="Include the two mutable workbook URLs")
    parser.add_argument("--live-age", action="store_true",
                        help="Also check the volatile age ZIP. A frozen 2024 extract ships separately.")
    args = parser.parse_args()
    for name, spec in PINS.items():
        if args.panel != 'all' and spec['panel'] != args.panel:
            continue
        if name == 'age.zip' and not args.live_age:
            continue
        if name.endswith('.xlsx') and not args.eurostat:
            continue
        if args.fetch:
            download(args.folder, name, spec)
        print(checked(args.folder, name), "OK")


if __name__ == "__main__":
    main()
