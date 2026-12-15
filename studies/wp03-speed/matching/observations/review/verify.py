"""Review entry point. Does not import the study implementation."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent


def run(chapter,frontier):
    if not __debug__ or sys.version_info<(3,10):
        raise ValueError("Use Python 3.10+ with assertions enabled")
    for line in (HERE/"SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest,name=line.split(maxsplit=1)
        if sha256((HERE/name).read_bytes()).hexdigest()!=digest:
            raise RuntimeError("Changed review file "+name)
    subprocess.run([sys.executable,"-B",str(HERE/"reconstruct.py"),
                    "--chapter",str(chapter)],check=True)
    subprocess.run([sys.executable,"-B",str(HERE/"coverage/certify.py"),
                    *(["--frontier"] if frontier else [])],check=True)
    print("Independent WP03-L static review complete")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--chapter",type=Path,default=HERE.parents[1])
    parser.add_argument("--frontier",action="store_true")
    args=parser.parse_args()
    run(args.chapter.resolve(),args.frontier)
