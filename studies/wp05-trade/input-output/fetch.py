"""Check the external OECD source snapshots. Network only with --download."""
import argparse
from hashlib import sha256
from pathlib import Path
import gzip
import os
import tempfile
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
ICIO = ("https://raw.githubusercontent.com/AadityaPala0211/International_Trade_Shock_Analysis/"
        "311e4c03398a9f97de901d34a719991259d02cb1/data/")
LABOR = ("https://raw.githubusercontent.com/DiogoRibeiro7/Medium-Blog/"
         "0d408bdb3f20e2267f037751f85b50aea30fd838/china-manufacturing-labour-costs/data/raw/")
EXPANDED = {
    "oecd_tim.csv.gz":"e629bd772680ac2e80d850a2b9592d75e22fbdc6d66fd355193d759c1b22eeca",
    "oecd_tiva.csv.gz":"ee265a57cf42612a8061788acbf4479031eb79b9a8e541b1ca76728f394c9e48"
}
URLS = {name:ICIO+name for name in ("2019_SML.csv","2022_SML.csv","ReadMe_ICIO_small.xlsx")}
URLS.update({name:LABOR+name for name in EXPANDED})


def digest(stream):
    h = sha256()
    while data := stream.read(1048576):
        h.update(data)
    return h.hexdigest()


def verify(path, expected):
    with path.open("rb") as fp:
        if digest(fp) != expected:
            raise ValueError(f"SHA-256 mismatch in {path}")
    if path.name in EXPANDED:
        with gzip.open(path, "rb") as fp:
            if digest(fp) != EXPANDED[path.name]:
                raise ValueError(f"uncompressed checksum mismatch in {path}")


def sources(dest, download=False):
    hashes = {line.split()[1]:line.split()[0] for line in
              (ROOT/"RAW.sha256").read_text(encoding="ascii").splitlines()}
    if set(hashes) != set(URLS):
        raise ValueError("unexpected source manifest")
    if download:
        dest.mkdir(parents=True, exist_ok=True)
    for name, url in URLS.items():
        path = dest / name
        if download and not path.exists():
            # Check before installing a file. Do not replace unexpected local data.
            with tempfile.TemporaryDirectory(dir=dest) as d:
                tmp = Path(d)/name
                req = Request(url,headers={"Accept-Encoding":"identity",
                                          "User-Agent":"WP05-IO-reproduction/0.2"})
                with urlopen(req,timeout=180) as response, tmp.open("wb") as target:
                    while block := response.read(1048576):
                        target.write(block)
                        if target.tell() > 100000000:
                            raise ValueError("longer than any expected snapshot")
                verify(tmp, hashes[name])
                os.link(tmp,path)
        verify(path,hashes[name])
        print("verified", name)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",type=Path,default=ROOT/"build/source")
    parser.add_argument("--download",action="store_true",
                        help="download absent snapshots from the public mirrors")
    parser.add_argument("--urls",action="store_true",help="print URLs and exit")
    opts=parser.parse_args()
    if opts.urls:
        print(*URLS.values(),sep="\n")
    else:
        sources(opts.source, opts.download)
