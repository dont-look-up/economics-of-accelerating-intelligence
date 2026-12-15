"""Replay WP06-B internal reviewer archive in its final chapter or a staging path."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent

def main(root,only):
    if not __debug__ or sys.version_info<(3,10):
        raise RuntimeError("Use Python 3.10 or later with assertions enabled")
    for base,name in ((HERE,"SHA256SUMS"),(root,"MODEL.sha256")):
        for line in (base/name).read_text(encoding="utf-8").splitlines():
            code,key=line.split(maxsplit=1)
            if sha256((base/key).read_bytes()).hexdigest()!=code:
                raise RuntimeError(f"Checksum mismatch for {key}")
    commands=["first_pass.py","verify_sources.py","dynamics/verify_model.py"]
    if not only:
        commands.extend(["compare_us.py","dynamics/compare_model.py"])
    for cmd in commands:
        args=["--chapter",str(root)] if cmd!="dynamics/verify_model.py" else []
        subprocess.run([sys.executable,"-B",str(HERE/cmd),*args],check=True)
    print("WP06-B reviewer replay complete")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--chapter",type=Path,default=HERE.parent)
    p.add_argument("--without-results",action="store_true",
                   help="Do not read study result tables. Recompute both first passes.")
    args=p.parse_args()
    main(args.chapter.resolve(),args.without_results)
